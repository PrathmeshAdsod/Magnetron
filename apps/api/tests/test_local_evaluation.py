import base64
from copy import deepcopy
import json
import os
from pathlib import Path
import time
from uuid import uuid4
import pytest
from pydantic import ValidationError
from magnetron.advanced.common import WorkRecord
from magnetron.artifacts import canonical,digest
from magnetron.db import Membership,Principal
from magnetron.execution_contracts import FixtureConsent
from magnetron.local_eval_contracts import EvaluationRequest,EvaluationAction,MediaReview
from magnetron.local_eval_examples import build,examples
from magnetron.local_eval_models import LocalEvaluation
from magnetron.local_eval_programs import CodeProgram,program,oracle,cases,PY_CURSOR,JS_CURSOR
from magnetron.local_eval_worker import step
from magnetron.local_sandbox import Sandbox,host_lock,ROOT
from magnetron.scope import DomainError
from magnetron.speech_metrics import transcript_metrics,alignment,speaker_time_metrics
from test_execution import setup,self_contained


@pytest.fixture
def sandbox():
    if os.getenv('MAGNETRON_TEST_SANDBOX')!='1': pytest.skip('Explicit local container test opt-in absent; no live fallback')
    return Sandbox()


def prepare(setup,family='Agents & Computer Use'):
    app,client,_,_=setup
    pid=client.post('/api/projects',json={'title':'Local evaluation fixture','goal':'Test bounded isolated execution and explicit media evidence limits.','mode':'improve','family':family}).json()['id']
    self_contained(app.state.creation,'demoowner',pid)
    service=app.state.workbench.local_evaluation
    cp=examples(service,'demoowner',pid)
    rows=app.state.workbench.records('demoowner',pid,cp['id'])['records']
    return app,client,pid,service,cp,rows


def enqueue(service,pid,cp,row):
    r=row['record']
    return service.queue('demoowner',pid,EvaluationRequest(checkpoint_id=cp['id'],row_id=r['id'],record_digest=WorkRecord.model_validate(r).fingerprint,rights_confirmed=True))


def drain(service,pid,job,sandbox):
    for _ in range(4):
        job=step(service,'demoowner',pid,job['id'],sandbox)
        if job['state']!='queued': return job
    pytest.fail('Finite local job did not terminate')


def test_reference_metrics_preserve_critical_negation_numbers_and_empty_reference():
    m=transcript_metrics('Do not pay 50 dollars','Do pay 500 dollars',['not','50'])
    assert m['word']=={'reference_units':5,'substitutions':1,'deletions':1,'insertions':0,'error_rate':.4,'empty_reference':False}
    assert all(not a['hypothesis_contains'] for a in m['critical_anchors'])
    assert transcript_metrics('', 'extra words')['word']['error_rate'] is None
    assert alignment(['one'],['two','three','four'])['error_rate']==3
    assert transcript_metrics('café','CAFE')['word']['error_rate']==1
    assert transcript_metrics('CAFÉ','cafe\u0301')['word']['error_rate']==0


def test_overlap_speaker_time_metrics_map_labels_and_expose_miss_false_alarm_and_unknown():
    segment=lambda start,end,speaker:{'start_ms':start,'end_ms':end,'speaker':speaker}
    reference=[segment(0,1000,'a'),segment(500,1500,'b')]
    renamed=[segment(0,1000,'y'),segment(500,1500,'x')]
    assert speaker_time_metrics(reference,renamed,2000)['error_rate']==0
    result=speaker_time_metrics(reference,[segment(0,2000,'x')],2000)
    assert result['missed_speaker_ms']==500 and result['false_alarm_speaker_ms']==500 and result['confused_speaker_ms']==500
    assert result['reference_speaker_ms']==2000 and result['error_rate']==.75
    assert speaker_time_metrics([segment(0,100,'unknown')],[],1000)['status']=='unknown_reference_attribution'
    with pytest.raises(ValueError):speaker_time_metrics([segment(0,3000,'a')],[],1000)


