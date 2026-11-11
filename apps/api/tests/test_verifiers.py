from copy import deepcopy
import pytest
from pydantic import ValidationError
from magnetron.advanced import registry
from magnetron.artifacts import digest
from magnetron.campaign_contracts import CampaignStart,CampaignAction,CampaignAcceptance,CampaignBuild,CampaignRelease
from magnetron.db import Membership
from magnetron.scope import DomainError
from magnetron.verifier_contracts import VerifierDefinition,VerifierRegister,VerifierReview,VerifierProbe
from magnetron.verifier_engine import evaluate
from test_execution import setup,self_contained
from test_campaign import drain


def definition(family='Language & Reasoning',case='L2',scope='row',rules=None):
    return VerifierDefinition(key='client_rules',title='Client declared local contract',rationale='Authored local criteria must hold independently of native checks and scientific qualification.',family=family,case_ids=[case],scope=scope,
        rules=rules or [{'key':'target_type','description':'The target is a structured object.','op':'type','path':['target'],'expected':'object'}])


def body(program=None):
    program=program or definition()
    return VerifierRegister(definition=program,calibration=[{'name':'valid output','sample':{'target':{'result':1}},'expected_gate':'pass','rationale':'Authored valid structured candidate.'},{'name':'wrong output type','sample':{'target':['wrong']},'expected_gate':'fail','rationale':'Substantive schema violation fails.'},{'name':'missing candidate','sample':{},'expected_gate':'hold','rationale':'Missing evidence is not accepted.'}],rights_confirmed=True)


def activate(service,pid,item):
    return service.review('demoowner',pid,item['id'],VerifierReview(expected_revision=item['revision'],definition_digest=item['definition_digest'],decision='activate',rationale='Reviewed authored controls and precise local criteria; scientific efficacy remains unqualified.',acknowledge_local_limits=True))


@pytest.mark.parametrize('op,expected,value,gate',[('equals',1,True,'fail'),('not_equals',1,True,'pass'),('type','number',True,'fail'),('type','integer',1,'pass'),('range',[1,3],2,'pass'),('one_of',[1,2],True,'fail'),('length',[2,5],[1,2],'pass'),('contains','30 days','return within 30 days','pass'),('exists',None,None,'pass')])
def test_closed_operators_keep_json_types_and_hard_outcomes(op,expected,value,gate):
    program=definition(rules=[{'key':'criterion','description':'Authored single local operator.','op':op,'path':['target','value'],'expected':expected}])
    assert evaluate(program,{'target':{'value':value}})['gate']==gate
    assert evaluate(program,{})['gate']!='pass'


def test_comparison_aggregate_and_unique_rules_have_missing_and_nonfinite_holds():
    program=definition(rules=[{'key':'sum_witness','description':'Line amounts agree with declared total.','op':'sum_equals','path':['input','lines'],'field':['amount'],'other_path':['target','total']}])
    assert evaluate(program,{'input':{'lines':[{'amount':2},{'amount':3}]},'target':{'total':5}})['gate']=='pass'
    assert evaluate(program,{'input':{'lines':[{'amount':True}]},'target':{'total':1}})['gate']=='hold'
    assert evaluate(program,{'input':{'lines':[{}]},'target':{'total':1}})['gate']=='hold'
    program=definition(scope='dataset',rules=[{'key':'unique_outputs','description':'Eligible outputs have unique values.','op':'unique','path':['rows'],'field':['target','value']}])
    assert evaluate(program,{'rows':[{'target':{'value':1}},{'target':{'value':True}}]})['gate']=='pass'
    assert evaluate(program,{'rows':[{'target':{'value':1}},{'target':{'value':1}}]})['gate']=='fail'
    assert evaluate(program,{'rows':[]})['gate']=='hold'
    for rule in [dict(op='compare',path=['target','x'],other_path=['target','x']),dict(op='equals',path=['reference','secret'])]:
        with pytest.raises(ValidationError):definition(rules=[{'key':'bad','description':'Forbidden authority or tautology.','expected':1,**rule}])
    with pytest.raises(ValueError):evaluate(program,{'rows':[{'reference':{'secret':True}}]})


