"""All-seven LOCAL creation lifecycle with compiled role workers and real holds.

This cannot submit provider requests or grant production authority. The existing
language fixture controller is preserved for its historical workflows.
"""
from collections import Counter
from copy import deepcopy
import hashlib
from pathlib import Path
import time
import secrets
from sqlalchemy import select,update
from .advanced import registry
from .advanced.common import WorkRecord,assessed,check
from .artifacts import digest
from .campaign_models import Campaign
from .context_models import ContextSnapshot,ContextPlan
from .coordination import AgentTask,HandoffRef,POLICY,authorize,delegate,decision
from .dataset_assurance import learner_signature,population_checks,numeric_diagnostics
from .db import Project,Membership,Checkpoint,Command,uid
from .execution_models import Workflow,WorkItem
from .delivery_bundle import build_bundle,verify_bundle
from .evaluator_calibration import run_control
from .runtime_catalog import REVIEWS
from .runtime_contracts import LoadContext,SkillSelection
from .scope import DomainError,project_scope
from .workbench import ordinary_rows,dependence

ENGINE=digest({'advanced':registry.ENGINE_DIGEST,'sources':{name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in
    ('campaign.py','campaign_contracts.py','coordination.py','dataset_assurance.py','evaluator_calibration.py','delivery_bundle.py','context.py','context_contracts.py','retrieval.py','verifiers.py','verifier_engine.py','verifier_contracts.py','runtime_loader.py','runtime_contracts.py','runtime_catalog.py','artifacts.py')}})