@pytest.mark.parametrize('path',['../main.py','/main.py','a/b.py','main.py.exe','__init__.py','Main.py'])
def test_customer_source_cannot_select_paths_or_tools(path):
    with pytest.raises(ValidationError): CodeProgram(kind='code',contract='transaction-ledger-v1',language='python',files={'main.py':'pass',path:'pass'})


def test_candidates_and_published_reference_do_not_leak_through_input_boundary(tmp_path):
    from magnetron.artifacts import LocalArtifacts
    store=LocalArtifacts(tmp_path)
    rows=build('Audio & Speech','projecta',store)
    for row in rows:
        assert 'transcript' not in row.inputs['provenance']
        assert row.reference['transcript'] not in canonical(row.learner()).decode()
        assert row.reference_class=='published_reference'
    assert rows[0].artifacts['speech'].rights_basis.id=='public-speech'


def test_api_queues_only_with_exact_visible_record_and_never_executes(setup):
    app,client,pid,service,cp,rows=prepare(setup)
    job=enqueue(service,pid,cp,rows[0])
    assert job['state']=='queued' and job['progress']['attempts']==0
    assert enqueue(service,pid,cp,rows[0])['id']==job['id']
    assert client.post(f'/api/projects/{pid}/local-evaluations/{job["id"]}/step',json={}).status_code==404
    with pytest.raises(DomainError): service.queue('demoowner',pid,EvaluationRequest(checkpoint_id=cp['id'],row_id=rows[0]['record']['id'],record_digest='f'*64,rights_confirmed=True))
    other=client.post('/api/projects',json={'title':'Other local project','goal':'No cross project evidence access or container execution.','mode':'improve','family':'Agents & Computer Use'}).json()['id']
    assert client.get(f'/api/projects/{other}/local-evaluations/{job["id"]}').status_code==404
    with app.state.sessions.begin() as session: session.get(Membership,(pid,'demoowner')).role='editor'
    with pytest.raises(DomainError): service.get('demoowner',pid,job['id'])


def test_cancel_recovery_and_failed_environment_do_not_pass(setup):
    app,_,pid,service,cp,rows=prepare(setup)
    job=enqueue(service,pid,cp,rows[0])
    class Broken:
        def run(self,*a,**kw): raise RuntimeError('No engine')
    held=step(service,'demoowner',pid,job['id'],Broken())
    assert held['state']=='held' and held['result']['checks'][0]['outcome']=='error'
    job=enqueue(service,pid,cp,rows[1])
    with app.state.sessions.begin() as session:
        saved=session.get(LocalEvaluation,job['id']); saved.state='running'
        saved.job={**saved.job,'lease_token':'old','lease_until':time.time()+100,'attempts':1}
    with pytest.raises(DomainError): service.action('demoowner',pid,job['id'],EvaluationAction(expected_revision=1),'recover')
    with app.state.sessions.begin() as session:
        saved=session.get(LocalEvaluation,job['id']);saved.job={**saved.job,'lease_until':0}
    recovered=service.action('demoowner',pid,job['id'],EvaluationAction(expected_revision=1),'recover')
    assert recovered['state']=='queued'
    canceled=service.action('demoowner',pid,job['id'],EvaluationAction(expected_revision=recovered['revision']),'cancel')
    assert canceled['state']=='canceled'
    with pytest.raises(DomainError): step(service,'demoowner',pid,job['id'],Broken())


def test_two_process_host_capacity_is_explicit():
    with host_lock():
        with pytest.raises(OSError):
            with host_lock(): pass


def test_real_python_multifile_and_javascript_behavior_with_external_grader(setup,sandbox):
    app,_,pid,service,cp,rows=prepare(setup)
    for row in rows:
        result=drain(service,pid,enqueue(service,pid,cp,row),sandbox)
        assert result['state']=='completed' and result['result']['checks'][0]['outcome']=='pass',result
        assert result['progress']['cursor']==result['progress']['total']
        assert all(c['receipt']['confinement']['NetworkMode']=='none' for c in result['result']['cases'])
    checked=app.state.workbench.records('demoowner',pid,cp['id'])['records']
    assert all(r['assessment']['gate']=='pass' for r in checked)


