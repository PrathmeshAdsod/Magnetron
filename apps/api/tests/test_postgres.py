"""Explicit, disposable LOCAL PostgreSQL qualification. Never targets Neon."""
import concurrent.futures
import os
import json
from pathlib import Path
from uuid import uuid4
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, event, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import sessionmaker
from magnetron.artifacts import LocalArtifacts
from magnetron.config import ExecutionPolicy
from magnetron.db import Account, Membership, Principal, Project, context
from magnetron.execution import CreationService
from magnetron.execution_contracts import DirectionAcceptance, ProductionAuthorization, ResearchAuthorization, SpecInput
from magnetron.execution_models import Budget
from magnetron.scope import DomainError
from magnetron.context_models import ContextPlan, ContextSource, ContextSnapshot, ContextBinding, SearchGrant, SearchJob
from magnetron.context_contracts import PlanInput, FreezeContext

PG_URL=os.getenv('MAGNETRON_TEST_POSTGRES_URL')
pytestmark=pytest.mark.skipif(not PG_URL,reason='Explicit disposable local PostgreSQL URL absent; no cloud fallback')

@pytest.fixture(scope='module')
def pg_engine():
    url=make_url(PG_URL)
    if url.host not in {'127.0.0.1','localhost'} or url.database!='magnetron_test':
        pytest.fail('PostgreSQL tests refuse nonlocal or non-test databases')
    old=os.environ.get('MAGNETRON_DATABASE_URL')
    os.environ['MAGNETRON_DATABASE_URL']=PG_URL
    try: command.upgrade(Config('alembic.ini'),'head')
    finally:
        if old is None: os.environ.pop('MAGNETRON_DATABASE_URL',None)
        else: os.environ['MAGNETRON_DATABASE_URL']=old
    admin=create_engine(PG_URL)
    with admin.begin() as conn:
        conn.execute(text('CREATE ROLE magnetron_runtime_test NOLOGIN NOSUPERUSER NOBYPASSRLS'))
        conn.execute(text('GRANT USAGE ON SCHEMA public TO magnetron_runtime_test'))
        conn.execute(text('GRANT SELECT ON accounts, principals, project_memberships TO magnetron_runtime_test'))
        conn.execute(text('GRANT SELECT, UPDATE ON projects TO magnetron_runtime_test'))
        for table in ['checkpoints','improvements','commands','outbox','spec_versions','creation_workflows','execution_budgets','work_items','context_plans','context_sources','context_snapshots','context_bindings','context_search_grants','context_search_jobs','project_invitations','task_deliveries','money_grants','money_attempts','semantic_studies','local_evaluations','dataset_campaigns','document_ingestions','custom_verifiers']:
            conn.execute(text(f'GRANT SELECT, INSERT, UPDATE ON {table} TO magnetron_runtime_test'))
        conn.execute(text('GRANT SELECT, INSERT ON research_records TO magnetron_runtime_test'))
    runtime=create_engine(PG_URL,pool_size=1,max_overflow=5)
    @event.listens_for(runtime,'begin')
    def restricted(connection): connection.exec_driver_sql('SET LOCAL ROLE magnetron_runtime_test')
    with admin.connect() as conn:
        environment={"server_version":conn.execute(text('SHOW server_version')).scalar(),"database":"magnetron_test","target":"localhost-only disposable Docker container","rls_tables":conn.execute(text("SELECT count(*) FROM pg_class WHERE relnamespace='public'::regnamespace AND relrowsecurity")).scalar(),"request_role":"magnetron_runtime_test","migration_head":"0009","cloud_connected":False}
    (Path(__file__).resolve().parents[3]/'docs/evidence/postgres-environment.json').write_text(json.dumps(environment,indent=2),encoding='utf-8')
    yield admin,runtime
    runtime.dispose();admin.dispose()

