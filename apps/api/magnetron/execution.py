"""Durable bounded creation mechanics. All executable providers are fixtures here."""
import time
from sqlalchemy import select, update
from .artifacts import digest
from .contracts import Row
from .db import Checkpoint, Command, Membership, Outbox, Project, uid
from .execution_models import Budget, SpecVersion, Workflow, WorkItem
from .campaign_models import Campaign
from .improvement import structural
from .ports import FixtureProvider, Invocation, UnknownOutcome
from .scope import DomainError, project_scope
from .context import ContextService
from .harnesses.registry import CATALOG, bind_legacy_requirement, science_binding
from .harnesses.language import fixture_science
from .runtime_catalog import default_runtime_registry
from .runtime_contracts import LoadContext
from .runtime_loader import RuntimeLoadError

def fields(record):
    return {c.name: getattr(record, c.name) for c in record.__table__.columns}

class CreationService:
    def __init__(self, sessions, artifacts, policy, provider=None, context=None, runtime=None):
        self.sessions, self.artifacts, self.policy = sessions, artifacts, policy
        self.provider = provider or FixtureProvider()
        self.context = context or ContextService(sessions, artifacts)
        self.runtime = runtime or default_runtime_registry()
        if not self.provider.is_fixture:
            raise ValueError("Live providers are not admitted by this local composition")

    def _scope(self, session, actor, pid, owner=False, edit=False):
        # Serialize short mutations per project, never across provider calls.
        # Distinct projects remain independent; budget updates also use CAS.
        return project_scope(session, actor, pid, owner=owner, edit=edit, lock=owner or edit)

    def _run(self, session, pid, rid):
        run = session.scalar(select(Workflow).where(Workflow.id == rid, Workflow.project_id == pid))
        if not run: raise DomainError(404, "Creation workflow not found")
        return run

    def _event(self, session, pid, kind, **payload):
        session.add(Outbox(project_id=pid, kind=kind, payload={**payload, "evidence_class": "authored_fixture_not_qualified"}))

    def _artifact(self, pid, key, checksum):
        try:
            return self.artifacts.read(pid, key, checksum)
        except (ValueError, FileNotFoundError):
            raise DomainError(409, "Required artifact is missing or corrupt; release remains blocked") from None

    def _latest_spec(self, session, pid):
        return session.scalar(select(SpecVersion).where(SpecVersion.project_id == pid).order_by(SpecVersion.sequence.desc()).limit(1))

    def _current(self, session, project, run):
        spec = self._latest_spec(session, project.id)
        try:
            return spec is not None and spec.id == run.spec_id and spec.digest == run.spec_digest and spec.digest == digest(spec.payload) and spec.payload.get("science") == bind_legacy_requirement(project.id, spec.payload) and spec.payload.get("runtime") == self._runtime_binding(project.id, spec.payload) and run.policy_digest == self.policy.fingerprint and project.head == run.head_at_start and self.context.current_binding(session, project.id, run.id)
        except RuntimeLoadError:
            return False

    def _runtime_context(self, pid, payload, phase="research"):
        return LoadContext(project_id=pid, family=payload["family"], mode=payload["task_mode"], phase=phase,
            purpose="development", requirement_digest=payload["science"]["requirement_digest"])

    def _runtime_binding(self, pid, payload):
        if not self.runtime.has_recipe(pid, payload["family"], payload["task_mode"]):
            return None
        return self.runtime.verified_binding(self._runtime_context(pid, payload))

    def _revision(self, session, run, expected):
        if session.execute(update(Workflow).where(Workflow.id == run.id, Workflow.revision == expected).values(revision=expected + 1)).rowcount != 1:
            raise DomainError(409, "Workflow changed. Reload before continuing.")
        session.refresh(run)

    def _command(self, session, pid, key, action, payload):
        checksum = digest({"action": action, "payload": payload})
        old = session.get(Command, (pid, key))
        if old and old.digest != checksum: raise DomainError(409, "Command key was used with different content")
        return checksum, old.result if old else None

    def _remember(self, session, pid, key, checksum, result):
        session.add(Command(project_id=pid, key=key, digest=checksum, result=result))

    def _binding(self, session, run, phase, ceiling, authorized_by):
        binding = self.context.binding(session, run.project_id, run.id)
        return digest({"project": run.project_id, "spec": run.spec_digest, "context": binding.digest if binding else None, "policy": run.policy_digest, "preview": run.preview_digest if phase == "production" else None, "phase": phase, "unit": self.policy.unit, "rights": "authored-fixtures-only-v1", "ceiling": ceiling, "authorized_by": authorized_by})

    def _grant_current(self, session, run, budget):
        membership = session.get(Membership, (run.project_id, budget.authorized_by))
        return membership is not None and membership.role == "owner" and budget.workflow_id == run.id and budget.project_id == run.project_id and budget.binding_digest == self._binding(session, run, budget.phase, budget.ceiling, budget.authorized_by)

    def _reserve(self, session, budget, amount):
        if type(amount) is not int or amount < 1:
            raise DomainError(422, "Reservation must be a positive integer in the authorized unit")
        if session.execute(update(Budget).where(Budget.id == budget.id, Budget.unit == self.policy.unit, Budget.spent + Budget.reserved + amount <= Budget.ceiling).values(reserved=Budget.reserved + amount)).rowcount != 1:
            raise DomainError(409, "The authorized fixture ceiling cannot cover this admission")

    def _queue(self, session, run, budget, offset, quantity):
        self._reserve(session, budget, quantity)
        item = WorkItem(project_id=run.project_id, workflow_id=run.id, budget_id=budget.id, phase=budget.phase, offset=offset, quantity=quantity, reserved=quantity)
        session.add(item); session.flush()
        self._event(session, run.project_id, "FixtureWorkRequested", operation_id=item.id, workflow_id=run.id, quantity=quantity)
        return item

    def _settle(self, session, item, actual):
        if actual < 0 or actual > item.reserved:
            raise DomainError(409, "Receipt exceeds reserved exposure; reconciliation required")
        changed = session.execute(update(Budget).where(Budget.id == item.budget_id, Budget.reserved >= item.reserved).values(reserved=Budget.reserved - item.reserved, spent=Budget.spent + actual)).rowcount
        if changed != 1: raise DomainError(409, "Reservation is not available for settlement")

    def overview(self, actor, pid):
        with self.sessions() as session:
            project = self._scope(session, actor, pid)
            specs = session.scalars(select(SpecVersion).where(SpecVersion.project_id == pid).order_by(SpecVersion.sequence.desc()).limit(10)).all()
            runs = session.scalars(select(Workflow).where(Workflow.project_id == pid).order_by(Workflow.created_at.desc()).limit(5)).all()
            run_ids = [run.id for run in runs]
            items = session.scalars(select(WorkItem).where(WorkItem.project_id == pid, WorkItem.workflow_id.in_(run_ids)).order_by(WorkItem.created_at)).all()
            budgets = session.scalars(select(Budget).where(Budget.project_id == pid, Budget.workflow_id.in_(run_ids))).all()
            ready, reason = self.context.readiness(session, pid)
            return {"capability": CATALOG[project.family].model_dump(mode="json"), "science_binding": science_binding(project.family), "context": {"ready": ready, "reason": reason}, "specs": [fields(s) for s in specs], "workflows": [fields(r) for r in runs], "operations": [{k:v for k,v in fields(i).items() if k != "lease_token"} for i in items], "budgets": [fields(b) for b in budgets], "policy": self.policy.model_dump(), "history_window": {"workflows": 5, "specs": 10, "older_records_preserved": True}, "real_production_eligible": False}

    def save_spec(self, actor, pid, body):
        with self.sessions.begin() as session:
            project = self._scope(session, actor, pid, owner=True)
            payload = {k: v for k, v in body.model_dump().items() if k != "expected_project_revision"}
            payload.update(goal=project.goal, family=project.family, task_mode=project.mode)
            payload["science"] = bind_legacy_requirement(pid, payload)
            try:
                payload["runtime"] = self._runtime_binding(pid, payload)
            except RuntimeLoadError:
                raise DomainError(409, "Reviewed runtime instructions are unavailable; no requirement was saved") from None
            if payload["quantity"] < len(payload["coverage"]): raise DomainError(422, "Quantity must accommodate the requested coverage slices")
            if session.execute(update(Project).where(Project.id == pid, Project.revision == body.expected_project_revision).values(revision=Project.revision + 1)).rowcount != 1:
                raise DomainError(409, "Project changed. Reload the current requirement.")
            prior = self._latest_spec(session, pid)
            spec = SpecVersion(project_id=pid, sequence=prior.sequence + 1 if prior else 1, payload=payload, digest=digest(payload))
            session.add(spec); session.flush()
            for run in session.scalars(select(Workflow).where(Workflow.project_id == pid, Workflow.status.not_in(["released", "canceled"]))):
                run.status = "stale"; run.revision += 1
                for item in session.scalars(select(WorkItem).where(WorkItem.workflow_id == run.id, WorkItem.status == "queued")):
                    self._settle(session, item, 0); item.status = "canceled"
            self._event(session, pid, "RequirementVersioned", spec_digest=spec.digest, version=spec.sequence)
            return fields(spec)

    def authorize_research(self, actor, pid, body, key):
        from .verifier_models import CustomVerifier
        with self.sessions.begin() as session:
            self._scope(session,actor,pid,owner=True)
            if session.scalar(select(CustomVerifier.id).where(CustomVerifier.project_id==pid,CustomVerifier.active.is_(True))):
                raise DomainError(409,'Use the semantic creation workflow so active custom verifier criteria cannot be bypassed by the earlier fixture bridge')
            project = self._scope(session, actor, pid, owner=True)
            if session.scalar(select(Campaign.id).where(Campaign.project_id==pid,Campaign.state.not_in(['released','canceled','held','changes_requested']))):
                raise DomainError(409,'A seven-family dataset workflow already owns creation; resolve it before another controller starts')
            checksum, old = self._command(session, pid, key, "fixture_research", body.model_dump())
            if old: return old
            spec = self._latest_spec(session, pid)
            if not spec or spec.id != body.spec_id or spec.digest != body.spec_digest:
                raise DomainError(409, "Research must bind the current requirement version")
            if spec.digest != digest(spec.payload) or spec.payload.get("science") != bind_legacy_requirement(pid, spec.payload):
                raise DomainError(409, "Contract or evaluator versions changed. Save and review a new requirement before research.")
            try:
                if spec.payload.get("runtime") != self._runtime_binding(pid, spec.payload):
                    raise RuntimeLoadError("Runtime binding changed")
            except RuntimeLoadError:
                raise DomainError(409, "Recipe, skill review or runtime policy changed; renew the requirement before research") from None
            if session.scalar(select(WorkItem.id).where(WorkItem.project_id == pid, WorkItem.status.in_(["executing", "unknown"])).limit(1)):
                raise DomainError(409, "Existing possible execution must be reconciled before new research admission")
            if session.scalar(select(Workflow.id).where(Workflow.project_id == pid, Workflow.spec_id == spec.id, Workflow.status.not_in(["released", "canceled", "stale"])).limit(1)):
                raise DomainError(409, "This requirement already has an active workflow. Reload or resolve it before starting another.")
            if project.family != "Language & Reasoning": raise DomainError(422, "Only the language fixture is executable; other families remain unqualified")
            if spec.payload["quantity"] > self.policy.maximum_fixture_rows: raise DomainError(422, "Requested quantity exceeds this development execution policy")
            preview_count = min(self.policy.preview_size, spec.payload["quantity"])
            if body.ceiling < preview_count: raise DomainError(422, "Research ceiling must cover the disclosed fixture preview units")
            run = Workflow(project_id=pid, spec_id=spec.id, spec_digest=spec.digest, policy_digest=self.policy.fingerprint, head_at_start=project.head)
            session.add(run); session.flush()
            self.context.bind(session, pid, run.id)
            budget = Budget(project_id=pid, workflow_id=run.id, phase="research", ceiling=body.ceiling, authorized_by=actor, binding_digest=self._binding(session, run, "research", body.ceiling, actor))
            session.add(budget); session.flush()
            self._queue(session, run, budget, 0, preview_count)
            self._event(session, pid, "FixtureResearchAuthorized", workflow_id=run.id, spec_digest=spec.digest)
            result = {"workflow_id": run.id}
            self._remember(session, pid, key, checksum, result)
            return result

    def preview(self, actor, pid, rid):
        with self.sessions() as session:
            self._scope(session, actor, pid)
            run = self._run(session, pid, rid)
            if not run.preview_key: raise DomainError(409, "Preview is not available")
            return self._artifact(pid, run.preview_key, run.preview_digest)

    def accept_direction(self, actor, pid, rid, body):
        with self.sessions.begin() as session:
            project = self._scope(session, actor, pid, edit=True)
            run = self._run(session, pid, rid)
            if run.status != "preview_ready" or run.preview_digest != body.preview_digest or not self._current(session, project, run):
                raise DomainError(409, "This preview cannot be accepted under the current versions")
            self._revision(session, run, body.expected_revision)
            run.status = "direction_accepted"
            self._event(session, pid, "FixtureDirectionAccepted", workflow_id=run.id, preview_digest=run.preview_digest)
            return fields(run)

    def authorize_production(self, actor, pid, rid, body, key):
        with self.sessions.begin() as session:
            project = self._scope(session, actor, pid, owner=True)
            checksum, old = self._command(session, pid, key, "fixture_production", {"workflow_id": rid, **body.model_dump()})
            if old: return old
            run = self._run(session, pid, rid)
            if run.status != "direction_accepted" or run.preview_digest != body.preview_digest or not self._current(session, project, run):
                raise DomainError(409, "Current preview direction and requirement versions are required")
            spec = session.get(SpecVersion, run.spec_id)
            if body.ceiling < spec.payload["quantity"]: raise DomainError(422, "Production ceiling is below the disclosed total fixture units")
            preview = self._artifact(pid, run.preview_key, run.preview_digest)
            checks = structural(preview["rows"])
            if checks["blank_rows"] or checks["duplicates"] or checks["split_leakage_groups"]:
                raise DomainError(409, "Preview has unresolved fixture checks")
            self._revision(session, run, body.expected_revision)
            budget = Budget(project_id=pid, workflow_id=rid, phase="production", ceiling=body.ceiling, authorized_by=actor, binding_digest=self._binding(session, run, "production", body.ceiling, actor))
            session.add(budget); session.flush()
            run.status = "producing"
            self._queue(session, run, budget, 0, min(self.policy.batch_size, spec.payload["quantity"]))
            self._event(session, pid, "FixtureProductionAuthorized", workflow_id=rid, preview_digest=run.preview_digest)
            result = {"workflow_id": rid}
            self._remember(session, pid, key, checksum, result)
            return result

    def cancel(self, actor, pid, rid, expected):
        with self.sessions.begin() as session:
            self._scope(session, actor, pid, owner=True)
            run = self._run(session, pid, rid)
            if run.status in {"released", "canceled"}: raise DomainError(409, "This workflow has already ended")
            self._revision(session, run, expected)
            run.status = "cancel_requested"
            for item in session.scalars(select(WorkItem).where(WorkItem.workflow_id == rid, WorkItem.status == "queued")):
                self._settle(session, item, 0); item.status = "canceled"
            outstanding = session.scalar(select(WorkItem.id).where(WorkItem.workflow_id == rid, WorkItem.status.in_(["executing", "unknown"])).limit(1))
            if not outstanding: run.status = "canceled"
            self._event(session, pid, "FixtureCancellationRequested", workflow_id=rid)
            return fields(run)

    def work(self, actor, pid, operation_id):
        # Transaction 1: claim and pin intent. Never hold it over provider work.
        with self.sessions.begin() as session:
            project = self._scope(session, actor, pid, owner=True)
            item = session.scalar(select(WorkItem).where(WorkItem.id == operation_id, WorkItem.project_id == pid))
            if not item: raise DomainError(404, "Operation not found")
            if item.status != "queued": return {"operation_id": item.id, "status": item.status, "provider_called": False}
            run = self._run(session, pid, item.workflow_id)
            budget = session.get(Budget, item.budget_id)
            current = self._current(session, project, run)
            if not current or run.status in {"cancel_requested", "canceled", "stale", "held"} or not self._grant_current(session, run, budget):
                item.status = "canceled"; self._settle(session, item, 0)
                if run.status not in {"cancel_requested", "canceled", "stale", "held"}:
                    run.status = "stale" if not current else "held"
                    run.revision += 1
                self._event(session, pid, "FixtureAdmissionStopped", workflow_id=run.id, operation_id=item.id)
                return {"operation_id": item.id, "status": "canceled", "provider_called": False}
            spec = session.get(SpecVersion, run.spec_id)
            try:
                packs = tuple({"row_offset": index, **self.context.row_context(session, pid, run.id, spec.payload["intended_input"] + " " + spec.payload["coverage"][index % len(spec.payload["coverage"])])} for index in range(item.offset, item.offset + item.quantity))
            except DomainError as error:
                item.status, item.issue = "canceled", error.message
                self._settle(session, item, 0)
                run.status = "held"; run.revision += 1
                self._event(session, pid, "ContextGapIdentified", workflow_id=run.id, operation_id=item.id)
                return {"operation_id": item.id, "status": "context_held", "provider_called": False}
            try:
                loaded = self.runtime.prepare(self._runtime_context(pid, spec.payload, item.phase), spec.payload["runtime"])
            except RuntimeLoadError:
                item.status, item.issue = "canceled", "Reviewed runtime instructions changed or are unavailable."
                self._settle(session, item, 0)
                run.status = "held"; run.revision += 1
                self._event(session, pid, "RuntimeAdmissionStopped", workflow_id=run.id, operation_id=item.id)
                return {"operation_id": item.id, "status": "runtime_held", "provider_called": False}
            token = uid()
            if session.execute(update(WorkItem).where(WorkItem.id == item.id, WorkItem.status == "queued").values(status="executing", lease_token=token, lease_expires=int(time.time()) + self.policy.lease_seconds)).rowcount != 1:
                return {"operation_id": item.id, "status": "already_claimed", "provider_called": False}
            invocation = Invocation(item.id, pid, run.id, item.phase, item.offset, item.quantity, tuple(spec.payload["coverage"]), packs, loaded)
        try:
            receipt = self.provider.invoke(invocation)
            if receipt.operation_id != invocation.operation_id or receipt.unit != self.policy.unit or type(receipt.cost) is not int or receipt.cost < 0 or receipt.cost > invocation.quantity or receipt.evidence_class != "authored_fixture_not_qualified" or receipt.observed_provider != "magnetron-fixture" or receipt.observed_model != "authored-template-v2":
                raise UnknownOutcome("Receipt cannot reconcile the admitted fixture attempt")
            rows = [Row.model_validate(row).model_dump() for row in receipt.rows]
            checks = structural(rows)
            if len(rows) != invocation.quantity or len({r["id"] for r in rows}) != len(rows) or checks["blank_rows"] or checks["duplicates"] or checks["split_leakage_groups"] or any(r["split"] != "development" or r["quarantined"] for r in rows):
                raise UnknownOutcome("Returned fixture is incomplete or invalid; preserve exposure for review")
            science = fixture_science(pid, spec.payload["science"]["requirement_digest"], rows, loaded.recipe)
            key, checksum = self.artifacts.put(pid, {"rows": rows, "science": science, "runtime_pack": loaded.model_dump(mode="json"), "runtime_audit": loaded.audit(), "operation_id": invocation.operation_id, "context_packs": list(invocation.context_packs), "evidence_class": receipt.evidence_class, "semantic_quality": "not_measured", "context_use": "retrieval_supplied_to_fixture_not_semantically_validated"})
        except Exception:
            # Submission may have happened. Even an unclassified SDK exception is
            # not permission to purchase a replacement attempt or refund exposure.
            with self.sessions.begin() as session:
                self._scope(session, actor, pid, owner=True)
                item = session.get(WorkItem, invocation.operation_id)
                if item.status == "executing" and item.lease_token == token:
                    item.status = "unknown"; item.issue = "Attempt outcome requires reconciliation; no automatic retry."
                    run = self._run(session, pid, item.workflow_id)
                    if run.status != "cancel_requested": run.status = "held"
                    run.revision += 1
                    self._event(session, pid, "FixtureOutcomeUnknown", workflow_id=run.id, operation_id=item.id)
            return {"operation_id": invocation.operation_id, "status": "unknown", "provider_called": True}
        # Transaction 2: recheck authority/version/cancellation and settle receipt.
        with self.sessions.begin() as session:
            project = self._scope(session, actor, pid, owner=True)
            item = session.get(WorkItem, invocation.operation_id)
            run = self._run(session, pid, item.workflow_id)
            if item.status != "executing" or item.lease_token != token:
                raise DomainError(409, "Lease changed. Captured result must be reconciled before acceptance.")
            item.artifact_key, item.artifact_digest = key, checksum
            item.receipt = {"observed_provider": receipt.observed_provider, "observed_model": receipt.observed_model, "cost": receipt.cost, "unit": receipt.unit, "evidence_class": receipt.evidence_class}
            self._settle(session, item, receipt.cost)
            if not self._current(session, project, run) or not self._grant_current(session, run, session.get(Budget, item.budget_id)) or run.status in {"cancel_requested", "canceled", "stale", "held"}:
                item.status = "quarantined"
                outstanding = session.scalar(select(WorkItem.id).where(WorkItem.workflow_id == run.id, WorkItem.id != item.id, WorkItem.status.in_(["executing", "unknown", "queued"])).limit(1))
                if run.status == "cancel_requested" and not outstanding: run.status = "canceled"
                elif run.status != "canceled": run.status = "held"
            else:
                item.status = "succeeded"
                if item.phase == "research":
                    run.preview_key, run.preview_digest, run.status = key, checksum, "preview_ready"
                else:
                    spec = session.get(SpecVersion, run.spec_id)
                    next_offset = item.offset + item.quantity
                    if next_offset < spec.payload["quantity"]:
                        self._queue(session, run, session.get(Budget, item.budget_id), next_offset, min(self.policy.batch_size, spec.payload["quantity"] - next_offset))
                    else: run.status = "release_review"
            run.revision += 1
            self._event(session, pid, "FixtureAttemptReconciled", workflow_id=run.id, operation_id=item.id, status=item.status, cost_units=receipt.cost, runtime_pack_digest=loaded.fingerprint)
            return {"operation_id": item.id, "status": item.status, "provider_called": True}

    def recover_expired(self, actor, pid):
        with self.sessions.begin() as session:
            self._scope(session, actor, pid, owner=True)
            count = 0
            for item in session.scalars(select(WorkItem).where(WorkItem.project_id == pid, WorkItem.status == "executing", WorkItem.lease_expires < int(time.time()))):
                item.status = "unknown"; item.issue = "Lease expired after possible submission. Reconcile before retrying."
                run = self._run(session, pid, item.workflow_id)
                if run.status != "cancel_requested": run.status = "held"
                run.revision += 1; count += 1
            return {"unknown_operations": count, "automatic_retry": False}

    def release_fixture(self, actor, pid, rid, expected):
        # Independent deterministic release check; customer preference cannot waive it.
        with self.sessions.begin() as session:
            project = self._scope(session, actor, pid, owner=True)
            run = self._run(session, pid, rid)
            if run.status != "release_review" or not self._current(session, project, run): raise DomainError(409, "Current versions and complete fixture execution are required")
            self._revision(session, run, expected)
            spec = session.get(SpecVersion, run.spec_id)
            operations = session.scalars(select(WorkItem).where(WorkItem.workflow_id == rid, WorkItem.phase == "production").order_by(WorkItem.offset)).all()
            budgets = session.scalars(select(Budget).where(Budget.workflow_id == rid)).all()
            if any(b.reserved or not self._grant_current(session, run, b) for b in budgets) or not operations or any(i.status != "succeeded" for i in operations): raise DomainError(409, "Unresolved attempts, exposure or changed approval scope block release")
            rows, row_evidence, runtime_evidence, expected_offset = [], [], [], 0
            for item in operations:
                if item.offset != expected_offset: raise DomainError(409, "Incomplete batch sequence")
                content = self._artifact(pid, item.artifact_key, item.artifact_digest)
                try:
                    expected_runtime = self.runtime.prepare(self._runtime_context(pid, spec.payload, item.phase), spec.payload["runtime"])
                    if content.get("runtime_pack") != expected_runtime.model_dump(mode="json") or content.get("runtime_audit") != expected_runtime.audit():
                        raise RuntimeLoadError("Captured runtime pack is inconsistent")
                except RuntimeLoadError:
                    raise DomainError(409, "Runtime instruction/evidence integrity check failed; fixture release held") from None
                runtime_evidence.append({"operation_id": item.id, **expected_runtime.audit()})
                try:
                    expected_science = fixture_science(pid, spec.payload["science"]["requirement_digest"], content["rows"], expected_runtime.recipe)
                    if content.get("science") != expected_science:
                        raise ValueError("Scientific evidence differs from the pinned rows or evaluator")
                except (ValueError, KeyError, TypeError):
                    raise DomainError(409, "Typed record/evaluation evidence is missing, stale or inconsistent; fixture release held") from None
                row_evidence.extend({"row_id": row["id"], **pack} for row, pack in zip(content["rows"], content["context_packs"], strict=True))
                rows.extend(content["rows"]); expected_offset += item.quantity
            checks = structural(rows)
            if len(rows) != spec.payload["quantity"] or len({r["id"] for r in rows}) != len(rows) or checks["duplicates"] or checks["blank_rows"] or checks["split_leakage_groups"] or set(spec.payload["coverage"]) - set(checks["categories"]):
                raise DomainError(409, "Final fixture quantity, integrity or coverage check failed")
            binding = self.context.binding(session, pid, rid)
            key, checksum = self.artifacts.put(pid, {"schema": "rows-v1", "origin": "creation_fixture", "rows": rows, "science": fixture_science(pid, spec.payload["science"]["requirement_digest"], rows, expected_runtime.recipe), "runtime": {"binding": spec.payload["runtime"], "batches": runtime_evidence}, "row_evidence": row_evidence, "context": {"snapshot_id": binding.snapshot_id, "context_digest": binding.digest, "semantic_support": "not_measured"}, "spec_digest": spec.digest, "policy_digest": run.policy_digest, "preview_digest": run.preview_digest, "evidence_class": "authored_fixture_not_qualified", "checks": checks, "semantic_quality": "not_measured", "fresh_qualification": "not_run", "downstream_gain": "not_measured"})
            prior = session.get(Checkpoint, project.head) if project.head else None
            cp = Checkpoint(project_id=pid, parent_id=project.head, sequence=prior.sequence + 1 if prior else 1, digest=checksum, row_count=len(rows), artifact_key=key)
            session.add(cp); session.flush()
            predicate = Project.head == run.head_at_start if run.head_at_start else Project.head.is_(None)
            if session.execute(update(Project).where(Project.id == pid, predicate).values(head=cp.id, revision=Project.revision + 1)).rowcount != 1:
                raise DomainError(409, "Current checkpoint changed; no overwrite was accepted")
            run.status, run.result_id = "released", cp.id
            self._event(session, pid, "CreationFixtureReleased", workflow_id=rid, checkpoint_digest=checksum, row_count=len(rows))
            return fields(cp)
