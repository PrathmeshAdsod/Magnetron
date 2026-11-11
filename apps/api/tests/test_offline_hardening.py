"""Authored regressions for exact numeric checks and scoped source evidence."""
import os
import pytest
from magnetron.advanced.common import WorkRecord
from magnetron.advanced.registry import construct
from magnetron.context_contracts import PlanInput,DocumentInput,SourceReview,FreezeContext
from magnetron.scope import DomainError
from magnetron.semantic_evidence import evidence_subject
from magnetron.verifier_engine import evaluate
from magnetron.workbench_contracts import ImportDataset,GroundingReview
from test_execution import setup
from test_verifiers import definition
from test_documents import parser
from document_fixtures import docx


def sum_rule():
    return definition(rules=[{'key':'exact_total','description':'Declared line amounts must agree without hidden float rounding.','op':'sum_equals','path':['input','lines'],'field':['amount'],'other_path':['target','total']}])


def test_integer_sum_cannot_round_away_a_substantive_error():
    program=sum_rule();amount=2**53
    sample={'input':{'lines':[{'amount':amount},{'amount':1}]},'target':{'total':amount}}
    assert evaluate(program,sample)['gate']=='fail'
    sample['target']['total']=amount+1
    assert evaluate(program,sample)['gate']=='pass'


def test_exact_sums_preserve_huge_integers_and_require_explicit_float_tolerance():
    huge=10**400;program=sum_rule()
    sample={'input':{'lines':[{'amount':huge},{'amount':1},{'amount':-huge}]},'target':{'total':1}}
    assert evaluate(program,sample)['gate']=='pass'
    mixed={'input':{'lines':[{'amount':2**53},{'amount':0.25}]},'target':{'total':2**53}}
    assert evaluate(program,mixed)['gate']=='fail'
    decimal={'input':{'lines':[{'amount':0.1},{'amount':0.2}]},'target':{'total':0.3}}
    assert evaluate(program,decimal)['gate']=='fail'
    tolerant=definition(rules=[{**program.rules[0].model_dump(mode='json'),'tolerance':1e-12}])
    assert evaluate(tolerant,decimal)['gate']=='pass'
    numeric=definition(rules=[{'key':'large_range','description':'Finite large integers remain exact numbers.','op':'range','path':['target','value'],'expected':[huge,huge+1]}])
    assert evaluate(numeric,{'target':{'value':huge}})['gate']=='pass'


def test_raw_json_api_and_exact_definition_keep_large_integer_literals(setup):
    import json
    from magnetron.artifacts import canonical
    app,client,_,pid=setup;large=2**53
    program=definition(rules=[*sum_rule().model_dump(mode='json')['rules'],{'key':'large_literal','description':'Do not round the declared integer literal in owner review.','op':'equals','path':['target','total'],'expected':large+1}])
    valid={'input':{'lines':[{'amount':large},{'amount':1}]},'target':{'total':large+1}}
    invalid={**valid,'target':{'total':large}}
    packet={'definition':program.model_dump(mode='json'),'calibration':[{'name':'exact integer total','sample':valid,'expected_gate':'pass','rationale':'The full integer total is present.'},{'name':'rounded wrong total','sample':invalid,'expected_gate':'fail','rationale':'One integer unit must never disappear.'},{'name':'missing evidence','sample':{},'expected_gate':'hold','rationale':'Missing evidence cannot pass.'}],'rights_confirmed':True}
    result=client.post(f'/api/projects/{pid}/verifiers',content=json.dumps(packet),headers={'Content-Type':'application/json'})
    assert result.status_code==201,result.text
    item=result.json();assert item['calibration']['contract_pass']
    assert item['definition_json']==canonical(program.model_dump(mode='json')).decode()
    assert str(large+1) in item['definition_json']
    for sample,gate in [(valid,'pass'),(invalid,'fail')]:
        result=client.post(f'/api/projects/{pid}/verifiers/{item["id"]}/probe',content=json.dumps({'sample':sample}),headers={'Content-Type':'application/json'})
        assert result.status_code==200 and result.json()['gate']==gate


