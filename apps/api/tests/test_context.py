"""Safety and integration mechanics; no Internet or paid-provider calls."""
from datetime import datetime, timedelta, timezone
import copy
import concurrent.futures
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from magnetron.api import create_app
from magnetron.context_contracts import PlanInput, DocumentInput, SourceReview, FreezeContext, RetrievalInput, SearchAuthorization, SearchInput
from magnetron.context_models import ContextSource, SearchGrant, SearchJob
from magnetron.execution_contracts import SpecInput, ResearchAuthorization, DirectionAcceptance, ProductionAuthorization
from magnetron.model_access.web_search import OpenAIWebSearch, SearchRequest, FixtureWebSearch
from magnetron.scope import DomainError

@pytest.fixture
def env(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'context.db'}", tmp_path / 'artifacts', True)
    with TestClient(app) as client:
        pid = client.post('/api/projects', json={'title':'Context fixture','goal':'Create policy examples based on explicitly authorized documents.','mode':'create'}).json()['id']
        service = app.state.creation
        spec = service.save_spec('demoowner', pid, SpecInput(expected_project_revision=1, intended_input='Policy context and the customer return request.', intended_output='A policy grounded reply with no invented exception.', constraints='Never invent return dates, rules, rights or exceptions.', quantity=3, coverage=['return']))
        clock = [datetime(2026, 11, 7, 10, tzinfo=timezone.utc)]
        app.state.context.clock = lambda: clock[0]
        yield app, client, pid, spec, clock

def plan(env, **overrides):
    app, _, pid, _, _ = env
    body = dict(expected_sequence=0, mode='grounded', rationale='Use approved source documents for the authorized return policy.', needs=[{'key':'policy','question':'What is the authorized return policy?'}], jurisdiction='Fictional company policy', as_of='2026-11-07', max_age_hours=24, allowed_domains=['example.gov'], top_k=4, context_chars=4000)
    body.update(overrides)
    return app.state.context.save_plan('demoowner',pid,PlanInput(**body))

def document(env, p, **overrides):
    app, _, pid, _, _ = env
    body = dict(plan_id=p['id'], title='Authored policy fixture', text='Authorized return policy: customers may request a return within 30 days of purchase. Ask for a purchase date if missing. Escalate exceptions for review.', need_keys=['policy'], jurisdiction='Fictional company policy', effective_from='2026-01-01', rights_confirmed=True)
    body.update(overrides)
    return app.state.context.add_document('demoowner',pid,DocumentInput(**body))

def approve(env, source):
    app, _, pid, _, _ = env
    return app.state.context.review('demoowner',pid,source['id'],SourceReview(decision='approve',reason='Authored test policy checked for this fictional source scope.'))

def freeze(env, p, sequence=0):
    app, _, pid, _, _ = env
    return app.state.context.freeze('demoowner',pid,FreezeContext(plan_id=p['id'],expected_snapshot_sequence=sequence))

def admit(env):
    app, _, pid, spec, _ = env
    return app.state.creation.authorize_research('demoowner',pid,ResearchAuthorization(spec_id=spec['id'],spec_digest=spec['digest'],ceiling=3,rights_confirmed=True,fixture_only=True),'context-research-command')

def search_scope(env, p, ceiling=2, gaps=True):
    app, _, pid, _, _ = env
    return app.state.context.authorize_search('demoowner',pid,SearchAuthorization(plan_id=p['id'],ceiling=ceiling,allow_row_gaps=gaps,fixture_only=True))

def queue(env, grant, query='Public authored return policy fixture', row=None):
    app, _, pid, _, _ = env
    return app.state.context.queue_search('demoowner',pid,SearchInput(grant_id=grant['id'],need_key='policy',public_query=query,public_query_confirmed=True,row_reference=row))

