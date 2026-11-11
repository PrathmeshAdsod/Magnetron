import os
from typing import Literal
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm.exc import StaleDataError
from .artifacts import LocalArtifacts, canonical, digest
from .contracts import Decision, Diagnose, FixtureRelease, PlanCheck, ProjectCreate
from .db import Account, Base, Checkpoint, Command, Improvement, Membership, Outbox, Principal, Project, context, database
from .improvement import check_candidate, fixture_changes, fixture_rows, materialize, sample, structural
from .config import DEFAULT_PROFILE, DeploymentProfile
from .execution import CreationService
from .execution_routes import execution_routes
from .execution_models import SpecVersion, Workflow
from .scope import DomainError, project_scope
from .context_routes import context_routes
from .science_routes import science_routes
from .identity import IdentityService
from .identity_routes import identity_routes
from . import platform_models
from .research import ResearchService
from .research_routes import research_routes
from .workbench import WorkbenchService
from .workbench_routes import workbench_routes
from .local_eval_routes import local_eval_routes
from .campaign import CampaignService
from .campaign_routes import campaign_routes
from .documents import DocumentService
from .document_routes import document_routes
from .verifier_routes import verifier_routes

def fail(status, message):
    raise HTTPException(status_code=status, detail=message)

def meta(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}

def plan_digest(run):
    return digest({"base": run.base_id, "context": run.report.get("context"), "changes": run.changes, "objective": run.report["objective"], "policy": "fixture-policy-v1", "evaluator": "mechanical-v1", "rights": "authored-fixtures-only"})

def emit(session, project_id, kind, payload):
    # Projection payloads deliberately exclude source text, prompts and row data.
    session.add(Outbox(project_id=project_id, kind=kind, payload=payload))

def seed(session):
    if session.get(Account, "demoaccount"):
        return
    session.add(Account(id="demoaccount", name="Your workspace"))
    session.flush()
    session.add(Principal(id="demoowner", account_id="demoaccount", issuer="local-fixture", subject="owner"))
    session.flush()
    for title, mode, goal in [("Support policy edge cases", "improve", "Improve grounding and remove duplicate examples while preserving coverage."), ("Tool-use evaluation", "create", "Create realistic tool-use evaluation cases with verifiable outcomes.")]:
        project = Project(account_id="demoaccount", title=title, mode=mode, goal=goal, family="Language & Reasoning" if mode == "improve" else "Agents & Computer Use")
        session.add(project)
        session.flush()
        session.add(Membership(project_id=project.id, principal_id="demoowner", role="owner"))
    session.commit()

