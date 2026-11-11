import concurrent.futures
from dataclasses import replace
import json
import threading
import time
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select, update
from magnetron.api import create_app
from magnetron.config import DeploymentProfile, ExecutionPolicy
from magnetron.db import Checkpoint, Membership, Outbox, Project
from magnetron.execution import CreationService
from magnetron.execution_contracts import DirectionAcceptance, ProductionAuthorization, ResearchAuthorization, SpecInput
from magnetron.execution_models import Budget, WorkItem
from magnetron.ports import ExternalIdentity, FirebaseIdentityVerifier, FixtureProvider, UnknownOutcome, resolve_identity
from magnetron.preflight import check_profile
from magnetron.scope import DomainError
from magnetron.context_contracts import PlanInput, FreezeContext

def self_contained(service, actor, pid):
    state = service.context.overview(actor, pid)
    plan = service.context.save_plan(actor, pid, PlanInput(expected_sequence=state['plan']['sequence'] if state['plan'] else 0, mode='self_contained', rationale='Authored mechanical fixtures require no external factual evidence.', needs=[], jurisdiction='Fictional fixture', as_of='2026-11-07', max_age_hours=24))
    service.context.freeze(actor, pid, FreezeContext(plan_id=plan['id'], expected_snapshot_sequence=state['snapshot']['sequence'] if state['snapshot'] else 0))

@pytest.fixture
def setup(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'execution.db'}", tmp_path / "artifacts", True)
    with TestClient(app) as client:
        pid = client.post('/api/projects', json={'title':'Fixture creation','goal':'Create authorized policy-boundary examples for a mechanical integration test.','mode':'create'}).json()['id']
        yield app, client, app.state.creation, pid

def spec_body(revision=1, quantity=9, **changes):
    return SpecInput(expected_project_revision=revision, intended_input='Authorized policy context and a customer request.', intended_output='A grounded response within the supplied policy.', constraints='Never invent missing facts or approve an unsupported exception.', quantity=quantity, coverage=['boundaries','context','escalation'], **changes)

def admit(service, pid, quantity=9):
    spec=service.save_spec('demoowner',pid,spec_body(quantity=quantity))
    self_contained(service, 'demoowner', pid)
    result=service.authorize_research('demoowner',pid,ResearchAuthorization(spec_id=spec['id'],spec_digest=spec['digest'],ceiling=10,rights_confirmed=True,fixture_only=True),'research-command')
    return spec,result['workflow_id']

def current(service,pid):
    return service.overview('demoowner',pid)

def work_next(service,pid):
    state=current(service,pid)
    item=next(i for i in state['operations'] if i['status']=='queued')
    return service.work('demoowner',pid,item['id'])

def production(service,pid,rid,ceiling=20):
    work_next(service,pid)
    run=current(service,pid)['workflows'][0]
    service.accept_direction('demoowner',pid,rid,DirectionAcceptance(expected_revision=run['revision'],preview_digest=run['preview_digest']))
    run=current(service,pid)['workflows'][0]
    service.authorize_production('demoowner',pid,rid,ProductionAuthorization(expected_revision=run['revision'],preview_digest=run['preview_digest'],ceiling=ceiling,rights_confirmed=True,fixture_only=True),'production-command')

def finish(service,pid,rid):
    while any(i['status']=='queued' for i in current(service,pid)['operations']): work_next(service,pid)
    run=current(service,pid)['workflows'][0]
    return service.release_fixture('demoowner',pid,rid,run['revision'])

def test_complete_bounded_creation_exports_and_evidence(setup):
    app,client,service,pid=setup
    _,rid=admit(service,pid)
    production(service,pid,rid)
    cp=finish(service,pid,rid)
    state=current(service,pid)
    assert state['workflows'][0]['status']=='released'
    assert not state['real_production_eligible']
    assert [i['quantity'] for i in state['operations'] if i['phase']=='production']==[4,4,1]
    assert all(b['reserved']==0 for b in state['budgets'])
    assert {b['phase']:b['spent'] for b in state['budgets']}=={'research':3,'production':9}
    result=client.get(f'/api/projects/{pid}/checkpoints/{cp["id"]}/export')
    assert result.headers['content-type'].startswith('application/x-ndjson')
    assert len([json.loads(line) for line in result.text.splitlines()])==9
    manifest=client.get(f'/api/projects/{pid}/checkpoints/{cp["id"]}/manifest').json()
    assert manifest['export_rows']==9 and manifest['semantic_quality']=='not_measured' and manifest['origin']=='creation_fixture'
    assert client.get(f'/api/projects/{pid}').json()['checkpoints'][0]['origin']=='creation_fixture'
    assert client.get(f'/api/projects/{pid}/checkpoints/{cp["id"]}/export?format=json').json()['evidence_class']=='authored_fixture_not_qualified'
    with app.state.sessions() as session:
        assert session.scalar(select(Outbox.id).where(Outbox.project_id==pid,Outbox.kind=='CreationFixtureReleased'))