def test_context_gate_and_exact_chunk_provenance_reach_the_worker(env):
    app, client, pid, _, _ = env
    with pytest.raises(DomainError): admit(env)
    p = plan(env)
    src = document(env,p)
    with pytest.raises(DomainError): freeze(env,p)
    approve(env,src); snap=freeze(env,p)
    pack=app.state.context.retrieve('demoowner',pid,RetrievalInput(snapshot_id=snap['id'],need_key='policy',query='return purchase date'))
    assert pack['status']=='retrieved_unqualified' and pack['serialized_chunk_chars'] <= pack['budget_chars']
    original=app.state.context.source('demoowner',pid,src['id'])['text']
    for chunk in pack['chunks']:
        assert chunk['text']==original[chunk['start']:chunk['end']]
        assert chunk['source_digest']==src['digest']
    admit(env)
    op=app.state.creation.overview('demoowner',pid)['operations'][0]
    assert app.state.creation.work('demoowner',pid,op['id'])['status']=='succeeded'
    preview=app.state.creation.preview('demoowner',pid,app.state.creation.overview('demoowner',pid)['workflows'][0]['id'])
    assert len(preview['context_packs'])==3
    assert all(p['snapshot_id']==snap['id'] and p['chunks'][0]['source_id']==src['id'] for p in preview['context_packs'])
    assert preview['semantic_quality']=='not_measured'
    assert client.get(f'/api/projects/{pid}/context').json()['ready']

def test_snapshot_missing_a_need_and_wrong_effective_scope_are_held(env):
    p=plan(env, needs=[{'key':'policy','question':'What is the authorized return policy?'},{'key':'exceptions','question':'Which exceptions require escalation?'}])
    src=document(env,p); approve(env,src)
    with pytest.raises(DomainError,match='Missing reviewed evidence'): freeze(env,p)
    wrong=document(env,p,title='Wrong jurisdiction fixture',jurisdiction='Another jurisdiction',need_keys=['exceptions']);approve(env,wrong)
    with pytest.raises(DomainError,match='Jurisdiction mismatch'): freeze(env,p)

def test_old_capture_cannot_be_refreshed_by_reapproving_and_revocation_blocks_work(env):
    app,_,pid,_,clock=env
    p=plan(env);src=document(env,p);approve(env,src);freeze(env,p);admit(env)
    clock[0] += timedelta(hours=25)
    approve(env,src)
    assert not app.state.context.overview('demoowner',pid)['ready']
    op=app.state.creation.overview('demoowner',pid)['operations'][0]
    assert not app.state.creation.work('demoowner',pid,op['id'])['provider_called']
    state=app.state.creation.overview('demoowner',pid)
    assert state['budgets'][0]['reserved']==0

def test_revoked_source_invalidates_accepted_preview_and_new_snapshot_invalidates_work(env):
    app,_,pid,_,_=env
    p=plan(env);src=document(env,p);approve(env,src);freeze(env,p);rid=admit(env)['workflow_id']
    op=app.state.creation.overview('demoowner',pid)['operations'][0]
    app.state.creation.work('demoowner',pid,op['id'])
    run=app.state.creation.overview('demoowner',pid)['workflows'][0]
    app.state.context.review('demoowner',pid,src['id'],SourceReview(decision='revoke',reason='Test revocation immediately blocks future use.'))
    with pytest.raises(DomainError): app.state.creation.accept_direction('demoowner',pid,rid,DirectionAcceptance(expected_revision=run['revision'],preview_digest=run['preview_digest']))
    with pytest.raises(DomainError): approve(env,src)

def test_context_plan_and_snapshot_are_immutable_and_requirement_bound(env):
    app,_,pid,_,_=env
    p=plan(env);src=document(env,p);approve(env,src);old=freeze(env,p);admit(env)
    new=freeze(env,p,sequence=1)
    assert new['id']!=old['id']
    item=app.state.creation.overview('demoowner',pid)['operations'][0]
    assert not app.state.creation.work('demoowner',pid,item['id'])['provider_called']
    app.state.creation.save_spec('demoowner',pid,SpecInput(expected_project_revision=2,intended_input='A materially revised policy input specification.',intended_output='Revised policy grounded answer specification.',constraints='Use only the revised sources for the revised task.',quantity=3,coverage=['return']))
    assert not app.state.context.overview('demoowner',pid)['ready']
    assert app.state.context.read(pid,old['artifact_key'],old['digest'])['plan_id']==p['id']