@pytest.fixture
def pg(pg_engine,tmp_path):
    admin,runtime=pg_engine
    suffix=uuid4().hex
    actor,other=f'a{suffix}',f'b{suffix}'
    account,other_account=f'c{suffix}',f'd{suffix}'
    pid,hidden,same_account_hidden=f'p{suffix}',f'q{suffix}',f'r{suffix}'
    with sessionmaker(admin).begin() as session:
        session.add_all([Account(id=account,name='Local fixture A'),Account(id=other_account,name='Local fixture B')]);session.flush()
        session.add_all([Principal(id=actor,account_id=account,issuer='fixture',subject=actor),Principal(id=other,account_id=other_account,issuer='fixture',subject=other)]);session.flush()
        for project_id,aid in [(pid,account),(hidden,other_account),(same_account_hidden,account)]:
            session.add(Project(id=project_id,account_id=aid,title='Local PostgreSQL fixture',goal='Test project isolation and bounded execution on PostgreSQL.',family='Language & Reasoning',mode='create'))
        session.flush()
        session.add_all([Membership(project_id=pid,principal_id=actor,role='owner'),Membership(project_id=hidden,principal_id=other,role='owner')])
    sessions=sessionmaker(runtime,expire_on_commit=False)
    service=CreationService(sessions,LocalArtifacts(tmp_path/'pg-artifacts'),ExecutionPolicy())
    return sessions,service,actor,account,pid,hidden,same_account_hidden

def pg_admit(service,actor,pid):
    spec=service.save_spec(actor,pid,SpecInput(expected_project_revision=1,intended_input='Authorized source context and a customer question.',intended_output='A grounded response without invented exceptions.',constraints='Stay inside the policy supplied with the question.',quantity=9,coverage=['one','two','three']))
    plan=service.context.save_plan(actor,pid,PlanInput(expected_sequence=0,mode='self_contained',rationale='Authored fixtures do not require external factual context.',needs=[],jurisdiction='Fictional fixture',as_of='2026-11-07',max_age_hours=24))
    service.context.freeze(actor,pid,FreezeContext(plan_id=plan['id'],expected_snapshot_sequence=0))
    rid=service.authorize_research(actor,pid,ResearchAuthorization(spec_id=spec['id'],spec_digest=spec['digest'],ceiling=10,fixture_only=True,rights_confirmed=True),'postgres-research')['workflow_id']
    return rid

def test_actual_nonowner_nonbypass_role_and_project_rls(pg):
    sessions,_,actor,account,pid,hidden,same_hidden=pg
    with sessions() as session:
        info=session.execute(text('SELECT current_user, rolsuper, rolbypassrls FROM pg_roles WHERE rolname=current_user')).one()
        assert info[0]=='magnetron_runtime_test' and not info[1] and not info[2]
        assert session.scalars(select(Project.id)).all()==[]
        context(session,account,actor)
        assert session.scalars(select(Project.id)).all()==[pid]
        assert session.get(Project,hidden) is None and session.get(Project,same_hidden) is None

def test_transaction_local_context_does_not_leak_through_pool(pg):
    sessions,_,actor,account,pid,_,_=pg
    with sessions.begin() as session:
        context(session,account,actor)
        assert session.get(Project,pid)
    with sessions() as session:
        assert session.execute(text("SELECT current_setting('app.account_id', true)")).scalar() in (None,'')
        assert session.scalars(select(Project.id)).all()==[]

def test_runtime_cannot_grant_itself_hidden_project_membership(pg):
    sessions,_,actor,account,_,_,same_hidden=pg
    with pytest.raises(DBAPIError):
        with sessions.begin() as session:
            context(session,account,actor)
            session.add(Membership(project_id=same_hidden,principal_id=actor,role='owner'))
            session.flush()