@pytest.mark.parametrize('wrapper',['sdt','customXml'])
def test_table_cell_wrappers_cannot_silently_drop_material_text(wrapper):
    contents='<w:p><w:r><w:t>Material exception: cash refunds require written approval.</w:t></w:r></w:p>'
    if wrapper=='sdt':contents='<w:sdtContent>'+contents+'</w:sdtContent>'
    nested='<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Reviewed ordinary cell content.</w:t></w:r></w:p><w:'+wrapper+'>'+contents+'</w:'+wrapper+'></w:tc></w:tr></w:tbl>'
    with pytest.raises(ValueError):parser.parse(docx(nested),'docx')


def test_supported_inline_wrapper_retains_its_entire_text():
    inline='<w:p><w:sdt><w:sdtContent><w:r><w:t>Reviewed inline exception requires approval.</w:t></w:r></w:sdtContent></w:sdt></w:p>'
    assert 'Reviewed inline exception requires approval.' in parser.parse(docx(inline),'docx')['text']


@pytest.mark.parametrize('unsupported',['sym','oMath'])
def test_nontextual_word_symbols_or_equations_need_a_reviewed_text_copy(unsupported):
    extra='<w:p><w:r><w:'+unsupported+'/></w:r></w:p>'
    with pytest.raises(ValueError):parser.parse(docx(extra),'docx')


def multi_need(app,pid):
    context=app.state.context
    p=context.save_plan('demoowner',pid,PlanInput(expected_sequence=0,mode='grounded',rationale='Keep each fictional claim linked to only its reviewed information need.',needs=[{'key':'returns','question':'What is the fictional return deadline?'},{'key':'approvals','question':'Who can approve the fictional exception?'}],jurisdiction='Fictional A',as_of='2026-11-07',max_age_hours=24,top_k=2,context_chars=4000))
    sources={}
    for key,text in [('returns','Fictional return deadline is thirty days after purchase.'),('approvals','Fictional exception approval requires the named supervisor signature.')]:
        source=context.add_document('demoowner',pid,DocumentInput(plan_id=p['id'],title='Authored '+key+' source',text=text,need_keys=[key],jurisdiction='Fictional A',effective_from='2026-01-01',rights_confirmed=True))
        context.review('demoowner',pid,source['id'],SourceReview(decision='approve',reason='Owner reviewed the explicitly fictional need-scoped source.'))
        sources[key]=source
    snap=context.freeze('demoowner',pid,FreezeContext(plan_id=p['id'],expected_snapshot_sequence=0))
    row=construct('L1',44,pid,'development',app.state.artifacts)
    row=WorkRecord.model_validate({**row.model_dump(mode='json'),'origin':'owner_supplied','reference_class':'owner_annotation','evidence_needs':[{'key':'returns','query':'fictional return deadline thirty days','claim':'The fictional deadline is thirty days.'},{'key':'approvals','query':'exception approval supervisor signature','claim':'The fictional supervisor must sign exceptions.'}]})
    cp=app.state.workbench.import_dataset('demoowner',pid,ImportDataset(records=(row,),origin='owner_supplied',rights_confirmed=True))
    pack=app.state.workbench.input_program('demoowner',pid,cp['id'],row.id)['context']
    chunks={key:next(c for c in pack['chunks'] if c['source_id']==src['id']) for key,src in sources.items()}
    return row,cp,snap,sources,chunks


def annotation(row,cp,snap,source,chunk,key):
    return GroundingReview(checkpoint_id=cp['id'],row_id=row.id,record_digest=row.fingerprint,snapshot_id=snap['id'],need_key=key,source_id=source['id'],source_digest=source['digest'],chunk_id=chunk['chunk_id'],exact_quote=chunk['text'],relation='supports',rationale='Authored owner assertion for one precise information need only.',confirm_owner_annotation=True)


