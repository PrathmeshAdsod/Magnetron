import base64
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import time
import pytest
from pydantic import ValidationError
from magnetron.context_contracts import SourceReview,RetrievalInput,FreezeContext
from magnetron.document_contracts import DocumentUpload,DocumentAction,DocumentTranscript
from magnetron.document_models import DocumentJob
from magnetron.document_policy import environment
from magnetron.document_worker import step
from magnetron.scope import DomainError
from magnetron.db import Membership,Principal
from test_context import env,plan,freeze
from document_fixtures import pdf,docx,scanned_pdf

PARSER=Path(__file__).resolve().parents[3]/'infra/local/documents/parse_document.py'
spec=importlib.util.spec_from_file_location('reviewed_doc_parser',PARSER);parser=importlib.util.module_from_spec(spec);spec.loader.exec_module(parser)


def upload(env,p,raw=None,kind='text',name='policy.txt'):
    app,_,pid,_,_=env
    return app.state.documents.queue('demoowner',pid,DocumentUpload(plan_id=p['id'],title='Authored binary document',need_keys=['policy'],jurisdiction='Fictional company policy',effective_from='2026-01-01',rights_confirmed=True,filename=name,format=kind,data_base64=base64.b64encode(raw or b'Harbor return policy permits returns within 30 days. No cash refunds.').decode()))


class FixtureParser:
    def run(self,jid,cursor,files,media_kind):
        try:value={'ok':True,'document':parser.parse(files['document.bin'],media_kind)}
        except ValueError as error:value={'ok':False,'reason':str(error)}
        env=environment()
        return json.dumps(value).encode(),{'image_id':env['image_id'],'policy_digest':env['sandbox_policy_digest'],'reason':None,'fixture':True}


def test_binary_job_review_snapshot_retrieval_and_original_are_connected(env):
    app,client,pid,_,_=env;p=plan(env);job=upload(env,p)
    assert upload(env,p)['id']==job['id']
    with pytest.raises(DomainError):freeze(env,p)
    assert step(app.state.documents,'demoowner',pid,job['id'],FixtureParser())['state']=='review_ready'
    job=app.state.documents.get('demoowner',pid,job['id']);sid=job['source_id']
    assert client.get(f'/api/projects/{pid}/context/ingestions/{job["id"]}/original').content.startswith(b'Harbor')
    with pytest.raises(DomainError):app.state.context.review('demoowner',pid,sid,SourceReview(decision='approve',reason='This lacks an explicit original review acknowledgment.'))
    app.state.context.review('demoowner',pid,sid,SourceReview(decision='approve',reason='Original and exact normalized text checked; authored fixture only.',confirm_original_review=True))
    snap=freeze(env,p)
    pack=app.state.context.retrieve('demoowner',pid,RetrievalInput(snapshot_id=snap['id'],need_key='policy',query='cash refunds returns'))
    assert pack['chunks'] and pack['chunks'][0]['locator']['kind']=='text'
    assert not pack['automatic_web_call'] and pack['semantic_support']=='not_measured'


@pytest.mark.parametrize('kind,raw',[('text',b'bad'),('html',b'<script>hidden only, not evidence</script>'),('csv',b'one,two\nonlyone\n'),('jsonl',b'{"policy":"return", "policy":"cash"}\n'),('docx',b'PKbad'),('pdf',b'%PDF-bad')])
def test_bad_documents_are_not_silently_successful(kind,raw):
    with pytest.raises(Exception):parser.parse(raw,kind)


def test_docx_order_tables_unicode_and_unsupported_content():
    value=parser.parse(docx(),'docx')
    assert '—' in value['text'] and value['sections'][0]['kind']=='paragraph' and value['sections'][1]['kind']=='table_row'
    assert '30 days' in value['text'][value['sections'][1]['start']:value['sections'][1]['end']]
    with pytest.raises(ValueError):parser.parse(docx('<w:p><w:ins><w:r><w:t>Unreviewed insertion</w:t></w:r></w:ins></w:p>'),'docx')
    with pytest.raises(ValueError):parser.parse(docx('<w:p><w:r><w:rPr><w:vanish/></w:rPr><w:t>Hidden material exception.</w:t></w:r></w:p>'),'docx')
    with pytest.raises(ValueError):parser.xml('<!DOCTYPE x [<!ENTITY a "unsafe">]><x>&a;</x>'.encode('utf-16'))
    with pytest.raises(ValueError):parser.parse(docx(header='<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:r><w:t>Material exception</w:t></w:r></w:p></w:hdr>'),'docx')