def test_platform_parent_scope_and_private_research_under_real_rls(pg,pg_engine):
    from magnetron.platform_models import MoneyAttempt,MoneyGrant,ResearchRecord
    from magnetron.artifacts import digest
    import time
    sessions,_,actor,account,pid,hidden,_=pg
    admin,_=pg_engine
    hidden_grant='grant'+uuid4().hex
    with sessionmaker(admin).begin() as session:
        other=session.scalar(select(Membership.principal_id).where(Membership.project_id==hidden))
        session.add(MoneyGrant(id=hidden_grant,project_id=hidden,authorized_by=other,binding_digest=digest('private fixture'),currency='USD',ceiling_micros=100,expires_at=int(time.time())+600))
        session.add(ResearchRecord(project_id=hidden,sequence=1,kind='fixture',digest=digest('hidden'),payload={'fixture':'not visible'}))
    with sessions() as session:
        context(session,account,actor)
        assert session.get(MoneyGrant,hidden_grant) is None
        assert session.scalars(select(ResearchRecord).where(ResearchRecord.project_id==hidden)).all()==[]
    with pytest.raises(DBAPIError):
        with sessions.begin() as session:
            context(session,account,actor)
            session.add(MoneyAttempt(id='attempt'+uuid4().hex,project_id=pid,grant_id=hidden_grant,request_digest=digest('cross-project'),reserved_micros=1))
            session.flush()


def test_real_postgres_currency_exposure_uses_bigints_and_atomic_reservations(pg):
    from magnetron.money import MoneyLedger
    from magnetron.artifacts import digest
    from magnetron.platform_models import MoneyGrant
    import time
    sessions,_,actor,account,pid,_,_=pg
    ledger=MoneyLedger(sessions)
    binding=digest('scoped monetary fixture')
    grant=ledger.authorize(actor,pid,binding_digest=binding,currency='USD',ceiling_micros=4_000_000_000,expires_at=int(time.time())+600,maximum_attempts=10)
    def reserve(i):
        try:
            return ledger.reserve(actor,pid,grant,operation_id='money'+uuid4().hex,request_digest=digest(str(i)),binding_digest=binding,currency='USD',maximum_micros=3_000_000_000)['new_reservation']
        except DomainError: return False
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(reserve,range(4)))==1
    with sessions() as session:
        context(session,account,actor)
        assert session.get(MoneyGrant,grant).reserved_micros==3_000_000_000


def test_real_postgres_dispatch_ledger_preserves_duplicate_safe_work(pg):
    from magnetron.dispatch import Dispatcher
    sessions,service,actor,_,pid,_,_=pg
    pg_admit(service,actor,pid)
    class Queue:
        calls=0
        def enqueue(self,envelope): self.calls+=1; return 'authored-task-name'
    queue=Queue(); dispatch=Dispatcher(sessions,queue)
    assert dispatch.step(actor,pid)['status']=='delivered'
    assert not dispatch.step(actor,pid)['queue_called']
    assert queue.calls==1


def test_semantic_review_jobs_and_child_checkpoint_under_postgres_rls(pg):
    from magnetron.workbench import WorkbenchService
    from magnetron.workbench_contracts import FixtureDataset,SemanticDiagnosis,SemanticDecision,SemanticAction,SemanticApproval,SemanticRelease
    from test_execution import self_contained
    sessions,creation,actor,_,pid,_,_=pg
    self_contained(creation,actor,pid)
    service=WorkbenchService(sessions,creation.artifacts,creation.context)
    cp=service.fixture(actor,pid,FixtureDataset(fixture_only=True,rights_confirmed=True))
    study=service.diagnose(actor,pid,SemanticDiagnosis(checkpoint_id=cp['id'],expected_digest=cp['digest'],objective='Repair typed semantics and preserve source/audit populations on PostgreSQL.',rights_confirmed=True))
    for proposal in study['proposals']:
        study=service.decision(actor,pid,study['id'],SemanticDecision(expected_revision=study['revision'],proposal_id=proposal['id'],decision='accept'))
    study=service.audit(actor,pid,study['id'],SemanticAction(expected_revision=study['revision']))
    while study['job']['status']=='queued': study=service.step(actor,pid,study['id'],SemanticAction(expected_revision=study['revision']))
    assert study['checks']['local_pass'] and study['checks']['exact_audit_input_overlap']==0
    study=service.approve(actor,pid,study['id'],SemanticApproval(expected_revision=study['revision'],candidate_digest=study['checks']['candidate_digest'],acknowledge_local_limits=True))
    body=SemanticRelease(expected_revision=study['revision'],candidate_digest=study['checks']['candidate_digest'],acknowledge_local_limits=True,expected_head=cp['id'],fixture_only=True)
    study=service.release(actor,pid,study['id'],body,'postgres-semantic-release')
    while study['job']['status']=='queued': study=service.step(actor,pid,study['id'],SemanticAction(expected_revision=study['revision']))
    child=service.release(actor,pid,study['id'],body,'postgres-semantic-release')
    assert child['sequence']==2 and child['parent_id']==cp['id']