@pytest.mark.parametrize('source,reason',[
    ("while True: pass",'time_limit'),
    ("import sys\nwhile True: sys.stdout.write('x'*8192);sys.stdout.flush()",'output_limit'),
    ("a=bytearray(900000000);print(len(a))",'memory_limit'),
])
def test_real_container_enforces_resource_bounds(sandbox,source,reason):
    output,receipt=sandbox.run(uuid4().hex,0,{'main.py':source.encode()},language='python')
    assert receipt['reason']==reason,receipt
    assert len(output)<=65536


def test_real_container_cannot_reach_network_host_or_write_input(sandbox):
    source="""import json,os,socket,subprocess
v={}
for name,path in [('input','/input/new.txt'),('root','/etc/blocked')]:
 try: open(path,'w').write('x');v[name]=False
 except OSError:v[name]=True
try: socket.create_connection(('1.1.1.1',443),timeout=.2);v['network']=False
except OSError:v['network']=True
v['host']=not os.path.exists('/var/run/docker.sock') and not os.path.exists('/input/grader.py')
v['uid']=os.getuid();v['nnp']='NoNewPrivs:\\t1' in open('/proc/self/status').read()
v['caps']='CapEff:\\t0000000000000000' in open('/proc/self/status').read()
print(json.dumps(v))
"""
    output,receipt=sandbox.run(uuid4().hex,0,{'main.py':source.encode()},language='python')
    assert receipt['reason'] is None,receipt
    assert json.loads(output)=={'input':True,'root':True,'network':True,'host':True,'uid':65534,'nnp':True,'caps':True}
    assert receipt['confinement']['PidsLimit']==48


def test_candidate_claiming_pass_cannot_replace_host_oracle(setup,sandbox):
    app,_,pid,service,cp,rows=prepare(setup)
    original=WorkRecord.model_validate(rows[0]['record'])
    changed=original.model_dump(mode='json');changed['id']='dishonest'
    changed['inputs']['local_evaluation']['files']={'main.py':'print(\'{"pass":true,"qualified":true}\')'}
    row=WorkRecord.model_validate(changed)
    context=None
    with app.state.sessions() as session: context=app.state.workbench._context(session,pid)
    child=app.state.workbench._import('demoowner',pid,[row],cp['id'],context,'authored_fixture')
    job=service.queue('demoowner',pid,EvaluationRequest(checkpoint_id=child['id'],row_id=row.id,record_digest=row.fingerprint,rights_confirmed=True))
    result=drain(service,pid,job,sandbox)
    assert result['result']['checks'][0]['outcome']=='fail'
    assert not result['result']['capability_qualified']


@pytest.mark.parametrize('family',['Audio & Speech','Images','Video'])
def test_real_natural_media_decode_preserves_source_and_holds_content(setup,sandbox,family):
    app,client,pid,service,cp,rows=prepare(setup,family)
    result=drain(service,pid,enqueue(service,pid,cp,rows[0]),sandbox)
    assert result['state']=='completed' and result['result']['outcome']=='pass',result
    inspection=result['result']['inspection']
    assert inspection['semantic_understanding']=='not_established'
    assert client.get(f'/api/projects/{pid}/local-evaluations/{result["id"]}/preview').status_code==200
    checked=app.state.workbench.records('demoowner',pid,cp['id'])['records'][0]
    assert checked['assessment']['gate'] in {'hold','fail'}
    assert any(c['key']=='qualified_content_support' and c['outcome']=='unknown' for c in checked['assessment']['checks'])
    if family=='Audio & Speech': assert result['result']['transcript_metrics']['word']['substitutions']==1
    if family=='Images':
        from PIL import Image
        import io
        raw,_=service.derivative('demoowner',pid,result['id'])
        with Image.open(io.BytesIO(raw)) as image: assert not image.getexif() and 'comment' not in image.info


