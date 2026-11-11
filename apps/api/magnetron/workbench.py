"""Local semantic change controller. No SDK, spend, arbitrary code or promotion."""
from collections import Counter,defaultdict,deque
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import time
from sqlalchemy import select,update
from .advanced import registry
from .advanced.common import WorkRecord
from .artifacts import digest
from .context_models import ContextSnapshot
from .db import Checkpoint,Command,Outbox,Project,Membership,uid
from .platform_models import ResearchRecord
from .scope import DomainError,project_scope
from .workbench_models import SemanticStudy
from .semantic_evidence import SemanticEvidence,evidence_subject
from .advanced.common import assessed
from .runtime_catalog import default_runtime_registry,REVIEWS
from .runtime_contracts import LoadContext,SkillSelection
from .local_evaluation import LocalEvaluationService, ENGINE as LOCAL_EVAL_ENGINE
from .local_eval_models import LocalEvaluation
from .verifiers import VerifierService
from . import retrieval


ENGINE_DIGEST=digest({'local_evaluation':LOCAL_EVAL_ENGINE,'tasks':registry.ENGINE_DIGEST,'sources':{name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
    for name in ('workbench.py','workbench_contracts.py','semantic_evidence.py','context.py','context_contracts.py','retrieval.py','verifiers.py','verifier_engine.py','verifier_contracts.py','runtime_loader.py','runtime_contracts.py','runtime_catalog.py','artifacts.py')}})


def ordinary_rows(records):
    return [{'id':r.id,'input':json.dumps(r.inputs,ensure_ascii=False,sort_keys=True),'target':json.dumps(r.target,ensure_ascii=False,sort_keys=True),
        'category':r.case_id,'group':r.group_ids[0],'split':r.partition if r.partition in {'development','qualification','sealed'} else 'development' if r.partition=='preview' else 'sealed','quarantined':r.quarantined} for r in records]


def dependence(records):
    # Closure matters when a multi-group record connects an apparently safe group.
    protected=registry.protected_groups(records)
    while True:
        extended=protected|{g for r in records if set(r.group_ids)&protected for g in r.group_ids}
        if extended==protected: return protected
        protected=extended


def sample(records,limit):
    protected=dependence(records); by_case=defaultdict(list)
    for r in records:
        if r.partition=='development' and not r.quarantined and not set(r.group_ids)&protected: by_case[r.case_id].append(r)
    queues=[deque(sorted(v,key=lambda r:digest([r.group_ids,r.id]))) for _,v in sorted(by_case.items())]
    selected=[]; groups=set()
    while queues and len(selected)<limit:
        remaining=[]
        for queue in queues:
            while queue and set(queue[0].group_ids)&groups: queue.popleft()
            if queue and len(selected)<limit:
                row=queue.popleft(); selected.append(row); groups.update(row.group_ids)
            if queue: remaining.append(queue)
        queues=remaining
    return selected


def signature(row):
    return digest({'case':row.case_id,'inputs':row.inputs,'target':row.target,'reference':row.reference,
        'assets':{k:v.digest for k,v in row.artifacts.items()}})


def input_signature(row):
    return digest({'case':row.case_id,'inputs':row.inputs,'assets':{k:v.digest for k,v in row.artifacts.items()}})


def materialize(before,proposals,decisions):
    rows={r.id:r for r in before}; protected=dependence(before); touched=set(); tombstones=[]
    for p in proposals:
        if decisions.get(p['id'])!='accept': continue
        rid=p['row_id']; prior=rows.get(rid)
        if rid in touched: raise DomainError(409,'Competing changes target the same record; revise the plan')
        touched.add(rid)
        if p['kind']=='add':
            new=WorkRecord.model_validate(p['after'])
            if prior or new.id!=rid or new.partition!='development' or set(new.group_ids)&protected:
                raise DomainError(409,'Addition collides or crosses a protected group')
            rows[rid]=new; continue
        if prior is None or prior.fingerprint!=p['before_digest']: raise DomainError(409,'Record precondition changed')
        if prior.partition!='development' or set(prior.group_ids)&protected: raise DomainError(403,'Protected populations cannot be optimized')
        if p['kind']=='remove': tombstones.append({'id':rid,'digest':prior.fingerprint,'reason':p['reason']}); del rows[rid]
        elif p['kind']=='quarantine': rows[rid]=WorkRecord.model_validate({**prior.model_dump(mode='json'),'quarantined':True})
        elif p['kind']=='update':
            new=WorkRecord.model_validate(p['after'])
            if any(getattr(new,k)!=getattr(prior,k) for k in ('id','project_id','family','case_id','group_ids','partition','inputs','artifacts','reference','reference_class','origin','evidence_needs')):
                raise DomainError(409,'Target repair cannot rewrite input/evidence/identity/splits; import a separately reviewed derived dataset')
            rows[rid]=new
        else: raise DomainError(422,'Unsupported intervention')
    return list(rows.values()),tombstones