def test_semantic_study_rls_rejects_cross_project_parent(pg,pg_engine):
    from magnetron.db import Checkpoint
    from magnetron.workbench_models import SemanticStudy
    from magnetron.artifacts import digest
    sessions,_,actor,account,pid,hidden,_=pg
    admin,_=pg_engine; cid='cp'+uuid4().hex
    with sessionmaker(admin).begin() as session:
        session.add(Checkpoint(id=cid,project_id=hidden,sequence=1,digest=digest('hidden'),artifact_key=hidden+'/hidden.json',row_count=1))
    with sessions() as session:
        context(session,account,actor)
        assert session.scalars(select(SemanticStudy).where(SemanticStudy.project_id==hidden)).all()==[]
    with pytest.raises(DBAPIError):
        with sessions.begin() as session:
            context(session,account,actor)
            session.add(SemanticStudy(project_id=pid,base_id=cid,binding_digest=digest('attempt'),plan_key=pid+'/untrusted.json',plan_digest=digest('attempt')))
            session.flush()

def test_full_creation_spine_under_postgres_rls(pg):
    _,service,actor,_,pid,_,_=pg
    rid=pg_admit(service,actor,pid)
    first=service.overview(actor,pid)['operations'][0]
    assert service.work(actor,pid,first['id'])['status']=='succeeded'
    run=service.overview(actor,pid)['workflows'][0]
    service.accept_direction(actor,pid,rid,DirectionAcceptance(expected_revision=run['revision'],preview_digest=run['preview_digest']))
    run=service.overview(actor,pid)['workflows'][0]
    service.authorize_production(actor,pid,rid,ProductionAuthorization(expected_revision=run['revision'],preview_digest=run['preview_digest'],ceiling=20,fixture_only=True,rights_confirmed=True),'postgres-production')
    while True:
        state=service.overview(actor,pid)
        queued=next((i for i in state['operations'] if i['status']=='queued'),None)
        if not queued: break
        service.work(actor,pid,queued['id'])
    run=service.overview(actor,pid)['workflows'][0]
    cp=service.release_fixture(actor,pid,rid,run['revision'])
    assert cp['row_count']==9
    assert all(b['reserved']==0 for b in service.overview(actor,pid)['budgets'])

def test_postgres_atomic_budget_exposure_under_concurrency(pg):
    sessions,service,actor,account,pid,_,_=pg
    pg_admit(service,actor,pid)
    bid=service.overview(actor,pid)['budgets'][0]['id']
    def reserve():
        try:
            with sessions.begin() as session:
                context(session,account,actor)
                service._reserve(session,session.get(Budget,bid),4)
            return True
        except DomainError: return False
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(lambda _:reserve(),range(4)))
    assert sum(results)==1
    assert service.overview(actor,pid)['budgets'][0]['reserved']==7

