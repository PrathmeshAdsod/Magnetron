from copy import deepcopy
import io,json,time,zipfile
import pytest
from pydantic import ValidationError
from sqlalchemy import select
from magnetron.advanced import registry
from magnetron.advanced.common import assessed,check,WorkRecord
from magnetron.artifacts import canonical,digest
from magnetron.campaign_contracts import CampaignStart,CampaignAction,CampaignAcceptance,CampaignBuild,CampaignRelease,CampaignFeedback
from magnetron.campaign_models import Campaign
from magnetron.coordination import AgentTask,HandoffRef,authorize,delegate
from magnetron.dataset_assurance import numeric_diagnostics,population_checks
from magnetron.db import Membership,Checkpoint
from magnetron.delivery_bundle import verify_bundle
from magnetron.evaluator_calibration import run_control
from magnetron.scope import DomainError
from magnetron.workbench_contracts import FreshLocalControls,SemanticDiagnosis
from test_execution import setup,self_contained


FAMILIES=['Language & Reasoning','Agents & Computer Use','Images','Video','Audio & Speech','Tables & Time Series','Robotics & 3D']


def start(setup,family='Language & Reasoning',cases=(),extra=()):
    app,client,_,_=setup
    pid=client.post('/api/projects',json={'title':'Seven-family creation fixture','goal':'Verify local data creation, independent evaluation and bounded review delivery.','mode':'create','family':family}).json()['id']
    self_contained(app.state.creation,'demoowner',pid)
    service=app.state.campaigns
    body=CampaignStart(expected_project_revision=1,intended_input='Legitimate authored scenario and explicitly supplied observations.',intended_output='Targets consistent with the declared bounded task contract.',constraints='Preserve all hard requirements; missing evidence is an explicit hold.',fixture_only=True,rights_confirmed=True,case_ids=cases,additional_requirements=extra)
    result=service.start('demoowner',pid,body,'start-campaign-fixture')
    return app,client,pid,service,result,body


def drain(service,pid,campaign):
    for _ in range(180):
        if campaign['state'] not in {'researching','building','release_checking'}: return campaign
        before=campaign['progress']['cursor']
        campaign=service.step('demoowner',pid,campaign['id'],CampaignAction(expected_revision=campaign['revision']))
        assert campaign['progress']['cursor']-before<=1
    pytest.fail('Compiled finite task graph did not terminate')


def accept(service,pid,c):
    return service.accept('demoowner',pid,c['id'],CampaignAcceptance(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True))


def build(service,pid,c):
    return service.build('demoowner',pid,c['id'],CampaignBuild(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True,local_record_ceiling=100,fixture_only=True),'campaign-build-command')


