import concurrent.futures
import io
import time
from types import SimpleNamespace
import pytest
from botocore.response import StreamingBody
from botocore.stub import Stubber
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from magnetron.api import create_app
from magnetron.artifacts import canonical, digest
from magnetron.cloud_adapters import CloudTarget, CloudTaskQueue, R2Artifacts, WorkerOIDCVerifier, r2_client
from magnetron.config import DeploymentProfile
from magnetron.db import Membership, Principal
from magnetron.dispatch import Dispatcher, create_worker_app
from magnetron.identity import InviteInput
from magnetron.money import MoneyLedger
from magnetron.platform_models import Delivery, Invitation, MoneyAttempt, MoneyGrant
from magnetron.ports import ExternalIdentity
from magnetron.scope import DomainError
from test_execution import setup, admit, current


def test_invitations_require_verified_exact_email_and_are_single_use(setup):
    app,client,_,pid=setup
    identities=app.state.identities
    invite=identities.invite('demoowner',pid,InviteInput(email='Person@example.test',role='editor'))
    assert invite['delivery']=='not_sent'
    with app.state.sessions() as session:
        stored=session.get(Invitation,invite['id'])
        assert stored.token_hash != invite['token'] and stored.email=='person@example.test'
    for email in (None,'other@example.test'):
        with pytest.raises(DomainError): identities.accept(ExternalIdentity('fixture-issuer','new-user',email),invite['token'])
    external=ExternalIdentity('fixture-issuer','new-user','person@example.test')
    accepted=identities.accept(external,invite['token'])
    assert identities.accept(external,invite['token'])==accepted
    with app.state.sessions() as session:
        assert session.get(Membership,(pid,accepted['principal_id'])).role=='editor'
    with pytest.raises(DomainError): identities.accept(ExternalIdentity('fixture-issuer','other-user','person@example.test'),invite['token'])


@pytest.mark.parametrize('failure',['expired','revoked','owner_removed'])
def test_invitation_rechecks_current_authority(setup,failure):
    app,_,_,pid=setup
    service=app.state.identities
    invite=service.invite('demoowner',pid,InviteInput(email='person@example.test',role='viewer'))
    with app.state.sessions.begin() as session:
        if failure=='expired': session.get(Invitation,invite['id']).expires_at=0
        if failure=='revoked': session.get(Invitation,invite['id']).status='revoked'
        if failure=='owner_removed': session.get(Membership,(pid,'demoowner')).role='viewer'
    with pytest.raises(DomainError): service.accept(ExternalIdentity('fixture','subject','person@example.test'),invite['token'])


def test_verified_identity_http_is_explicit_and_never_auto_joins_by_domain(tmp_path):
    class Verifier:
        def verify(self,token):
            if token=='invalid': raise ValueError('rejected')
            return ExternalIdentity('fixture-verified',token,token+'@example.test')
    app=create_app(f'sqlite:///{tmp_path / "auth.db"}',tmp_path/'objects',False,
        DeploymentProfile(environment='test',seed_fixtures=False),identity_verifier=Verifier())
    with TestClient(app) as client:
        assert client.get('/api/projects').status_code==401
        assert client.get('/api/projects',headers={'Authorization':'Bearer invalid'}).status_code==401
        headers={'Authorization':'Bearer user-one'}
        created=client.post('/api/identity/workspace',json={'workspace_name':'Authored fixture workspace'},headers=headers)
        assert created.status_code==201
        assert client.post('/api/identity/workspace',json={'workspace_name':'Other name'},headers=headers).json()['created'] is False
        project=client.post('/api/projects',json={'title':'Private fixture','goal':'An isolated authenticated fixture project.','mode':'create'},headers=headers).json()
        assert 'id' in project
        assert client.get('/api/projects',headers={'Authorization':'Bearer user-two'}).status_code==401
        client.post('/api/identity/workspace',json={'workspace_name':'Second workspace'},headers={'Authorization':'Bearer user-two'})
        assert client.get('/api/projects/'+project['id'],headers={'Authorization':'Bearer user-two'}).status_code==404