def test_independent_reviews_disagreement_replacement_and_revocation(setup,sandbox):
    app,_,pid,service,cp,rows=prepare(setup,'Audio & Speech')
    job=drain(service,pid,enqueue(service,pid,cp,rows[1]),sandbox)
    with app.state.sessions.begin() as session:
        session.add(Principal(id='listener',account_id='demoaccount',issuer='fixture',subject='listener'));session.flush()
        session.add(Membership(project_id=pid,principal_id='listener',role='reviewer'))
    body={'result_digest':job['result_digest'],'observations':[{'criterion':c,'outcome':'pass','start_ms':0,'end_ms':100,'note':'Authored review fixture, not an actual calibrated listener.'} for c in job['result']['criteria']],
        'transcript':'Authored review fixture transcript','viewed_original_in_full':True,'acknowledge_unqualified_review':True}
    one=service.review('demoowner',pid,job['id'],MediaReview.model_validate(body))
    assert one['reviews']['reviewer_count']==1 and all(c['outcome']=='unknown' for c in one['reviews']['checks'])
    assert service.source('listener',pid,job['id'])[1]=='audio/flac'
    # Same person submitting again cannot become a second independent reviewer.
    assert service.review('demoowner',pid,job['id'],MediaReview.model_validate(body))['reviews']['reviewer_count']==1
    dissent=deepcopy(body);dissent['observations'][0]['outcome']='fail'
    two=service.review('listener',pid,job['id'],MediaReview.model_validate(dissent))
    assert two['reviews']['disagreement'] and two['reviews']['checks'][0]['outcome']=='unknown'
    agreed=service.review('listener',pid,job['id'],MediaReview.model_validate(body))
    assert all(c['outcome']=='pass' for c in agreed['reviews']['checks'])
    row=WorkRecord.model_validate(rows[1]['record'])
    assert any(c['key']=='qualified_content_support' and c['outcome']=='unknown' for c in service.assess('demoowner',pid,row))
    invalid=deepcopy(body);invalid['observations'][0]['end_ms']=30_000
    with pytest.raises(DomainError): service.review('listener',pid,job['id'],MediaReview.model_validate(invalid))
    with app.state.sessions.begin() as session: session.get(Membership,(pid,'listener')).role='viewer'
    assert service.get('demoowner',pid,job['id'])['reviews']['reviewer_count']==1
    with pytest.raises(DomainError): service.source('listener',pid,job['id'])


def test_failed_environment_can_retry_once_without_counting_error_as_candidate_failure(setup):
    app,_,pid,service,cp,rows=prepare(setup)
    job=enqueue(service,pid,cp,rows[0])
    class Broken:
        def run(self,*a,**kw): raise RuntimeError('No engine')
    held=step(service,'demoowner',pid,job['id'],Broken())
    recovered=service.action('demoowner',pid,job['id'],EvaluationAction(expected_revision=held['revision']),'recover')
    assert recovered['state']=='queued' and recovered['result'] is None
    class FixtureRunner:
        def run(self,jid,cursor,files,stdin,**kwargs):
            return canonical(oracle('transaction-ledger-v1',json.loads(stdin))),{'reason':None,'fixture':True}
    result=drain(service,pid,recovered,FixtureRunner())
    assert result['result']['checks'][0]['outcome']=='pass' and len(result['result']['environment_errors'])==1
    with app.state.sessions.begin() as session: session.get(Membership,(pid,'demoowner')).role='editor'
    with app.state.sessions() as session:
        saved=session.get(LocalEvaluation,result['id'])
        assert not service._public(session,saved)['current']
    with app.state.sessions.begin() as session: session.get(Membership,(pid,'demoowner')).role='owner'
    job=enqueue(service,pid,cp,rows[1])
    held=step(service,'demoowner',pid,job['id'],Broken())
    service.action('demoowner',pid,job['id'],EvaluationAction(expected_revision=held['revision']),'recover')
    held=step(service,'demoowner',pid,job['id'],Broken())
    with pytest.raises(DomainError):service.action('demoowner',pid,job['id'],EvaluationAction(expected_revision=held['revision']),'recover')