@pytest.mark.parametrize('family',FAMILIES)
def test_all_seven_customer_flows_calibrate_preview_and_reach_correct_delivery_or_hold(setup,family):
    app,client,pid,service,c,body=start(setup,family)
    assert service.start('demoowner',pid,body,'start-campaign-fixture')['id']==c['id']
    c=drain(service,pid,c)
    assert len(c['calibration'])==4 and all(v['contract_pass'] for v in c['calibration'].values()),c
    assert len(c['preview'])==4
    for preview in c['preview']:
        for name,ref in preview['record']['artifacts'].items():
            url=f'/api/projects/{pid}/dataset-workflows/{c["id"]}/preview/{preview["record"]["id"]}/assets/{name}'
            response=client.get(url);assert response.status_code==200 and response.content
    assert not c['capability_qualified'] and not c['live_calls']
    assert all('reference' not in r['record'] for r in c['preview'])
    c=accept(service,pid,c)
    if family=='Audio & Speech':
        assert not c['preview_eligible']
        with pytest.raises(DomainError):build(service,pid,c)
        raw=service.bundle('demoowner',pid,c['id'])
        with zipfile.ZipFile(io.BytesIO(raw)) as z:assert json.loads(z.read('manifest.json'))['diagnostic']
        assert client.get(f'/api/projects/{pid}').json()['project']['head'] is None
        return
    c=drain(service,pid,build(service,pid,c))
    assert c['state']=='release_review',c
    assert c['review']['local_pass'] and c['review']['scientifically_qualified']==0 and not c['review']['sealed_evaluated']
    assert {v['percent'] for v in c['milestones']}=={25,50,75,85}
    release=CampaignRelease(expected_revision=c['revision'],review_digest=c['review_digest'],fixture_only=True)
    queued=service.release('demoowner',pid,c['id'],release,'campaign-release-command')
    assert queued['state']=='release_checking' and queued['result_id'] is None
    c=drain(service,pid,queued)
    assert c['state']=='released' and c['result_id']
    assert service.release('demoowner',pid,c['id'],release,'campaign-release-command')['result_id']==c['result_id']
    raw=service.bundle('demoowner',pid,c['id']);verified=verify_bundle(raw)
    assert verified['records']==8
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        manifest=json.loads(archive.read('manifest.json'));rows=[json.loads(v) for v in archive.read('dataset.jsonl').splitlines()]
        assert manifest['protected_records_excluded']==8 and not manifest['capability_qualified']
        assert len(rows)==8 and all('reference' not in r and 'partition' not in r for r in rows)
        assert not any('qualification' in name or 'sealed' in name for name in archive.namelist())
        assert not any('protected_reference' in line for line in archive.read('evidence.json').decode().splitlines())
    with app.state.sessions() as s:
        cp=s.get(Checkpoint,c['result_id']);payload=app.state.artifacts.read(pid,cp.artifact_key,cp.digest)
    assert len(payload['records'])==16
    assert set(r['role'] for r in c['decisions'])>={'generator','evaluator','release_checker'}
    # Delivery produces the exact advanced schema accepted by existing improvement.
    fresh=app.state.workbench.fresh_controls('demoowner',pid,FreshLocalControls(expected_head=cp.id,expected_digest=cp.digest,fixture_only=True,rights_confirmed=True,seed=120000))
    study=app.state.workbench.diagnose('demoowner',pid,SemanticDiagnosis(checkpoint_id=fresh['id'],expected_digest=fresh['digest'],objective='Continue improvement from the created dataset without rewriting source or reusing audit groups.',rights_confirmed=True))
    assert study['report']['coverage_cases']


def test_audio_signal_subset_has_local_delivery_without_claiming_speech_qualification(setup):
    app,_,pid,service,c,_=start(setup,'Audio & Speech',('U3',))
    c=drain(service,pid,c);assert c['preview_eligible']
    c=drain(service,pid,build(service,pid,accept(service,pid,c)))
    assert c['state']=='release_review'
    c=drain(service,pid,service.release('demoowner',pid,c['id'],CampaignRelease(expected_revision=c['revision'],review_digest=c['review_digest'],fixture_only=True),'audio-local-release'))
    assert c['state']=='released' and verify_bundle(service.bundle('demoowner',pid,c['id']))['records']==2


@pytest.mark.parametrize('case',list(registry.BY_CASE))
def test_substantive_errors_type_aliases_and_missing_judges_are_calibrated(setup,case):
    app,_,_,pid=setup
    result=run_control(case,52,pid,app.state.artifacts)
    assert result['contract_pass'] and result['false_accepts']==0 and not result['natural_error_calibration'],result


def test_malformed_evaluator_plans_and_typed_aliases_never_pass(setup):
    app,_,_,pid=setup
    with pytest.raises(ValueError):assessed([])
    with pytest.raises(ValueError):assessed([check('a',True,'fixture'),check('a',True,'fixture')])
    with pytest.raises(ValueError):check('a',None,'fixture')
    with pytest.raises(ValueError):assessed([check('a',True,'fixture',mandatory=False)])
    row=registry.construct('A3',52,pid,'development',app.state.artifacts)
    raw=row.model_dump(mode='json');raw['target']['submitted']=0
    assert registry.evaluate(WorkRecord.model_validate(raw),app.state.artifacts)['gate']=='fail'