def money_grant(app,pid,ceiling=100):
    ledger=MoneyLedger(app.state.sessions)
    gid=ledger.authorize('demoowner',pid,binding_digest=digest('approved fixture monetary contract'),currency='USD',ceiling_micros=ceiling,expires_at=int(time.time())+600,maximum_attempts=10)
    return ledger,gid


def reserve(ledger,pid,gid,op='op1',maximum=60):
    return ledger.reserve('demoowner',pid,gid,operation_id=op,request_digest=digest('request '+op),binding_digest=digest('approved fixture monetary contract'),currency='USD',maximum_micros=maximum)


def test_money_is_currency_bound_idempotent_and_preserves_unknown_exposure(setup):
    app,_,_,pid=setup
    ledger,gid=money_grant(app,pid)
    assert reserve(ledger,pid,gid)['new_reservation']
    assert not reserve(ledger,pid,gid)['new_reservation']
    ledger.mark_unknown('demoowner',pid,'op1')
    with pytest.raises(DomainError): reserve(ledger,pid,gid,'op2')
    with app.state.sessions() as session:
        assert session.get(MoneyGrant,gid).reserved_micros==60
    with pytest.raises(DomainError): ledger.settle('demoowner',pid,'op1',actual_micros=61,receipt_digest=digest('overrun'))
    assert not ledger.settle('demoowner',pid,'op1',actual_micros=55,receipt_digest=digest('captured fixture receipt'))['duplicate']
    assert ledger.settle('demoowner',pid,'op1',actual_micros=55,receipt_digest=digest('captured fixture receipt'))['duplicate']
    with pytest.raises(DomainError): ledger.settle('demoowner',pid,'op1',actual_micros=0,receipt_digest=digest('different'))
    with app.state.sessions() as session:
        g=session.get(MoneyGrant,gid)
        assert (g.reserved_micros,g.spent_micros)==(0,55)


@pytest.mark.parametrize('amount',[True,0,-1,1.2,'5'])
def test_money_rejects_noninteger_or_nonpositive_reservations(setup,amount):
    app,_,_,pid=setup
    ledger,gid=money_grant(app,pid)
    with pytest.raises(DomainError): reserve(ledger,pid,gid,maximum=amount)


def test_concurrent_money_reservations_cannot_oversubscribe(setup):
    app,_,_,pid=setup
    ledger,gid=money_grant(app,pid,100)
    def attempt(i):
        try: return reserve(ledger,pid,gid,'op'+str(i),60)['new_reservation']
        except DomainError: return False
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(attempt,range(4)))==1


def test_zero_cost_settlement_does_not_refund_attempt_authority(setup):
    app,_,_,pid=setup
    ledger=MoneyLedger(app.state.sessions)
    gid=ledger.authorize('demoowner',pid,binding_digest=digest('approved fixture monetary contract'),
        currency='USD',ceiling_micros=100,expires_at=int(time.time())+600,maximum_attempts=2)
    for op in ('free1','free2'):
        reserve(ledger,pid,gid,op,1)
        ledger.settle('demoowner',pid,op,actual_micros=0,receipt_digest=digest('zero cost '+op))
    assert not reserve(ledger,pid,gid,'free2',1)['new_reservation']
    with pytest.raises(DomainError): reserve(ledger,pid,gid,'free3',1)
    with app.state.sessions() as session:
        grant=session.get(MoneyGrant,gid)
        assert (grant.spent_micros,grant.reserved_micros,grant.attempts_admitted)==(0,0,2)


def test_default_monetary_grant_allows_only_one_attempt(setup):
    app,_,_,pid=setup
    ledger=MoneyLedger(app.state.sessions)
    gid=ledger.authorize('demoowner',pid,binding_digest=digest('approved fixture monetary contract'),
        currency='USD',ceiling_micros=100,expires_at=int(time.time())+600)
    reserve(ledger,pid,gid,'first',1)
    with pytest.raises(DomainError): reserve(ledger,pid,gid,'second',1)