def test_annotation_cannot_use_another_needs_chunk_from_the_shared_pack(setup):
    app,_,_,pid=setup;row,cp,snap,sources,chunks=multi_need(app,pid)
    wrong=annotation(row,cp,snap,sources['returns'],chunks['returns'],'approvals')
    with pytest.raises(DomainError,match='information need'):app.state.workbench.source_review('demoowner',pid,wrong)
    for key in ['returns','approvals']:
        app.state.workbench.source_review('demoowner',pid,annotation(row,cp,snap,sources[key],chunks[key],key))
    checks=app.state.workbench.records('demoowner',pid,cp['id'])['records'][0]['assessment']['checks']
    assert {c['key']:c['outcome'] for c in checks if c['key'].startswith('source_')}=={'source_returns':'pass','source_approvals':'pass'}


def test_reassessment_does_not_inherit_a_historical_cross_need_annotation(setup):
    app,_,_,pid=setup;row,cp,snap,sources,chunks=multi_need(app,pid)
    wrong=annotation(row,cp,snap,sources['returns'],chunks['returns'],'approvals')
    payload={**wrong.model_dump(mode='json'),'claim_subject_digest':evidence_subject(row),'owner_id':'demoowner','evidence_status':'owner_assertion_not_independent_qualification'}
    with app.state.sessions.begin() as s:
        app.state.context.scope(s,'demoowner',pid,True)
        app.state.workbench._event(s,pid,'SemanticSourceAnnotation',payload,row.id)
    checks=app.state.workbench.records('demoowner',pid,cp['id'])['records'][0]['assessment']['checks']
    assert next(c for c in checks if c['key']=='source_approvals')['outcome']=='unknown'


def test_parser_drift_invalidates_existing_reviewed_binary_sources(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from magnetron.api import create_app
    from magnetron.document_policy import environment
    import magnetron.document_policy as policy
    from test_context import plan,freeze
    from test_documents import upload,FixtureParser,step
    app=create_app(f'sqlite:///{tmp_path / "source-drift.db"}',tmp_path/'artifacts',True)
    with TestClient(app) as client:
        pid=client.post('/api/projects',json={'title':'Parser drift fixture','goal':'Preserve current parser approval without inheriting old extraction.','mode':'create'}).json()['id']
        env=(app,client,pid,None,None);p=plan(env);job=upload(env,p)
        job=step(app.state.documents,'demoowner',pid,job['id'],FixtureParser())
        app.state.context.review('demoowner',pid,job['source_id'],SourceReview(decision='approve',reason='Original and extraction inspected for current local parser.',confirm_original_review=True))
        snap=freeze(env,p);current=environment();assert current is not None
        monkeypatch.setattr(policy,'environment',lambda:{**current,'parser_digest':'0'*64})
        with app.state.sessions() as s:
            app.state.context.scope(s,'demoowner',pid)
            ready,reason=app.state.context.readiness(s,pid,snap['id'])
            assert not ready and 're-ingest' in reason


@pytest.mark.skipif(os.getenv('MAGNETRON_TEST_SANDBOX')!='1',reason='Explicit local document container opt-in absent')
def test_actual_container_rejects_omitted_nested_docx_text():
    import json
    from magnetron.document_sandbox import DocumentSandbox
    from magnetron.local_sandbox import host_lock
    nested='<w:tbl><w:tr><w:tc><w:sdt><w:sdtContent><w:p><w:r><w:t>Material hidden exception requires written approval.</w:t></w:r></w:p></w:sdtContent></w:sdt></w:tc></w:tr></w:tbl>'
    with host_lock():
        raw,receipt=DocumentSandbox().run('hardeningdocx',0,{'document.bin':docx(nested)},media_kind='docx')
    result=json.loads(raw)
    assert result['ok'] is False and 'omitted' in result['reason']
    assert receipt['exit_code']==0 and receipt['confinement']['NetworkMode']=='none'