def test_documents_searches_and_retrieval_do_not_cross_projects_or_trace_text(env):
    app,client,pid,_,_=env
    p=plan(env);src=document(env,p,text='PRIVATE_MARKER authorized return policy document with a sufficient body.');approve(env,src);snap=freeze(env,p)
    other=client.post('/api/projects',json={'title':'Isolated sibling','goal':'This sibling must never retrieve another project source.','mode':'create'}).json()['id']
    assert client.get(f'/api/projects/{other}/context/sources/{src["id"]}').status_code==404
    assert client.post(f'/api/projects/{other}/context/retrieve',json={'snapshot_id':snap['id'],'need_key':'policy','query':'PRIVATE_MARKER'}).status_code==409
    assert client.get(f'/api/projects/{other}/context').json()['sources']==[]
    with app.state.sessions() as s:
        from magnetron.db import Outbox
        assert 'PRIVATE_MARKER' not in str([e.payload for e in s.scalars(select(Outbox))])

def test_search_reserves_once_deduplicates_gaps_and_requires_review(env):
    app,_,pid,_,_=env
    p=plan(env);grant=search_scope(env,p,ceiling=1)
    job=queue(env,grant,row='row-17')
    assert queue(env,grant,query='  PUBLIC authored RETURN policy fixture  ',row='row-18')['id']==job['id']
    with pytest.raises(DomainError): queue(env,grant,query='A different public query beyond the authorized cap')
    result=app.state.context.work_search('demoowner',pid,job['id'])
    assert result['status']=='pending_review'
    assert not app.state.context.work_search('demoowner',pid,job['id'])['provider_called']
    assert not app.state.context.overview('demoowner',pid)['ready']
    src=app.state.context.source('demoowner',pid,result['source_id'])
    assert src['kind']=='authored_search_fixture' and not src['citations']
    approve(env,src);freeze(env,p)
    state=app.state.context.overview('demoowner',pid)
    assert state['grants'][0]['spent']==1 and state['grants'][0]['reserved']==0

def test_unknown_search_outcome_and_expired_lease_keep_exposure_and_never_retry(env):
    app,_,pid,_,clock=env
    p=plan(env);grant=search_scope(env,p);job=queue(env,grant)
    class Unknown(FixtureWebSearch):
        calls=0
        def search(self, request): self.calls+=1;raise TimeoutError('Possible remote acceptance')
    app.state.context.search=Unknown()
    assert app.state.context.work_search('demoowner',pid,job['id'])['status']=='unknown'
    assert not app.state.context.work_search('demoowner',pid,job['id'])['provider_called']
    assert app.state.context.search.calls==1
    second=queue(env,grant,query='Another approved public policy fixture question')
    with app.state.sessions.begin() as s:
        record=s.get(SearchJob,second['id']);record.status='executing';record.lease_expires=int(clock[0].timestamp())-1
    assert app.state.context.recover_searches('demoowner',pid)['unknown_operations']==1
    budget=app.state.context.overview('demoowner',pid)['grants'][0]
    assert budget['reserved']==2 and budget['spent']==0

def test_search_cancellation_during_submission_quarantines_late_output(env):
    app,_,pid,_,_=env
    p=plan(env);grant=search_scope(env,p);job=queue(env,grant)
    class Cancel(FixtureWebSearch):
        def search(self,request):
            app.state.context.revoke_search('demoowner',pid,grant['id'])
            return super().search(request)
    app.state.context.search=Cancel()
    result=app.state.context.work_search('demoowner',pid,job['id'])
    assert result['status']=='quarantined'
    assert app.state.context.source('demoowner',pid,result['source_id'])['status']=='quarantined'
    assert app.state.context.overview('demoowner',pid)['grants'][0]['spent']==1

def test_search_cap_concurrent_requests_and_cancel_before_call(env):
    app,_,pid,_,_=env
    p=plan(env);grant=search_scope(env,p,ceiling=1)
    def reserve(i):
        try: return queue(env,grant,query=f'Public policy fixture question number {i}')
        except DomainError: return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: jobs=list(pool.map(reserve,range(4)))
    assert sum(j is not None for j in jobs)==1
    job=next(j for j in jobs if j)
    app.state.context.revoke_search('demoowner',pid,grant['id'])
    assert not app.state.context.work_search('demoowner',pid,job['id'])['provider_called']
    assert app.state.context.overview('demoowner',pid)['grants'][0]['reserved']==0

