import sqlite3
import pytest
from fastapi.testclient import TestClient
from magnetron.api import create_app
from magnetron.db import Principal
from magnetron.local_snapshot import restore_copy, snapshot, verify
from test_execution import setup, admit, current


def test_local_restore_preserves_isolation_grants_and_no_automatic_execution(setup,tmp_path):
    app,client,service,pid=setup
    admit(service,pid)
    with app.state.sessions.begin() as session:
        session.add(Principal(id='restore-outsider',account_id='demoaccount',issuer='local-fixture',subject='restore-outsider'))
    original=current(service,pid)
    source=app.state.sessions.kw['bind'].url.database
    bundle=tmp_path/'backup'; restored=tmp_path/'restored'
    result=snapshot(source,app.state.artifacts.root,bundle)
    assert result['verified'] and not result['workers_activated']
    assert restore_copy(bundle,restored)['verified']
    recovered=create_app(f'sqlite:///{restored / "state.db"}',restored/'artifacts',True)
    with TestClient(recovered) as review:
        assert recovered.state.creation.overview('demoowner',pid)==original
        assert review.get(f'/api/projects/{pid}').status_code==200
        recovered.dependency_overrides[recovered.state.identity_dependency]=lambda:'restore-outsider'
        assert review.get(f'/api/projects/{pid}').status_code==404
    assert current(service,pid)==original


def test_recovery_rejects_overwrite_and_corruption(setup,tmp_path):
    app,_,service,pid=setup
    admit(service,pid)
    key,_=app.state.artifacts.put(pid,{'fixture':'restore corruption test'})
    source=app.state.sessions.kw['bind'].url.database
    bundle=tmp_path/'backup'
    snapshot(source,app.state.artifacts.root,bundle)
    with pytest.raises(ValueError): snapshot(source,app.state.artifacts.root,bundle)
    (bundle/'artifacts'/key).write_bytes(b'corrupt')
    with pytest.raises(ValueError): restore_copy(bundle,tmp_path/'must-not-be-created')
    assert not (tmp_path/'must-not-be-created').exists()


def test_recovery_holds_missing_referenced_artifacts(setup,tmp_path):
    app,_,service,pid=setup
    admit(service,pid)
    source=app.state.sessions.kw['bind'].url.database
    empty=tmp_path/'empty'; empty.mkdir()
    with pytest.raises(ValueError,match='missing'):
        snapshot(source,empty,tmp_path/'incomplete')


@pytest.mark.parametrize('mode',['valid','tampered_manifest','cross_project','missing_reference'])
def test_portable_bundle_recovery_distinguishes_verified_zip_members_from_real_artifacts(setup,tmp_path,mode):
    from copy import deepcopy
    from magnetron.advanced import registry
    from magnetron.campaign_models import Campaign
    from magnetron.delivery_bundle import build_bundle
    app,_,_,pid=setup
    row=registry.construct('I1',73,pid,'development',app.state.artifacts)
    raw,manifest=build_bundle(pid,[row],app.state.artifacts,{'fixture':'actual portable bundle recovery'})
    key,sha=app.state.artifacts.put_bytes(pid,raw,'application/zip')
    spec_key,spec_sha=app.state.artifacts.put(pid,{'fixture':'scoped recovery spec'})
    data={'delivery_ref':{'key':key,'digest':sha},'delivery_manifest':deepcopy(manifest)}
    if mode=='tampered_manifest':data['delivery_manifest']['record_count']=99
    if mode=='cross_project':data['delivery_ref']['key']='otherproject/'+sha+'.bin'
    if mode=='missing_reference':data['other_reference']=pid+'/'+'0'*64+'.json'
    with app.state.sessions.begin() as session:
        session.add(Campaign(id='recovery-campaign',project_id=pid,owner_id='demoowner',binding_digest='b'*64,spec_key=spec_key,spec_digest=spec_sha,data=data))
    source=app.state.sessions.kw['bind'].url.database;bundle=tmp_path/'portable-backup'
    if mode=='valid':
        assert snapshot(source,app.state.artifacts.root,bundle)['verified']
        assert restore_copy(bundle,tmp_path/'portable-restored')['verified']
    else:
        with pytest.raises(ValueError):snapshot(source,app.state.artifacts.root,bundle)