def test_context_sources_search_budget_and_snapshot_under_real_rls(pg):
    from magnetron.context_contracts import DocumentInput, SourceReview, SearchAuthorization, SearchInput, RetrievalInput
    sessions,service,actor,account,pid,hidden,same_hidden=pg
    context_service=service.context
    plan=context_service.save_plan(actor,pid,PlanInput(expected_sequence=0,mode='grounded',rationale='Check private source retrieval and separate research budgets under real RLS.',needs=[{'key':'policy','question':'What does the authorized policy permit?'}],jurisdiction='Fictional company policy',as_of='2026-11-07',max_age_hours=24,allowed_domains=['example.gov']))
    source=context_service.add_document(actor,pid,DocumentInput(plan_id=plan['id'],title='Private PostgreSQL policy fixture',text='Authored return policy fixture: returns are permitted within thirty days of purchase. Ask for missing dates.',need_keys=['policy'],jurisdiction='Fictional company policy',effective_from='2026-01-01',rights_confirmed=True))
    context_service.review(actor,pid,source['id'],SourceReview(decision='approve',reason='Fictional policy inspected for this local PostgreSQL test.'))
    snapshot=context_service.freeze(actor,pid,FreezeContext(plan_id=plan['id'],expected_snapshot_sequence=0))
    pack=context_service.retrieve(actor,pid,RetrievalInput(snapshot_id=snapshot['id'],need_key='policy',query='return policy missing dates'))
    assert pack['chunks'][0]['source_id']==source['id']
    with pytest.raises(DomainError):context_service.source(actor,same_hidden,source['id'])
    grant=context_service.authorize_search(actor,pid,SearchAuthorization(plan_id=plan['id'],ceiling=1,fixture_only=True,allow_row_gaps=True))
    def reserve(i):
        try:
            return context_service.queue_search(actor,pid,SearchInput(grant_id=grant['id'],need_key='policy',public_query=f'Public policy fixture regulator question {i}',public_query_confirmed=True,row_reference=f'row-{i}'))
        except DomainError:return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:jobs=list(pool.map(reserve,range(4)))
    assert sum(j is not None for j in jobs)==1
    with sessions() as s:
        context(s,account,actor)
        for model in [ContextPlan,ContextSource,ContextSnapshot,ContextBinding,SearchGrant,SearchJob]:
            assert all(record.project_id==pid for record in s.scalars(select(model)))
    job=next(j for j in jobs if j)
    assert context_service.work_search(actor,pid,job['id'])['status']=='pending_review'
    state=context_service.overview(actor,pid)
    assert state['grants'][0]['spent']==1 and state['grants'][0]['reserved']==0

def test_every_context_table_denies_unjoined_same_account_rows(pg,pg_engine):
    from magnetron.execution_models import SpecVersion,Workflow
    admin,_=pg_engine
    sessions,_,actor,account,pid,_,hidden=pg
    with sessionmaker(admin).begin() as s:
        spec=SpecVersion(project_id=hidden,sequence=1,digest='a'*64,payload={});s.add(spec);s.flush()
        workflow=Workflow(project_id=hidden,spec_id=spec.id,spec_digest=spec.digest,policy_digest='b'*64);s.add(workflow);s.flush()
        plan=ContextPlan(project_id=hidden,sequence=1,digest='c'*64,payload={});s.add(plan);s.flush()
        source=ContextSource(project_id=hidden,plan_id=plan.id,title='Hidden source',kind='private_document',artifact_key='hidden',digest='d'*64,attributes={});s.add(source)
        snapshot=ContextSnapshot(project_id=hidden,plan_id=plan.id,sequence=1,digest='e'*64,artifact_key='hidden');s.add(snapshot);s.flush()
        s.add(ContextBinding(project_id=hidden,workflow_id=workflow.id,snapshot_id=snapshot.id,digest=snapshot.digest))
        grant=SearchGrant(project_id=hidden,plan_id=plan.id,authorized_by=actor,ceiling=1);s.add(grant);s.flush()
        s.add(SearchJob(project_id=hidden,grant_id=grant.id,query_digest='f'*64,payload={}))
    with sessions() as s:
        context(s,account,actor)
        for model in [ContextPlan,ContextSource,ContextSnapshot,ContextBinding,SearchGrant,SearchJob]:
            assert s.scalars(select(model).where(model.project_id==hidden)).all()==[]


