from copy import deepcopy
import concurrent.futures
import pytest
from sqlalchemy import select
from magnetron.advanced.common import WorkRecord
from magnetron.advanced.registry import construct,evaluate
from magnetron.db import Membership,Checkpoint
from magnetron.workbench_contracts import FixtureDataset,FreshLocalControls,ImportDataset,SemanticDiagnosis,SemanticDecision,SemanticAction,SemanticApproval,SemanticRelease,TargetProposal
from magnetron.workbench import materialize
from magnetron.scope import DomainError
from magnetron.workbench_models import SemanticStudy
from test_execution import setup,self_contained


def start(app,client,pid,family='Language & Reasoning',cases=()):
    if family!='Language & Reasoning':
        pid=client.post('/api/projects',json={'title':'Advanced local dataset','goal':'Exercise advanced local semantic workflows with explicit evidence limits.','mode':'improve','family':family}).json()['id']
    self_contained(app.state.creation,'demoowner',pid)
    cp=app.state.workbench.fixture('demoowner',pid,FixtureDataset(fixture_only=True,rights_confirmed=True,case_ids=cases))
    study=app.state.workbench.diagnose('demoowner',pid,SemanticDiagnosis(checkpoint_id=cp['id'],expected_digest=cp['digest'],objective='Repair supported target errors while preserving coverage and protected groups.',rights_confirmed=True))
    return pid,cp,study


def reviewed(service,pid,study):
    for p in study['proposals']:
        study=service.decision('demoowner',pid,study['id'],SemanticDecision(expected_revision=study['revision'],proposal_id=p['id'],decision='accept'))
    return study


def finish_job(service,pid,study):
    for _ in range(100):
        if not study['job'] or study['job']['status']!='queued': return study
        previous=study['job']['cursor']
        study=service.step('demoowner',pid,study['id'],SemanticAction(expected_revision=study['revision']))
        assert study['job']['cursor']-previous<=2
    pytest.fail('Bounded local job did not finish')


@pytest.mark.parametrize('family',['Language & Reasoning','Agents & Computer Use','Images','Video','Audio & Speech','Tables & Time Series','Robotics & 3D'])
def test_all_families_have_connected_checkpoint_diagnosis_review_and_independent_release(setup,family):
    app,client,_,pid=setup
    pid,cp,study=start(app,client,pid,family)
    original=app.state.artifacts.read(pid,next(c['artifact_key'] for c in client.get(f'/api/projects/{pid}').json()['checkpoints'] if c['id']==cp['id']),cp['digest'])
    service=app.state.workbench
    assert study['report']['diagnosis_count']>0 and study['report']['population_defect_rate']=='not_estimated'
    assert study['proposals'] and len(study['report']['coverage_cases'])==4
    checked=finish_job(service,pid,service.audit('demoowner',pid,study['id'],SemanticAction(expected_revision=reviewed(service,pid,study)['revision'])))
    assert checked['checks']['protected_intact']
    assert checked['checks']['local_pass']==(family!='Audio & Speech'),checked['checks']
    if family=='Audio & Speech':
        assert checked['state']=='held' and checked['checks']['quarantined_unknown']>0
        assert all(p['kind']=='quarantine' for p in checked['proposals'] if p['row_id'].startswith(('U1','U2','U4')))
        with pytest.raises(DomainError): service.approve('demoowner',pid,study['id'],SemanticApproval(expected_revision=checked['revision'],candidate_digest=checked['checks']['candidate_digest'],acknowledge_local_limits=True))
        return
    approved=service.approve('demoowner',pid,study['id'],SemanticApproval(expected_revision=checked['revision'],candidate_digest=checked['checks']['candidate_digest'],acknowledge_local_limits=True))
    body=SemanticRelease(expected_revision=approved['revision'],candidate_digest=approved['checks']['candidate_digest'],acknowledge_local_limits=True,expected_head=cp['id'],fixture_only=True)
    pending=service.release('demoowner',pid,study['id'],body,'local-release-command')
    completed=finish_job(service,pid,pending)
    child=service.release('demoowner',pid,study['id'],body,'local-release-command')
    assert completed['result_id']==child['id']
    assert service.release('demoowner',pid,study['id'],body,'local-release-command')==child
    assert child['parent_id']==cp['id'] and child['sequence']==2 and not child['capability_qualified']
    exported=service.export('demoowner',pid,child['id'])
    assert exported['protected_records_excluded']==8 and all(r['partition']=='development' for r in exported['records'])
    assert exported['excluded_records']==exported['protected_records_excluded']+exported['quarantined_records_excluded']
    if family=='Language & Reasoning': assert exported['quarantined_records_excluded']==1
    with app.state.sessions() as session: original_cp=session.get(Checkpoint,cp['id'])
    assert app.state.artifacts.read(pid,original_cp.artifact_key,cp['digest'])==original