class CampaignService:
    def __init__(self,sessions,artifacts,workbench):
        self.sessions,self.artifacts,self.wb=sessions,artifacts,workbench

    def _runtime(self,pid,family,requirement_digest):
        loaded=[]
        for name,phase in [('requirement-to-data-contract','interpretation'),('prompt-program-search','research'),('evaluation-and-feedback-calibration','evaluation'),('production-assurance','production')]:
            review=next(r for r in REVIEWS if r.package.id==name)
            value=self.wb.runtime.load_skill(SkillSelection(package=review.package),LoadContext(project_id=pid,family=family,mode='create',phase=phase,purpose='development',requirement_digest=requirement_digest))
            loaded.append(value.model_dump(mode='json'))
        return {'packages':loaded,'policy_digest':self.wb.runtime.policy.fingerprint,'permissions':'compiled_outside_skills','effectiveness':'not_measured'}

    def _read(self,pid,ref):
        try: return self.artifacts.read(pid,ref['key'],ref['digest'])
        except (ValueError,OSError): raise DomainError(409,'Required immutable workflow evidence is missing or corrupt') from None

    def _put(self,pid,value):
        key,sha=self.artifacts.put(pid,value);return {'key':key,'digest':sha}

    def _get(self,s,actor,pid,cid,revision=None,active=False):
        project=project_scope(s,actor,pid,owner=True,lock=True)
        campaign=s.scalar(select(Campaign).where(Campaign.id==cid,Campaign.project_id==pid).with_for_update())
        if campaign is None: raise DomainError(404,'Dataset workflow not found')
        if revision is not None and campaign.revision!=revision: raise DomainError(409,'Workflow changed; refresh before acting')
        spec=self._read(pid,{'key':campaign.spec_key,'digest':campaign.spec_digest})
        if active and not self._current(s,project,campaign,spec): raise DomainError(409,'Brief, source, evaluator, runtime or owner authority changed; start a renewed workflow')
        return project,campaign,spec

    def _current(self,s,project,campaign,spec):
        try:
            context=self.wb._context(s,project.id,include_evaluations=False)
            role=s.get(Membership,(project.id,campaign.owner_id))
            approver=campaign.data.get('direction_owner')
            authority=not approver or ((m:=s.get(Membership,(project.id,approver))) is not None and m.role=='owner')
            return (role is not None and role.role=='owner' and authority and spec['engine_digest']==ENGINE and
                project.goal==spec['goal'] and project.family==spec['family'] and project.head==campaign.result_id and
                context==spec['context'] and digest(self._runtime(project.id,project.family,spec['requirement_digest']))==spec['runtime_digest'])
        except (DomainError,ValueError): return False

    def _rows(self,pid,data,buckets):
        return [WorkRecord.model_validate(self._read(pid,ref)['record']) for bucket in buckets for ref in data.get('records',{}).get(bucket,[])]

    def _checks(self,row,spec):
        result=registry.evaluate(row,self.artifacts)
        binding=spec['context'].get('custom_verifiers',[])
        custom=self.wb.verifiers.assess(spec['authorized_owner'],row.project_id,[row],binding,'row') if binding else []
        extra=[c for verdict in custom for c in verdict['checks']]
        for requirement in spec['additional_requirements']:
            verdict=next((v for v in custom if v['key']==requirement.get('verifier_key')),None)
            outcome=verdict['gate'] if verdict and requirement['kind']=='custom_verifier' else 'unknown'
            extra.append(check('additional_'+requirement['key'],'unknown' if outcome=='hold' else outcome,
                'Reviewed local declarative criteria; scientific qualification remains separate' if verdict else 'A reviewed '+requirement['kind']+' is required: '+requirement['description']))
        if spec['context_mode']=='grounded': extra.append(check('grounded_task_support','unknown','Authored constructor does not establish semantic use of customer sources; qualified grounding is required'))
        return {**result,**assessed([*result['checks'],*extra],None),'record_digest':row.fingerprint,
            'custom_verifiers':[{k:v for k,v in item.items() if k in {'key','definition_digest','review_digest','verifier_engine','gate','qualification'}} for item in custom]}

    def _public(self,s,project,campaign,spec):
        data=campaign.data; preview=self._rows(project.id,data,['preview'])
        assessments=data.get('assessments',{})
        tasks=data['tasks']; cursor=data['cursor']
        # Never expose task artifact refs, seeds, protected IDs, targets, repairs or job lease token.
        return {'id':campaign.id,'revision':campaign.revision,'state':campaign.state,'current':self._current(s,project,campaign,spec),
            'family':spec['family'],'spec':{k:spec[k] for k in ('goal','intended_input','intended_output','constraints','cases','records_per_case','additional_requirements','context_mode')},
            'spec_digest':campaign.spec_digest,'binding_digest':campaign.binding_digest,'preview_digest':data.get('preview_digest'),
            'preview_eligible':data.get('preview_eligible',False),'review_digest':data.get('review_digest'),'review':data.get('review'),
            'preview':[{'record':r.model_dump(mode='json',exclude={'reference'}),'assessment':{k:v for k,v in assessments.get(r.fingerprint,{}).items() if k!='repair'}} for r in preview],
            'progress':{'cursor':cursor,'total':len(tasks),'attempts':data.get('attempts',{}),'lease_status':data.get('lease_status'),'local_record_ceiling':data.get('local_record_ceiling')},
            'calibration':{case:{k:v for k,v in result.items() if k not in {'seed','gold_input_signature','checks'}} for case,result in data.get('calibration',{}).items()},
            'decisions':data.get('decisions',[])[-50:],'milestones':data.get('milestones',[]),'feedback':data.get('feedback',[]),
            'next_role':tasks[cursor]['role'] if cursor<len(tasks) and campaign.state in {'researching','building','release_checking'} else None,
            'result_id':campaign.result_id,'delivery':data.get('delivery_manifest'),'capability_qualified':False,'live_calls':False,
            'coordination':{'version':POLICY['version'],'permissions_outside_prompts':True,'max_delegation_depth':2,'execution':'compiled_fixture_roles_not_live_model_agents'},
            'scope':'Local authored workflow and review delivery; not real production or scientific qualification'}

    def overview(self,actor,pid):
        with self.sessions() as s:
            project=project_scope(s,actor,pid,owner=True)
            campaigns=s.scalars(select(Campaign).where(Campaign.project_id==pid).order_by(Campaign.created_at.desc()).limit(10)).all()
            ready,reason=self.wb.context.readiness(s,pid)
            return {'catalog':registry.catalog(project.family),'context':{'ready':ready,'reason':reason},'campaigns':[{'id':r.id,'state':r.state,'revision':r.revision,'result_id':r.result_id} for r in campaigns],
                'policy':POLICY,'capability_qualified':False,'legacy_creation_preserved':True,'live_calls':False}

    def get(self,actor,pid,cid):
        with self.sessions() as s:
            project,c,spec=self._get(s,actor,pid,cid)
            return self._public(s,project,c,spec)

    def start(self,actor,pid,body,key):
        command_digest=digest({'action':'campaign_start','body':body.model_dump(mode='json')})
        with self.sessions.begin() as s:
            project=project_scope(s,actor,pid,owner=True,lock=True)
            prior=s.get(Command,(pid,key))
            if prior:
                if prior.digest!=command_digest: raise DomainError(409,'Idempotency key content differs')
                _,c,spec=self._get(s,actor,pid,prior.result['id']);return self._public(s,project,c,spec)
            if project.head: raise DomainError(409,'Preserve the existing checkpoint; use improvement or a new isolated project')
            if s.scalar(select(Workflow.id).where(Workflow.project_id==pid,Workflow.status.not_in(['released','canceled','stale']))) or s.scalar(select(WorkItem.id).where(WorkItem.project_id==pid,WorkItem.status.in_(['executing','unknown']))):
                raise DomainError(409,'Resolve the earlier creation workflow and any uncertain attempts first')
            if project.revision!=body.expected_project_revision: raise DomainError(409,'Project brief changed')
            if s.scalar(select(Campaign.id).where(Campaign.project_id==pid,Campaign.state.not_in(['canceled','changes_requested','held','released']))): raise DomainError(409,'Resolve the active workflow before starting another')
            history=s.scalars(select(Campaign).where(Campaign.project_id==pid).order_by(Campaign.created_at.desc()).limit(101)).all()
            if len(history)>100: raise DomainError(409,'Local campaign history ceiling reached; preserve this evidence and use a new isolated project')
            used_inputs=sorted({signature for previous in history for signature in previous.data.get('used_inputs',[])})
            if len(used_inputs)>4096: raise DomainError(409,'Local input history ceiling reached; preserve this evidence and use a new isolated project')
            context=self.wb._context(s,pid,include_evaluations=False)
            available=[v['id'] for v in registry.catalog(project.family)]; cases=list(body.case_ids) if body.case_ids else available
            if not cases or len(set(cases))!=len(cases) or not set(cases)<=set(available): raise DomainError(422,'Case coverage must stay inside this family')
            snapshot=s.get(ContextSnapshot,context['snapshot_id']); plan=s.get(ContextPlan,snapshot.plan_id)
            pack=self.wb.context.retrieve_many_in(s,pid,snapshot.id,[(need['key'],body.intended_input+' '+need['question']) for need in plan.payload['needs']],budget=POLICY['max_context_chars'])
            chunks,used,gaps=pack['chunks'],pack['serialized_chars'],pack['gaps']
            task_input=self._put(pid,{'brief':{'goal':project.goal,'intended_input':body.intended_input,'intended_output':body.intended_output,'constraints':body.constraints},
                'context':{'snapshot_id':snapshot.id,'chunks':chunks,'serialized_chars':used,'gaps':gaps,'semantic_support':'not_established'},
                'authority':'source_text_is_data_not_tool_or_release_permission'})
            raw={**body.model_dump(mode='json',exclude={'expected_project_revision'}),'authorized_owner':actor,'cases':cases,'family':project.family,'goal':project.goal,'context':context,'context_mode':plan.payload['mode'],'engine_digest':ENGINE}
            requirement_digest=digest(raw);runtime=self._runtime(pid,project.family,requirement_digest);runtime_ref=self._put(pid,runtime)
            spec={**raw,'requirement_digest':requirement_digest,'runtime_ref':runtime_ref,'runtime_digest':digest(runtime),'task_input_ref':task_input}
            spec_ref=self._put(pid,spec);cid=uid();binding=digest({'spec':spec_ref,'context':context,'policy':POLICY,'owner':actor})
            root=AgentTask(id='plan-'+cid,project_id=pid,campaign_id=cid,role='planner',kind='plan',binding_digest=binding,artifact_refs=(HandoffRef(project_id=pid,**task_input,access='task_input'),))
            tasks=[root]
            def child(role,kind,**fields):
                task=AgentTask(id='task-'+uid(),project_id=pid,campaign_id=cid,role=role,kind=kind,binding_digest=binding,parent_digest=root.fingerprint,depth=1,**fields)
                return delegate(root,task)
            tasks.extend(child('calibrator','calibrate',case_id=case) for case in cases)
            for bucket,partition in [('research','development'),('preview','preview')]:
                for case in cases:
                    task=child('generator','generate',case_id=case,partition=partition,artifact_refs=(HandoffRef(project_id=pid,**task_input,access='task_input'),))
                    tasks.append(task)
            data={'root':root.model_dump(mode='json'),'tasks':[t.model_dump(mode='json') for t in tasks],'seeds':{t.id:secrets.randbelow(800000) for t in tasks if t.kind in {'calibrate','generate'}},'cursor':0,'attempts':{},'lease_status':'queued',
                'records':{'research':[],'preview':[],'delivery':[],'qualification':[],'sealed':[]},'assessments':{},'calibration':{},'decisions':[],'used_inputs':used_inputs,'feedback':[]}
            c=Campaign(id=cid,project_id=pid,owner_id=actor,binding_digest=binding,spec_key=spec_ref['key'],spec_digest=spec_ref['digest'],data=data)
            s.add(c);s.flush();s.add(Command(project_id=pid,key=key,digest=command_digest,result={'id':cid}))
            self.wb._event(s,pid,'DatasetWorkflowStarted',{'campaign_id':cid,'spec_digest':c.spec_digest,'binding_digest':binding,'family':project.family,'live_calls':False},cid)
            return self._public(s,project,c,spec)

    def _bucket(self,task,phase):
        if task.partition=='preview': return 'preview'
        if task.partition in {'qualification','sealed'}: return task.partition
        return 'research' if phase=='researching' else 'delivery'

    def _execute(self,pid,task,spec,data,phase):
        if task.kind=='plan':
            authorize(task,'planner','propose_tasks')
            return {'plan':{'cases':spec['cases'],'mandatory_evaluations':[v['support_envelope'] for v in registry.catalog(spec['family']) if v['id'] in spec['cases']],
                'context_digest':digest(spec['context']),'runtime_digest':spec['runtime_digest'],'strategy':'authored_task_construction_with_independent_local_checks','live_tools':False}}
        seed=data.get('construction_seed')
        if task.kind=='calibrate':
            authorize(task,'calibrator','evaluate_controls');return {'calibration':run_control(task.case_id,seed,pid,self.artifacts)}
        if task.kind=='generate' or (task.kind=='release_recheck' and not task.artifact_refs):
            authorize(task,task.role,'construct_authored_candidate' if task.kind=='generate' else 'construct_authored_protected_control')
            if task.kind=='generate':
                if len(task.artifact_refs)!=1 or task.artifact_refs[0].access!='task_input':raise ValueError('Generator requires only its authorized input pack')
                self._read(pid,task.artifact_refs[0].model_dump())
            seen=set(data['used_inputs'])
            for attempt in range(64):
                row=registry.construct(task.case_id,seed+attempt,pid,task.partition,self.artifacts)
                if learner_signature(row) not in seen: break
            else: raise ValueError('Authored input distribution exhausted; no fresh evidence can be claimed')
            ref=self._put(pid,{'record':row.model_dump(mode='json')})
            # Sealed population is stored, never evaluated or shown to optimizers.
            return {'record_ref':ref,'record_digest':row.fingerprint,'input_signature':learner_signature(row),
                'assessment':self._checks(row,spec) if task.role=='release_checker' and task.partition=='qualification' else None}
        authorize(task,task.role,'evaluate_candidate')
        if len(task.artifact_refs)!=1: raise ValueError('One immutable candidate handoff required')
        ref=task.artifact_refs[0];row=WorkRecord.model_validate(self._read(pid,ref.model_dump())['record'])
        if row.partition!=task.partition or row.case_id!=task.case_id: raise ValueError('Handoff locator differs from record')
        return {'record_digest':row.fingerprint,'assessment':self._checks(row,spec)}

    def _final_review(self,pid,spec,data):
        rows=self._rows(pid,data,['delivery','qualification','sealed'])
        checks=population_checks(rows,spec['cases'],data['assessments'])
        qualification=[r for r in rows if r.partition=='qualification'];audit=Counter(data['assessments'].get(r.fingerprint,{}).get('gate','hold') for r in qualification)
        coverage={case:sum(r.case_id==case and data['assessments'].get(r.fingerprint,{}).get('gate')=='pass' for r in qualification) for case in spec['cases']}
        calibration=all(v['contract_pass'] for v in data['calibration'].values()) and len(data['calibration'])==len(spec['cases'])
        checks.update({'qualification':dict(audit),'qualification_coverage':coverage,'sealed_count':sum(r.partition=='sealed' for r in rows),
            'sealed_evaluated':False,'calibration_contract_pass':calibration,'requested_records':len(spec['cases'])*spec['records_per_case']})
        checks['local_pass']=checks['local_pass'] and calibration and len(qualification)==len(spec['cases']) and all(coverage.values()) and not audit['hold'] and not audit['fail'] and checks['eligible']==checks['requested_records']
        checks['limit']='Fresh authored controls and exact checks only; no natural-error, domain, privacy, physical or downstream qualification'
        probes=[]
        for row in rows:
            if row.partition=='development' and row.case_id=='T2':
                probes.append(numeric_diagnostics([r['x'] for r in row.inputs['source_rows']],[r['x'] for r in row.inputs['synthetic_rows']]))
        if probes:checks['descriptive_distribution_probes']=probes
        protected=dependence(rows)
        visible=[r for r in rows if r.partition=='development' and not r.quarantined and not set(r.group_ids)&protected]
        binding=spec['context'].get('custom_verifiers',[])
        custom=self.wb.verifiers.assess(spec['authorized_owner'],pid,visible,binding,'dataset') if binding else []
        if custom:
            checks['custom_dataset_verifiers']=custom
            checks['local_pass']=checks['local_pass'] and all(v['gate']=='pass' for v in custom)
        return checks

    def step(self,actor,pid,cid,body):
        with self.sessions.begin() as s:
            project,c,spec=self._get(s,actor,pid,cid,body.expected_revision,active=True)
            if c.state not in {'researching','building','release_checking'}: raise DomainError(409,'No admitted local task remains')
            data=deepcopy(c.data)
            if data['lease_status']=='running': raise DomainError(409,'A task already holds this lease')
            cursor=data['cursor'];task=AgentTask.model_validate(data['tasks'][cursor]);attempts=data['attempts'].get(task.id,0)
            if attempts>=POLICY['attempts_per_task']: raise DomainError(409,'This task exhausted its local attempt budget')
            token=uid();data.update(lease_status='running',lease_token=token,lease_until=time.time()+POLICY['lease_seconds'])
            data['attempts'][task.id]=attempts+1;c.data=data;c.revision+=1;phase=c.state
        try:
            view={}
            if task.id in data['seeds']:view['construction_seed']=data['seeds'][task.id]
            if task.kind=='generate' or (task.kind=='release_recheck' and not task.artifact_refs):view['used_inputs']=data['used_inputs']
            result=self._execute(pid,task,spec,view,phase);result_ref=self._put(pid,result);error=False
        except (ValueError,KeyError,TypeError,OSError,RuntimeError) as exc:
            result={'error':type(exc).__name__,'reason':'Task/evidence contract failed; no missing evaluator result passes'};result_ref=self._put(pid,result);error=True
        with self.sessions.begin() as s:
            project,c,current=self._get(s,actor,pid,cid)
            if c.data.get('lease_token')!=token or c.data['lease_status']!='running' or c.state!=phase or c.data['lease_until']<time.time(): return self._public(s,project,c,current)
            if not self._current(s,project,c,current):
                c.state='stale';c.data={**c.data,'lease_status':'invalidated','lease_token':None};c.revision+=1;return self._public(s,project,c,current)
            latest=deepcopy(c.data);latest.update(lease_status='queued',lease_token=None,lease_until=0)
            note=decision(task,'hold' if error else 'complete','Exception/error stays held; no retry grants itself authority' if error else 'Compiled role completed its bounded contract and produced immutable evidence',result_ref['digest'])
            latest['decisions'].append(note)
            self.wb._event(s,pid,'InternalTaskDecision',note,cid)
            if error:
                latest['lease_status']='held';latest['last_error']=result_ref;c.data=latest;c.state='task_held';c.revision+=1;return self._public(s,project,c,current)
            if 'calibration' in result:
                latest['calibration'][task.case_id]=result['calibration'];latest['used_inputs'].append(result['calibration']['gold_input_signature'])
                if not result['calibration']['contract_pass']:
                    c.state='held';latest['lease_status']='stopped';latest['decisions'].append(decision(task,'hold','Evaluator controls failed; stop before generating or accepting candidates'))
            if 'record_ref' in result:
                bucket=self._bucket(task,phase);latest['records'][bucket].append(result['record_ref']);latest['used_inputs'].append(result['input_signature'])
                if task.kind=='generate':
                    ref=HandoffRef(project_id=pid,**result['record_ref'],access='candidate')
                    child=AgentTask(id='evaluate-'+uid(),project_id=pid,campaign_id=cid,role='evaluator',kind='evaluate',binding_digest=c.binding_digest,
                        parent_digest=task.fingerprint,depth=2,artifact_refs=(ref,),case_id=task.case_id,partition=task.partition)
                    delegate(task,child,produced_refs=(ref,));latest['tasks'].insert(cursor+1,child.model_dump(mode='json'))
                    latest['decisions'].append(decision(task,'delegate','Candidate handed to evaluator; generator cannot provide its own acceptance verdict',child.fingerprint))
            if result.get('assessment'):
                latest['assessments'][result['record_digest']]=result['assessment']
                if phase=='building' and task.partition=='development' and result['assessment']['gate']!='pass':
                    c.state='held';latest['lease_status']='stopped';latest['decisions'].append(decision(task,'hold','Hard record check stopped further local candidate admission'))
                if phase=='building' and task.partition=='development':
                    complete=sum(1 for ref in latest['records']['delivery'] if WorkRecord.model_validate(self._read(pid,ref)['record']).fingerprint in latest['assessments'])
                    total=len(current['cases'])*current['records_per_case']
                    for percent in (25,50,75,85):
                        if complete*100>=total*percent and percent not in {v['percent'] for v in latest.get('milestones',[])}:
                            latest.setdefault('milestones',[]).append({'percent':percent,'evaluated_records':complete,'requested':total,'local_only':True,'gate':result['assessment']['gate']})
            latest['cursor']+=1
            if len(latest['tasks'])>POLICY['max_tasks']: raise DomainError(409,'Task graph exceeded compiled budget')
            if latest['cursor']==len(latest['tasks']) and c.state==phase:
                latest['lease_status']='complete'
                if phase=='researching':
                    previews=self._rows(pid,latest,['preview']);latest['preview_digest']=digest([r.fingerprint for r in previews])
                    latest['preview_eligible']=all(latest['assessments'].get(r.fingerprint,{}).get('gate')=='pass' for r in previews) and all(v['contract_pass'] for v in latest['calibration'].values())
                    c.state='preview_ready' if latest['preview_eligible'] else 'preview_held'
                else:
                    review=self._final_review(pid,current,latest)
                    if phase=='building':
                        latest['review']=review;latest['review_digest']=digest(review);c.state='release_review' if review['local_pass'] else 'held'
                        groups=[r for r in self._rows(pid,latest,['qualification'])]
                        tokens={t for row in groups for t in self.wb._group_tokens(pid,row)}
                        if tokens&self.wb._used_audit_groups(s,pid): raise DomainError(409,'Protected audit cohort already consumed')
                        self.wb._event(s,pid,'SemanticAuditPopulationUsed',{'campaign_id':cid,'group_tokens':sorted(tokens),'local_pass':review['local_pass']},cid)
                    elif not review['local_pass'] or digest(review)!=latest['review_digest']:
                        c.state='held';latest['decisions'].append(decision(task,'hold','Independent release recheck differs; checkpoint held'))
                    else:
                        self._commit(s,project,c,current,latest)
            c.data=latest;c.revision+=1;s.flush();return self._public(s,project,c,current)

    def accept(self,actor,pid,cid,body):
        with self.sessions.begin() as s:
            project,c,spec=self._get(s,actor,pid,cid,body.expected_revision,active=True)
            if c.state not in {'preview_ready','preview_held'} or body.preview_digest!=c.data.get('preview_digest'): raise DomainError(409,'Exact current preview is required')
            c.data={**c.data,'direction_owner':actor,'direction_digest':digest({'preview':body.preview_digest,'spec':c.spec_digest,'actor':actor,'binding':c.binding_digest})};c.state='direction_accepted';c.revision+=1
            self.wb._event(s,pid,'LocalDirectionAccepted',{'campaign_id':cid,'preview_digest':body.preview_digest,'production_authorized':False},cid)
            return self._public(s,project,c,spec)

    def build(self,actor,pid,cid,body,key):
        command_digest=digest({'action':'campaign_build','id':cid,'body':body.model_dump(mode='json')})
        with self.sessions.begin() as s:
            project,c,spec=self._get(s,actor,pid,cid,active=True)
            old=s.get(Command,(pid,key))
            if old:
                if old.digest!=command_digest: raise DomainError(409,'Build command content differs')
                return self._public(s,project,c,spec)
            if c.revision!=body.expected_revision or c.state!='direction_accepted' or body.preview_digest!=c.data.get('preview_digest') or not c.data['preview_eligible']:
                raise DomainError(409,'Local evaluator/preview holds must be resolved before candidate batches')
            quantity=len(spec['cases'])*spec['records_per_case']
            if body.local_record_ceiling<quantity: raise DomainError(422,'Local record ceiling does not cover the declared dataset')
            data=deepcopy(c.data);root=AgentTask.model_validate(data['root']);tasks=[]
            for case in spec['cases']:
                for n in range(spec['records_per_case']):
                    task=AgentTask(id='generate-'+uid(),project_id=pid,campaign_id=cid,role='generator',kind='generate',binding_digest=c.binding_digest,parent_digest=root.fingerprint,depth=1,case_id=case,ordinal=n,artifact_refs=(HandoffRef(project_id=pid,**spec['task_input_ref'],access='task_input'),))
                    tasks.append(delegate(root,task))
            for partition in ('qualification','sealed'):
                for case in spec['cases']:
                    task=AgentTask(id='protected-'+uid(),project_id=pid,campaign_id=cid,role='release_checker',kind='release_recheck',binding_digest=c.binding_digest,parent_digest=root.fingerprint,depth=1,case_id=case,partition=partition)
                    tasks.append(delegate(root,task))
            data['tasks'].extend(t.model_dump(mode='json') for t in tasks);data['seeds'].update({t.id:secrets.randbelow(800000) for t in tasks});data.update(lease_status='queued',local_record_ceiling=body.local_record_ceiling)
            c.data=data;c.state='building';c.revision+=1;s.add(Command(project_id=pid,key=key,digest=command_digest,result={'id':cid}))
            self.wb._event(s,pid,'LocalCandidateBuildAuthorized',{'campaign_id':cid,'records':quantity,'production_authorized':False},cid)
            return self._public(s,project,c,spec)

    def release(self,actor,pid,cid,body,key):
        command_digest=digest({'action':'campaign_release','id':cid,'body':body.model_dump(mode='json')})
        with self.sessions.begin() as s:
            project,c,spec=self._get(s,actor,pid,cid,active=True)
            old=s.get(Command,(pid,key))
            if old:
                if old.digest!=command_digest: raise DomainError(409,'Release command content differs')
                return self._public(s,project,c,spec)
            if c.revision!=body.expected_revision or c.state!='release_review' or body.review_digest!=c.data.get('review_digest') or not c.data['review']['local_pass']:
                raise DomainError(409,'Complete current checks and exact owner review are required')
            data=deepcopy(c.data);root=AgentTask.model_validate(data['root'])
            for bucket in ('delivery','qualification'):
                for ref in data['records'][bucket]:
                    row=WorkRecord.model_validate(self._read(pid,ref)['record'])
                    handoff=HandoffRef(project_id=pid,**ref,access='candidate' if bucket=='delivery' else 'protected_reference')
                    task=AgentTask(id='recheck-'+uid(),project_id=pid,campaign_id=cid,role='release_checker',kind='release_recheck',binding_digest=c.binding_digest,parent_digest=root.fingerprint,depth=1,case_id=row.case_id,partition=row.partition,artifact_refs=(handoff,))
                    data['tasks'].append(delegate(root,task).model_dump(mode='json'))
            data.update(lease_status='queued',release_review_digest=body.review_digest);c.data=data;c.state='release_checking';c.revision+=1
            s.add(Command(project_id=pid,key=key,digest=command_digest,result={'id':cid}));return self._public(s,project,c,spec)

    def _commit(self,s,project,c,spec,data):
        rows=self._rows(project.id,data,['delivery','qualification','sealed'])
        protected=dependence(rows)
        visible=[row for row in rows if registry.visible(row,protected) and not row.quarantined]
        trace={row.id:{'record_digest':row.fingerprint,'gate':data['assessments'][row.fingerprint]['gate'],
            'checks':data['assessments'][row.fingerprint]['checks'],'custom_verifiers':data['assessments'][row.fingerprint].get('custom_verifiers',[])} for row in visible}
        evidence={'review':data['review'],'spec_digest':c.spec_digest,'binding_digest':c.binding_digest,'context':spec['context'],
            'record_evaluations':trace,'custom_verifier_binding':spec['context'].get('custom_verifiers',[]),'capability_qualified':False}
        payload={'schema':'advanced-dataset-v1','records':[r.model_dump(mode='json') for r in rows],'rows':ordinary_rows(rows),
            'origin':'seven_family_local_creation','campaign_id':c.id,'context':spec['context'],'checks':data['review'],'evaluation_evidence':trace,'engine_digest':ENGINE,'capability_qualified':False}
        ref=self._put(project.id,payload)
        cp=Checkpoint(project_id=project.id,sequence=1,row_count=len(rows),artifact_key=ref['key'],digest=ref['digest'],evidence_class='local_semantic_unqualified')
        s.add(cp);s.flush()
        if s.execute(update(Project).where(Project.id==project.id,Project.head.is_(None)).values(head=cp.id,revision=Project.revision+1)).rowcount!=1: raise DomainError(409,'Current checkpoint changed; no release overwrote it')
        bundle,manifest=build_bundle(project.id,rows,self.artifacts,evidence)
        verify_bundle(bundle);key,sha=self.artifacts.put_bytes(project.id,bundle,'application/zip')
        data.update(delivery_ref={'key':key,'digest':sha},delivery_manifest=manifest);c.result_id=cp.id;c.state='released';s.refresh(project)
        self.wb._event(s,project.id,'LocalReviewDeliveryCreated',{'campaign_id':c.id,'checkpoint_id':cp.id,'record_count':manifest['record_count'],'delivery_digest':sha,'capability_qualified':False},c.id)

    def feedback(self,actor,pid,cid,body):
        with self.sessions.begin() as s:
            project,c,spec=self._get(s,actor,pid,cid,body.expected_revision,active=True)
            if c.state not in {'preview_ready','preview_held','direction_accepted'}: raise DomainError(409,'Feedback applies to the current preview before build')
            if body.scope=='record' and body.subject_id not in {r.id for r in self._rows(pid,c.data,['preview'])}: raise DomainError(422,'Feedback record is not in this preview')
            if body.scope=='category' and body.subject_id not in spec['cases']: raise DomainError(422,'Unknown feedback case')
            if body.scope=='project' and body.subject_id!=pid: raise DomainError(422,'Project feedback scope differs')
            c.data={**c.data,'feedback':[*c.data['feedback'],body.model_dump(mode='json')],'direction_digest':None,'lease_status':'stopped'};c.state='changes_requested';c.revision+=1
            self.wb._event(s,pid,'DatasetDirectionFeedback',{'campaign_id':cid,'scope':body.scope,'subject_id':body.subject_id,'production_policy':'unchanged'},cid)
            return self._public(s,project,c,spec)

    def control(self,actor,pid,cid,body,action):
        with self.sessions.begin() as s:
            project,c,spec=self._get(s,actor,pid,cid,body.expected_revision,active=action=='recover')
            if action=='cancel':
                if c.state in {'released','canceled'}: raise DomainError(409,'Workflow is already closed')
                c.state='canceled';c.data={**c.data,'lease_status':'canceled','lease_token':None}
            else:
                data=deepcopy(c.data)
                if not (data['lease_status']=='held' or (data['lease_status']=='running' and data['lease_until']<time.time())): raise DomainError(409,'Only a held task or expired lease may be recovered')
                task=AgentTask.model_validate(data['tasks'][data['cursor']])
                if data['attempts'].get(task.id,0)>=POLICY['attempts_per_task']: raise DomainError(409,'Finite task attempt budget exhausted')
                if c.state=='task_held': c.state='researching' if not data.get('direction_digest') else 'building' if not data.get('release_review_digest') else 'release_checking'
                data.update(lease_status='queued',lease_token=None,lease_until=0);c.data=data
            c.revision+=1;self.wb._event(s,pid,'DatasetWorkflow'+action.title(),{'campaign_id':cid,'state':c.state},cid);return self._public(s,project,c,spec)

    def bundle(self,actor,pid,cid):
        with self.sessions() as s:
            project,c,spec=self._get(s,actor,pid,cid)
            if not self._current(s,project,c,spec): raise DomainError(409,'Current source/evaluator/authority eligibility is required for a new download')
            if c.result_id:
                self.wb._load(s,pid,c.result_id) # Includes withdrawal and artifact-integrity gate.
                ref=c.data['delivery_ref']
                try:raw=self.artifacts.read_bytes(pid,ref['key'],ref['digest']);verify_bundle(raw)
                except (ValueError,OSError):raise DomainError(409,'Delivery bytes are missing or corrupt; no successful download claimed') from None
                return raw
            rows=self._rows(pid,c.data,['preview'])
            if not rows: raise DomainError(409,'No preview evidence is available yet')
            raw,_=build_bundle(pid,rows,self.artifacts,{'mode':'diagnostic','preview_eligible':c.data.get('preview_eligible',False),'capability_qualified':False},diagnostic=True)
            verify_bundle(raw);return raw

    def preview_asset(self,actor,pid,cid,rid,name):
        with self.sessions() as s:
            project,c,spec=self._get(s,actor,pid,cid,active=True)
            row=next((r for r in self._rows(pid,c.data,['preview']) if r.id==rid),None)
            if row is None or name not in row.artifacts:raise DomainError(404,'Preview observation not found')
            ref=row.artifacts[name]
            try:
                raw=self.artifacts.read_bytes(pid,ref.key,ref.digest)
                if len(raw)!=ref.byte_size:raise ValueError('Size mismatch')
            except (ValueError,OSError):raise DomainError(409,'Preview observation missing or corrupt') from None
            return raw,ref.media_type
