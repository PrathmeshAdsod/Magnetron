import json
import pytest
from sqlalchemy import select
from magnetron.api import create_app
from magnetron.artifacts import digest
from magnetron.context_contracts import FreezeContext, PlanInput
from magnetron.db import Membership
from magnetron.harnesses.procedural import FAMILY_CASES, construct, inspect_media, validate_control
from magnetron.research import CalibrationInput, ConstructControls, ExperimentInput, ObservationInput
from magnetron.scope import DomainError
from fastapi.testclient import TestClient
from test_execution import setup, self_contained


@pytest.mark.parametrize('family',list(FAMILY_CASES))
def test_each_family_has_real_narrow_controls_with_explicit_limits(setup,family):
    app,client,_,_=setup
    pid=client.post('/api/projects',json={'title':'Authored family controls','goal':'Test narrow procedural controls, not scientific qualification.','mode':'create','family':family}).json()['id']
    self_contained(app.state.creation,'demoowner',pid)
    body=ConstructControls(expected_sequence=0,complexity=3,seed=43,quantity=1,fixture_only=True,rights_confirmed=True)
    result=app.state.research.controls('demoowner',pid,body)
    case=result['payload']['cases'][0]
    assert case['record']['family']==family and not case['capability_qualified']
    assert case['evaluations']['typed_contract']=='pass'
    assert case['evaluations']['task_generalization']=='unknown'
    if family in {'Images','Audio & Speech'}:
        assert case['evaluations']['media_integrity']=='pass' and case['evaluations']['label_support']=='pass'
    elif family=='Video':
        assert case['evaluations']['media_integrity']=='pass' and case['evaluations']['label_support']=='unknown'
    else:
        assert case['evaluations']['procedural_oracle_check']=='pass'
    calibration=app.state.research.calibrate('demoowner',pid,CalibrationInput(expected_sequence=1,controls_id=result['id'],fixture_only=True,rights_confirmed=True))
    assert calibration['payload']['results'][0]['valid_result']=='pass'
    assert calibration['payload']['results'][0]['corruption_result']=='fail'
    assert not calibration['payload']['capability_qualified']


@pytest.mark.parametrize('complexity',[1,2,3,4])
def test_accounting_controls_keep_units_and_totals_checkable(setup,complexity):
    app,_,_,pid=setup
    for seed in (0,1,44):
        case=construct('Tables & Time Series',complexity,seed,pid,digest('r'),app.state.artifacts)
        assert validate_control(case['record'])=='pass'
        target=json.loads(next(p['text'] for p in case['record']['parts'] if p['role']=='target'))
        assert target['total_cents']>=0


def experiment(sequence=0):
    return ExperimentInput(expected_sequence=sequence,hypothesis='A scoped change should detect more authored boundary errors.',comparator='The original authored control policy.',intervention='A reviewed targeted intervention.',
        controlled_variables=['same source groups','same evaluator'],group_ids=['group1','group2'],partition='development',metrics=['correctness'],stop_rule='Stop at two observations or any evaluator error.',maximum_attempts=2)


def test_experiments_keep_reports_separate_from_verified_measurements(setup):
    app,client,_,pid=setup
    self_contained(app.state.creation,'demoowner',pid)
    service=app.state.research
    plan=service.experiment('demoowner',pid,experiment())
    assert plan['payload']['state']=='planned_unrun'
    body=ObservationInput(expected_sequence=1,experiment_id=plan['id'],artifact_digest=digest('reported fixture receipt'),group_id='group1',arm='comparator',outcome='unknown',metrics={'correctness':0.0},evidence_class='reported_fixture',rationale='Reported fixture only; judge unavailable.')
    result=service.observation('demoowner',pid,body)
    assert result['payload']['state']=='reported_not_independently_verified'
    with pytest.raises(DomainError): service.observation('demoowner',pid,body.model_copy(update={'expected_sequence':2}))
    with pytest.raises(DomainError): service.observation('demoowner',pid,body.model_copy(update={'expected_sequence':2,'group_id':'undeclared'}))
    service.observation('demoowner',pid,body.model_copy(update={'expected_sequence':2,'group_id':'group2'}))
    with pytest.raises(DomainError): service.observation('demoowner',pid,body.model_copy(update={'expected_sequence':3,'arm':'intervention'}))