def test_r2_sdk_uses_scoped_conditional_writes_and_bounded_verified_reads():
    account='a'*32
    client=r2_client(account,'authored-fixture-key','authored-fixture-secret')
    data=canonical({'fixture':'not private data'})
    import hashlib
    checksum=hashlib.sha256(data).hexdigest(); key=f'project1/{checksum}.json'
    with Stubber(client) as stub:
        stub.add_response('put_object',{}, {'Bucket':'fixture-bucket','Key':key,'Body':data,'ContentType':'application/json','Metadata':{'sha256':checksum},'IfNoneMatch':'*'})
        stub.add_response('get_object',{'Body':StreamingBody(io.BytesIO(data),len(data)),'ContentLength':len(data)}, {'Bucket':'fixture-bucket','Key':key})
        objects=R2Artifacts(client,account_id=account,bucket='fixture-bucket')
        assert objects.put('project1',{'fixture':'not private data'})==(key,checksum)
        assert objects.read('project1',key,checksum)=={'fixture':'not private data'}
        with pytest.raises(ValueError): objects.read('project2',key,checksum)
        with pytest.raises(ValueError): objects.presign('project1',key,checksum,ttl=3600)
        stub.assert_no_pending_responses()


def queue_target():
    return CloudTarget(gcp_project='fixture-project',region='us-central1',queue='fixture-queue',
        worker_url='https://fixture-123.us-central1.run.app/internal/creation-step',worker_service_account='worker-service@fixture-project.iam.gserviceaccount.com')


def test_cloud_tasks_request_pins_target_oidc_body_and_disables_sdk_retries():
    from google.cloud import tasks_v2
    seen=[]
    class SDK:
        def create_task(self,request,retry,timeout):
            assert retry is None and timeout==20
            seen.append(request)
            return tasks_v2.Task(**request['task'])
    from magnetron.cloud_adapters import DispatchEnvelope
    envelope=DispatchEnvelope(project_id='project1',operation_id='operation1',principal_id='principal1',delivery_id='delivery1',generation=1)
    queue=CloudTaskQueue(SDK(),queue_target())
    assert queue.enqueue(envelope)==queue.task_name(envelope)
    assert seen[0]['task']['http_request']['oidc_token']['audience']==queue_target().worker_url
    assert seen[0]['task']['http_request']['body']==canonical(envelope.model_dump())


def test_durable_dispatch_and_private_worker_are_duplicate_safe(setup):
    app,_,service,pid=setup
    admit(service,pid)
    class Queue:
        envelopes=[]
        def enqueue(self,e): self.envelopes.append(e); return 'fixture-task'
    queue=Queue(); dispatcher=Dispatcher(app.state.sessions,queue)
    assert dispatcher.step('demoowner',pid)['status']=='delivered'
    assert not dispatcher.step('demoowner',pid)['queue_called']
    target=queue_target()
    verifier=WorkerOIDCVerifier(target.worker_url,target.worker_service_account,
        lambda token,audience:{'aud':audience,'iss':'https://accounts.google.com','email':target.worker_service_account,'email_verified':token=='fixture-token','sub':'fixture-worker'})
    worker=create_worker_app(service,verifier)
    with TestClient(worker) as client:
        body=queue.envelopes[0].model_dump()
        assert client.post('/internal/creation-step',json=body).status_code==401
        response=client.post('/internal/creation-step',json=body,headers={'Authorization':'Bearer fixture-token'})
        assert response.status_code==200 and response.json()['provider_called']
        assert not client.post('/internal/creation-step',json=body,headers={'Authorization':'Bearer fixture-token'}).json()['provider_called']
        assert client.post('/internal/creation-step',json={**body,'operation_id':'forged'},headers={'Authorization':'Bearer fixture-token'}).status_code==409


def test_dispatch_ambiguous_submission_is_not_automatically_retried(setup):
    app,_,service,pid=setup
    admit(service,pid)
    class Queue:
        def enqueue(self,e): raise TimeoutError('ambiguous fixture queue acceptance')
    dispatcher=Dispatcher(app.state.sessions,Queue())
    assert dispatcher.step('demoowner',pid)['status']=='unknown'
    assert not dispatcher.step('demoowner',pid)['queue_called']
    with app.state.sessions() as session:
        assert session.scalar(select(Delivery.state).where(Delivery.project_id==pid))=='unknown'
