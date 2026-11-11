from types import SimpleNamespace
import pytest
from pydantic import ValidationError
from magnetron.artifacts import canonical,digest
from magnetron.retrieval import make_index,rank,select_chunks,chunk_document
from magnetron.context_contracts import RetrievalInput,SourceReview,PlanInput
from magnetron.scope import DomainError
from test_context import env,plan,document,approve,freeze


def test_versioned_index_aliases_numbers_unicode_and_exact_page_offsets(env):
    app,_,pid,_,_=env;p=plan(env,retrieval_aliases=[['reimbursement','refund']])
    one=document(env,p,text='Harbor refund policy: order AB1234 permits a refund within 30 days. Cash reimbursement is prohibited. नागपूर policy scope is fictional.')
    other=document(env,p,title='Different material policy',text='Harbor office seating policy: desks must remain clear and quiet hours begin at 18. This does not establish refund rules.')
    approve(env,one);approve(env,other);snap=freeze(env,p)
    result=app.state.context.retrieve('demoowner',pid,RetrievalInput(snapshot_id=snap['id'],need_key='policy',query='AB1234 reimbursement'))
    assert result['chunks'][0]['source_id']==one['id'] and result['retriever']=='bounded-hybrid-lexical-v2'
    assert len(canonical(result['chunks']).decode())==result['serialized_chunk_chars']<=result['budget_chars']
    original=app.state.context.source('demoowner',pid,one['id'])['text']
    for chunk in result['chunks']:
        if chunk['source_id']==one['id']:assert original[chunk['start']:chunk['end']]==chunk['text']
    app.state.context.review('demoowner',pid,one['id'],SourceReview(decision='revoke',reason='Authored source revocation must invalidate its index.'))
    with pytest.raises(DomainError):app.state.context.retrieve('demoowner',pid,RetrievalInput(snapshot_id=snap['id'],need_key='policy',query='AB1234 reimbursement'))


def test_shared_budget_serves_each_need_before_filling_one_source(env):
    app,_,pid,_,_=env;p=plan(env,needs=[{'key':'policy','question':'Which returns are permitted?'},{'key':'exceptions','question':'Which exceptions require approval?'}],top_k=2,context_chars=4000)
    for key,text in [('policy','Return policy: allow returns within 30 days. '*30),('exceptions','Written approval is mandatory for every exception. '*30)]:
        source=document(env,p,need_keys=[key],text=text);approve(env,source)
    snap=freeze(env,p)
    with app.state.sessions() as s:
        app.state.context.scope(s,'demoowner',pid)
        pack=app.state.context.retrieve_many_in(s,pid,snap['id'],[('policy','return policy'),('exceptions','written approval')])
    assert not pack['gaps'] and len(pack['chunks'])==2 and pack['serialized_chars']<=pack['budget_chars']


def test_no_fuzzy_prose_entailment_or_cross_need_candidates():
    text='This document concerns an unrelated supply chain and contains no required regulatory fact.'
    source=SimpleNamespace(id='s1',title='Authored unrelated source',digest='a'*64,kind='private_document',attributes={'need_keys':['policy']})
    index=make_index([(source,{'chunks':chunk_document(text),'citations':[]})],{'aliases':[]})
    assert rank(index,'other','supply chain')==[]
    assert rank(index,'policy','zebras volcanoes')==[]
    assert not select_chunks(rank(index,'policy','supply chain'),2,20)
    with pytest.raises(ValidationError):PlanInput(expected_sequence=0,mode='self_contained',rationale='Authored bounded context without any external needs.',needs=[],jurisdiction='Fictional',as_of='2026-11-07',max_age_hours=24,retrieval_aliases=[['onlyone']])


def test_shared_chunk_keeps_each_need_assignment_without_duplicate_context(env):
    app,_,pid,_,_=env;p=plan(env,needs=[{'key':'policy','question':'Which returns are permitted?'},{'key':'exceptions','question':'Which exceptions require approval?'}],top_k=1,context_chars=4000)
    source=document(env,p,need_keys=['policy','exceptions'],text='Authored return policy permits thirty days; exceptions require written approval.')
    approve(env,source);snap=freeze(env,p)
    with app.state.sessions() as s:
        app.state.context.scope(s,'demoowner',pid)
        pack=app.state.context.retrieve_many_in(s,pid,snap['id'],[('policy','return policy'),('exceptions','written approval')])
    assert not pack['gaps'] and len(pack['chunks'])==1
    assert pack['need_chunk_ids']['policy']==pack['need_chunk_ids']['exceptions']==[pack['chunks'][0]['chunk_id']]
    assert pack['serialized_chars']==len(canonical(pack['chunks']).decode())<=4000