def test_research_cannot_skip_context_or_cross_project_scope(setup):
    app,client,_,pid=setup
    body=ConstructControls(expected_sequence=0,complexity=1,seed=0,quantity=1,fixture_only=True,rights_confirmed=True)
    with pytest.raises(DomainError): app.state.research.controls('demoowner',pid,body)
    self_contained(app.state.creation,'demoowner',pid)
    app.state.research.controls('demoowner',pid,body)
    with pytest.raises(DomainError): app.state.research.controls('demoowner',pid,body)
    with app.state.sessions.begin() as session:
        session.get(Membership,(pid,'demoowner')).role='viewer'
    with pytest.raises(DomainError): app.state.research.controls('demoowner',pid,body.model_copy(update={'expected_sequence':1}))


def test_media_asset_routes_bind_project_record_and_case_identity(setup):
    app,client,_,_=setup
    pid=client.post('/api/projects',json={'title':'Image controls','goal':'Inspect authored geometric diagrams with scoped evidence.','mode':'create','family':'Images'}).json()['id']
    self_contained(app.state.creation,'demoowner',pid)
    result=app.state.research.controls('demoowner',pid,ConstructControls(expected_sequence=0,complexity=2,seed=11,quantity=2,fixture_only=True,rights_confirmed=True))
    cases=result['payload']['cases']
    responses=[client.get(f"/api/projects/{pid}/research/{result['id']}/assets/{case['record']['id']}/observation") for case in cases]
    assert all(r.status_code==200 and r.content.startswith(b'\x89PNG') for r in responses)
    assert responses[0].content!=responses[1].content
    assert client.get(f"/api/projects/{pid}/research/{result['id']}/assets/missing/observation").status_code==404


def test_withdrawal_holds_future_exports_without_rewriting_history(setup):
    app,client,_,pid=setup
    cp=client.post(f'/api/projects/{pid}/fixture-checkpoint').json()
    assert client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/export").status_code==200
    original=app.state.artifacts.read(pid,cp['artifact_key'],cp['digest'])
    path=f'/api/projects/{pid}/research/withdrawals'
    body={'expected_sequence':0,'checkpoint_id':cp['id'],
        'reason':'Authored QA withdrawal pending a reviewed replacement.', 'confirm_withdrawal':True}
    for confirmation in (False,'true',1):
        assert client.post(path,json={**body,'confirm_withdrawal':confirmation}).status_code==422
    result=client.post(path,json=body)
    assert result.status_code==201, result.text
    assert result.json()['payload']['bytes_deleted'] is False
    assert client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/export").status_code==409
    assert client.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/rows").status_code==200
    assert app.state.artifacts.read(pid,cp['artifact_key'],cp['digest'])==original
    assert client.post(path,json={**body,'expected_sequence':1}).status_code==409


def test_spatial_control_rejects_reflections_even_with_consistent_coordinates(setup):
    app,_,_,pid=setup
    case=construct('Robotics & 3D',2,11,pid,digest('r'),app.state.artifacts)
    source=next(p for p in case['record']['parts'] if p['id']=='task')
    target=next(p for p in case['record']['parts'] if p['id']=='target')
    facts=json.loads(source['text'])
    facts['rotation_world_from_camera']=[[-1,0,0],[0,1,0],[0,0,1]]
    source['text']=json.dumps(facts)
    point=facts['point_camera']; translation=facts['translation_world']
    target['text']=json.dumps({'point_world':[-point[0]+translation[0],point[1]+translation[1],point[2]+translation[2]]})
    assert validate_control(case['record'])=='fail'