class WorkbenchService:
    def __init__(self,sessions,artifacts,context):
        self.sessions,self.artifacts,self.context=sessions,artifacts,context
        self.evidence=SemanticEvidence(sessions,context)
        self.runtime=default_runtime_registry()
        self.local_evaluation=LocalEvaluationService(sessions,artifacts,self)
        self.verifiers=VerifierService(sessions,artifacts)

    def _runtime(self,pid,family,requirement_digest):
        loaded=[]
        for skill,phase in [('dataset-improvement','improvement'),('evaluation-and-feedback-calibration','evaluation')]:
            review=next(r for r in REVIEWS if r.package.id==skill)
            value=self.runtime.load_skill(SkillSelection(package=review.package),LoadContext(project_id=pid,family=family,mode='improve',phase=phase,purpose='development',requirement_digest=requirement_digest))
            loaded.append(value.model_dump(mode='json'))
        return {'skills':loaded,'policy_digest':self.runtime.policy.fingerprint,'effectiveness':'not_measured','permissions':'outside_instructions'}

    def _evaluate(self,actor,pid,row,context):
        result=assessed(self.local_evaluation.assess(actor,pid,row)) if 'local_evaluation' in row.inputs else registry.evaluate(row,self.artifacts)
        if row.evidence_needs: findings,evidence=self.evidence.assess(actor,pid,row,context)
        else: findings,evidence=[],{'snapshot_id':context['snapshot_id'],'semantic_support':'explicit_self_contained_task_contract'}
        custom=self.verifiers.assess(actor,pid,[row],context.get('custom_verifiers',[]),'row') if context.get('custom_verifiers') else []
        custom_checks=[c for verdict in custom for c in verdict['checks']]
        combined=assessed([*result['checks'],*findings,*custom_checks],result.get('repair') if all(c['outcome']=='pass' for c in findings) else None)
        return {**result,**combined,'record_digest':row.fingerprint,'source_evidence':evidence,'custom_verifiers':[{k:v for k,v in item.items() if k!='checks'} for item in custom]}

    def _context(self,session,pid,include_evaluations=True):
        ready,reason=self.context.readiness(session,pid)
        if not ready: raise DomainError(409,reason)
        value=self.context.latest(session,ContextSnapshot,pid)
        result={'snapshot_id':value.id,'snapshot_digest':value.digest}
        verifier_binding=self.verifiers.bindings(session,pid)
        if verifier_binding:result['custom_verifiers']=verifier_binding
        if include_evaluations:
            jobs=session.execute(select(LocalEvaluation.id,LocalEvaluation.revision,LocalEvaluation.state,LocalEvaluation.result_digest).where(LocalEvaluation.project_id==pid).order_by(LocalEvaluation.id)).all()
            reviews=session.scalars(select(ResearchRecord.digest).where(ResearchRecord.project_id==pid,ResearchRecord.kind=='LocalMediaObservation').order_by(ResearchRecord.sequence)).all()
            # Authority revocation invalidates reviewer agreement and any derived approval.
            roles=session.execute(select(Membership.principal_id,Membership.role).where(Membership.project_id==pid).order_by(Membership.principal_id)).all()
            if jobs or reviews: result['local_evaluation_evidence']=digest({'jobs':[list(v) for v in jobs],'reviews':reviews,'roles':[list(v) for v in roles]})
        return result

    def _event(self,session,pid,kind,payload,parent=None):
        sequence=session.scalar(select(ResearchRecord.sequence).where(ResearchRecord.project_id==pid).order_by(ResearchRecord.sequence.desc()).limit(1)) or 0
        session.add(ResearchRecord(project_id=pid,sequence=sequence+1,kind=kind,digest=digest(payload),payload=payload,parent_id=parent))
        session.add(Outbox(project_id=pid,kind='ResearchEvidenceRecorded',payload={'kind':kind,'record_digest':digest(payload),'evidence_class':'local_semantic_not_qualified'}))

    def _load(self,session,pid,cid):
        cp=session.scalar(select(Checkpoint).where(Checkpoint.id==cid,Checkpoint.project_id==pid))
        if cp is None: raise DomainError(404,'Checkpoint not found')
        if session.scalar(select(ResearchRecord.id).where(ResearchRecord.project_id==pid,ResearchRecord.kind=='release_withdrawal',ResearchRecord.parent_id==cid)):
            raise DomainError(409,'Checkpoint is withdrawn; historical evidence remains preserved')
        try: content=self.artifacts.read(pid,cp.artifact_key,cp.digest)
        except (ValueError,OSError): raise DomainError(409,'Checkpoint bytes missing or corrupt') from None
        if content.get('schema')!='advanced-dataset-v1': raise DomainError(409,'Import a typed semantic dataset; the legacy mechanical fixture remains separate')
        try: records=[WorkRecord.model_validate(r) for r in content['records']]
        except Exception: raise DomainError(409,'Invalid semantic checkpoint schema') from None
        if any(r.project_id!=pid for r in records) or len({r.id for r in records})!=len(records): raise DomainError(409,'Checkpoint identities are inconsistent')
        return cp,records,content

    def _study(self,session,actor,pid,sid,revision=None):
        project=project_scope(session,actor,pid,edit=True,lock=True)
        study=session.scalar(select(SemanticStudy).where(SemanticStudy.id==sid,SemanticStudy.project_id==pid).with_for_update())
        if study is None: raise DomainError(404,'Semantic study not found')
        if revision is not None and study.revision!=revision: raise DomainError(409,'Study changed; reload before acting')
        if study.state in {'released','canceled'}: raise DomainError(409,'This study is closed; start a new cycle from the current checkpoint')
        if project.head!=study.base_id: raise DomainError(409,'Current checkpoint changed; rebase and renew the study')
        plan=self.artifacts.read(pid,study.plan_key,study.plan_digest)
        current=self._context(session,pid)
        if plan['engine_digest']!=ENGINE_DIGEST or current!=plan['context'] or digest(plan['binding'])!=study.binding_digest:
            raise DomainError(409,'Source/context/constructor/evaluator binding changed; renew diagnosis and review')
        if project.goal!=plan['binding']['objective_source'] or project.family!=plan['binding']['family']:
            raise DomainError(409,'Project requirement changed; renew diagnosis')
        if digest(self._runtime(pid,project.family,study.binding_digest))!=plan['runtime_digest']:
            raise DomainError(409,'Runtime instruction/review/policy changed; renew the plan')
        return project,study,plan

    def _state(self,study,plan):
        return {'id':study.id,'revision':study.revision,'state':study.state,'base_id':study.base_id,'binding_digest':study.binding_digest,
            'plan_digest':study.plan_digest,'report':plan['report'],'proposals':plan['proposals'],'decisions':study.decisions,'checks':study.checks,
            'approved':study.approval_digest is not None,'result_id':study.result_id,'capability_qualified':False,
            'job':{k:study.job[k] for k in ('id','stage','cursor','total','status','attempts')} if study.job else None}

    def _invalidate_job(self,session,pid,study):
        if study.job and study.job.get('command_key'):
            command=session.get(Command,(pid,study.job['command_key']))
            if command: command.result={'id':study.id,'state':'canceled','result_id':None,'reason':'Plan changed or was canceled; no child checkpoint was created'}

    def overview(self,actor,pid):
        with self.sessions() as session:
            project=project_scope(session,actor,pid)
            current=None
            if project.head:
                cp=session.get(Checkpoint,project.head); content=self.artifacts.read(pid,cp.artifact_key,cp.digest)
                if content.get('schema')=='advanced-dataset-v1': current={'id':cp.id,'digest':cp.digest,'sequence':cp.sequence,'row_count':cp.row_count,
                    'authored_controls_available':all(r['origin']=='authored_fixture' for r in content['records'])}
            studies=session.scalars(select(SemanticStudy).where(SemanticStudy.project_id==pid).order_by(SemanticStudy.created_at.desc()).limit(30)).all()
            return {'family':project.family,'catalog':registry.catalog(project.family),'checkpoint':current,
                'studies':[{'id':s.id,'revision':s.revision,'state':s.state,'base_id':s.base_id,'result_id':s.result_id} for s in studies],
                'engine_digest':ENGINE_DIGEST,'capability_qualified':False,'live_integrations':False}

    def records(self,actor,pid,cid,offset=0,limit=8):
        if type(offset) is not int or type(limit) is not int or offset<0 or not 1<=limit<=12: raise DomainError(422,'Use a bounded record page')
        with self.sessions() as session:
            project_scope(session,actor,pid,owner=True)
            cp,records,_=self._load(session,pid,cid); protected=dependence(records); context=self._context(session,pid)
        visible=[r for r in records if registry.visible(r,protected)]
        return {'checkpoint_id':cid,'protected_count':len(records)-len(visible),'visible_count':len(visible),'offset':offset,'limit':limit,
            'records':[{'record':r.model_dump(mode='json'),'assessment':self._evaluate(actor,pid,r,context)} for r in visible[offset:offset+limit]],'capability_qualified':False}

    def fixture(self,actor,pid,body):
        with self.sessions() as session:
            project=project_scope(session,actor,pid,owner=True)
            if project.head: raise DomainError(409,'Preserve the current checkpoint; use a new project or explicit import')
            context=self._context(session,pid); family=project.family
        cases=[v['id'] for v in registry.catalog(family)]
        if body.case_ids:
            if len(set(body.case_ids))!=len(body.case_ids) or not set(body.case_ids)<=set(cases): raise DomainError(422,'Case selection differs from this family')
            cases=list(body.case_ids)
        records=[]
        for case in cases:
            seen_inputs=set()
            for i in range(body.seeds_per_case):
                row=registry.construct(case,body.seed+i,pid,'development',self.artifacts)
                seen_inputs.add(input_signature(row))
                if body.include_defects and i==0: row=registry.corrupt(row)
                records.append(row)
            for partition,offset in [('qualification',1000),('sealed',2000)]:
                for attempt in range(32):
                    row=registry.construct(case,body.seed+offset+attempt,pid,partition,self.artifacts)
                    if input_signature(row) not in seen_inputs:
                        seen_inputs.add(input_signature(row)); records.append(row); break
                else: raise DomainError(409,'Local constructor exhausted distinct inputs; widen the reviewed distribution before claiming a fresh control')
        return self._import(actor,pid,records,None,context,'authored_fixture')

    def import_dataset(self,actor,pid,body):
        with self.sessions() as session:
            project_scope(session,actor,pid,owner=True); context=self._context(session,pid)
        if any(r.origin!='owner_supplied' or r.reference_class=='authored_fixture' for r in body.records):
            raise DomainError(422,'Owner imports cannot claim Magnetron-authored or independently verified evidence')
        return self._import(actor,pid,list(body.records),body.expected_head,context,'owner_supplied_unqualified')

    def _import(self,actor,pid,records,expected_head,context,origin):
        if not 1<=len(records)<=1000 or len({r.id for r in records})!=len(records): raise DomainError(422,'Unique bounded records required')
        with self.sessions.begin() as session:
            project=project_scope(session,actor,pid,owner=True,lock=True)
            if project.head!=expected_head or context!=self._context(session,pid): raise DomainError(409,'Head or source review changed during import')
            if any(r.project_id!=pid or r.family!=project.family or registry.BY_CASE.get(r.case_id) is None or registry.BY_CASE[r.case_id].FAMILY!=r.family for r in records): raise DomainError(422,'Records must match the project and registered family')
            if expected_head:
                prior,old,_=self._load(session,pid,expected_head); protected=dependence(old)
                old_private={r.id:r.fingerprint for r in old if not registry.visible(r,protected)}
                incoming={r.id:r.fingerprint for r in records}
                if any(incoming.get(k)!=v for k,v in old_private.items()): raise DomainError(403,'Import cannot rewrite or remove existing protected populations')
                sequence=prior.sequence+1
            else: sequence=1
            for row in records:
                for ref in row.artifacts.values():
                    try:
                        raw=self.artifacts.read_bytes(pid,ref.key,ref.digest)
                        if len(raw)!=ref.byte_size: raise ValueError()
                    except (ValueError,OSError): raise DomainError(422,'Imported artifact is missing/corrupt; no source is inferred from a URL') from None
            key,sha=self.artifacts.put(pid,{'schema':'advanced-dataset-v1','records':[r.model_dump(mode='json') for r in records],'rows':ordinary_rows(records),
                'origin':origin,'parent_digest':prior.digest if expected_head else None,'context':context,'engine_digest':ENGINE_DIGEST,'capability_qualified':False})
            cp=Checkpoint(project_id=pid,parent_id=expected_head,sequence=sequence,digest=sha,artifact_key=key,row_count=len(records),evidence_class='local_semantic_unqualified')
            session.add(cp); session.flush()
            if session.execute(update(Project).where(Project.id==pid,Project.head==expected_head).values(head=cp.id,revision=Project.revision+1)).rowcount!=1: raise DomainError(409,'Checkpoint import lost a concurrent race')
            self._event(session,pid,'SemanticDatasetImported',{'checkpoint_id':cp.id,'digest':sha,'record_count':len(records),'origin':origin})
            return {'id':cp.id,'digest':sha,'sequence':sequence,'row_count':len(records),'capability_qualified':False}

    def diagnose(self,actor,pid,body):
        with self.sessions() as session:
            project=project_scope(session,actor,pid,edit=True)
            cp,records,_=self._load(session,pid,body.checkpoint_id)
            if project.head!=cp.id or cp.digest!=body.expected_digest: raise DomainError(409,'Diagnose the exact current checkpoint')
            context=self._context(session,pid)
            binding={'base_id':cp.id,'base_digest':cp.digest,'context':context,'engine_digest':ENGINE_DIGEST,'objective_source':project.goal,'family':project.family}
            family=project.family
        selected=sample(records,body.sample_limit); protected=dependence(records); proposals=[]; findings=[]
        def propose(kind,row,reason,after=None):
            proposals.append({'id':'proposal-'+str(len(proposals)+1),'kind':kind,'row_id':row.id if row else after.id,'before_digest':row.fingerprint if row else None,
                'after':after.model_dump(mode='json') if after else None,'reason':reason})
        duplicates={}; duplicate_ids=set()
        for row in records:
            if not registry.visible(row,protected) or row.partition!='development' or row.quarantined: continue
            sig=signature(row)
            if sig in duplicates: duplicate_ids.add(row.id); propose('remove',row,'Exact task/evidence/annotation duplicate of '+duplicates[sig]+'; preserve a removal tombstone')
            else: duplicates[sig]=row.id
        for row in selected:
            result=self._evaluate(actor,pid,row,context)
            findings.append({'row_id':row.id,'case_id':row.case_id,'assessment':result})
            if row.id in duplicate_ids or result['gate']=='pass': continue
            if result.get('repair') is not None and result['repair']!=row.target and not any(c['outcome'] in {'unknown','error'} for c in result['checks'] if c['mandatory']):
                after=WorkRecord.model_validate({**row.model_dump(mode='json'),'target':result['repair']})
                propose('update',row,'Re-derive only the target under the explicit local task contract; independent rechecks still required',after)
            else: propose('quarantine',row,'Missing/conflicting/unavailable semantic evidence: preserve the record and hold it for review')
        coverage=list(body.coverage_cases) or sorted({r.case_id for r in records if registry.visible(r,protected)})
        valid_cases={v['id'] for v in registry.catalog(family)}
        if not coverage or len(set(coverage))!=len(coverage) or not set(coverage)<=valid_cases: raise DomainError(422,'Explicit coverage must use this family cases')
        present={r.case_id for r in records if registry.visible(r,protected) and not r.quarantined}
        if body.allow_authored_additions:
            for case in sorted(set(coverage)-present):
                addition=registry.construct(case,int(digest(binding)[:6],16)%800000+5000,pid,'development',self.artifacts)
                if addition.id in {r.id for r in records}: raise DomainError(409,'Authored addition identity collides; start a separately scoped plan')
                propose('add',None,'Explicitly authorized authored coverage addition; not a real observation or measured downstream benefit',addition)
        # A repaired label can reveal a duplicate that was previously contradictory.
        expected_by_id={p['row_id']:p for p in proposals}; post_seen={}
        for row in sorted(records,key=lambda r:(r.id in expected_by_id,r.id)):
            if not registry.visible(row,protected) or row.quarantined: continue
            p=expected_by_id.get(row.id)
            if p and p['kind'] in {'remove','quarantine'}: continue
            candidate=WorkRecord.model_validate(p['after']) if p and p['kind']=='update' else row
            sig=signature(candidate)
            if sig in post_seen:
                if p: p.update(kind='remove',after=None,reason='After target correction this duplicates unchanged evidence '+post_seen[sig]+'; preserve the control and record a tombstone')
                else: propose('remove',row,'Exact duplicate after planned repairs; preserve '+post_seen[sig])
            else: post_seen[sig]=row.id
        report={'objective':body.objective,'selected_ids':[r.id for r in selected],'diagnosis_count':len(selected),'total_records':len(records),
            'protected_records':sum(not registry.visible(r,protected) for r in records),'coverage_cases':coverage,'missing_cases':sorted(set(coverage)-present),
            'findings':findings,'sampling':'Case-balanced, dependence-group-distinct development diagnosis; not a probability audit',
            'population_defect_rate':'not_estimated','semantic_scope':'Explicit structured rules and observations; free prose requires unavailable qualified judges',
            'provider_calls':0,'capability_qualified':False}
        runtime=self._runtime(pid,family,digest(binding)); runtime_key,runtime_sha=self.artifacts.put(pid,runtime)
        plan={'binding':binding,'engine_digest':ENGINE_DIGEST,'context':context,'report':report,'proposals':proposals,
            'runtime_digest':digest(runtime),'runtime_artifact_key':runtime_key,'runtime_artifact_digest':runtime_sha}
        key,sha=self.artifacts.put(pid,plan)
        with self.sessions.begin() as session:
            project=project_scope(session,actor,pid,edit=True,lock=True)
            if project.head!=body.checkpoint_id or context!=self._context(session,pid): raise DomainError(409,'Head/context changed during diagnosis')
            study=SemanticStudy(project_id=pid,base_id=body.checkpoint_id,binding_digest=digest(binding),plan_key=key,plan_digest=sha)
            session.add(study); session.flush(); self._event(session,pid,'SemanticDiagnosisRecorded',{'study_id':study.id,'plan_digest':sha,'diagnosis_count':len(selected)},study.id)
            return self._state(study,plan)

    def get(self,actor,pid,sid):
        with self.sessions() as session:
            project_scope(session,actor,pid,edit=True)
            study=session.scalar(select(SemanticStudy).where(SemanticStudy.id==sid,SemanticStudy.project_id==pid))
            if study is None: raise DomainError(404,'Study not found')
            return self._state(study,self.artifacts.read(pid,study.plan_key,study.plan_digest))

    def decision(self,actor,pid,sid,body):
        with self.sessions.begin() as session:
            _,study,plan=self._study(session,actor,pid,sid,body.expected_revision)
            if body.proposal_id not in {p['id'] for p in plan['proposals']}: raise DomainError(404,'Proposal not found')
            self._invalidate_job(session,pid,study)
            study.decisions={**study.decisions,body.proposal_id:body.decision}; study.revision+=1
            study.checks,study.approval_digest,study.state,study.job=None,None,'review',None
            self._event(session,pid,'SemanticDirectionReviewed',{'study_id':sid,'revision':study.revision,'proposal_id':body.proposal_id,'decision':body.decision},sid)
            return self._state(study,plan)

    def proposal(self,actor,pid,sid,body):
        with self.sessions.begin() as session:
            _,study,plan=self._study(session,actor,pid,sid,body.expected_revision)
            _,before,_=self._load(session,pid,study.base_id)
            if body.after and (body.after.project_id!=pid or body.after.family!=plan['binding']['family']): raise DomainError(422,'Proposal scope differs')
            proposal={'id':'proposal-'+uid(),'kind':body.kind,'row_id':body.row_id,'before_digest':body.before_digest,
                'after':body.after.model_dump(mode='json') if body.after else None,'reason':body.reason}
            materialize(before,[proposal],{proposal['id']:'accept'})
            # Replace a conflicting automatic proposal explicitly, never double-apply.
            replaced={p['id'] for p in plan['proposals'] if p['row_id']==body.row_id}
            plan={**plan,'proposals':[p for p in plan['proposals'] if p['id'] not in replaced]+[proposal]}
            self._invalidate_job(session,pid,study)
            study.plan_key,study.plan_digest=self.artifacts.put(pid,plan)
            study.decisions={k:v for k,v in study.decisions.items() if k not in replaced}; study.revision+=1
            study.checks,study.approval_digest,study.state,study.job=None,None,'review',None
            self._event(session,pid,'SemanticInterventionProposed',{'study_id':sid,'revision':study.revision,'plan_digest':study.plan_digest},sid)
            return self._state(study,plan)

    def _checks(self,actor,pid,before,after,plan,cache=None,audit_population=None):
        protected=dependence(before); before_by={r.id:r for r in before}; after_by={r.id:r for r in after}
        private={r.id:r.fingerprint for r in before if not registry.visible(r,protected)}
        protected_intact=all(k in after_by and after_by[k].fingerprint==v for k,v in private.items())
        eligible=[r for r in after if registry.visible(r,protected) and not r.quarantined]
        def verdict(row):
            if cache is None: return self._evaluate(actor,pid,row,plan['context'])
            if row.fingerprint not in cache: raise DomainError(409,'Incomplete audit receipt; no missing result is pass')
            return cache[row.fingerprint]
        results={r.id:verdict(r) for r in eligible}
        baseline={r.id:verdict(r) for r in before if registry.visible(r,protected) and not r.quarantined}
        regressions=[rid for rid,result in results.items() if rid in baseline and baseline[rid]['gate']=='pass' and result['gate']!='pass']
        duplicates=len(eligible)-len({signature(r) for r in eligible})
        coverage={case:sum(r.case_id==case and results[r.id]['gate']=='pass' for r in eligible) for case in plan['report']['coverage_cases']}
        # Protected corpus audit has no optimizer-visible row IDs, targets or repairs.
        audit=Counter(); audit_coverage=Counter()
        population=[r for r in before if r.partition=='qualification'] if audit_population is None else audit_population
        for row in population:
            outcome=verdict(row)['gate']; audit[outcome]+=1
            if outcome=='pass': audit_coverage[row.case_id]+=1
        failures=sum(v['gate']=='fail' for v in results.values()); holds=sum(v['gate']=='hold' for v in results.values())
        training_inputs={input_signature(r) for r in before if registry.visible(r,protected)}
        audit_overlap=sum(input_signature(r) in training_inputs for r in population)
        passed=protected_intact and sum(audit.values())>0 and not (regressions or duplicates or failures or holds or audit_overlap or any(v<1 for v in coverage.values()) or any(audit_coverage[c]<1 for c in coverage) or audit['fail'] or audit['hold'])
        custom_dataset=self.verifiers.assess(actor,pid,eligible,plan['context'].get('custom_verifiers',[]),'dataset') if plan['context'].get('custom_verifiers') else []
        passed=passed and all(v['gate']=='pass' for v in custom_dataset)
        return {'local_pass':passed,'candidate_digest':digest([r.model_dump(mode='json') for r in after]),'eligible_records':len(eligible),
            'pass':sum(v['gate']=='pass' for v in results.values()),'fail':failures,'hold':holds,'quarantined':sum(r.quarantined for r in after),
            'duplicates':duplicates,'coverage_pass_counts':coverage,'regressions':regressions,'protected_intact':protected_intact,
            'exact_audit_input_overlap':audit_overlap,'development_dependence_groups':len({g for r in eligible for g in r.group_ids}),
            'quarantined_unknown':sum(r.quarantined and baseline.get(r.id,{}).get('gate')=='hold' for r in after),
            'protected_audit':dict(audit),'audit_coverage_counts':dict(audit_coverage),'audit_selection_digest':digest(sorted(r.fingerprint for r in population)),
            'audit_scope':'Untouched qualification groups; aggregate only, not independent domain/scientific certification',
            'record_checks':results,'custom_dataset_verifiers':custom_dataset,'engine_digest':ENGINE_DIGEST,'capability_qualified':False,'population_defect_rate':'not_estimated',
            'limitation':'A passing local contract does not establish general semantic accuracy, real speech/code/media qualification or downstream learning benefit'}

    def audit(self,actor,pid,sid,body):
        with self.sessions.begin() as session:
            _,study,plan=self._study(session,actor,pid,sid,body.expected_revision)
            if set(study.decisions)!={p['id'] for p in plan['proposals']}: raise DomainError(422,'Review every proposal before independent checks')
            if study.checks is not None: raise DomainError(409,'Current plan is already audited; reuse its evidence instead of repeated peeking')
            if study.job and study.job['status'] in {'queued','running'}: raise DomainError(409,'An evaluation job already owns this plan')
            _,before,_=self._load(session,pid,study.base_id)
            after,_=materialize(before,plan['proposals'],study.decisions)
            used=self._used_audit_groups(session,pid)
            population=[r for r in before if r.partition=='qualification' and not self._group_tokens(pid,r)&used]
            if not population: raise DomainError(409,'Fresh protected audit groups are exhausted; add genuinely new authorized groups before another audit')
            self._queue_job(study,pid,before,after,population,'audit')
            study.state='auditing'; study.revision+=1; study.approval_digest=None
            self._event(session,pid,'SemanticAuditQueued',{'study_id':sid,'job_id':study.job['id'],'evaluations':study.job['total']},sid)
            return self._state(study,plan)

    def _group_tokens(self,pid,row): return {digest([pid,g]) for g in row.group_ids}

    def _used_audit_groups(self,session,pid):
        entries=session.scalars(select(ResearchRecord).where(ResearchRecord.project_id==pid,ResearchRecord.kind=='SemanticAuditPopulationUsed')).all()
        return {v for e in entries for v in e.payload['group_tokens']}

    def _queue_job(self,study,pid,before,after,population,stage,request=None):
        protected=dependence(before)
        work={r.fingerprint:r for r in before+after if registry.visible(r,protected) and not r.quarantined}
        work.update({r.fingerprint:r for r in population})
        data={'records':[r.model_dump(mode='json') for r in work.values()],
            'population':[r.id for r in population],'population_fingerprints':{r.id:r.fingerprint for r in population},'stage':stage,'request':request}
        key,sha=self.artifacts.put(pid,data)
        study.job={'id':uid(),'stage':stage,'cursor':0,'total':len(work),'status':'queued','attempts':0,
            'data_key':key,'data_digest':sha,'results':{},'lease_token':None,'lease_until':None,'command_key':request['key'] if request else None}

    def step(self,actor,pid,sid,body):
        with self.sessions.begin() as session:
            _,study,plan=self._study(session,actor,pid,sid,body.expected_revision)
            job=deepcopy(study.job)
            if not job or job['status']!='queued': raise DomainError(409,'No queued evaluation step; reconcile a running lease instead of duplicating it')
            if job['stage']=='release': project_scope(session,actor,pid,owner=True)
            if job['attempts']>=job['total']*3+3: raise DomainError(409,'Local evaluation attempt cap exhausted')
            token=uid(); job.update(status='running',lease_token=token,lease_until=int(time.time())+120,attempts=job['attempts']+1)
            study.job=job; study.revision+=1; claimed_revision=study.revision
            data=self.artifacts.read(pid,job['data_key'],job['data_digest'])
        rows=[WorkRecord.model_validate(r) for r in data['records']]
        # At most two media-heavy or four other records; no DB transaction spans it.
        batch=rows[job['cursor']:job['cursor']+2]
        results=dict(job['results'])
        for row in batch:
            result=self._evaluate(actor,pid,row,plan['context'])
            key,sha=self.artifacts.put(pid,result); results[row.fingerprint]={'key':key,'digest':sha}
        with self.sessions.begin() as session:
            _,study,latest=self._study(session,actor,pid,sid,claimed_revision)
            if not study.job or study.job['lease_token']!=token: raise DomainError(409,'Evaluation lease changed; late results cannot mutate this plan')
            job.update(results=results,cursor=job['cursor']+len(batch),status='queued',lease_token=None,lease_until=None)
            study.job=job; study.revision+=1
            if job['cursor']<job['total']: return self._state(study,latest)
            _,before,_=self._load(session,pid,study.base_id); after,_=materialize(before,latest['proposals'],study.decisions)
            before_map={r.id:r for r in before}
            population=[before_map[rid] for rid in data['population'] if rid in before_map and before_map[rid].fingerprint==data['population_fingerprints'][rid]]
            if len(population)!=len(data['population']): raise DomainError(409,'Protected audit population changed')
            cache={fp:self.artifacts.read(pid,ref['key'],ref['digest']) for fp,ref in results.items()}
            checks=self._checks(actor,pid,before,after,latest,cache,population)
            if job['stage']=='audit':
                tokens={t for row in population for t in self._group_tokens(pid,row)}
                if tokens&self._used_audit_groups(session,pid): raise DomainError(409,'A concurrent audit consumed these groups; renew with fresh evidence')
                pop_key,pop_sha=self.artifacts.put(pid,{'population':data['population_fingerprints']})
                checks['audit_population_ref']={'key':pop_key,'digest':pop_sha}
                study.checks=checks; study.state='checked' if checks['local_pass'] else 'held'; study.approval_digest=None
                self._event(session,pid,'SemanticAuditPopulationUsed',{'study_id':sid,'group_tokens':sorted(tokens),'local_pass':checks['local_pass']},sid)
            else:
                checks['audit_population_ref']=study.checks['audit_population_ref']
                if not checks['local_pass'] or digest(checks)!=digest(study.checks): raise DomainError(409,'Independent release re-evaluation differs; no child checkpoint created')
                self._commit_release(session,actor,pid,study,latest,before,after,checks,data['request'])
            study.job={**job,'status':'complete'}
            self._event(session,pid,'SemanticEvaluationCompleted',{'study_id':sid,'job_id':job['id'],'stage':job['stage'],'local_pass':checks['local_pass']},sid)
            return self._state(study,latest)

    def recover(self,actor,pid,sid,body):
        with self.sessions.begin() as session:
            _,study,plan=self._study(session,actor,pid,sid,body.expected_revision)
            job=deepcopy(study.job)
            if not job or job['status']!='running' or job['lease_until']>=int(time.time()): raise DomainError(409,'Only an expired local CPU lease can be resumed')
            job.update(status='queued',lease_token=None,lease_until=None); study.job=job; study.revision+=1
            self._event(session,pid,'SemanticEvaluationRecovered',{'study_id':sid,'job_id':job['id'],'cursor':job['cursor']},sid)
            return self._state(study,plan)

    def cancel(self,actor,pid,sid,body):
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,edit=True,lock=True)
            study=session.scalar(select(SemanticStudy).where(SemanticStudy.id==sid,SemanticStudy.project_id==pid))
            if not study: raise DomainError(404,'Study not found')
            if study.revision!=body.expected_revision or study.state=='released': raise DomainError(409,'Study revision changed or already released')
            self._invalidate_job(session,pid,study)
            study.state='canceled'; study.approval_digest=None; study.revision+=1
            if study.job: study.job={**study.job,'status':'canceled','lease_token':None,'lease_until':None}
            self._event(session,pid,'SemanticStudyCanceled',{'study_id':sid,'revision':study.revision},sid)
            return self._state(study,self.artifacts.read(pid,study.plan_key,study.plan_digest))

    def approve(self,actor,pid,sid,body):
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True)
            _,study,plan=self._study(session,actor,pid,sid,body.expected_revision)
            if not study.checks or not study.checks['local_pass'] or body.candidate_digest!=study.checks['candidate_digest']: raise DomainError(409,'Passing current checks and exact candidate are required')
            study.approval_digest=digest({'plan':study.plan_digest,'checks':study.checks,'binding':study.binding_digest,'candidate':body.candidate_digest})
            study.state='approved'; study.revision+=1
            self._event(session,pid,'SemanticFixtureApproved',{'study_id':sid,'approval_digest':study.approval_digest},sid)
            return self._state(study,plan)

    def release(self,actor,pid,sid,body,key):
        with self.sessions.begin() as session:
            project=project_scope(session,actor,pid,owner=True,lock=True)
            command_digest=digest({'study_id':sid,**body.model_dump(mode='json')})
            existing=session.get(Command,(pid,key))
            if existing:
                if existing.digest!=command_digest: raise DomainError(409,'Idempotency key belongs to a different payload')
                return existing.result
            _,study,plan=self._study(session,actor,pid,sid,body.expected_revision)
            expected=digest({'plan':study.plan_digest,'checks':study.checks,'binding':study.binding_digest,'candidate':body.candidate_digest})
            if study.state!='approved' or study.approval_digest!=expected or project.head!=body.expected_head: raise DomainError(409,'Approval/head/candidate is stale or absent')
            cp,before,_=self._load(session,pid,study.base_id)
            after,_=materialize(before,plan['proposals'],study.decisions)
            ref=study.checks['audit_population_ref']; population_ref=self.artifacts.read(pid,ref['key'],ref['digest'])['population']
            population=[r for r in before if r.id in population_ref and r.fingerprint==population_ref[r.id]]
            if len(population)!=len(population_ref): raise DomainError(409,'Approved audit references differ')
            request={'body':body.model_dump(mode='json'),'key':key,'command_digest':command_digest}
            self._queue_job(study,pid,before,after,population,'release',request)
            study.state='release_checking'; study.revision+=1
            self._event(session,pid,'SemanticReleaseCheckQueued',{'study_id':sid,'job_id':study.job['id']},sid)
            result=self._state(study,plan)
            session.add(Command(project_id=pid,key=key,digest=command_digest,result=result))
            return result

    def _commit_release(self,session,actor,pid,study,plan,before,after,checks,request):
        project_scope(session,actor,pid,owner=True)
        cp=session.get(Checkpoint,study.base_id)
        _,tombstones=materialize(before,plan['proposals'],study.decisions)
        artifact,sha=self.artifacts.put(pid,{'schema':'advanced-dataset-v1','records':[r.model_dump(mode='json') for r in after],'rows':ordinary_rows(after),
            'origin':'local_semantic_review','parent_digest':cp.digest,'change_manifest':plan['proposals'],'decisions':study.decisions,'tombstones':tombstones,
            'checks':checks,'context':plan['context'],'engine_digest':ENGINE_DIGEST,'capability_qualified':False})
        child=Checkpoint(project_id=pid,parent_id=cp.id,sequence=cp.sequence+1,digest=sha,artifact_key=artifact,row_count=len(after),evidence_class='local_semantic_unqualified')
        session.add(child); session.flush()
        if session.execute(update(Project).where(Project.id==pid,Project.head==request['body']['expected_head']).values(head=child.id,revision=Project.revision+1)).rowcount!=1: raise DomainError(409,'A competing checkpoint won; renew review')
        study.state='released'; study.result_id=child.id; study.revision+=1
        result={'id':child.id,'digest':sha,'sequence':child.sequence,'parent_id':cp.id,'stored_records':len(after),'export_records':checks['eligible_records'],'capability_qualified':False}
        command=session.get(Command,(pid,request['key']))
        if command is None or command.digest!=request['command_digest']: raise DomainError(409,'Canonical release command is unavailable')
        command.result=result
        self._event(session,pid,'SemanticReviewCheckpointCreated',{'checkpoint_id':child.id,'digest':sha,'study_id':study.id,'eligible_records':checks['eligible_records']},study.id)

    def export(self,actor,pid,cid):
        with self.sessions() as session:
            project_scope(session,actor,pid,owner=True)
            cp,rows,content=self._load(session,pid,cid); protected=dependence(rows)
            allowed=[r for r in rows if registry.visible(r,protected) and not r.quarantined]
            return {'schema':'semantic-review-export-v1','checkpoint_id':cp.id,'parent_id':cp.parent_id,'checkpoint_digest':cp.digest,
                'records':[r.model_dump(mode='json') for r in allowed],'record_digest':digest([r.model_dump(mode='json') for r in allowed]),
                'protected_records_excluded':sum(not registry.visible(r,protected) for r in rows),
                'quarantined_records_excluded':sum(registry.visible(r,protected) and r.quarantined for r in rows),
                'excluded_records':len(rows)-len(allowed),'checks':content.get('checks'),'tombstones':content.get('tombstones',[]),
                'recorded_context':content.get('context'),'evaluation_evidence':{rid:value for rid,value in content.get('evaluation_evidence',{}).items() if rid in {r.id for r in allowed}},
                'purpose':'historical_local_review_not_current_production_eligibility',
                'evidence_class':'local_review_data_not_qualified','capability_qualified':False,'limitations':'Review bundle only; no scientific, privacy, physical or downstream-learning guarantee'}

    def asset(self,actor,pid,cid,rid,name):
        with self.sessions() as session:
            project_scope(session,actor,pid,owner=True)
            _,records,_=self._load(session,pid,cid); protected=dependence(records)
            row=next((r for r in records if r.id==rid and registry.visible(r,protected)),None)
            if row is None or name not in row.artifacts: raise DomainError(404,'Visible record asset not found')
            ref=row.artifacts[name]
        return self.artifacts.read_bytes(pid,ref.key,ref.digest),ref.media_type

    def input_program(self,actor,pid,cid,rid):
        with self.sessions() as session:
            project_scope(session,actor,pid,edit=True)
            _,records,_=self._load(session,pid,cid); protected=dependence(records); context=self._context(session,pid)
            row=next((r for r in records if r.id==rid and registry.visible(r,protected)),None)
            if row is None: raise DomainError(404,'Development/preview record not found')
        return {'schema':'bounded-input-program-v1','record_id':row.id,'learner':row.learner(),
            'context':self.evidence.retrieve(actor,pid,row,context),'engine_digest':ENGINE_DIGEST,'target_included':False,'reference_included':False}

    def source_review(self,actor,pid,body):
        with self.sessions() as session:
            project_scope(session,actor,pid,owner=True)
            _,records,_=self._load(session,pid,body.checkpoint_id); protected=dependence(records); context=self._context(session,pid)
            row=next((r for r in records if r.id==body.row_id and registry.visible(r,protected)),None)
            if row is None: raise DomainError(404,'Reviewable record not found')
            if row.fingerprint!=body.record_digest or context['snapshot_id']!=body.snapshot_id or body.need_key not in {n.key for n in row.evidence_needs}: raise DomainError(409,'Record/need/snapshot changed')
        pack=self.evidence.retrieve(actor,pid,row,context)
        if body.chunk_id not in pack.get('need_chunk_ids',{}).get(body.need_key,[]):
            raise DomainError(422,'Passage must be retrieved for this exact information need within the shared budget')
        chunk=next((c for c in pack['chunks'] if c['source_id']==body.source_id and c['source_digest']==body.source_digest and c['chunk_id']==body.chunk_id),None)
        if chunk is None or body.exact_quote not in chunk['text']: raise DomainError(422,'Quote must match the exact bounded retrieved source chunk')
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True,lock=True)
            if context!=self._context(session,pid): raise DomainError(409,'Source snapshot changed during annotation')
            payload={**body.model_dump(mode='json'),'claim_subject_digest':evidence_subject(row),'owner_id':actor,'evidence_status':'owner_assertion_not_independent_qualification'}
            self._event(session,pid,'SemanticSourceAnnotation',payload,row.id)
            return {'annotation_digest':digest(payload),'relation':body.relation,'evidence_status':'owner_assertion_not_independent_qualification'}

    def upload_asset(self,actor,pid,body):
        import base64,binascii
        from .science_contracts import ArtifactRef,VersionRef
        with self.sessions() as session: project_scope(session,actor,pid,owner=True)
        try: raw=base64.b64decode(body.data_base64,validate=True)
        except (ValueError,binascii.Error): raise DomainError(422,'Use bounded base64 bytes, never a fetch URL') from None
        if not 1<=len(raw)<=2_000_000: raise DomainError(422,'Local asset upload exceeds its byte envelope')
        key,sha=self.artifacts.put_bytes(pid,raw,body.media_type)
        ref=ArtifactRef(project_id=pid,key=key,digest=sha,byte_size=len(raw),media_type=body.media_type,purpose=body.partition,
            rights_basis=VersionRef(id='owner-local-use-assertion',version='1.0.0',digest=digest({'actor':actor,'project_id':pid,'bytes':sha,'purpose':body.partition,'rights_assertion':True})))
        with self.sessions.begin() as session:
            project_scope(session,actor,pid,owner=True,lock=True)
            self._event(session,pid,'SemanticAssetPreserved',{'artifact_digest':sha,'byte_size':len(raw),'purpose':body.partition,'evidence_status':'owner_supplied_uninspected'})
        return {'artifact':ref.model_dump(mode='json'),'inspection':'not_performed','semantic_support':'unknown','external_transmission':False}

    def fresh_controls(self,actor,pid,body):
        with self.sessions() as session:
            project=project_scope(session,actor,pid,owner=True)
            cp,before,_=self._load(session,pid,body.expected_head)
            if project.head!=cp.id or cp.digest!=body.expected_digest: raise DomainError(409,'Current checkpoint changed')
            if any(r.origin!='authored_fixture' for r in before): raise DomainError(403,'Authored controls cannot be substituted for fresh real-data qualification')
            context=self._context(session,pid); cases=[c['id'] for c in registry.catalog(project.family)]
        seen={input_signature(r) for r in before}; ids={r.id for r in before}; added=[]
        for case in cases:
            for partition,offset in [('qualification',0),('sealed',64)]:
                for attempt in range(32):
                    row=registry.construct(case,body.seed+offset+attempt,pid,partition,self.artifacts)
                    signature_value=input_signature(row)
                    if row.id not in ids and signature_value not in seen:
                        added.append(row); ids.add(row.id); seen.add(signature_value); break
                else: raise DomainError(409,'The authored input distribution is exhausted; widen/review the constructor instead of fabricating freshness')
        result=self._import(actor,pid,before+added,cp.id,context,'authored_fixture_control_refresh')
        return {**result,'added_protected_records':len(added),'scientific_independence':'not_established','source_records_unchanged':True}