def test_cancellation_during_worker_and_changed_checkpoint_discard_late_output(setup):
    app,_,pid,service,cp,rows=prepare(setup)
    job=enqueue(service,pid,cp,rows[0])
    class Canceling:
        def run(self,jid,cursor,files,stdin,**kw):
            current=service.get('demoowner',pid,jid)
            service.action('demoowner',pid,jid,EvaluationAction(expected_revision=current['revision']),'cancel')
            return canonical(oracle('transaction-ledger-v1',json.loads(stdin))),{'reason':None,'fixture':True}
    canceled=step(service,'demoowner',pid,job['id'],Canceling())
    assert canceled['state']=='canceled' and canceled['result'] is None and canceled['progress']['cursor']==0
    job=enqueue(service,pid,cp,rows[1])
    class MovingHead:
        def run(self,jid,cursor,files,stdin,**kw):
            with app.state.sessions() as session: ctx=app.state.workbench._context(session,pid)
            records=[WorkRecord.model_validate(v['record']) for v in rows]
            app.state.workbench._import('demoowner',pid,records,cp['id'],ctx,'authored_fixture')
            return canonical(oracle('cursor-client-v1',json.loads(stdin))),{'reason':None,'fixture':True}
    stale=step(service,'demoowner',pid,job['id'],MovingHead())
    assert stale['state']=='superseded' and stale['result'] is None and not stale['current']


@pytest.mark.parametrize('kind',['image','speech','video'])
def test_real_decoders_reject_malformed_inputs_without_inventing_semantics(sandbox,kind):
    output,receipt=sandbox.run(uuid4().hex,0,{'media.bin':b'not valid media'},media_kind=kind)
    assert receipt['reason']=='nonzero_exit' and json.loads(output)['ok'] is False


def test_media_json_cannot_authorize_arbitrary_executables_or_bypass_protected_population(setup):
    app,client,pid,service,cp,rows=prepare(setup)
    from magnetron.workbench_contracts import FixtureDataset
    other=client.post('/api/projects',json={'title':'Protected test fixture','goal':'Protected local evaluation populations are not a debugging service.','mode':'improve','family':'Agents & Computer Use'}).json()['id']
    self_contained(app.state.creation,'demoowner',other)
    protected=app.state.workbench.fixture('demoowner',other,FixtureDataset(fixture_only=True,rights_confirmed=True,case_ids=('A1',)))
    with pytest.raises(DomainError): service.queue('demoowner',other,EvaluationRequest(checkpoint_id=protected['id'],row_id='A1-1020-qualification',record_digest='a'*64,rights_confirmed=True))
    raw=deepcopy(rows[0]['record']);raw['inputs']['local_evaluation']['image']='bad-image';raw['inputs']['local_evaluation']['command']='run anything'
    with pytest.raises(ValueError): program(WorkRecord.model_validate(raw))


@pytest.mark.parametrize('family',['Images','Video'])
def test_actual_http_region_and_time_observations_accept_json_arrays_and_reject_outside_source(setup,sandbox,family):
    app,client,pid,service,cp,rows=prepare(setup,family)
    job=drain(service,pid,enqueue(service,pid,cp,rows[0]),sandbox)
    location={'region':[0,0,100,100]} if family=='Images' else {'start_ms':0,'end_ms':1000}
    body={'result_digest':job['result_digest'],'observations':[{'criterion':c,'outcome':'uncertain','note':'Authored HTTP fixture observation, no qualified visual understanding.',**location} for c in job['result']['criteria']],
        'viewed_original_in_full':True,'acknowledge_unqualified_review':True}
    path=f'/api/projects/{pid}/local-evaluations/{job["id"]}/observations'
    response=client.post(path,json=body)
    assert response.status_code==201,response.text
    assert response.json()['reviews']['reviewer_count']==1
    invalid=deepcopy(body)
    if family=='Images': invalid['observations'][0]['region']=[0,0,999999,10]
    else: invalid['observations'][0]['end_ms']=30_000
    assert client.post(path,json=invalid).status_code==422
    invalid=deepcopy(body);invalid['observations']=invalid['observations'][:1]
    assert client.post(path,json=invalid).status_code==422