def test_empty_retrieval_and_corrupt_artifacts_hold_instead_of_inventing_context(env):
    app,_,pid,_,_=env
    p=plan(env);src=document(env,p);approve(env,src);snap=freeze(env,p)
    result=app.state.context.retrieve('demoowner',pid,RetrievalInput(snapshot_id=snap['id'],need_key='policy',query='unmatchedquux'))
    assert result['status']=='evidence_gap' and not result['automatic_web_call']
    root=app.state.artifacts.root
    (root / src['artifact_key']).write_text('tampered',encoding='utf-8')
    with pytest.raises(DomainError,match='corrupt'): admit(env)

def test_grounded_checkpoint_delivers_exact_row_context_lineage(env):
    app,client,pid,_,_=env
    p=plan(env);src=document(env,p);approve(env,src);snap=freeze(env,p);rid=admit(env)['workflow_id']
    service=app.state.creation
    op=service.overview('demoowner',pid)['operations'][0];service.work('demoowner',pid,op['id'])
    run=service.overview('demoowner',pid)['workflows'][0]
    service.accept_direction('demoowner',pid,rid,DirectionAcceptance(expected_revision=run['revision'],preview_digest=run['preview_digest']))
    run=service.overview('demoowner',pid)['workflows'][0]
    service.authorize_production('demoowner',pid,rid,ProductionAuthorization(expected_revision=run['revision'],preview_digest=run['preview_digest'],ceiling=3,fixture_only=True,rights_confirmed=True),'grounded-fixture-production')
    op=next(i for i in service.overview('demoowner',pid)['operations'] if i['status']=='queued');service.work('demoowner',pid,op['id'])
    run=service.overview('demoowner',pid)['workflows'][0];cp=service.release_fixture('demoowner',pid,rid,run['revision'])
    evidence=client.get(f'/api/projects/{pid}/checkpoints/{cp["id"]}/row-evidence').json()
    assert len(evidence['rows'])==3 and {r['snapshot_id'] for r in evidence['rows']}=={snap['id']}
    assert all(r['chunks'][0]['source_digest']==src['digest'] for r in evidence['rows'])
    manifest=client.get(f'/api/projects/{pid}/checkpoints/{cp["id"]}/manifest').json()
    assert manifest['context']['context_digest']==snap['digest'] and manifest['row_evidence_available']

def test_insufficient_shared_row_budget_stops_before_provider_submission(env):
    app,_,pid,_,_=env
    p=plan(env,needs=[{'key':'policy','question':'What is the authorized return policy?'},{'key':'exceptions','question':'Which exceptions require escalation?'}],top_k=1,context_chars=2000)
    first=document(env,p);second=document(env,p,title='Escalation instructions fixture',need_keys=['exceptions'],text='Escalation policy: exceptions require an authorized reviewer. Do not approve exceptions automatically.')
    approve(env,first);approve(env,second);freeze(env,p);admit(env)
    item=app.state.creation.overview('demoowner',pid)['operations'][0]
    result=app.state.creation.work('demoowner',pid,item['id'])
    assert result['status']=='context_held' and not result['provider_called']
    assert app.state.creation.overview('demoowner',pid)['budgets'][0]['reserved']==0

def test_improvement_diagnosis_and_checks_bind_the_same_context_snapshot(env):
    app,client,pid,_,_=env
    cp=client.post(f'/api/projects/{pid}/fixture-checkpoint').json()
    body={'checkpoint_id':cp['id'],'rights_confirmed':True,'objective':'Improve the authored policy fixture with the reviewed source scope.'}
    assert client.post(f'/api/projects/{pid}/improvements',json=body).status_code==409
    p=plan(env);src=document(env,p);approve(env,src);snap=freeze(env,p)
    result=client.post(f'/api/projects/{pid}/improvements',json=body)
    assert result.status_code==201
    run=result.json();assert run['report']['context']['snapshot_id']==snap['id']
    freeze(env,p,sequence=1)
    assert client.post(f'/api/projects/{pid}/improvements/{run["id"]}/checks',json={'expected_revision':run['revision']}).status_code==409