def test_registration_calibration_activation_probe_retire_and_versioning_are_separate(setup):
    app,client,_,pid=setup;service=app.state.verifiers
    item=service.register('demoowner',pid,body())
    assert item['status']=='draft' and not item['active'] and item['calibration']['contract_pass']
    assert not item['capability_qualified']
    path=f'/api/projects/{pid}/verifiers/{item["id"]}'
    assert client.post(path+'/probe',json={'sample':{'reference':{'secret':True}}}).status_code==422
    active=activate(service,pid,item)
    with app.state.sessions() as s:
        from magnetron.scope import project_scope
        project_scope(s,'demoowner',pid);assert len(service.bindings(s,pid))==1
    next_version=service.register('demoowner',pid,body())
    assert next_version['version']==2 and service.get('demoowner',pid,item['id'])['active']
    active2=activate(service,pid,next_version)
    assert not service.get('demoowner',pid,item['id'])['active'] and active2['active']
    with pytest.raises(DomainError):activate(service,pid,item)
    bad=body().model_dump(mode='json');bad['calibration'][1]['expected_gate']='pass'
    with pytest.raises(ValidationError):VerifierRegister(**bad)


@pytest.mark.parametrize('family,case',[(m.FAMILY,next(iter(m.CASES))) for m in registry.MODULES])
def test_custom_rules_apply_across_all_seven_without_replacing_native_holds(setup,family,case):
    app,client,_,_=setup
    pid=client.post('/api/projects',json={'title':'Custom family fixture','goal':'Test project-private reviewed criteria without replacing native scientific gates.','mode':'create','family':family}).json()['id']
    self_contained(app.state.creation,'demoowner',pid)
    item=activate(app.state.verifiers,pid,app.state.verifiers.register('demoowner',pid,body(definition(family,case))))
    with app.state.sessions() as s:
        from magnetron.scope import project_scope
        project_scope(s,'demoowner',pid);context=app.state.workbench._context(s,pid)
    row=registry.construct(case,321,pid,'development',app.state.artifacts)
    result=app.state.workbench._evaluate('demoowner',pid,row,context)
    assert any(c['key']=='custom_client_rules_target_type' for c in result['checks'])
    if family=='Audio & Speech':assert result['gate']=='hold'
    assert not result['capability_qualified']


def test_creation_named_custom_requirement_and_replacement_invalidates_owner_direction(setup):
    app,_,_,pid=setup;self_contained(app.state.creation,'demoowner',pid)
    service=app.state.campaigns;verifiers=app.state.verifiers
    item=activate(verifiers,pid,verifiers.register('demoowner',pid,body()))
    c=service.start('demoowner',pid,CampaignStart(expected_project_revision=1,intended_input='Authored legitimate filing records with explicit periods and units.',intended_output='Structured totals that satisfy both task and custom contract.',constraints='Keep hard constraints and source scope; missing expert evidence remains unknown.',case_ids=['L2'],fixture_only=True,rights_confirmed=True,additional_requirements=[{'key':'custom_output','kind':'custom_verifier','description':'Require the reviewed client output structure.','verifier_key':'client_rules'}]),'custom-create')
    c=drain(service,pid,c);assert c['preview_eligible']
    assert next(x for x in c['preview'][0]['assessment']['checks'] if x['key']=='additional_custom_output')['outcome']=='pass'
    c=service.accept('demoowner',pid,c['id'],CampaignAcceptance(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True))
    activate(verifiers,pid,verifiers.register('demoowner',pid,body()))
    assert not service.get('demoowner',pid,c['id'])['current']
    with pytest.raises(DomainError):service.build('demoowner',pid,c['id'],CampaignBuild(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True,fixture_only=True,local_record_ceiling=2),'stale-custom-build')


def test_bad_controls_and_revoked_reviewer_cannot_activate_or_silently_drop_rules(setup):
    app,_,_,pid=setup;service=app.state.verifiers
    invalid=body().model_dump(mode='json');invalid['calibration'][0]['sample']={'target':['bad but called good']}
    item=service.register('demoowner',pid,VerifierRegister(**invalid))
    assert not item['calibration']['contract_pass']
    with pytest.raises(DomainError):activate(service,pid,item)
    active=activate(service,pid,service.register('demoowner',pid,body()))
    with app.state.sessions.begin() as s:s.get(Membership,(pid,'demoowner')).role='editor'
    with app.state.sessions() as s:
        from magnetron.scope import project_scope
        project_scope(s,'demoowner',pid)
        with pytest.raises(DomainError):service.bindings(s,pid)
    with pytest.raises(DomainError):service.get('demoowner',pid,active['id'])


