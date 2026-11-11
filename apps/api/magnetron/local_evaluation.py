"""Durable local evaluation commands and evidence. This module cannot launch code."""
import base64
import hashlib
import time
from pathlib import Path
from sqlalchemy import select
from .advanced.common import check
from .advanced.registry import visible
from .artifacts import digest
from .db import Membership, uid
from .local_eval_models import LocalEvaluation
from .local_eval_programs import program
from .platform_models import ResearchRecord
from .scope import DomainError, project_scope

ROOT=Path(__file__).resolve().parents[3]
def environment_digest():
    lock=ROOT/'config/local-evaluator.lock.json'
    if not lock.exists(): return digest('operator_environment_not_prepared')
    import json
    value=json.loads(lock.read_text(encoding='utf-8-sig'))
    return digest({k:value.get(k) for k in ('images','policy_digest','parser_digest')})
ENGINE=digest({'sources':{name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in
    ('local_evaluation.py','local_eval_programs.py','local_eval_contracts.py','speech_metrics.py','local_sandbox.py','local_eval_worker.py')},'environment':environment_digest()})
PARSER_DIGEST=hashlib.sha256((ROOT/'infra/local/evaluator/inspect_media.py').read_bytes()).hexdigest()


class LocalEvaluationService:
    def __init__(self,sessions,artifacts,workbench):
        self.sessions,self.artifacts,self.workbench=sessions,artifacts,workbench

    def _row(self,session,actor,pid,cid,rid,owner=False):
        from .workbench import dependence
        project=project_scope(session,actor,pid,owner=owner,edit=True,lock=True)
        cp,rows,_=self.workbench._load(session,pid,cid)
        row=next((r for r in rows if r.id==rid and visible(r,dependence(rows))),None)
        if row is None: raise DomainError(404,'Visible development/preview record not found')
        if project.head!=cid or row.quarantined: raise DomainError(409,'Use an active record in the current checkpoint')
        try: spec=program(row)
        except ValueError: raise DomainError(422,'Invalid or absent code/media evaluation contract') from None
        context=self.workbench._context(session,pid,include_evaluations=False)
        binding=digest({'checkpoint':cid,'record':row.fingerprint,'context':context,'engine':ENGINE,'environment':environment_digest(),'parser':PARSER_DIGEST})
        return row,spec,binding

    def _job(self,session,actor,pid,jid,owner=False):
        project_scope(session,actor,pid,owner=owner,edit=True,lock=True)
        job=session.scalar(select(LocalEvaluation).where(LocalEvaluation.project_id==pid,LocalEvaluation.id==jid).with_for_update())
        if job is None: raise DomainError(404,'Local evaluation not found')
        return job

    def _public(self,session,job):
        result=None
        if job.result_key:
            try: result=self.artifacts.read(job.project_id,job.result_key,job.result_digest)
            except (ValueError,OSError): raise DomainError(409,'Evaluation evidence missing or corrupt') from None
        current=True
        try:
            _,_,binding=self._row(session,job.requester,job.project_id,job.checkpoint_id,job.row_id,owner=True)
            current=binding==job.binding_digest
        except DomainError: current=False
        return {'id':job.id,'revision':job.revision,'state':job.state,'row_id':job.row_id,
            'checkpoint_id':job.checkpoint_id,'record_digest':job.record_digest,'binding_digest':job.binding_digest,
            'result_digest':job.result_digest,'current':current,'progress':{k:v for k,v in job.job.items() if k not in {'lease_token'}},
            'result':result,'reviews':self._review_summary(session,job,result) if result else None,
            'capability_qualified':False,'live_calls':False}

    def list(self,actor,pid,cid,rid):
        with self.sessions() as session:
            self._row(session,actor,pid,cid,rid,owner=True)
            jobs=session.scalars(select(LocalEvaluation).where(LocalEvaluation.project_id==pid,LocalEvaluation.checkpoint_id==cid,LocalEvaluation.row_id==rid).order_by(LocalEvaluation.created_at.desc()).limit(8)).all()
            return [self._public(session,j) for j in jobs]

    def queue(self,actor,pid,body):
        with self.sessions.begin() as session:
            row,spec,binding=self._row(session,actor,pid,body.checkpoint_id,body.row_id,owner=True)
            if row.fingerprint!=body.record_digest: raise DomainError(409,'Record changed; refresh before evaluation')
            existing=session.scalar(select(LocalEvaluation).where(LocalEvaluation.project_id==pid,LocalEvaluation.binding_digest==binding).order_by(LocalEvaluation.created_at.desc()).limit(1))
            if existing: return self._public(session,existing)
            count=session.scalars(select(LocalEvaluation).where(LocalEvaluation.project_id==pid,LocalEvaluation.state.in_(['queued','running']))).all()
            if len(count)>=8: raise DomainError(409,'Local project queue is full; finish or cancel pending jobs')
            from .local_eval_programs import cases
            total=len(cases(spec.contract)) if spec.kind=='code' else 1
            job=LocalEvaluation(project_id=pid,checkpoint_id=body.checkpoint_id,row_id=row.id,record_digest=row.fingerprint,
                binding_digest=binding,requester=actor,job={'kind':spec.kind,'cursor':0,'total':total,'attempts':0,'receipts':[]})
            session.add(job); session.flush()
            self.workbench._event(session,pid,'LocalEvaluationQueued',{'job_id':job.id,'record_digest':row.fingerprint,'binding_digest':binding})
            return self._public(session,job)

    def get(self,actor,pid,jid):
        with self.sessions() as session:
            job=self._job(session,actor,pid,jid)
            if session.get(Membership,(pid,actor)).role not in {'owner','reviewer'} or (job.job['kind']=='code' and session.get(Membership,(pid,actor)).role!='owner'):
                raise DomainError(403,'This evidence is restricted to its project owner or media reviewers')
            return self._public(session,job)

    def action(self,actor,pid,jid,body,kind):
        with self.sessions.begin() as session:
            job=self._job(session,actor,pid,jid,owner=True)
            if body.expected_revision!=job.revision: raise DomainError(409,'Evaluation changed; reload before acting')
            if kind=='recover':
                if job.state not in {'running','held'} or (job.state=='running' and job.job['lease_until']>time.time()): raise DomainError(409,'Only an expired lease or held environment failure can be recovered')
                _,_,binding=self._row(session,actor,pid,job.checkpoint_id,job.row_id,owner=True)
                if binding!=job.binding_digest: raise DomainError(409,'Evidence binding changed; queue a new evaluation')
                if job.job.get('attempts_by_step',{}).get(str(job.job['cursor']),0)>=2: raise DomainError(409,'This step exhausted its finite local attempt budget')
                job.state='queued'
                job.result_key=None; job.result_digest=None
            else:
                if job.state not in {'queued','running'}: raise DomainError(409,'Evaluation is already closed')
                job.state='canceled'
            job.job={**job.job,'lease_token':None,'lease_until':0}; job.revision+=1
            self.workbench._event(session,pid,'LocalEvaluation'+kind.title(),{'job_id':job.id,'state':job.state})
            return self._public(session,job)

    def derivative(self,actor,pid,jid):
        with self.sessions() as session:
            job=self._job(session,actor,pid,jid)
            if session.get(Membership,(pid,actor)).role not in {'owner','reviewer'}: raise DomainError(403,'Reviewer role required')
            # Revalidate record visibility, withdrawal and current authority for playback too.
            self._row(session,actor,pid,job.checkpoint_id,job.row_id)
            result=self._public(session,job)['result']
            if not result or not result.get('inspection',{}).get('preview'): raise DomainError(404,'No validated preview')
            ref=result['inspection']['preview']
            try: return self.artifacts.read_bytes(pid,ref['key'],ref['digest']),ref['media_type']
            except (ValueError,OSError): raise DomainError(409,'Preview bytes missing or corrupt') from None

    def source(self,actor,pid,jid):
        with self.sessions() as session:
            job=self._job(session,actor,pid,jid)
            if session.get(Membership,(pid,actor)).role not in {'owner','reviewer'} or job.job['kind']=='code': raise DomainError(403,'Media reviewer role required')
            row,spec,_=self._row(session,actor,pid,job.checkpoint_id,job.row_id)
            ref=row.artifacts[spec.asset_name]
            try: return self.artifacts.read_bytes(pid,ref.key,ref.digest),ref.media_type
            except (ValueError,OSError): raise DomainError(409,'Source bytes missing or corrupt') from None

    def _review_summary(self,session,job,result):
        if result.get('kind')=='code': return None
        entries=session.scalars(select(ResearchRecord).where(ResearchRecord.project_id==job.project_id,ResearchRecord.kind=='LocalMediaObservation').order_by(ResearchRecord.sequence.desc()).limit(500)).all()
        active={}
        for entry in entries:
            p=entry.payload
            if p.get('job_id')!=job.id or p.get('result_digest')!=job.result_digest or p['reviewer_id'] in active: continue
            membership=session.get(Membership,(job.project_id,p['reviewer_id']))
            if membership and membership.role in {'owner','reviewer'}: active[p['reviewer_id']]=p
        spec=result.get('criteria',[]); outcomes=[]
        for criterion in spec:
            votes=[next(o['outcome'] for o in p['observations'] if o['criterion']==criterion) for p in active.values()]
            state='unknown' if len(votes)<2 or 'uncertain' in votes or len(set(votes))>1 else 'fail' if 'fail' in votes else 'pass'
            outcomes.append(check('review_'+criterion,state,'Two distinct current project reviewers must agree; disagreement/uncertainty holds. Not expert qualification.'))
        return {'reviewer_count':len(active),'checks':outcomes,'qualification':'unqualified_local_annotations',
            'disagreement':any(len({o['outcome'] for p in active.values() for o in p['observations'] if o['criterion']==c})>1 for c in spec),
            'transcripts_agree':len(active)>=2 and len({p.get('transcript') for p in active.values()})==1}

    def review(self,actor,pid,jid,body):
        with self.sessions.begin() as session:
            job=self._job(session,actor,pid,jid)
            role=session.get(Membership,(pid,actor)).role
            if role not in {'owner','reviewer'}: raise DomainError(403,'A project reviewer role is required')
            row,spec,binding=self._row(session,actor,pid,job.checkpoint_id,job.row_id)
            if spec.kind=='code' or job.state!='completed' or binding!=job.binding_digest or body.result_digest!=job.result_digest:
                raise DomainError(409,'Only current, completed media inspections can receive bound observations')
            if {o.criterion for o in body.observations}!=set(spec.criteria) or len(body.observations)!=len(spec.criteria):
                raise DomainError(422,'Observe every required criterion exactly once')
            result=self.artifacts.read(pid,job.result_key,job.result_digest)
            if result.get('outcome')!='pass' or 'inspection' not in result: raise DomainError(409,'Decode failed; semantic observations cannot override integrity failure')
            inspection=result['inspection']
            for o in body.observations:
                if spec.kind in {'speech','video'}:
                    if o.region is not None or o.start_ms is None or o.end_ms is None or not o.start_ms<o.end_ms<=inspection['duration_ms']+1:
                        raise DomainError(422,'A valid source-time interval is required per observation')
                else:
                    width,height=inspection['dimensions']
                    if o.start_ms is not None or o.end_ms is not None or o.region is None or any(type(v) is not int for v in o.region) or not (0<=o.region[0]<o.region[2]<=width and 0<=o.region[1]<o.region[3]<=height):
                        raise DomainError(422,'A valid oriented-source pixel region is required per observation')
            if spec.kind=='speech' and not body.transcript: raise DomainError(422,'A listener transcript is required; automated reference metrics alone are insufficient')
            payload={**body.model_dump(mode='json'),'reviewer_id':actor,'job_id':jid,'record_digest':row.fingerprint}
            self.workbench._event(session,pid,'LocalMediaObservation',payload,parent=jid)
            session.flush()
            return self._public(session,job)

    def assess(self,actor,pid,row):
        try: spec=program(row)
        except ValueError: return [check('local_evaluation_contract','error','Invalid declared local evaluation contract')]
        with self.sessions() as session:
            project_scope(session,actor,pid,edit=True)
            jobs=session.scalars(select(LocalEvaluation).where(LocalEvaluation.project_id==pid,LocalEvaluation.record_digest==row.fingerprint).order_by(LocalEvaluation.created_at.desc()).limit(8)).all()
            job=next((j for j in jobs if j.state=='completed'),None)
            if not job: return [check('isolated_execution' if spec.kind=='code' else 'media_inspection','unknown','Queue and run a bounded local worker job; unavailable/error/canceled evidence never passes')]
            public=self._public(session,job)
            if not public['current']: return [check('local_evaluation_binding','unknown','Record/source/evaluator/requester authority changed; renew evidence')]
            result=public['result']
            if spec.kind=='code': return result['checks']
            if result.get('outcome')!='pass': return result['checks']
            checks=[check('media_integrity',True,'Bounded isolated decode completed; this establishes format/integrity only')]
            checks+=public['reviews']['checks']
            if spec.kind=='speech':
                checks.append(check('listener_transcript_agreement','pass' if public['reviews']['transcripts_agree'] else 'unknown','Distinct reviewer transcripts must agree under this exact local annotation contract; no automatic adjudication'))
                metrics=result.get('transcript_metrics')
                if metrics:
                    checks.append(check('published_transcript_consistency',metrics['word']['error_rate']==0,'Exact normalized reference consistency only; WER is not acoustic or semantic truth'))
                    checks.append(check('critical_reference_anchors','error' if any(not a['reference_contains'] for a in metrics['critical_anchors']) else all(a['hypothesis_contains'] for a in metrics['critical_anchors']),'Critical anchors must exist in the supplied reference and candidate; exact token matching only'))
            # Raw-media claims always remain held until qualified acoustic/vision evaluation is authorized and calibrated.
            checks.append(check('qualified_content_support','unknown','Local reviewer agreement and reference metrics are not qualified speech/vision/temporal evidence'))
            return checks