def test_local_evaluations_queue_idempotently_with_checkpoint_rls_and_cross_project_holds(pg,pg_engine):
    from magnetron.workbench import WorkbenchService
    from magnetron.local_evaluation import LocalEvaluationService
    from magnetron.local_eval_examples import examples
    from magnetron.local_eval_contracts import EvaluationRequest,EvaluationAction
    from magnetron.local_eval_models import LocalEvaluation
    from magnetron.advanced.common import WorkRecord
    sessions,creation,actor,account,pid,hidden,same_hidden=pg
    admin,_=pg_engine
    with sessionmaker(admin).begin() as session: session.get(Project,pid).family='Agents & Computer Use'
    plan=creation.context.save_plan(actor,pid,PlanInput(expected_sequence=0,mode='self_contained',rationale='Authored code evaluates a self-contained local behavioral contract.',needs=[],jurisdiction='Fictional fixture',as_of='2026-11-07',max_age_hours=24))
    creation.context.freeze(actor,pid,FreezeContext(plan_id=plan['id'],expected_snapshot_sequence=0))
    wb=WorkbenchService(sessions,creation.artifacts,creation.context)
    service=wb.local_evaluation
    cp=examples(service,actor,pid)
    row=WorkRecord.model_validate(wb.records(actor,pid,cp['id'])['records'][0]['record'])
    body=EvaluationRequest(checkpoint_id=cp['id'],row_id=row.id,record_digest=row.fingerprint,rights_confirmed=True)
    def reserve(_): return service.queue(actor,pid,body)['id']
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: ids=list(pool.map(reserve,range(3)))
    assert len(set(ids))==1
    with sessions() as session:
        context(session,account,actor)
        assert len(session.scalars(select(LocalEvaluation)).all())==1
    with pytest.raises(DomainError): service.get(actor,same_hidden,ids[0])
    # Even a valid visible project cannot attach a job to another project's checkpoint.
    with pytest.raises(DBAPIError):
        with sessions.begin() as session:
            context(session,account,actor)
            session.add(LocalEvaluation(project_id=same_hidden,checkpoint_id=cp['id'],row_id=row.id,record_digest=row.fingerprint,binding_digest='f'*64,requester=actor,job={}))
    with sessionmaker(admin).begin() as session: session.get(Membership,(pid,actor)).role='viewer'
    with sessions() as session:
        context(session,account,actor)
        assert session.scalars(select(LocalEvaluation)).all()==[]


def test_seven_family_workflow_has_durable_role_handoffs_release_and_real_rls(pg,pg_engine):
    from magnetron.workbench import WorkbenchService
    from magnetron.campaign import CampaignService
    from magnetron.campaign_models import Campaign
    from magnetron.campaign_contracts import CampaignStart,CampaignAction,CampaignAcceptance,CampaignBuild,CampaignRelease
    sessions,creation,actor,account,pid,hidden,same_hidden=pg
    admin,_=pg_engine
    plan=creation.context.save_plan(actor,pid,PlanInput(expected_sequence=0,mode='self_contained',rationale='Authored campaign tests use bounded self-contained inputs and no remote providers.',needs=[],jurisdiction='Local test',as_of=creation.context.clock().date().isoformat(),max_age_hours=24))
    creation.context.freeze(actor,pid,FreezeContext(plan_id=plan['id'],expected_snapshot_sequence=0))
    service=CampaignService(sessions,creation.artifacts,WorkbenchService(sessions,creation.artifacts,creation.context))
    body=CampaignStart(expected_project_revision=1,intended_input='An authored source record with explicit periods and units.',intended_output='A reference-consistent result with no hidden required inputs.',constraints='Unknown or conflicting source evidence must hold the row.',case_ids=('L2',),fixture_only=True,rights_confirmed=True)
    def start(_):return service.start(actor,pid,body,'pg-campaign-start')['id']
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:ids=list(pool.map(start,range(3)))
    assert len(set(ids))==1
    cid=ids[0]
    def finish(c):
        for _ in range(100):
            if c['state'] not in {'researching','building','release_checking'}:return c
            c=service.step(actor,pid,cid,CampaignAction(expected_revision=c['revision']))
        pytest.fail('Bounded PG campaign failed to finish')
    c=finish(service.get(actor,pid,cid))
    c=service.accept(actor,pid,cid,CampaignAcceptance(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True))
    c=finish(service.build(actor,pid,cid,CampaignBuild(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True,local_record_ceiling=2,fixture_only=True),'pg-campaign-build'))
    c=finish(service.release(actor,pid,cid,CampaignRelease(expected_revision=c['revision'],review_digest=c['review_digest'],fixture_only=True),'pg-campaign-release'))
    assert c['state']=='released' and c['delivery']['record_count']==2
    with sessions() as s:
        context(s,account,actor);assert len(s.scalars(select(Campaign)).all())==1
    with pytest.raises(DomainError):service.get(actor,same_hidden,cid)
    with pytest.raises(DBAPIError):
        with sessions.begin() as s:
            context(s,account,actor)
            s.add(Campaign(project_id=same_hidden,owner_id=actor,binding_digest='a'*64,spec_key='missing',spec_digest='b'*64,data={},result_id=c['result_id']))
    with sessionmaker(admin).begin() as s:s.get(Membership,(pid,actor)).role='viewer'
    with sessions() as s:
        context(s,account,actor);assert s.scalars(select(Campaign)).all()==[]