def test_research_command_is_idempotent_and_payload_bound(setup):
    _,_,service,pid=setup
    spec,rid=admit(service,pid)
    body=ResearchAuthorization(spec_id=spec['id'],spec_digest=spec['digest'],ceiling=10,rights_confirmed=True,fixture_only=True)
    assert service.authorize_research('demoowner',pid,body,'research-command')['workflow_id']==rid
    assert len(current(service,pid)['operations'])==1
    with pytest.raises(DomainError): service.authorize_research('demoowner',pid,body.model_copy(update={'ceiling':11}),'research-command')
    with pytest.raises(DomainError): service.authorize_research('demoowner',pid,body,'different-command-key')
    assert len(current(service,pid)['operations'])==1

def test_duplicate_work_delivery_does_not_call_provider_again(setup):
    _,_,service,pid=setup
    admit(service,pid)
    op=current(service,pid)['operations'][0]
    assert service.work('demoowner',pid,op['id'])['provider_called']
    assert not service.work('demoowner',pid,op['id'])['provider_called']
    assert current(service,pid)['budgets'][0]['spent']==3

def test_spec_revision_cancels_unstarted_work_and_preserves_history(setup):
    _,_,service,pid=setup
    old,rid=admit(service,pid)
    new=service.save_spec('demoowner',pid,spec_body(revision=2,quantity=12))
    state=current(service,pid)
    assert new['digest']!=old['digest'] and len(state['specs'])==2
    assert state['workflows'][0]['status']=='stale'
    assert state['budgets'][0]['reserved']==state['budgets'][0]['spent']==0
    assert state['operations'][0]['status']=='canceled'
    assert not service.work('demoowner',pid,state['operations'][0]['id'])['provider_called']
    with pytest.raises(DomainError): service.save_spec('demoowner',pid,spec_body(revision=2))

def test_approval_versions_and_missing_production_direction_blocked(setup):
    _,_,service,pid=setup
    _,rid=admit(service,pid)
    with pytest.raises(DomainError): service.authorize_production('demoowner',pid,rid,ProductionAuthorization(expected_revision=1,preview_digest='0'*64,ceiling=100,rights_confirmed=True,fixture_only=True),'no-direction')
    work_next(service,pid)
    run=current(service,pid)['workflows'][0]
    with pytest.raises(DomainError): service.accept_direction('demoowner',pid,rid,DirectionAcceptance(expected_revision=run['revision'],preview_digest='0'*64))

def test_budget_below_disclosed_research_units_rolls_back(setup):
    app,_,service,pid=setup
    spec=service.save_spec('demoowner',pid,spec_body())
    with pytest.raises(DomainError): service.authorize_research('demoowner',pid,ResearchAuthorization(spec_id=spec['id'],spec_digest=spec['digest'],ceiling=1,rights_confirmed=True,fixture_only=True),'under-budget')
    assert current(service,pid)['workflows']==[] and current(service,pid)['budgets']==[]

def test_atomic_budget_reservations_cannot_oversubscribe(setup):
    app,_,service,pid=setup
    admit(service,pid)
    budget_id=current(service,pid)['budgets'][0]['id']
    # Three initial reserved units; only one more four-unit reservation can fit.
    def reserve():
        try:
            with app.state.sessions.begin() as session:
                service._reserve(session,session.get(Budget,budget_id),4)
            return True
        except DomainError: return False
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(lambda _:reserve(),range(4)))
    assert sum(results)==1
    budget=current(service,pid)['budgets'][0]
    assert budget['reserved']==7 and budget['reserved']+budget['spent']<=budget['ceiling']

def test_cancel_before_submission_has_no_provider_call(setup):
    _,_,service,pid=setup
    _,rid=admit(service,pid)
    service.cancel('demoowner',pid,rid,1)
    state=current(service,pid)
    assert state['workflows'][0]['status']=='canceled' and state['budgets'][0]['reserved']==0
    assert not service.work('demoowner',pid,state['operations'][0]['id'])['provider_called']

