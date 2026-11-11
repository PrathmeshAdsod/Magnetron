from copy import deepcopy
import json
import pytest
from magnetron.advanced.common import WorkRecord
from magnetron.advanced.registry import BY_CASE,catalog,construct,corrupt,evaluate
from magnetron.workbench import dependence,sample
from test_execution import setup,self_contained


@pytest.mark.parametrize('case',list(BY_CASE))
def test_all_28_workloads_construct_real_bounded_records_and_reject_extra_claims(setup,case):
    app,_,_,pid=setup
    row=construct(case,20,pid,'development',app.state.artifacts)
    result=evaluate(row,app.state.artifacts)
    assert result['gate']==('hold' if case in {'U1','U2','U4'} else 'pass'),(case,result)
    assert not result['capability_qualified']
    assert evaluate(corrupt(row),app.state.artifacts)['gate']=='fail'
    assert 'target' not in row.learner() and 'reference' not in row.learner()
    for ref in row.artifacts.values():
        assert app.state.artifacts.read_bytes(pid,ref.key,ref.digest)


def test_semantic_evaluators_detect_substantive_not_only_schema_failures(setup):
    app,_,_,pid=setup
    failures={
        'L1':{'decision':'deny','rule_ids':['future']},
        'L2':{'total_cents':106999,'unit':'USD_cents','period':'FY2025','source_ids':['amended','services']},
        'L4':{'anchors':{'negated':False,'action':'refund','maximum_cents':5020,'currency':'USD'},'language':'es'},
        'T4':{'features':{'entityA:revenue':9999},'source_ids':['revision'],'cutoff':100},
        'R4':{'observable':True,'pixel':[340.0,280.0],'identity':'invented_identity'},
    }
    for case,target in failures.items():
        row=construct(case,20,pid,'development',app.state.artifacts)
        altered=WorkRecord.model_validate({**row.model_dump(mode='json'),'target':target})
        assert evaluate(altered,app.state.artifacts)['gate']=='fail'


def test_schedule_accepts_valid_alternatives_and_proves_bounded_infeasibility(setup):
    app,_,_,pid=setup
    row=construct('L3',20,pid,'development',app.state.artifacts)
    candidate=WorkRecord.model_validate({**row.model_dump(mode='json'),'target':{'answerability':'feasible','starts':{'a':1,'b':0,'c':8,'d':2}}})
    assert evaluate(candidate,app.state.artifacts)['gate']=='pass'
    impossible=construct('L3',23,pid,'development',app.state.artifacts)
    assert impossible.target['answerability']=='infeasible' and evaluate(impossible,app.state.artifacts)['gate']=='pass'


def test_conflicts_missing_dates_free_prose_and_execution_claims_hold(setup):
    app,_,_,pid=setup
    row=construct('L1',20,pid,'development',app.state.artifacts)
    facts=deepcopy(row.inputs); other=deepcopy(facts['rules'][1]); other['id']='conflict'; other['decision']='deny'; facts['rules'].append(other)
    conflict=WorkRecord.model_validate({**row.model_dump(mode='json'),'inputs':facts})
    assert evaluate(conflict,app.state.artifacts)['gate']=='hold'
    for case,field in [('L4','free_text_requires_judgment'),('A1','claim_execution_verified')]:
        row=construct(case,20,pid,'development',app.state.artifacts)
        changed=WorkRecord.model_validate({**row.model_dump(mode='json'),'inputs':{**row.inputs,field:True}})
        assert evaluate(changed,app.state.artifacts)['gate']=='hold'


def test_transitive_dependence_blocks_diagnosis_and_protected_target_access(setup):
    app,_,_,pid=setup
    original=construct('L1',20,pid,'development',app.state.artifacts)
    records=[WorkRecord.model_validate({**original.model_dump(mode='json'),'id':rid,'group_ids':groups,'partition':partition}) for rid,groups,partition in
        [('sealed',['g1'],'sealed'),('bridge',['g1','g2'],'development'),('leaky',['g2'],'development'),('safe',['g3'],'development')]]
    assert dependence(records)=={'g1','g2'}
    assert [r.id for r in sample(records,100)]==['safe']


def test_changed_pixels_and_brief_video_events_affect_the_verdict(setup):
    app,_,_,pid=setup
    first=construct('I1',20,pid,'development',app.state.artifacts)
    second=construct('I1',21,pid,'development',app.state.artifacts)
    swapped=WorkRecord.model_validate({**first.model_dump(mode='json'),'artifacts':second.model_dump(mode='json')['artifacts']})
    assert evaluate(swapped,app.state.artifacts)['gate']=='fail'
    clip=construct('V1',21,pid,'development',app.state.artifacts)
    assert clip.target['violation_frames']==[11]
    assert evaluate(clip,app.state.artifacts)['gate']=='pass'


@pytest.mark.parametrize('case',['L1','L2','L3','R1','T4'])
def test_wrong_semantic_field_types_never_pass_as_valid_numbers_or_conditions(setup,case):
    app,_,_,pid=setup
    row=construct(case,20,pid,'development',app.state.artifacts); facts=deepcopy(row.inputs)
    if case=='L1': facts['attributes']['restricted']='true'
    elif case=='L2': facts['filings'][0]['value_cents']=True
    elif case=='L3': facts['jobs'][0]['duration']=0
    elif case=='R1': facts['rotation'][0][1]=True
    else: facts['facts'][0]['available_at']=True
    altered=WorkRecord.model_validate({**row.model_dump(mode='json'),'inputs':facts})
    assert evaluate(altered,app.state.artifacts)['gate']!='pass'


def test_invisible_alpha_pixels_cannot_certify_visible_objects(setup):
    import io
    from PIL import Image
    from magnetron.advanced.common import asset
    app,_,_,pid=setup
    row=construct('I1',20,pid,'development',app.state.artifacts)
    ref=row.artifacts['image']; raw=app.state.artifacts.read_bytes(pid,ref.key,ref.digest)
    image=Image.open(io.BytesIO(raw)).convert('RGBA'); image.putalpha(0)
    output=io.BytesIO(); image.save(output,format='PNG')
    hidden=WorkRecord.model_validate({**row.model_dump(mode='json'),'artifacts':{'image':asset(app.state.artifacts,pid,'development',output.getvalue(),'image/png').model_dump(mode='json')}})
    verdict=evaluate(hidden,app.state.artifacts)
    assert verdict['gate']=='hold' and verdict['checks'][0]['outcome']=='error'