@pytest.mark.parametrize('maximum,expected_state',[(2,'released'),(1,'held')])
def test_dataset_custom_criteria_gate_final_review_without_reading_protected_rows(setup,maximum,expected_state):
    app,_,_,pid=setup;self_contained(app.state.creation,'demoowner',pid)
    program=definition(scope='dataset',rules=[{'key':'count_scope','description':'Only visible active delivery rows count toward the client ceiling.','op':'length','path':['rows'],'expected':[1,maximum]}])
    registration=VerifierRegister(definition=program,calibration=[{'name':'valid row population','sample':{'rows':[{'target':{'x':1}}]},'expected_gate':'pass','rationale':'One visible row is within scope.'},{'name':'population too large','sample':{'rows':[{'target':{}}]*(maximum+1)},'expected_gate':'fail','rationale':'Over-budget visible rows must fail.'},{'name':'missing population','sample':{},'expected_gate':'hold','rationale':'Missing population is not evidence.'}],rights_confirmed=True)
    activate(app.state.verifiers,pid,app.state.verifiers.register('demoowner',pid,registration))
    service=app.state.campaigns
    c=service.start('demoowner',pid,CampaignStart(expected_project_revision=1,intended_input='Filing observations with explicit periods and units.',intended_output='Correct typed filing totals without ungrounded claims.',constraints='Respect the exact dataset-wide client ceiling and all native checks.',case_ids=['L2'],fixture_only=True,rights_confirmed=True),'custom-dataset-flow')
    c=drain(service,pid,c)
    c=service.accept('demoowner',pid,c['id'],CampaignAcceptance(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True))
    c=drain(service,pid,service.build('demoowner',pid,c['id'],CampaignBuild(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True,fixture_only=True,local_record_ceiling=2),'custom-dataset-build'))
    assert c['review']['custom_dataset_verifiers'][0]['gate']==('pass' if maximum==2 else 'fail')
    if c['state']=='release_review':
        c=drain(service,pid,service.release('demoowner',pid,c['id'],CampaignRelease(expected_revision=c['revision'],review_digest=c['review_digest'],fixture_only=True),'custom-dataset-release'))
        assert c['delivery']['record_count']==2
    assert c['state']==expected_state


def test_native_unknown_cannot_be_replaced_with_a_declarative_expert_claim():
    from magnetron.campaign_contracts import AdditionalRequirement
    with pytest.raises(ValidationError):AdditionalRequirement(key='expert_gate',kind='domain_expert',description='A true domain expert must verify applicability.',verifier_key='client_rules')


def test_active_criteria_cannot_be_bypassed_through_earlier_creation_bridge(setup):
    from test_execution import admit
    app,_,service,pid=setup
    activate(app.state.verifiers,pid,app.state.verifiers.register('demoowner',pid,body()))
    with pytest.raises(DomainError,match='semantic creation'):admit(service,pid)


def test_portable_evidence_pins_visible_row_rules_and_excludes_protected_results(setup):
    import io,json,zipfile
    app,_,_,pid=setup;self_contained(app.state.creation,'demoowner',pid)
    item=activate(app.state.verifiers,pid,app.state.verifiers.register('demoowner',pid,body()))
    service=app.state.campaigns
    c=service.start('demoowner',pid,CampaignStart(expected_project_revision=1,intended_input='Authored filing facts with dates and units.',intended_output='A structured local target satisfying the declared rules.',constraints='Keep native checks, distinct evidence and protected populations.',case_ids=['L2'],fixture_only=True,rights_confirmed=True),'portable-verifier-flow')
    c=drain(service,pid,c);c=service.accept('demoowner',pid,c['id'],CampaignAcceptance(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True))
    c=drain(service,pid,service.build('demoowner',pid,c['id'],CampaignBuild(expected_revision=c['revision'],preview_digest=c['preview_digest'],acknowledge_fixture_limits=True,fixture_only=True,local_record_ceiling=2),'portable-verifier-build'))
    c=drain(service,pid,service.release('demoowner',pid,c['id'],CampaignRelease(expected_revision=c['revision'],review_digest=c['review_digest'],fixture_only=True),'portable-verifier-release'))
    with zipfile.ZipFile(io.BytesIO(service.bundle('demoowner',pid,c['id']))) as archive:
        evidence=json.loads(archive.read('evidence.json'));rows=[json.loads(line) for line in archive.read('dataset.jsonl').splitlines()]
    assert set(evidence['record_evaluations'])=={r['id'] for r in rows} and len(rows)==2
    assert evidence['custom_verifier_binding'][0]['definition_digest']==item['definition_digest']
    assert all(any(check['key']=='custom_client_rules_target_type' for check in row['checks']) for row in evidence['record_evaluations'].values())
    assert all(row['custom_verifiers'][0]['review_digest'] for row in evidence['record_evaluations'].values())
    assert 'protected_reference' not in json.dumps(evidence) and not evidence['capability_qualified']