def test_rejection_stale_versions_context_drift_and_roles_fail_closed(setup):
    app,client,_,pid=setup
    pid,cp,study=start(app,client,pid)
    service=app.state.workbench
    stale=SemanticDecision(expected_revision=study['revision'],proposal_id=study['proposals'][0]['id'],decision='reject')
    updated=service.decision('demoowner',pid,study['id'],stale)
    with pytest.raises(DomainError): service.decision('demoowner',pid,study['id'],stale)
    with pytest.raises(DomainError): service.audit('demoowner',pid,study['id'],SemanticAction(expected_revision=updated['revision']))
    for p in updated['proposals']:
        updated=service.decision('demoowner',pid,study['id'],SemanticDecision(expected_revision=updated['revision'],proposal_id=p['id'],decision='reject'))
    checked=finish_job(service,pid,service.audit('demoowner',pid,study['id'],SemanticAction(expected_revision=updated['revision'])))
    assert not checked['checks']['local_pass']
    with app.state.sessions.begin() as session: session.get(Membership,(pid,'demoowner')).role='viewer'
    with pytest.raises(DomainError): service.get('demoowner',pid,study['id'])


def test_protected_rows_and_assets_are_unavailable_through_legacy_and_new_routes(setup):
    app,client,_,pid=setup
    pid,cp,study=start(app,client,pid,'Images')
    data=client.get(f"/api/projects/{pid}/workbench/checkpoints/{cp['id']}/records").json()
    assert data['protected_count']==8 and len(data['records'])==8
    old=client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/rows").json()
    assert all('Protected population' in r['target'] for r in old if r['split']!='development')
    assert client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/export").status_code==409
    assert client.get(f"/api/projects/{pid}/workbench/checkpoints/{cp['id']}/records/I1-1020-qualification/assets/image").status_code==404
    other=client.post('/api/projects',json={'title':'Isolated account project','goal':'Separate private project without inherited studies.','mode':'improve','family':'Images'}).json()['id']
    assert client.get(f"/api/projects/{other}/workbench/studies/{study['id']}").status_code==404
    assert client.get(f"/api/projects/{other}/workbench/checkpoints/{cp['id']}/records").status_code==404


def test_owner_supplied_semantic_import_and_protected_changes(setup):
    app,client,_,pid=setup
    self_contained(app.state.creation,'demoowner',pid)
    row=construct('L1',44,pid,'development',app.state.artifacts)
    row=WorkRecord.model_validate({**row.model_dump(mode='json'),'origin':'owner_supplied','reference_class':'owner_annotation'})
    service=app.state.workbench
    cp=service.import_dataset('demoowner',pid,ImportDataset(records=(row,),origin='owner_supplied',rights_confirmed=True))
    assert cp['row_count']==1
    assert service.records('demoowner',pid,cp['id'])['records'][0]['record']['origin']=='owner_supplied'
    protected=WorkRecord.model_validate({**row.model_dump(mode='json'),'partition':'sealed'})
    changed=WorkRecord.model_validate({**protected.model_dump(mode='json'),'target':{'fake':'unsupported'}})
    with pytest.raises(DomainError): materialize([protected],[{'id':'p','kind':'update','row_id':protected.id,'before_digest':protected.fingerprint,'after':changed.model_dump(mode='json')}],{'p':'accept'})