def test_compiled_agent_handoffs_cannot_expand_permissions_or_cross_environments():
    pack=HandoffRef(project_id='projecta',key='projecta/input.json',digest='c'*64,access='task_input')
    candidate=HandoffRef(project_id='projecta',key='projecta/candidate.json',digest='d'*64,access='candidate')
    root=AgentTask(id='plan',project_id='projecta',campaign_id='campaign',role='planner',kind='plan',binding_digest='a'*64,artifact_refs=(pack,))
    gen=AgentTask(id='gen',project_id='projecta',campaign_id='campaign',role='generator',kind='generate',binding_digest='a'*64,parent_digest=root.fingerprint,depth=1,case_id='L1',artifact_refs=(pack,))
    assert delegate(root,gen)==gen
    with pytest.raises(ValueError):authorize(gen,'generator','evaluate_candidate')
    with pytest.raises(ValueError):authorize(gen,'evaluator','evaluate_candidate')
    for access in ['evaluator_reference','protected_reference','candidate']:
        with pytest.raises(ValidationError): AgentTask.model_validate({**gen.model_dump(),'artifact_refs':[{'project_id':'projecta','key':'projecta/gold.json','digest':'f'*64,'access':access}]})
    with pytest.raises(ValueError):delegate(root,AgentTask.model_validate({**gen.model_dump(),'project_id':'projectb'}))
    with pytest.raises(ValueError):delegate(root,AgentTask.model_validate({**gen.model_dump(),'parent_digest':'b'*64}))
    with pytest.raises(ValidationError):AgentTask.model_validate({**gen.model_dump(),'partition':'sealed'})
    evaluator=AgentTask(id='evaluator',project_id='projecta',campaign_id='campaign',role='evaluator',kind='evaluate',binding_digest='a'*64,parent_digest=gen.fingerprint,depth=2,case_id='L1',artifact_refs=(candidate,))
    assert delegate(gen,evaluator,produced_refs=(candidate,))==evaluator
    with pytest.raises(ValueError):delegate(gen,evaluator)
    with pytest.raises(ValueError):delegate(gen,AgentTask.model_validate({**evaluator.model_dump(),'partition':'sealed'}),produced_refs=(candidate,))
    with pytest.raises(ValueError):delegate(evaluator,gen)


def test_generators_receive_only_input_handoffs_not_shared_state_or_other_results(setup,monkeypatch):
    app,_,pid,service,c,_=start(setup,cases=('L1',))
    original=service._execute;seen=[]
    def capture(project,task,spec,view,phase):
        if task.role=='generator':
            seen.append(view)
            assert set(view)=={'used_inputs','construction_seed'}
            assert all(ref.access=='task_input' for ref in task.artifact_refs)
            pack=service._read(pid,task.artifact_refs[0].model_dump())
            assert 'reference' not in pack and pack['context']['serialized_chars']<=6000
        return original(project,task,spec,view,phase)
    monkeypatch.setattr(service,'_execute',capture)
    c=drain(service,pid,c)
    assert seen and c['preview_eligible']


def test_feedback_revokes_direction_and_custom_requirements_stay_held(setup):
    app,_,pid,service,c,body=start(setup,cases=('L1',))
    c=accept(service,pid,drain(service,pid,c))
    feedback=CampaignFeedback(expected_revision=c['revision'],scope='project',subject_id=pid,feedback='Need a different interpretation of the output obligations.',interpretation='Renew the brief and test new examples; no production method is changed.')
    c=service.feedback('demoowner',pid,c['id'],feedback)
    assert c['state']=='changes_requested'
    with pytest.raises(DomainError):build(service,pid,c)
    raw=body.model_dump();raw['additional_requirements']=[{'key':'expert_law','description':'An appropriately qualified legal reviewer must establish applicability.','kind':'domain_expert'}]
    renewed=service.start('demoowner',pid,CampaignStart.model_validate(raw),'renewed-campaign-fixture')
    renewed=drain(service,pid,renewed)
    assert renewed['state']=='preview_held' and any(k['outcome']=='unknown' for k in renewed['preview'][0]['assessment']['checks'])


def test_cancellation_recovery_expiry_role_and_project_scope(setup,monkeypatch):
    app,client,pid,service,c,_=start(setup,cases=('L1',))
    with pytest.raises(DomainError):service.step('demoowner',pid,c['id'],CampaignAction(expected_revision=99))
    other=client.post('/api/projects',json={'title':'Isolated project','goal':'No sharing of workflow memory or agent handoffs.','mode':'create','family':'Language & Reasoning'}).json()['id']
    assert client.get(f'/api/projects/{other}/dataset-workflows/{c["id"]}').status_code==404
    original=service._execute
    def fail(*a):raise ValueError('Authored worker failure')
    monkeypatch.setattr(service,'_execute',fail)
    held=service.step('demoowner',pid,c['id'],CampaignAction(expected_revision=c['revision']))
    assert held['state']=='task_held'
    recovered=service.control('demoowner',pid,c['id'],CampaignAction(expected_revision=held['revision']),'recover')
    monkeypatch.setattr(service,'_execute',original)
    c=drain(service,pid,recovered)
    assert c['state']=='preview_ready'
    with app.state.sessions.begin() as s:s.get(Membership,(pid,'demoowner')).role='viewer'
    with pytest.raises(DomainError):service.get('demoowner',pid,c['id'])