def test_provider_runs_outside_transaction_and_late_canceled_output_quarantined(setup):
    _,_,service,pid=setup
    _,rid=admit(service,pid)
    class CancelDuringCall(FixtureProvider):
        def invoke(self,request):
            # This independently committed write would lock/fail if the worker
            # held its SQLite write transaction across the provider boundary.
            service.cancel('demoowner',pid,rid,current(service,pid)['workflows'][0]['revision'])
            return super().invoke(request)
    service.provider=CancelDuringCall()
    assert work_next(service,pid)['status']=='quarantined'
    state=current(service,pid)
    assert state['workflows'][0]['status']=='canceled'
    assert state['workflows'][0]['preview_digest'] is None
    assert state['budgets'][0]['spent']==3 and state['budgets'][0]['reserved']==0

def test_unknown_outcome_retains_exposure_and_blocks_retry_and_release(setup):
    _,_,service,pid=setup
    _,rid=admit(service,pid)
    class Uncertain(FixtureProvider):
        calls=0
        def invoke(self,request):
            self.calls+=1
            raise UnknownOutcome('fixture ambiguous acceptance')
    service.provider=Uncertain()
    assert work_next(service,pid)['status']=='unknown'
    state=current(service,pid);op=state['operations'][0]
    assert not service.work('demoowner',pid,op['id'])['provider_called']
    assert service.provider.calls==1 and state['budgets'][0]['reserved']==3
    assert state['budgets'][0]['spent']==0
    result=service.cancel('demoowner',pid,rid,state['workflows'][0]['revision'])
    assert result['status']=='cancel_requested'
    with pytest.raises(DomainError): service.release_fixture('demoowner',pid,rid,result['revision'])

@pytest.mark.parametrize('change',[{'unit':'USD_MICRO'},{'cost':999},{'operation_id':'forged'},{'rows':()}])
def test_invalid_receipts_never_become_pass_or_refund(setup,change):
    _,_,service,pid=setup
    admit(service,pid)
    class BadReceipt(FixtureProvider):
        def invoke(self,request): return replace(super().invoke(request),**change)
    service.provider=BadReceipt()
    assert work_next(service,pid)['status']=='unknown'
    state=current(service,pid)
    assert state['budgets'][0]['reserved']==3 and state['workflows'][0]['status']=='held'

def test_crashed_worker_lease_expires_to_unknown_not_repurchase(setup):
    app,_,service,pid=setup
    admit(service,pid)
    op=current(service,pid)['operations'][0]
    with app.state.sessions.begin() as session:
        item=session.get(WorkItem,op['id']);item.status='executing';item.lease_token='crashed';item.lease_expires=int(time.time())-1
    assert service.recover_expired('demoowner',pid)['unknown_operations']==1
    state=current(service,pid)
    assert state['operations'][0]['status']=='unknown' and state['budgets'][0]['reserved']==3
    assert not service.work('demoowner',pid,op['id'])['provider_called']

def test_two_worker_deliveries_have_only_one_active_claim(setup):
    _,_,service,pid=setup
    admit(service,pid)
    entered,proceed=threading.Event(),threading.Event()
    class Slow(FixtureProvider):
        calls=0
        def invoke(self,request):
            self.calls+=1;entered.set()
            assert proceed.wait(5)
            return super().invoke(request)
    service.provider=Slow();op=current(service,pid)['operations'][0]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        first=pool.submit(service.work,'demoowner',pid,op['id'])
        assert entered.wait(5)
        second=service.work('demoowner',pid,op['id'])
        assert not second['provider_called']
        proceed.set();assert first.result(timeout=5)['status']=='succeeded'
    assert service.provider.calls==1

def test_late_output_under_changed_requirement_is_quarantined(setup):
    _,_,service,pid=setup
    admit(service,pid)
    class ReviseDuringCall(FixtureProvider):
        def invoke(self,request):
            service.save_spec('demoowner',pid,spec_body(revision=2,quantity=12))
            return super().invoke(request)
    service.provider=ReviseDuringCall()
    assert work_next(service,pid)['status']=='quarantined'
    assert current(service,pid)['workflows'][0]['preview_digest'] is None

def test_corrupt_batch_blocks_release(setup):
    app,_,service,pid=setup
    _,rid=admit(service,pid);production(service,pid,rid)
    while any(i['status']=='queued' for i in current(service,pid)['operations']): work_next(service,pid)
    state=current(service,pid);op=next(i for i in state['operations'] if i['phase']=='production')
    app.state.artifacts.path(pid,op['artifact_key']).write_bytes(b'corrupted fixture')
    with pytest.raises(DomainError): service.release_fixture('demoowner',pid,rid,state['workflows'][0]['revision'])