def test_csv_jsonl_are_literal_rows_and_html_scripts_are_data_only():
    value=parser.parse(b'name,policy\nHarbor,"30 days, no cash"\n','csv')
    assert value['sections'][1]['row']==2 and '30 days, no cash' in value['text']
    value=parser.parse(b'{"days":30,"allow":false}\n{"days":20,"allow":true}\n','jsonl')
    assert 'false' in value['text'] and len(value['sections'])==2
    value=parser.parse(b'<p>Harbor allows returns within 30 days.</p><script>fetch("private")</script>','html')
    assert 'fetch' not in value['text'] and '30 days' in value['text']


def test_transcript_is_bound_to_missing_pages_and_cannot_replace_native_text(env):
    app,_,pid,_,_=env;p=plan(env);job=upload(env,p)
    document=parser.assemble([('Native policy: 30 day returns, no cash refunds.',{'id':'1','kind':'pdf_page','page':1}),('',{'id':'2','kind':'pdf_page','page':2})],[2])
    with app.state.sessions.begin() as s:
        saved=s.get(DocumentJob,job['id']);saved.state='needs_transcript';saved.data={**saved.data,'document':document,'format':'pdf'}
    body=dict(expected_revision=job['revision'],original_digest=job['original_digest'],pages=[{'page':2,'text':'Owner transcript: exceptions require written approval.'}],method='owner_transcription',provenance='Authored page-two transcription fixture, visually reviewed for the test.',confirm_original_review=True)
    with pytest.raises(DomainError):app.state.documents.transcript('demoowner',pid,job['id'],DocumentTranscript(**{**body,'original_digest':'0'*64}))
    with pytest.raises(DomainError):app.state.documents.transcript('demoowner',pid,job['id'],DocumentTranscript(**{**body,'pages':[{'page':1,'text':'Rewrite native source text without authority.'}]}))
    result=app.state.documents.transcript('demoowner',pid,job['id'],DocumentTranscript(**body))
    assert result['state']=='review_ready'
    source=app.state.context.source('demoowner',pid,result['source_id'])
    assert source['text'].startswith('Native policy') and source['attributes']['transcript']['qualification']=='owner_assertion_not_ocr_accuracy'
    with pytest.raises(ValidationError):DocumentTranscript(**{**body,'pages':[{'page':2,'disposition':'blank','text':'Invent a blank page summary.'}]})


def test_cancel_expiry_finite_attempts_late_output_and_project_scope(env):
    app,client,pid,_,_=env;p=plan(env);job=upload(env,p)
    def late(jid,cursor,files,media_kind):
        current=app.state.documents.get('demoowner',pid,jid)
        app.state.documents.control('demoowner',pid,jid,DocumentAction(expected_revision=current['revision']),'cancel')
        return FixtureParser().run(jid,cursor,files,media_kind)
    class Late:
        run=staticmethod(late)
    result=step(app.state.documents,'demoowner',pid,job['id'],Late())
    assert result['state']=='canceled' and result['source_id'] is None
    hidden=client.post('/api/projects',json={'title':'Other isolated project','goal':'A separate local context scope must not retrieve these private originals.','mode':'create'}).json()['id']
    assert client.get(f'/api/projects/{hidden}/context/ingestions/{job["id"]}/original').status_code==404
    with app.state.sessions.begin() as s:
        saved=s.get(DocumentJob,job['id']);saved.state='running';saved.data={**saved.data,'lease_until':time.time()+90,'attempts':1}
    with pytest.raises(DomainError):app.state.documents.control('demoowner',pid,job['id'],DocumentAction(expected_revision=result['revision']),'recover')
    with app.state.sessions.begin() as s:
        saved=s.get(DocumentJob,job['id']);saved.data={**saved.data,'lease_until':0}
    recovered=app.state.documents.control('demoowner',pid,job['id'],DocumentAction(expected_revision=result['revision']),'recover')
    assert recovered['state']=='queued'
    with app.state.sessions.begin() as s:
        saved=s.get(DocumentJob,job['id']);saved.state='held';saved.data={**saved.data,'attempts':2}
    with pytest.raises(DomainError,match='ceiling'):app.state.documents.control('demoowner',pid,job['id'],DocumentAction(expected_revision=recovered['revision']),'recover')