def test_audit_jobs_resume_expired_cpu_leases_and_reject_late_or_stale_commands(setup):
    import time
    app,client,_,pid=setup
    pid,cp,study=start(app,client,pid)
    service=app.state.workbench; study=reviewed(service,pid,study)
    queued=service.audit('demoowner',pid,study['id'],SemanticAction(expected_revision=study['revision']))
    request=SemanticAction(expected_revision=queued['revision'])
    advanced=service.step('demoowner',pid,study['id'],request)
    assert advanced['job']['cursor']==2
    with pytest.raises(DomainError): service.step('demoowner',pid,study['id'],request)
    with app.state.sessions.begin() as session:
        stored=session.get(SemanticStudy,study['id']); stored.job={**stored.job,'status':'running','lease_token':'crashed-worker','lease_until':int(time.time())-1}
    resumed=service.recover('demoowner',pid,study['id'],SemanticAction(expected_revision=advanced['revision']))
    assert resumed['job']['cursor']==2
    checked=finish_job(service,pid,resumed)
    assert checked['checks']['local_pass']
    changed=service.decision('demoowner',pid,study['id'],SemanticDecision(expected_revision=checked['revision'],proposal_id=checked['proposals'][0]['id'],decision='accept'))
    assert changed['checks'] is None and not changed['approved']
    with pytest.raises(DomainError,match='exhausted'):
        service.audit('demoowner',pid,study['id'],SemanticAction(expected_revision=changed['revision']))


def test_cancellation_and_requirement_drift_prevent_admission(setup):
    from magnetron.db import Project
    app,client,_,pid=setup
    pid,cp,study=start(app,client,pid)
    service=app.state.workbench
    canceled=service.cancel('demoowner',pid,study['id'],SemanticAction(expected_revision=study['revision']))
    assert canceled['state']=='canceled'
    with pytest.raises(DomainError): service.decision('demoowner',pid,study['id'],SemanticDecision(expected_revision=canceled['revision'],proposal_id=study['proposals'][0]['id'],decision='accept'))
    second=service.diagnose('demoowner',pid,SemanticDiagnosis(checkpoint_id=cp['id'],expected_digest=cp['digest'],objective='A separately versioned local repair experiment.',rights_confirmed=True))
    with app.state.sessions.begin() as session: session.get(Project,pid).goal='A materially different task requirement.'
    with pytest.raises(DomainError,match='requirement changed'):
        service.decision('demoowner',pid,second['id'],SemanticDecision(expected_revision=second['revision'],proposal_id=second['proposals'][0]['id'],decision='accept'))


def test_new_cycle_adds_distinct_protected_controls_without_rewriting_the_checkpoint(setup):
    app,client,_,pid=setup
    pid,cp,study=start(app,client,pid)
    service=app.state.workbench
    reviewed_state=reviewed(service,pid,study)
    checked=finish_job(service,pid,service.audit('demoowner',pid,study['id'],SemanticAction(expected_revision=reviewed_state['revision'])))
    assert checked['checks']['local_pass']
    original=service.export('demoowner',pid,cp['id'])
    refreshed=service.fresh_controls('demoowner',pid,FreshLocalControls(expected_head=cp['id'],expected_digest=cp['digest'],seed=4500,fixture_only=True,rights_confirmed=True))
    assert refreshed['added_protected_records']==8 and refreshed['source_records_unchanged'] and refreshed['sequence']==2
    assert service.export('demoowner',pid,refreshed['id'])['records']==original['records']
    next_study=service.diagnose('demoowner',pid,SemanticDiagnosis(checkpoint_id=refreshed['id'],expected_digest=refreshed['digest'],objective='Use a distinct authored audit population for the next local cycle.',rights_confirmed=True))
    next_study=reviewed(service,pid,next_study)
    final=finish_job(service,pid,service.audit('demoowner',pid,next_study['id'],SemanticAction(expected_revision=next_study['revision'])))
    assert final['checks']['local_pass'] and final['checks']['protected_audit']=={'pass':4}
    assert final['checks']['audit_selection_digest']!=checked['checks']['audit_selection_digest']
