"""Project-private reviewed declarative criteria; no executable extension loading."""
import hashlib
from pathlib import Path
from sqlalchemy import select
from .artifacts import digest,canonical
from .advanced.common import check
from .db import Membership,Project,Outbox
from .scope import DomainError,project_scope
from .verifier_contracts import VerifierDefinition,CalibrationCase
from .verifier_engine import ENGINE as DSL_ENGINE,LIMITS,evaluate,calibrate
from .verifier_models import CustomVerifier
from .execution_models import Workflow

ENGINE=digest({'dsl':DSL_ENGINE,'service':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})


def row_sample(row):
    return {'input':row.inputs,'target':row.target,'artifacts':{name:{'digest':ref.digest,'media_type':ref.media_type,'byte_size':ref.byte_size} for name,ref in row.artifacts.items()}}


class VerifierService:
    def __init__(self,sessions,artifacts):self.sessions,self.artifacts=sessions,artifacts

    def _read(self,pid,item):
        try:
            packet=self.artifacts.read(pid,item.artifact_key,item.artifact_digest)
            definition=VerifierDefinition.model_validate(packet['definition'])
            if definition.fingerprint!=item.definition_digest:raise ValueError('Definition identity differs')
            return packet,definition
        except (ValueError,OSError,KeyError):raise DomainError(409,'Custom verifier evidence missing, corrupt or incompatible') from None

    def _get(self,s,actor,pid,vid,revision=None):
        project=project_scope(s,actor,pid,owner=True,lock=True)
        item=s.scalar(select(CustomVerifier).where(CustomVerifier.project_id==pid,CustomVerifier.id==vid).with_for_update())
        if item is None:raise DomainError(404,'Custom verifier not found')
        if revision is not None and item.revision!=revision:raise DomainError(409,'Verifier changed; reload')
        return project,item

    def _public(self,pid,item,detail=False):
        packet,definition=self._read(pid,item)
        return {'id':item.id,'key':item.key,'version':item.version,'revision':item.revision,'status':item.status,'active':item.active,
            'definition_digest':item.definition_digest,'definition':definition.model_dump(mode='json'),'definition_json':canonical(definition.model_dump(mode='json')).decode(),'calibration':packet['calibration_result'],
            'calibration_examples':packet['calibration'] if detail else None,'review':item.review,'engine_current':item.engine_digest==ENGINE,
            'capability_qualified':False,'permissions':LIMITS}

    def overview(self,actor,pid):
        with self.sessions() as s:
            project_scope(s,actor,pid,owner=True)
            items=s.scalars(select(CustomVerifier).where(CustomVerifier.project_id==pid).order_by(CustomVerifier.created_at.desc(),CustomVerifier.version.desc()).limit(100)).all()
            return {'versions':[self._public(pid,item) for item in items],'limits':LIMITS,'live_calls':False,'scientific_qualification':False}

    def get(self,actor,pid,vid):
        with self.sessions() as s:
            _,item=self._get(s,actor,pid,vid);return self._public(pid,item,True)

    def register(self,actor,pid,body):
        try:calibration=calibrate(body.definition,body.calibration)
        except (ValueError,KeyError,TypeError):raise DomainError(422,'Calibration samples exceed the authorized verifier input contract') from None
        with self.sessions.begin() as s:
            project=project_scope(s,actor,pid,owner=True,lock=True)
            if body.definition.family!=project.family:raise DomainError(422,'Verifier family must match the project')
            items=s.scalars(select(CustomVerifier).where(CustomVerifier.project_id==pid)).all()
            if len(items)>=100:raise DomainError(422,'Local verifier version ceiling reached')
            previous=[i for i in items if i.key==body.definition.key]
            version=max([i.version for i in previous],default=0)+1
            packet={'definition':body.definition.model_dump(mode='json'),'calibration':[c.model_dump(mode='json') for c in body.calibration],
                'calibration_result':calibration,'engine':ENGINE,'author':actor,'rights':'owner_confirmed_local_use_only'}
            key,sha=self.artifacts.put(pid,packet)
            item=CustomVerifier(project_id=pid,key=body.definition.key,version=version,artifact_key=key,artifact_digest=sha,definition_digest=body.definition.fingerprint,engine_digest=ENGINE)
            s.add(item);s.flush();s.add(Outbox(project_id=pid,kind='CustomVerifierRegistered',payload={'id':item.id,'definition_digest':item.definition_digest,'calibration_contract_pass':calibration['contract_pass']}))
            return self._public(pid,item)

    def review(self,actor,pid,vid,body):
        with self.sessions.begin() as s:
            project,item=self._get(s,actor,pid,vid,body.expected_revision)
            if body.definition_digest!=item.definition_digest:raise DomainError(409,'Review must pin the exact definition')
            if item.status in {'retired','rejected'}:raise DomainError(409,'Closed versions cannot reactivate; register and review a new version')
            if body.decision=='activate':
                if s.scalar(select(Workflow.id).where(Workflow.project_id==pid,Workflow.status.not_in(['released','canceled','stale']))):raise DomainError(409,'Resolve the earlier fixture creation workflow before activating custom criteria')
                if project.head:
                    from .db import Checkpoint
                    cp=s.get(Checkpoint,project.head)
                    if self.artifacts.read(pid,cp.artifact_key,cp.digest).get('schema')!='advanced-dataset-v1':raise DomainError(409,'Custom criteria require a semantic checkpoint or a new isolated project; legacy fixture releases cannot bypass them')
                packet,definition=self._read(pid,item)
                if definition.family!=project.family or item.engine_digest!=ENGINE or not calibrate(definition,[CalibrationCase.model_validate(c) for c in packet['calibration']])['contract_pass']:
                    raise DomainError(409,'Current scope/engine and independently rerun authored controls must pass before activation')
                active=s.scalars(select(CustomVerifier).where(CustomVerifier.project_id==pid,CustomVerifier.key==item.key,CustomVerifier.active.is_(True))).all()
                if not active and len(s.scalars(select(CustomVerifier.id).where(CustomVerifier.project_id==pid,CustomVerifier.active.is_(True))).all())>=8:raise DomainError(422,'At most eight custom verifier keys can be active')
                for prior in active:
                    if prior.id==item.id:raise DomainError(409,'This exact verifier version is already active')
                    prior.active=False;prior.status='retired';prior.revision+=1
                s.flush();item.active=True;item.status='active'
            else:item.active=False;item.status='retired' if body.decision=='retire' else 'rejected'
            item.review={'owner_id':actor,'rationale':body.rationale,'decision':body.decision,'definition_digest':item.definition_digest,'engine':ENGINE}
            item.revision+=1;s.flush();s.add(Outbox(project_id=pid,kind='CustomVerifierReviewed',payload={'id':item.id,'version':item.version,'definition_digest':item.definition_digest,'active':item.active,'review_digest':digest(item.review)}))
            return self._public(pid,item)

    def bindings(self,s,pid):
        items=s.scalars(select(CustomVerifier).where(CustomVerifier.project_id==pid,CustomVerifier.active.is_(True)).order_by(CustomVerifier.key)).all()
        if len(items)>8 or len({i.key for i in items})!=len(items):raise DomainError(409,'Active verifier set exceeds the compiled scope')
        result=[];project=s.get(Project,pid)
        for item in items:
            owner=s.get(Membership,(pid,item.review.get('owner_id')))
            _,definition=self._read(pid,item)
            if not owner or owner.role!='owner' or item.engine_digest!=ENGINE or definition.family!=project.family:raise DomainError(409,'Verifier review authority, family or engine changed; retire and review a renewed version')
            result.append({'id':item.id,'key':item.key,'version':item.version,'definition_digest':item.definition_digest,'artifact_digest':item.artifact_digest,'review_digest':digest(item.review),'engine':ENGINE})
        return result

    def assess(self,actor,pid,rows,binding,scope):
        with self.sessions() as s:
            project_scope(s,actor,pid)
            current=self.bindings(s,pid)
            if current!=binding:raise DomainError(409,'Custom verifier policy changed; renew current evaluation and approval')
            results=[]
            for ref in current:
                item=s.get(CustomVerifier,ref['id']);_,definition=self._read(pid,item)
                if definition.scope!=scope:continue
                selected=[r for r in rows if r.family==definition.family and r.case_id in definition.case_ids]
                if not selected:continue
                sample=row_sample(selected[0]) if scope=='row' else {'rows':[row_sample(r) for r in selected]}
                verdict=evaluate(definition,sample)
                results.append({'key':item.key,'definition_digest':item.definition_digest,'review_digest':ref['review_digest'],**verdict})
            return results

    def probe(self,actor,pid,vid,body):
        with self.sessions() as s:
            _,item=self._get(s,actor,pid,vid);_,definition=self._read(pid,item)
            if item.engine_digest!=ENGINE:raise DomainError(409,'Verifier engine changed; register and review a new version before probing')
            try:return evaluate(definition,body.sample)
            except (ValueError,TypeError,KeyError):raise DomainError(422,'Probe contains unauthorized or out-of-envelope sample data') from None