def test_late_canceled_output_and_midstep_source_changes_cannot_apply(setup,monkeypatch):
    app,_,pid,service,c,_=start(setup,cases=('L1',))
    original=service._execute
    def cancel(project,task,spec,view,phase):
        running=service.get('demoowner',pid,c['id'])
        service.control('demoowner',pid,c['id'],CampaignAction(expected_revision=running['revision']),'cancel')
        return original(project,task,spec,view,phase)
    monkeypatch.setattr(service,'_execute',cancel)
    result=service.step('demoowner',pid,c['id'],CampaignAction(expected_revision=c['revision']))
    assert result['state']=='canceled' and result['progress']['cursor']==0


def test_numeric_distribution_diagnostics_do_not_grant_privacy_or_utility():
    result=numeric_diagnostics([0,1,2],[0,1,2])
    assert result['empirical_cdf_max_gap']==0 and result['exact_reference_match_fraction']==1
    assert result['formal_privacy']=='not_established' and result['downstream_utility']=='not_measured'
    assert numeric_diagnostics([0,0,0],[10,10])['empirical_cdf_max_gap']==1
    with pytest.raises(ValueError):numeric_diagnostics([True],[1])


def test_record_failure_stops_admission_and_independent_recheck_cannot_reuse_cached_pass(setup,monkeypatch):
    app,_,pid,service,c,_=start(setup,cases=('L2',))
    c=accept(service,pid,drain(service,pid,c));c=build(service,pid,c)
    original=service._execute
    def wrong(project,task,spec,view,phase):
        result=original(project,task,spec,view,phase)
        if phase=='building' and task.kind=='generate':
            row=WorkRecord.model_validate(service._read(pid,result['record_ref'])['record'])
            target={**row.target,'total_cents':row.target['total_cents']+1}
            bad=WorkRecord.model_validate({**row.model_dump(mode='json'),'target':target})
            result.update(record_ref=service._put(pid,{'record':bad.model_dump(mode='json')}),record_digest=bad.fingerprint)
        return result
    monkeypatch.setattr(service,'_execute',wrong)
    c=drain(service,pid,c)
    assert c['state']=='held' and c['progress']['cursor']<c['progress']['total']
    with pytest.raises(DomainError):service.step('demoowner',pid,c['id'],CampaignAction(expected_revision=c['revision']))


def test_protected_seeds_gold_and_reference_refs_are_not_in_public_state(setup):
    app,_,pid,service,c,_=start(setup,cases=('L2',))
    c=drain(service,pid,build(service,pid,accept(service,pid,drain(service,pid,c))))
    encoded=canonical(c).decode()
    assert '"seeds"' not in encoded and 'construction_seed' not in encoded and 'protected_reference' not in encoded
    with app.state.sessions() as s:
        saved=s.get(Campaign,c['id']);private=service._rows(pid,saved.data,['qualification','sealed'])
    assert all(row.id not in encoded and canonical(row.target).decode() not in encoded for row in private)
    history=canonical(app.state.research.overview('demoowner',pid)).decode()
    assert 'group_tokens' not in history
    release=service.release('demoowner',pid,c['id'],CampaignRelease(expected_revision=c['revision'],review_digest=c['review_digest'],fixture_only=True),'recheck-fresh-results')
    original=service._checks
    def fail(row,spec):
        value=original(row,spec);return {**value,**assessed([check('fresh_recheck_failure',False,'Authored independent recheck failure')])}
    service._checks=fail
    final=drain(service,pid,release)
    assert final['state']=='held' and final['result_id'] is None


def test_bundle_corruption_and_checkpoint_withdrawal_block_new_downloads(setup):
    from magnetron.research import WithdrawInput
    app,_,pid,service,c,_=start(setup,cases=('L2',))
    c=drain(service,pid,build(service,pid,accept(service,pid,drain(service,pid,c))))
    c=drain(service,pid,service.release('demoowner',pid,c['id'],CampaignRelease(expected_revision=c['revision'],review_digest=c['review_digest'],fixture_only=True),'withdraw-local-release'))
    state=app.state.research.overview('demoowner',pid)
    app.state.research.withdraw('demoowner',pid,WithdrawInput(expected_sequence=state['sequence'],checkpoint_id=c['result_id'],reason='Authored local withdrawal fixture requires future delivery to stop.',confirm_withdrawal=True))
    with pytest.raises(DomainError):service.bundle('demoowner',pid,c['id'])