def test_confirmations_cannot_be_coerced_or_omitted(env):
    _,client,pid,_,_=env
    p=plan(env)
    prefix=f'/api/projects/{pid}/context'
    for flag in [False,1,'true',None]:
        response=client.post(prefix+'/search-authorizations',json={'plan_id':p['id'],'ceiling':2,'allow_row_gaps':True,'fixture_only':flag})
        assert response.status_code==422

def response_data():
    return {'id':'resp-fixture','model':'explicit-test-model','status':'completed','usage':{'input_tokens':10,'output_tokens':20},'output':[
        {'type':'web_search_call','status':'completed','action':{'sources':[{'url':'https://example.gov/rule'}]}},
        {'type':'message','content':[{'type':'output_text','text':'A cited research note.','annotations':[{'type':'url_citation','url':'https://example.gov/rule','title':'Rule source','start_index':2,'end_index':7}]}]}]}

def adapter(data):
    seen={}
    class Client:
        def with_options(self,**options): seen['options']=options;return self
        @property
        def responses(self):return self
        def create(self,**request):seen['request']=request;return copy.deepcopy(data)
    return OpenAIWebSearch(Client(),qualified_model='explicit-test-model'),seen

def test_openai_adapter_contract_preserves_citations_and_only_sends_public_query():
    search,seen=adapter(response_data())
    result=search.search(SearchRequest('op-private-id','Public regulator source query',('example.gov',)))
    assert seen['options']['max_retries']==0
    body=seen['request']
    assert body['input']=='Public regulator source query' and body['store'] is False and body['max_tool_calls']==1
    assert 'op-private-id' not in str(body)
    assert body['tools'][0]['filters']=={'allowed_domains':['example.gov']}
    assert body['tools'][0]['external_web_access'] is True and body['tool_choice']=='required'
    assert result.note[result.citations[0]['start']:result.citations[0]['end']]=='cited'
    assert result.evidence_class=='provider_research_note_unverified'

@pytest.mark.parametrize('alteration',['unapproved_domain','private_ip','missing_citation','invalid_span','incomplete','second_call'])
def test_openai_adapter_rejects_ineligible_or_incomplete_receipts(alteration):
    data=response_data()
    if alteration=='unapproved_domain': data['output'][0]['action']['sources'][0]['url']='https://example.gov.evil.invalid/rule'
    elif alteration=='private_ip': data['output'][1]['content'][0]['annotations'][0]['url']='https://127.0.0.1/secret'
    elif alteration=='missing_citation': data['output'][1]['content'][0]['annotations']=[]
    elif alteration=='invalid_span': data['output'][1]['content'][0]['annotations'][0]['end_index']=999
    elif alteration=='incomplete': data['status']='incomplete'
    elif alteration=='second_call': data['output'].append(data['output'][0])
    search,_=adapter(data)
    with pytest.raises(ValueError):search.search(SearchRequest('op','Public regulator source query',('example.gov',)))
def test_facts_date_boundary_uses_explicit_timezone_without_allowing_future_facts(env):
    from datetime import datetime,timezone
    from pydantic import ValidationError
    from magnetron.context_contracts import PlanInput
    from magnetron.scope import DomainError
    app,client,pid,_,_=env
    service=app.state.creation.context
    service.clock=lambda:datetime(2026,11,7,20,0,tzinfo=timezone.utc)
    fields={'expected_sequence':0,'mode':'self_contained','rationale':'Authored test for a jurisdiction date boundary; no factual accuracy claim.','needs':[],'jurisdiction':'Explicit boundary test','as_of':'2026-11-08','max_age_hours':24}
    with pytest.raises(DomainError):service.save_plan('demoowner',pid,PlanInput(**fields,timezone='UTC'))
    accepted=service.save_plan('demoowner',pid,PlanInput(**fields,timezone='Asia/Kolkata'))
    assert accepted['payload']['timezone']=='Asia/Kolkata'
    fields.update(expected_sequence=1,as_of='2026-11-09')
    with pytest.raises(DomainError):service.save_plan('demoowner',pid,PlanInput(**fields,timezone='Asia/Kolkata'))
    with pytest.raises(ValidationError):PlanInput(**fields,timezone='Not/A_Zone')

