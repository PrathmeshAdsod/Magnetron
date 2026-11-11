"""Project-private, append-only research/control ledger; no automatic promotion."""
import math
import subprocess
import json
from copy import deepcopy
from typing import Literal
from pydantic import Field, StrictBool, field_validator, model_validator
from sqlalchemy import select
from .artifacts import digest
from .db import Outbox
from .execution_contracts import ExecutionContract, FixtureConsent
from .harnesses.procedural import CONTROL, FAMILY_CASES, construct, inspect_media, validate_control
from .platform_models import ResearchRecord
from .scope import DomainError, project_scope
from .science_contracts import DataRecord, Identifier, Sha256


class ConstructControls(FixtureConsent):
    expected_sequence: int = Field(ge=0)
    complexity: int = Field(ge=1, le=4)
    seed: int = Field(ge=0, le=999980)
    quantity: int = Field(default=1, ge=1, le=8)


class ExperimentInput(ExecutionContract):
    expected_sequence: int = Field(ge=0)
    hypothesis: str = Field(min_length=20, max_length=2000)
    comparator: str = Field(min_length=10, max_length=1000)
    intervention: str = Field(min_length=10, max_length=1000)
    controlled_variables: list[str] = Field(min_length=1, max_length=20)
    group_ids: list[Identifier] = Field(min_length=2, max_length=100)
    partition: Literal["development", "calibration"]
    metrics: list[Identifier] = Field(min_length=1, max_length=20)
    stop_rule: str = Field(min_length=20, max_length=1000)
    maximum_attempts: int = Field(ge=1, le=1000)
    fixture_only: Literal[True] = True

    @model_validator(mode="after")
    def groups(self):
        if len(set(self.group_ids)) != len(self.group_ids): raise ValueError("Dependent groups cannot be counted twice")
        if len(set(self.metrics)) != len(self.metrics): raise ValueError("Metric names must be unique")
        return self


class ObservationInput(ExecutionContract):
    expected_sequence: int = Field(ge=0)
    experiment_id: Identifier
    artifact_digest: Sha256
    group_id: Identifier
    arm: Literal["comparator", "intervention"]
    outcome: Literal["pass", "fail", "unknown", "error"]
    metrics: dict[str, float] = Field(max_length=20)
    evidence_class: Literal["reported_fixture"]
    rationale: str = Field(min_length=10, max_length=1000)

    @field_validator("metrics")
    @classmethod
    def finite(cls, value):
        if any(not math.isfinite(v) for v in value.values()): raise ValueError("Metrics must be finite")
        return value


class FeedbackInput(ExecutionContract):
    expected_sequence: int = Field(ge=0)
    scope: Literal["record", "category", "project"]
    subject_id: Identifier
    feedback: str = Field(min_length=10, max_length=2000)
    interpretation: str = Field(min_length=10, max_length=2000)
    proposed_intervention: str = Field(min_length=10, max_length=2000)
    confirmation_required: StrictBool = True


class CalibrationInput(FixtureConsent):
    expected_sequence: int = Field(ge=0)
    controls_id: Identifier


class WithdrawInput(ExecutionContract):
    expected_sequence: int = Field(ge=0)
    checkpoint_id: Identifier
    reason: str = Field(min_length=20,max_length=1000)
    confirm_withdrawal: StrictBool

    @field_validator('confirm_withdrawal')
    @classmethod
    def explicit_withdrawal(cls,value):
        if value is not True: raise ValueError('Explicit withdrawal confirmation is required')
        return value