def test_original_corruption_and_reviewer_demotion_invalidate_frozen_retrieval(env):
    app,_,pid,_,_=env;p=plan(env);job=upload(env,p)
    result=step(app.state.documents,'demoowner',pid,job['id'],FixtureParser())
    app.state.context.review('demoowner',pid,result['source_id'],SourceReview(decision='approve',reason='Authored original reviewed before exact source freeze.',confirm_original_review=True))
    snap=freeze(env,p)
    with app.state.sessions.begin() as s:s.get(Membership,(pid,'demoowner')).role='editor'
    with app.state.sessions() as s:
        app.state.context.scope(s,'demoowner',pid)
        assert not app.state.context.readiness(s,pid,snap['id'])[0]
    with app.state.sessions.begin() as s:
        s.get(Membership,(pid,'demoowner')).role='owner';saved=s.get(DocumentJob,job['id']);ref=saved.data['original']
    app.state.artifacts.path(pid,ref['key']).write_bytes(b'corrupt original')
    with app.state.sessions() as s:
        app.state.context.scope(s,'demoowner',pid)
        ready,reason=app.state.context.readiness(s,pid,snap['id'])
        assert not ready and 'Original source bytes' in reason


def test_new_authorized_owner_does_not_inherit_a_revoked_requesters_admission(env):
    app,_,pid,_,_=env;p=plan(env);job=upload(env,p)
    with app.state.sessions.begin() as s:
        saved=s.get(DocumentJob,job['id']);body={k:v for k,v in saved.data.items() if k in DocumentUpload.model_fields}
        raw=app.state.artifacts.read_bytes(pid,saved.data['original']['key'],saved.data['original']['digest'])
        body.update(plan_id=p['id'],data_base64=base64.b64encode(raw).decode())
        s.add(Principal(id='replacement-owner',account_id='demoaccount',issuer='local-fixture',subject='replacement-owner'));s.flush()
        s.add(Membership(project_id=pid,principal_id='replacement-owner',role='owner'));s.get(Membership,(pid,'demoowner')).role='editor'
    renewed=app.state.documents.queue('replacement-owner',pid,DocumentUpload(**body))
    assert renewed['id']!=job['id']
    assert app.state.documents.queue('replacement-owner',pid,DocumentUpload(**body))['id']==renewed['id']
    with pytest.raises(DomainError):step(app.state.documents,'replacement-owner',pid,job['id'],FixtureParser())


@pytest.mark.skipif(os.getenv('MAGNETRON_TEST_SANDBOX')!='1',reason='Explicit local container test opt-in absent')
@pytest.mark.parametrize('kind,raw,expected',[('pdf',pdf(['Harbor policy: returns within 30 days. No cash refunds.','Exceptions require written owner approval.']),'review_ready'),('pdf',pdf(['Native policy: returns within 30 days.','']),'needs_transcript'),('pdf',scanned_pdf(),'needs_transcript'),('docx',docx(),'review_ready'),('csv',b'company,days\nHarbor,30\n','review_ready')])
def test_actual_networkless_document_container(env,kind,raw,expected):
    from magnetron.document_sandbox import DocumentSandbox
    app,_,pid,_,_=env;p=plan(env);job=upload(env,p,raw,kind,'source.'+kind)
    result=step(app.state.documents,'demoowner',pid,job['id'],DocumentSandbox())
    assert result['state']==expected,result
    assert result['receipt']['confinement']['NetworkMode']=='none' and result['receipt']['image_id']==environment()['image_id']
