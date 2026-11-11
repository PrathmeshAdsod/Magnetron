"""Substantive, versioned local controls. Not expert or natural-error calibration."""
from copy import deepcopy
from .advanced import registry
from .advanced.common import WorkRecord
from .artifacts import digest
from .dataset_assurance import learner_signature


def mutate(value,alias=False):
    if isinstance(value,dict):
        for key,v in value.items():
            if key in {'scope','evidence_class','formal_privacy','dynamic_safety','causal_claim','perceptual_audibility','hidden_attributes','interpretation','population_prevalence'}: continue
            changed,ok=mutate(v,alias)
            if ok: return {**value,key:changed},True
    elif isinstance(value,list):
        for i,v in enumerate(value):
            changed,ok=mutate(v,alias)
            if ok: return [*value[:i],changed,*value[i+1:]],True
    elif type(value) is bool: return (int(value) if alias else not value),True
    elif type(value) is int: return (float(value) if alias else value+7),True
    elif type(value) is float: return (str(value) if alias else value+1.125),True
    elif isinstance(value,str) and not alias: return value+'-contradicted',True
    return value,False


def run_control(case,seed,pid,store):
    gold=registry.construct(case,seed,pid,'development',store)
    original=registry.evaluate(gold,store)
    # Speech gold is correctly held for unavailable acoustic qualification.
    expected_gold='hold' if case in {'U1','U2','U4'} else 'pass'
    probes=[('gold',expected_gold,gold)]
    for alias,label in [(False,'substantive_target_error'),(True,'type_alias')]:
        target,changed=mutate(gold.target,alias)
        if changed: probes.append((label,'fail',WorkRecord.model_validate({**gold.model_dump(mode='json'),'target':target})))
    prose=WorkRecord.model_validate({**gold.model_dump(mode='json'),'inputs':{**gold.inputs,'free_text_requires_judgment':True}})
    probes.append(('missing_semantic_judge','hold',prose))
    results=[]
    for label,expected,row in probes:
        result=registry.evaluate(row,store)
        # Unknown is not a successful rejection when a known material defect should fail.
        results.append({'control':label,'expected':expected,'observed':result['gate'],
            'matched':result['gate']==expected,'record_digest':row.fingerprint,'check_outcomes':[c['outcome'] for c in result['checks']]})
    return {'case_id':case,'seed':seed,'gold_input_signature':learner_signature(gold),'checks':results,'contract_pass':all(v['matched'] for v in results),
        'false_accepts':sum(v['expected']!='pass' and v['observed']=='pass' for v in results),
        'false_rejects':sum(v['expected']=='pass' and v['observed']=='fail' for v in results),
        'unresolved_controls':sum(v['observed']!=v['expected'] for v in results),
        'evaluator_digest':registry.ENGINE_DIGEST,'evidence_class':'authored_mutation_controls',
        'natural_error_calibration':False,'capability_qualified':False}