def test_document_jobs_are_idempotent_owner_scoped_and_plan_correlated(pg,pg_engine):
    import base64
    from magnetron.documents import DocumentService
    from magnetron.document_contracts import DocumentUpload
    from magnetron.document_models import DocumentJob
    sessions,creation,actor,account,pid,hidden,same_hidden=pg
    admin,_=pg_engine
    plan=creation.context.save_plan(actor,pid,PlanInput(expected_sequence=0,mode='grounded',rationale='Authored document test uses an isolated source ledger without any external calls.',needs=[{'key':'policy','question':'Which return conditions are in scope?'}],jurisdiction='Local fixture',as_of=creation.context.clock().date().isoformat(),max_age_hours=24))
    service=DocumentService(creation.context)
    body=DocumentUpload(plan_id=plan['id'],title='Authored PG document',filename='fixture.txt',format='text',need_keys=['policy'],jurisdiction='Local fixture',effective_from='2026-01-01',rights_confirmed=True,data_base64=base64.b64encode(b'Authored policy permits returns within thirty days. No cash refund.').decode())
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:ids=list(pool.map(lambda _:service.queue(actor,pid,body)['id'],range(3)))
    assert len(set(ids))==1
    with pytest.raises(DomainError):service.get(actor,same_hidden,ids[0])
    with pytest.raises(DBAPIError):
        with sessions.begin() as s:
            context(s,account,actor)
            s.add(DocumentJob(project_id=same_hidden,plan_id=plan['id'],requester=actor,binding_digest='a'*64,request_digest='b'*64,data={}))
    with sessionmaker(admin).begin() as s:s.get(Membership,(pid,actor)).role='viewer'
    with sessions() as s:
        context(s,account,actor);assert s.scalars(select(DocumentJob)).all()==[]


def test_custom_verifier_activation_races_and_cross_project_artifacts_are_denied(pg,pg_engine):
    from magnetron.verifiers import VerifierService
    from magnetron.verifier_models import CustomVerifier
    from magnetron.verifier_contracts import VerifierReview
    from test_verifiers import body
    sessions,creation,actor,account,pid,hidden,same_hidden=pg
    admin,_=pg_engine;service=VerifierService(sessions,creation.artifacts)
    item=service.register(actor,pid,body())
    review=VerifierReview(expected_revision=item['revision'],definition_digest=item['definition_digest'],decision='activate',rationale='Authored criteria and controls reviewed without any scientific capability claim.',acknowledge_local_limits=True)
    def activate(_):
        try:return service.review(actor,pid,item['id'],review)['active']
        except DomainError:return False
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:assert sum(pool.map(activate,range(3)))==1
    with pytest.raises(DomainError):service.get(actor,same_hidden,item['id'])
    with pytest.raises(DBAPIError):
        with sessions.begin() as s:
            context(s,account,actor)
            s.add(CustomVerifier(project_id=pid,key='wrong_scope',version=1,artifact_key=same_hidden+'/'+'a'*64+'.json',artifact_digest='a'*64,definition_digest='b'*64,engine_digest='c'*64,review={}))
    with sessionmaker(admin).begin() as s:s.get(Membership,(pid,actor)).role='viewer'
    with pytest.raises(DomainError):service.get(actor,pid,item['id'])