class ResearchService:
    def __init__(self, sessions, artifacts, context):
        self.sessions, self.artifacts, self.context = sessions, artifacts, context

    def _latest(self, session, pid):
        return session.scalar(select(ResearchRecord.sequence).where(ResearchRecord.project_id == pid).order_by(ResearchRecord.sequence.desc()).limit(1)) or 0

    def _append(self, session, pid, kind, payload, expected, parent=None):
        sequence = self._latest(session, pid)
        if expected != sequence: raise DomainError(409, "Research ledger changed; reload before appending")
        record = ResearchRecord(project_id=pid, sequence=sequence+1, kind=kind, payload=payload, digest=digest({"kind":kind,"payload":payload}), parent_id=parent)
        session.add(record); session.flush()
        session.add(Outbox(project_id=pid, kind="ResearchEvidenceRecorded", payload={"record_id":record.id,"record_digest":record.digest,"kind":kind,"evidence_class":"local_research_not_qualified"}))
        return {"id":record.id,"sequence":record.sequence,"kind":kind,"digest":record.digest,"payload":record.payload,"parent_id":record.parent_id}

    def overview(self, actor, pid):
        with self.sessions() as session:
            project = project_scope(session, actor, pid)
            rows = session.scalars(select(ResearchRecord).where(ResearchRecord.project_id==pid).order_by(ResearchRecord.sequence.desc()).limit(100)).all()
            ready, reason = self.context.readiness(session, pid)
            return {"sequence":self._latest(session,pid),"family":project.family,"context":{"ready":ready,"reason":reason},
                "capability_qualified":False,"control_limit":FAMILY_CASES[project.family][1],"history_limit":100,
                "records":[{"id":r.id,"sequence":r.sequence,"kind":r.kind,"digest":r.digest,"parent_id":r.parent_id,
                    "payload":{'status':'Protected audit cohort consumed; identifiers and matching tokens are private','local_pass':r.payload.get('local_pass')} if r.kind=='SemanticAuditPopulationUsed' else r.payload} for r in rows]}

    def controls(self, actor, pid, body):
        # No remote work. CPU/media encoding is outside the database transaction.
        with self.sessions() as session:
            project = project_scope(session,actor,pid,owner=True)
            ready, reason = self.context.readiness(session,pid)
            if not ready: raise DomainError(409,reason)
            if self._latest(session,pid)!=body.expected_sequence: raise DomainError(409,"Research ledger changed")
            binding = {"project_goal":project.goal,"family":project.family,"control":CONTROL.model_dump(),"complexity":body.complexity}
            family, requirement_digest = project.family, digest(binding)
            from .context_models import ContextSnapshot
            snapshot = self.context.latest(session,ContextSnapshot,pid)
            snapshot_id, snapshot_digest = snapshot.id,snapshot.digest
        cases=[]
        for seed in range(body.seed,body.seed+body.quantity):
            try:
                case=construct(family,body.complexity,seed,pid,requirement_digest,self.artifacts)
                check=validate_control(case["record"])
                media=inspect_media(case["record"],self.artifacts) if family in {"Images","Video","Audio & Speech"} else None
            except (ValueError, OSError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
                raise DomainError(409,"Procedural control failed; no successful research result was recorded") from error
            case["evaluations"]["procedural_oracle_check"]=check
            if media: case["evaluations"].update(media)
            cases.append(case)
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True,lock=True)
            ready,_=self.context.readiness(session,pid,snapshot_id)
            if not ready: raise DomainError(409,"Context changed during control construction; renew the review")
            return self._append(session,pid,"controls",{"cases":cases,"context_digest":snapshot_digest,"context_snapshot_id":snapshot_id,
                "evidence_class":"measured_local_fixture","provider_calls":0,"capability_qualified":False},body.expected_sequence)

    def experiment(self, actor,pid,body):
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True,lock=True)
            ready,reason=self.context.readiness(session,pid)
            if not ready: raise DomainError(409,reason)
            return self._append(session,pid,"experiment",{**body.model_dump(exclude={"expected_sequence"}),"state":"planned_unrun","production_policy":"unchanged"},body.expected_sequence)

    def observation(self, actor,pid,body):
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True,lock=True)
            experiment=session.scalar(select(ResearchRecord).where(ResearchRecord.id==body.experiment_id,ResearchRecord.project_id==pid,ResearchRecord.kind=="experiment"))
            if experiment is None: raise DomainError(404,"Experiment not found")
            observations=session.scalars(select(ResearchRecord).where(ResearchRecord.project_id==pid,ResearchRecord.kind=="observation",ResearchRecord.parent_id==experiment.id)).all()
            if len(observations)>=experiment.payload["maximum_attempts"]: raise DomainError(409,"Experiment attempt limit reached")
            if body.group_id not in experiment.payload["group_ids"] or set(body.metrics)-set(experiment.payload["metrics"]): raise DomainError(422,"Observation is outside the experiment groups/metrics")
            if any(r.payload["group_id"]==body.group_id and r.payload["arm"]==body.arm for r in observations): raise DomainError(409,"This group/arm already has an observation; append a separately scoped revision")
            # Caller reports fixture observations; no API can label them as live/model-qualified.
            return self._append(session,pid,"observation",{**body.model_dump(exclude={"expected_sequence"}),"state":"reported_not_independently_verified"},body.expected_sequence,experiment.id)

    def calibrate(self,actor,pid,body):
        with self.sessions() as session:
            project_scope(session,actor,pid,owner=True)
            controls=session.scalar(select(ResearchRecord).where(ResearchRecord.id==body.controls_id,ResearchRecord.project_id==pid,ResearchRecord.kind=="controls"))
            if controls is None: raise DomainError(404,"Controls not found")
            payload=deepcopy(controls.payload)
        results=[]
        for case in payload["cases"]:
            original=case["record"]
            altered=deepcopy(original)
            target=next(p for p in altered["parts"] if p["role"]=="target")
            data=json.loads(target["text"])
            family=original["family"]
            if family=="Language & Reasoning": data["elapsed_days"]+=1
            elif family=="Agents & Computer Use": data["billable_transfers"]+=1
            elif family=="Tables & Time Series": data["total_cents"]+=1
            elif family=="Robotics & 3D": data["point_world"][0]+=1
            elif family=="Images": data["rectangle_count"]+=1
            elif family=="Audio & Speech": data["events"][0]["frequency_hz"]=660 if data["events"][0]["frequency_hz"]==440 else 440
            else: data["frame_count"]+=1
            target["text"]=json.dumps(data,sort_keys=True)
            if family in {"Images","Video","Audio & Speech"}:
                valid=inspect_media(original,self.artifacts); corrupt=inspect_media(altered,self.artifacts)
                key="media_integrity" if family=="Video" else "label_support"
                valid,corrupt=valid[key],corrupt[key]
            else: valid,corrupt=validate_control(original),validate_control(altered)
            results.append({"record_id":original["id"],"valid_result":valid,"corruption_result":corrupt,
                "scope":"authored procedural check only"})
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True,lock=True)
            ready,reason=self.context.readiness(session,pid,payload["context_snapshot_id"])
            if not ready: raise DomainError(409,reason)
            return self._append(session,pid,"calibration",{"results":results,"evaluator":CONTROL.model_dump(),
                "evidence_class":"measured_local_fixture","capability_qualified":False,
                "limitations":"Crafted corruptions only; natural errors, expert references, bias and generalization remain unqualified"},body.expected_sequence,body.controls_id)

    def feedback(self,actor,pid,body):
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,edit=True,lock=True)
            return self._append(session,pid,"feedback",{**body.model_dump(exclude={"expected_sequence"}),"state":"proposed_not_applied","production_policy":"unchanged"},body.expected_sequence)

    def withdraw(self,actor,pid,body):
        from .db import Checkpoint
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True,lock=True)
            cp=session.scalar(select(Checkpoint).where(Checkpoint.id==body.checkpoint_id,Checkpoint.project_id==pid))
            if cp is None: raise DomainError(404,'Checkpoint not found')
            if session.scalar(select(ResearchRecord.id).where(ResearchRecord.project_id==pid,ResearchRecord.kind=='release_withdrawal',ResearchRecord.parent_id==cp.id)):
                raise DomainError(409,'Checkpoint is already withdrawn; issue a reviewed replacement')
            return self._append(session,pid,'release_withdrawal',{'checkpoint_id':cp.id,'checkpoint_digest':cp.digest,'reason':body.reason,
                'status':'withdrawn','delivered_files':'Previously downloaded files cannot be recalled','bytes_deleted':False},body.expected_sequence,cp.id)

    def asset(self,actor,pid,rid,case_id,part_id):
        with self.sessions() as session:
            project_scope(session,actor,pid,owner=True)
            record=session.scalar(select(ResearchRecord).where(ResearchRecord.id==rid,ResearchRecord.project_id==pid,ResearchRecord.kind=="controls"))
            if record is None: raise DomainError(404,"Research record not found")
            for case in record.payload["cases"]:
                value=DataRecord.model_validate(case["record"])
                if value.partition!="development" or value.id!=case_id: continue
                for part in value.parts:
                    if getattr(part,"kind",None)=="artifact" and part.id==part_id:
                        return self.artifacts.read_bytes(pid,part.artifact.key,part.artifact.digest),part.artifact.media_type
            raise DomainError(404,"Asset is not available in this research review")