def create_app(database_url=None, artifact_root=None, local_demo=None, profile=None, identity_verifier=None, identity_management_sessions=None):
    enabled = local_demo if local_demo is not None else os.getenv("MAGNETRON_LOCAL_DEMO") == "1"
    profile = profile or (DeploymentProfile.model_validate_json(Path(os.environ["MAGNETRON_PROFILE_FILE"]).read_text(encoding="utf-8")) if os.getenv("MAGNETRON_PROFILE_FILE") else DEFAULT_PROFILE)
    Path("../../.local").mkdir(exist_ok=True, parents=True)
    engine, sessions = database(database_url)
    if enabled and engine.dialect.name != "sqlite":
        raise ValueError("Local fixture identity cannot access a nonlocal database. PostgreSQL identity/isolation qualification is pending.")
    artifacts = LocalArtifacts(artifact_root or "../../.local/artifacts")
    local_verified_test = identity_verifier is not None and profile.environment == "test" and engine.dialect.name == "sqlite"
    if identity_verifier is not None and not local_verified_test:
        raise ValueError("Non-fixture identity composition needs the reviewed staging profile and dedicated management role")
    identities = IdentityService(sessions, management_sessions=identity_management_sessions or (sessions if engine.dialect.name == "sqlite" and (enabled or local_verified_test) else None))

    @asynccontextmanager
    async def lifespan(_):
        if (enabled or local_verified_test) and engine.dialect.name == "sqlite":
            Base.metadata.create_all(engine)
            # Explicit local development only; production never auto-migrates.
            for table in Base.metadata.tables.values():
                for index in table.indexes:
                    index.create(engine, checkfirst=True)
            if enabled and profile.seed_fixtures:
                with sessions() as session:
                    seed(session)
        yield

    app = FastAPI(title="Magnetron local foundation", lifespan=lifespan)
    app.state.sessions, app.state.artifacts = sessions, artifacts

    @app.exception_handler(DomainError)
    async def domain_error(_request, error):
        return JSONResponse(status_code=error.status, content={"detail": error.message})

    @app.exception_handler(IntegrityError)
    async def integrity_conflict(_request, _error):
        return JSONResponse(status_code=409, content={"detail": "A concurrent command or relationship conflict occurred. Reload before retrying."})

    @app.exception_handler(StaleDataError)
    async def stale_transition(_request, _error):
        return JSONResponse(status_code=409, content={"detail": "Workflow changed concurrently. Reload; no stale transition was accepted."})

    @app.exception_handler(OperationalError)
    async def database_unavailable(_request, _error):
        return JSONResponse(status_code=503, content={"detail": "The local store is temporarily unavailable. No successful change is being claimed."})

    @app.middleware("http")
    async def boundary(request: Request, call_next):
        # Local identity must never be promoted to a publicly bound auth system.
        if not enabled and not local_verified_test:
            return JSONResponse(status_code=503, content={"detail": "Live identity is not configured. Local fixture mode must be explicitly enabled."})
        if request.url.hostname not in {"127.0.0.1", "localhost", "testserver"}:
            return JSONResponse(status_code=403, content={"detail": "Local-only service"})
        if request.headers.get("origin") not in {None, "http://127.0.0.1:5187", "http://localhost:5187", "http://testserver"}:
            return JSONResponse(status_code=403, content={"detail": "Origin is not allowed"})
        if request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse(status_code=403, content={"detail": "Cross-site requests are not allowed"})
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    def db():
        with sessions() as session:
            yield session

    def identity(authorization: str | None = Header(default=None)):
        # Deliberate server-owned fixture identity. Browser headers/role/UID ignored.
        if identity_verifier is not None:
            if not authorization or not authorization.startswith("Bearer "): fail(401, "Bearer identity is required")
            try: external = identity_verifier.verify(authorization[7:])
            except Exception: fail(401, "Identity token is invalid, expired or revoked")
            return identities.resolve(external)
        return "demoowner"

    app.state.identity_dependency = identity
    creation = CreationService(sessions, artifacts, profile.execution)
    app.state.creation = creation
    app.state.context = creation.context
    app.state.documents = DocumentService(creation.context)
    app.include_router(document_routes(app.state.documents,identity))
    app.state.identities = identities
    app.state.research = ResearchService(sessions,artifacts,creation.context)
    app.state.workbench = WorkbenchService(sessions,artifacts,creation.context)
    app.state.verifiers = app.state.workbench.verifiers
    app.include_router(verifier_routes(app.state.verifiers,identity))
    app.state.campaigns = CampaignService(sessions,artifacts,app.state.workbench)
    app.include_router(campaign_routes(app.state.campaigns,identity))
    app.include_router(workbench_routes(app.state.workbench,identity))
    app.include_router(local_eval_routes(app.state.workbench.local_evaluation,identity))
    app.include_router(execution_routes(creation, identity))
    app.include_router(context_routes(creation.context, identity))
    app.include_router(science_routes(creation, identity))
    app.include_router(identity_routes(identities, identity, identity_verifier))
    app.include_router(research_routes(app.state.research, identity))

    def project_access(session, who, project_id, edit=False, owner=False):
        return project_scope(session, who, project_id, edit=edit, owner=owner)

    def checkpoint(session, project_id, checkpoint_id):
        cp = session.scalar(select(Checkpoint).where(Checkpoint.id == checkpoint_id, Checkpoint.project_id == project_id))
        if not cp:
            fail(404, "Checkpoint not found")
        return cp

    def checkpoint_content(cp):
        try:
            value=artifacts.read(cp.project_id,cp.artifact_key,cp.digest)
            if not isinstance(value,dict) or not isinstance(value.get('rows'),list): raise ValueError('Invalid checkpoint body')
            return value
        except (ValueError,OSError):
            fail(409, "Checkpoint artifact is missing or corrupt. No changes were applied.")

    def rows_for(cp): return checkpoint_content(cp)['rows']

    def run_for(session, project_id, run_id):
        run = session.scalar(select(Improvement).where(Improvement.id == run_id, Improvement.project_id == project_id))
        if not run:
            fail(404, "Improvement not found")
        return run

    def improvement_context(session, pid, run=None):
        ready, reason = creation.context.readiness(session, pid, run.report.get("context", {}).get("snapshot_id") if run else None)
        if not ready or (run and not run.report.get("context")):
            fail(409, reason if not ready else "This historical plan needs a current context review")
        from .context_models import ContextSnapshot
        snap = creation.context.latest(session, ContextSnapshot, pid)
        return {"snapshot_id": snap.id, "context_digest": snap.digest, "semantic_support": "not_measured"}

    def claim_revision(session, run, expected):
        if run.status == "released" or session.execute(update(Improvement).where(Improvement.id == run.id, Improvement.revision == expected, Improvement.status != "released").values(revision=expected + 1)).rowcount != 1:
            fail(409, "The plan changed. Reload before continuing.")
        session.refresh(run)

    @app.get("/api/session")
    def session_info():
        return {"mode": "local_verified_contract" if local_verified_test else "local_fixture", "account": profile.company_name, "company_provenance": profile.company_provenance, "identity": "Injected verified identity" if local_verified_test else "Server-owned demo identity", "inference": "disabled", "tracking": "Canonical ledger; optional local MLflow projection", "cross_project_reuse": False}

    @app.get("/api/projects")
    def projects(session: Session = Depends(db), who=Depends(identity)):
        principal = session.get(Principal, who)
        if not principal:
            fail(401, "Identity is not mapped")
        context(session, principal.account_id, who)
        return [meta(p) for p in session.scalars(select(Project).join(Membership).where(Project.account_id == principal.account_id, Membership.principal_id == who).order_by(Project.title))]

    @app.post("/api/projects", status_code=201)
    def new_project(body: ProjectCreate, session: Session = Depends(db), who=Depends(identity)):
        principal = session.get(Principal, who)
        if not principal:
            fail(401, "Identity is not mapped")
        context(session, principal.account_id, who)
        project = Project(**body.model_dump(), account_id=principal.account_id)
        session.add(project)
        session.flush()
        session.add(Membership(project_id=project.id, principal_id=who, role="owner"))
        session.commit()
        return meta(project)

    @app.get("/api/projects/{pid}")
    def project_detail(pid: str, session: Session = Depends(db), who=Depends(identity)):
        project = project_access(session, who, pid)
        formats = {cid: payload["export_format"] for cid, payload in session.execute(select(Workflow.result_id, SpecVersion.payload).join(SpecVersion, SpecVersion.id == Workflow.spec_id).where(Workflow.project_id == pid, Workflow.result_id.is_not(None)))}
        return {"project": meta(project), "checkpoints": [{**meta(c), "export_format": formats.get(c.id, "json"), "origin": "creation_fixture" if c.id in formats else "improvement_fixture" if c.parent_id else "imported_fixture"} for c in session.scalars(select(Checkpoint).where(Checkpoint.project_id == pid).order_by(Checkpoint.sequence.desc()))], "runs": [meta(r) for r in session.scalars(select(Improvement).where(Improvement.project_id == pid).order_by(Improvement.created_at.desc()))], "tracking": [{"id": e.id, "kind": e.kind, "projected": e.projected, "payload": e.payload} for e in session.scalars(select(Outbox).where(Outbox.project_id == pid))], "role": session.get(Membership, (pid, who)).role}

    @app.post("/api/projects/{pid}/fixture-checkpoint", status_code=201)
    def fixture_checkpoint(pid: str, session: Session = Depends(db), who=Depends(identity)):
        project = project_access(session, who, pid, owner=True)
        if project.family != "Language & Reasoning":
            fail(422, "This increment includes only a language fixture. Other families are not qualified.")
        if project.head:
            return meta(checkpoint(session, pid, project.head))
        key, checksum = artifacts.put(pid, {"schema": "rows-v1", "rows": fixture_rows(), "origin": "authored_fixture"})
        cp = Checkpoint(project_id=pid, sequence=1, digest=checksum, artifact_key=key, row_count=8)
        session.add(cp)
        session.flush()
        if session.execute(update(Project).where(Project.id == pid, Project.head.is_(None)).values(head=cp.id, revision=Project.revision + 1)).rowcount != 1:
            fail(409, "A starting checkpoint already exists. Reload.")
        emit(session, pid, "CheckpointImported", {"checkpoint_digest": checksum, "row_count": 8, "evidence_class": "authored_fixture"})
        session.commit()
        return meta(cp)

    @app.get("/api/projects/{pid}/checkpoints/{cid}/rows")
    def checkpoint_rows(pid: str, cid: str, session: Session = Depends(db), who=Depends(identity)):
        project_access(session, who, pid)
        cp=checkpoint(session,pid,cid)
        content=checkpoint_content(cp)
        if content.get('schema')=='advanced-dataset-v1':
            from .workbench import dependence
            from .advanced.common import WorkRecord
            from .advanced.registry import visible
            records=[WorkRecord.model_validate(r) for r in content['records']]; protected=dependence(records)
            allowed={r.id for r in records if visible(r,protected)}
            return [{**r,'input':'Protected population is hidden in review.','target':'Protected population is hidden in review.'} if r['id'] not in allowed else r for r in content['rows']]
        return [{**r, "input": "Protected input is hidden in this review.", "target": "Protected target is hidden in this review."} if r["split"] == "sealed" else r for r in rows_for(cp)]

    @app.get("/api/projects/{pid}/checkpoints/{cid}/export")
    def export(pid: str, cid: str, format: Literal["json", "jsonl"] | None = None, session: Session = Depends(db), who=Depends(identity)):
        project_access(session, who, pid, owner=True)
        cp = checkpoint(session, pid, cid)
        if checkpoint_content(cp).get('schema')=='advanced-dataset-v1':
            fail(409,'Use the purpose-scoped semantic review export; protected populations are excluded.')
        if session.scalar(select(platform_models.ResearchRecord.id).where(platform_models.ResearchRecord.project_id==pid,platform_models.ResearchRecord.kind=='release_withdrawal',platform_models.ResearchRecord.parent_id==cid)):
            fail(409,'This checkpoint was withdrawn. Historical evidence remains inspectable; request a reviewed replacement.')
        rows = [r for r in rows_for(cp) if not r["quarantined"]]
        workflow = session.scalar(select(Workflow).where(Workflow.project_id == pid, Workflow.result_id == cid))
        selected_format = format or (session.get(SpecVersion, workflow.spec_id).payload["export_format"] if workflow else "json")
        if selected_format == "jsonl":
            return Response(b"\n".join(canonical(row) for row in rows) + b"\n", media_type="application/x-ndjson", headers={"Content-Disposition": f'attachment; filename="magnetron-fixture-v{cp.sequence}.jsonl"', "X-Magnetron-Evidence": "authored_fixture_not_qualified"})
        return Response(canonical({"evidence_class": "authored_fixture_not_qualified", "checkpoint": {"id": cp.id, "parent_id": cp.parent_id, "digest": cp.digest}, "rows": rows, "export_digest": digest(rows), "limitations": "No semantic qualification or learning gains measured."}), media_type="application/json", headers={"Content-Disposition": f'attachment; filename="magnetron-fixture-v{cp.sequence}.json"'})

    @app.get("/api/projects/{pid}/checkpoints/{cid}/manifest")
    def manifest(pid: str, cid: str, session: Session = Depends(db), who=Depends(identity)):
        project_access(session, who, pid)
        cp = checkpoint(session, pid, cid)
        rows = rows_for(cp)
        creation_origin = session.scalar(select(Workflow.id).where(Workflow.project_id == pid, Workflow.result_id == cid)) is not None
        content = artifacts.read(pid, cp.artifact_key, cp.digest)
        science = content.get("science")
        scientific_summary = {"record_schema": science["record_schema"], "record_count": len(science["records"]), "evaluator_plan_digest": science["evaluator_plan_digest"], "capability_qualified": False} if science else None
        return {"checkpoint_id": cp.id, "parent_id": cp.parent_id, "origin": "creation_fixture" if creation_origin else "improvement_fixture" if cp.parent_id else "imported_fixture", "artifact_digest": cp.digest, "stored_rows": len(rows), "export_rows": sum(not r["quarantined"] for r in rows), "row_evidence_available": bool(content.get("row_evidence")), "science": scientific_summary, "runtime": content.get("runtime"), "context": content.get("context"), "evidence_class": "authored_fixture_not_qualified", "semantic_quality": "not_measured", "rights": "Included authored fixtures only; no real production authorization"}

    @app.get("/api/projects/{pid}/checkpoints/{cid}/scientific-evidence")
    def scientific_evidence(pid: str, cid: str, session: Session = Depends(db), who=Depends(identity)):
        project_access(session, who, pid, owner=True)
        cp = checkpoint(session, pid, cid)
        content = artifacts.read(pid, cp.artifact_key, cp.digest)
        science = content.get("science")
        if not science:
            fail(409, "Historical checkpoint has no typed scientific evidence; no qualification is inferred")
        allowed = {r["id"] for r in content["rows"] if r["split"] == "development" and not r["quarantined"]}
        records = [r for r in science["records"] if r["partition"] == "development" and r["id"] in allowed]
        digests = {digest(r) for r in records}
        return {**science, "records": records, "evaluations": [e for e in science["evaluations"] if e["subject_digest"] in digests], "checkpoint_id": cid}

    @app.get("/api/projects/{pid}/checkpoints/{cid}/row-evidence")
    def row_evidence(pid: str, cid: str, session: Session = Depends(db), who=Depends(identity)):
        project_access(session, who, pid, owner=True)
        cp = checkpoint(session, pid, cid)
        content = artifacts.read(pid, cp.artifact_key, cp.digest)
        allowed = {r["id"] for r in content["rows"] if r["split"] == "development" and not r["quarantined"]}
        return {"checkpoint_id": cid, "semantic_support": "not_measured", "rows": [r for r in content.get("row_evidence", []) if r["row_id"] in allowed]}

    @app.post("/api/projects/{pid}/improvements", status_code=201)
    def diagnose(pid: str, body: Diagnose, session: Session = Depends(db), who=Depends(identity)):
        project = project_access(session, who, pid, edit=True)
        cp = checkpoint(session, pid, body.checkpoint_id)
        if checkpoint_content(cp).get('schema')=='advanced-dataset-v1':
            fail(409,'Use the version-bound semantic workbench for this checkpoint; legacy fixture proposals cannot alter its schema.')
        if cp.id != project.head:
            fail(409, "Start from the current checkpoint. Historical versions remain inspectable.")
        evidence = improvement_context(session, pid)
        rows = rows_for(cp)
        report = {"objective": body.objective, "sample_ids": sample(rows, body.sample_limit), "requested_sample_limit": body.sample_limit, "total_rows": len(rows), "method": "Deterministic category-balanced, source-group-distinct development selection; no probability estimate", "scan": structural(rows), "semantic_diagnosis": "Authored fixture proposals only; no model run", "population_claim": "Sample findings do not estimate overall semantic defect rates.", "provider_calls": 0}
        report["context"] = evidence
        run = Improvement(project_id=pid, base_id=cp.id, report=report, changes=fixture_changes(rows), digest="pending")
        run.digest = plan_digest(run)
        session.add(run)
        session.flush()
        emit(session, pid, "DiagnosisRecorded", {"run_id": run.id, "checkpoint_digest": cp.digest, "sample_count": len(report["sample_ids"]), "row_count": len(rows), "evidence_class": "fixture_mechanics"})
        session.commit()
        return meta(run)

    @app.post("/api/projects/{pid}/improvements/{rid}/decisions")
    def decision(pid: str, rid: str, body: Decision, session: Session = Depends(db), who=Depends(identity)):
        project_access(session, who, pid, edit=True)
        run = run_for(session, pid, rid)
        if not any(c["id"] == body.change_id for c in run.changes):
            fail(404, "Change not found")
        claim_revision(session, run, body.expected_revision)
        run.changes = [{**c, "decision": body.decision} if c["id"] == body.change_id else c for c in run.changes]
        run.checks, run.status = None, "review"
        run.digest = plan_digest(run)
        session.commit()
        return meta(run)

    @app.post("/api/projects/{pid}/improvements/{rid}/checks")
    def checks(pid: str, rid: str, body: PlanCheck, session: Session = Depends(db), who=Depends(identity)):
        project = project_access(session, who, pid, edit=True)
        run = run_for(session, pid, rid)
        if project.head != run.base_id:
            fail(409, "Current checkpoint changed; this plan must be rebased and reviewed.")
        improvement_context(session, pid, run)
        if not run.changes or any(c["decision"] == "pending" for c in run.changes):
            fail(422, "Review every proposed change before running fixture checks.")
        claim_revision(session, run, body.expected_revision)
        before = rows_for(checkpoint(session, pid, run.base_id))
        try:
            after = materialize(before, run.changes)
        except ValueError as error:
            fail(409, str(error))
        run.checks = check_candidate(before, after)
        run.status = "fixture_checked" if run.checks["mechanical_pass"] else "held"
        emit(session, pid, "CandidateChecked", {"run_id": run.id, "plan_digest": run.digest, "mechanical_pass": int(run.checks["mechanical_pass"]), "evidence_class": "fixture_mechanics"})
        session.commit()
        return meta(run)

    @app.post("/api/projects/{pid}/improvements/{rid}/fixture-release", status_code=201)
    def release(pid: str, rid: str, body: FixtureRelease, idempotency_key: str = Header(min_length=8, max_length=100), session: Session = Depends(db), who=Depends(identity)):
        project = project_access(session, who, pid, owner=True)
        command_digest = digest({"run_id": rid, **body.model_dump()})
        existing = session.get(Command, (pid, idempotency_key))
        if existing:
            if existing.digest != command_digest:
                fail(409, "Idempotency key already used for a different command")
            return existing.result
        run = run_for(session, pid, rid)
        if run.status != "fixture_checked" or not run.checks or not run.checks["mechanical_pass"]:
            fail(409, "Passing current fixture checks are required; this cannot authorize real production.")
        improvement_context(session, pid, run)
        if body.plan_digest != run.digest or body.expected_head != run.base_id or project.head != run.base_id:
            fail(409, "Plan or checkpoint changed. Renew review and checks.")
        claim_revision(session, run, body.expected_revision)
        before = rows_for(checkpoint(session, pid, run.base_id))
        try:
            after = materialize(before, run.changes)
        except ValueError as error:
            fail(409, str(error))
        if not check_candidate(before, after)["mechanical_pass"]:
            fail(409, "Candidate failed revalidation")
        prior = checkpoint(session, pid, run.base_id)
        key, checksum = artifacts.put(pid, {"schema": "rows-v1", "rows": after, "parent_digest": prior.digest, "change_manifest": run.changes, "plan_digest": run.digest, "context": run.report["context"], "checks": run.checks, "origin": "authored_fixture"})
        cp = Checkpoint(project_id=pid, parent_id=prior.id, sequence=prior.sequence + 1, digest=checksum, artifact_key=key, row_count=len(after))
        session.add(cp)
        session.flush()
        if session.execute(update(Project).where(Project.id == pid, Project.head == body.expected_head).values(head=cp.id, revision=Project.revision + 1)).rowcount != 1:
            fail(409, "Another checkpoint won the race. Reload and rebase.")
        run.status, run.result_id = "released", cp.id
        result = meta(cp)
        session.add(Command(project_id=pid, key=idempotency_key, digest=command_digest, result=result))
        emit(session, pid, "FixtureCheckpointCreated", {"run_id": run.id, "checkpoint_digest": checksum, "row_count": len(after), "export_rows": sum(not r["quarantined"] for r in after), "evidence_class": "authored_fixture_not_qualified"})
        session.commit()
        return result

    return app