def test_expired_lease_recovery_has_finite_attempts_and_no_background_resume(setup):
    app,_,pid,service,c,_=start(setup,cases=('L2',))
    with app.state.sessions.begin() as s:
        saved=s.get(Campaign,c['id']);data=deepcopy(saved.data);task=data['tasks'][0]
        data.update(lease_status='running',lease_token='old',lease_until=time.time()+90);data['attempts'][task['id']]=1;saved.data=data
    with pytest.raises(DomainError):service.control('demoowner',pid,c['id'],CampaignAction(expected_revision=c['revision']),'recover')
    with app.state.sessions.begin() as s:
        saved=s.get(Campaign,c['id']);saved.data={**saved.data,'lease_until':0}
    recovered=service.control('demoowner',pid,c['id'],CampaignAction(expected_revision=c['revision']),'recover')
    assert recovered['progress']['cursor']==0
    with app.state.sessions.begin() as s:
        saved=s.get(Campaign,c['id']);data=deepcopy(saved.data);data['attempts'][task['id']]=2;data['lease_status']='held';saved.data=data;saved.state='task_held'
    with pytest.raises(DomainError):service.control('demoowner',pid,c['id'],CampaignAction(expected_revision=recovered['revision']),'recover')


def test_failed_calibration_stops_before_any_preview_generation(setup,monkeypatch):
    app,_,pid,service,c,_=start(setup,cases=('L2',))
    original=service._execute
    def bad(project,task,spec,view,phase):
        result=original(project,task,spec,view,phase)
        if 'calibration' in result:result['calibration']['contract_pass']=False
        return result
    monkeypatch.setattr(service,'_execute',bad)
    result=drain(service,pid,c)
    assert result['state']=='held' and not result['preview'] and result['progress']['cursor']<result['progress']['total']


def test_http_creation_and_role_fields_are_not_a_permission_grant(setup):
    app,client,pid,service,c,body=start(setup,cases=('L2',))
    path=f'/api/projects/{pid}/dataset-workflows'
    injected={**body.model_dump(mode='json'),'role':'release_checker','capabilities':['spend','read_sealed']}
    assert client.post(path,json=injected,headers={'Idempotency-Key':'injected-role-request'}).status_code==422
    while c['state']=='researching':
        response=client.post(f'{path}/{c["id"]}/step',json={'expected_revision':c['revision']})
        assert response.status_code==200,response.text
        c=response.json()
    assert client.post(f'{path}/{c["id"]}/direction',json={'expected_revision':c['revision'],'preview_digest':'f'*64,'acknowledge_fixture_limits':True}).status_code==409
    response=client.post(f'{path}/{c["id"]}/direction',json={'expected_revision':c['revision'],'preview_digest':c['preview_digest'],'acknowledge_fixture_limits':True})
    assert response.status_code==200
    c=response.json()
    response=client.post(f'{path}/{c["id"]}/local-build',json={'expected_revision':c['revision'],'preview_digest':c['preview_digest'],'acknowledge_fixture_limits':True,'fixture_only':False,'local_record_ceiling':2},headers={'Idempotency-Key':'no-real-production'})
    assert response.status_code==422


def test_renewed_workflow_keeps_project_input_history_private_and_does_not_repeat_inputs(setup):
    app,_,pid,service,c,body=start(setup,cases=('L2',))
    c=drain(service,pid,c)
    with app.state.sessions() as s: previous=set(s.get(Campaign,c['id']).data['used_inputs'])
    assert previous
    service.control('demoowner',pid,c['id'],CampaignAction(expected_revision=c['revision']),'cancel')
    renewed=service.start('demoowner',pid,body,'renewed-input-history')
    with app.state.sessions() as s: assert set(s.get(Campaign,renewed['id']).data['used_inputs'])==previous
    renewed=drain(service,pid,renewed)
    from magnetron.dataset_assurance import learner_signature
    with app.state.sessions() as s:
        rows=service._rows(pid,s.get(Campaign,renewed['id']).data,['research','preview'])
    assert not {learner_signature(row) for row in rows}&previous
    assert 'used_inputs' not in canonical(renewed).decode()