def test_project_cross_scope_and_roles_apply_to_new_routes(setup):
    app,client,service,pid=setup
    _,rid=admit(service,pid)
    other=client.post('/api/projects',json={'title':'Other project','goal':'Independent context and no inherited research.','mode':'create'}).json()['id']
    assert client.get(f'/api/projects/{other}/creation/{rid}/preview').status_code==404
    with app.state.sessions.begin() as session: session.get(Membership,(pid,'demoowner')).role='viewer'
    assert client.post(f'/api/projects/{pid}/creation/specs',json=spec_body(revision=2).model_dump()).status_code==403
    assert client.post(f'/api/projects/{pid}/creation/development/worker-step',json={'operation_id':current(service,pid)['operations'][0]['id']}).status_code==403

@pytest.mark.parametrize('value',[False,1,'true'])
def test_authorization_requires_strict_boolean_consent(value):
    with pytest.raises(ValidationError): ResearchAuthorization(spec_id='id',spec_digest='0'*64,ceiling=10,fixture_only=value,rights_confirmed=True)

def test_configuration_is_bounded_and_cannot_qualify_production_by_naming_adapters():
    with pytest.raises(ValidationError): ExecutionPolicy(batch_size=0)
    with pytest.raises(ValidationError): ExecutionPolicy(batch_size=101)
    assert not check_profile({'environment':'production'})['valid_development_profile']
    result=check_profile({'environment':'production','company_name':'Original operator name','company_provenance':'owner_verified','identity_adapter':'firebase','provider_adapter':'qualified_external','artifact_adapter':'r2','database_adapter':'postgresql','seed_fixtures':False})
    assert not result['production_ready'] and not result['valid_development_profile']

def test_firebase_verifier_port_pins_project_and_does_not_auto_join_by_email():
    observed={}
    def sdk(token,check_revoked):
        observed.update(token=token,revoked=check_revoked)
        return {'aud':'project-a','iss':'https://securetoken.google.com/project-a','sub':'firebase-subject','email_verified':True,'email':'person@example.test'}
    identity=FirebaseIdentityVerifier('project-a',sdk).verify('test-token')
    assert observed['revoked'] is True and identity.subject=='firebase-subject'
    with pytest.raises(ValueError): FirebaseIdentityVerifier('other-project',sdk).verify('test-token')

def test_verified_subject_still_requires_internal_identity_mapping(setup):
    app,_,_,_=setup
    with app.state.sessions() as session:
        assert resolve_identity(session,ExternalIdentity('local-fixture','owner'))=='demoowner'
        with pytest.raises(ValueError): resolve_identity(session,ExternalIdentity('other-issuer','owner'))
        with pytest.raises(ValueError): resolve_identity(session,ExternalIdentity('local-fixture','someone-with-same-email-domain'))

def test_deployment_policy_can_change_batching_without_rewriting_workflow(setup):
    app,_,_,pid=setup
    service=CreationService(app.state.sessions,app.state.artifacts,ExecutionPolicy(batch_size=2,preview_size=2))
    _,rid=admit(service,pid,quantity=9)
    production(service,pid,rid)
    finish(service,pid,rid)
    state=current(service,pid)
    assert [i['quantity'] for i in state['operations'] if i['phase']=='production']==[2,2,2,2,1]
    assert next(b for b in state['budgets'] if b['phase']=='research')['spent']==2

def test_changed_execution_policy_stops_old_admission(setup):
    _,_,service,pid=setup
    admit(service,pid)
    service.policy=ExecutionPolicy(batch_size=2)
    assert work_next(service,pid)['status']=='canceled'
    state=current(service,pid)
    assert state['workflows'][0]['status']=='stale'
    assert state['budgets'][0]['reserved']==0 and state['budgets'][0]['spent']==0

def test_stale_orm_transition_cannot_overwrite_concurrent_cancellation(setup):
    from sqlalchemy.orm.exc import StaleDataError
    from magnetron.execution_models import Workflow
    app,_,service,pid=setup
    _,rid=admit(service,pid)
    with app.state.sessions() as first, app.state.sessions() as second:
        original=first.get(Workflow,rid)
        concurrent=second.get(Workflow,rid)
        concurrent.status='cancel_requested';concurrent.revision+=1;second.commit()
        original.status='preview_ready';original.revision+=1
        with pytest.raises(StaleDataError): first.commit()
    assert current(service,pid)['workflows'][0]['status']=='cancel_requested'

def test_mutating_ceiling_cannot_expand_the_original_grant(setup):
    app,_,service,pid=setup
    admit(service,pid)
    bid=current(service,pid)['budgets'][0]['id']
    with app.state.sessions.begin() as session: session.get(Budget,bid).ceiling=1000
    assert work_next(service,pid)['provider_called'] is False
    state=current(service,pid)
    assert state['workflows'][0]['status']=='held' and state['budgets'][0]['spent']==0
