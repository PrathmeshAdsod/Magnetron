"""Closed declarative operators. No eval, executable plugin, I/O or model access."""
import hashlib
import math
import json
from fractions import Fraction
from pathlib import Path
from .advanced.common import assessed,check,same
from .artifacts import canonical,digest

ENGINE=digest({name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in ('verifier_engine.py','verifier_contracts.py')})
LIMITS={'max_rules':24,'max_rows':1000,'max_operations':30000,'tools':[],'can_grant_authority':False,'scope':'local_declared_contract_only'}
MISSING=object()


def lookup(value,path):
    for key in path:
        if isinstance(value,dict):value=value.get(key,MISSING)
        elif isinstance(value,list) and key.isascii() and key.isdigit() and len(key)<5 and int(key)<len(value):value=value[int(key)]
        else:return MISSING
        if value is MISSING:return MISSING
    return value


def number(value):return type(value) is int or (type(value) is float and math.isfinite(value))


def compare(left,right,operation):
    if operation=='eq':return same(left,right)
    if operation=='ne':return not same(left,right)
    if not number(left) or not number(right):raise ValueError('Ordered comparison requires finite numbers')
    return {'lt':lambda:left<right,'le':lambda:left<=right,'gt':lambda:left>right,'ge':lambda:left>=right}[operation]()


def normalize_sample(sample,scope):
    if not isinstance(sample,dict):raise ValueError('Expected declared sample object')
    roots={'input','target','artifacts'} if scope=='row' else {'rows'}
    if set(sample)-roots:raise ValueError('Unauthorized sample roots; references and protected identifiers are forbidden')
    if scope=='dataset':
        rows=sample.get('rows',[])
        if not isinstance(rows,list) or len(rows)>LIMITS['max_rows']:raise ValueError('Dataset verifier row ceiling')
        for row in rows:normalize_sample(row,'row')
    return sample


def evaluate(definition,sample):
    sample=normalize_sample(sample,definition.scope);checks=[];operations=0
    try:json.dumps([sample,definition.model_dump(mode='json')],allow_nan=False)
    except (ValueError,TypeError,OverflowError,RecursionError):
        return {**assessed([check('custom_'+definition.key+'_json_values','unknown','Nonfinite or invalid JSON is not evaluator evidence')]),
            'verifier_engine':ENGINE,'definition_digest':definition.fingerprint,'qualification':'local_contract_not_expert_validation'}
    for rule in definition.rules:
        value=lookup(sample,rule.path);expected=lookup(sample,rule.other_path) if rule.other_path else rule.expected
        result='unknown';reason=rule.description+'; declared local rule only'
        try:
            if rule.op=='exists':result=value is not MISSING
            elif value is MISSING or expected is MISSING:reason+='; required field unavailable'
            elif rule.op=='type':
                actual='null' if value is None else {str:'string',int:'integer',float:'number',bool:'boolean',dict:'object',list:'array'}.get(type(value))
                result=number(value) if expected=='number' else actual==expected
            elif rule.op in {'equals','not_equals'}:result=same(value,expected)==(rule.op=='equals')
            elif rule.op=='one_of':result=any(same(value,allowed) for allowed in expected)
            elif rule.op=='range':result=number(value) and expected[0]<=value<=expected[1]
            elif rule.op=='length':result=isinstance(value,(str,list,dict)) and expected[0]<=len(value)<=expected[1]
            elif rule.op=='compare':result=compare(value,expected,rule.comparator)
            elif rule.op=='contains':result=expected in value if isinstance(value,str) and isinstance(expected,str) else any(same(v,expected) for v in value) if isinstance(value,list) else False
            else:
                if not isinstance(value,list) or not value:raise ValueError('Nonempty declared collection required')
                if len(value)>LIMITS['max_rows']:raise ValueError('Collection ceiling')
                operations+=len(value)
                if operations>LIMITS['max_operations']:raise ValueError('Operator budget exhausted')
                items=[lookup(v,rule.field) if rule.field else v for v in value]
                if any(v is MISSING for v in items):raise ValueError('Collection field unavailable')
                if rule.op=='unique':result=len({canonical(v) for v in items})==len(items)
                elif rule.op=='sum_equals':
                    if not all(number(v) for v in items) or not number(expected):raise ValueError('Finite numeric aggregation required')
                    # Never coerce integer minor units or large IDs into floats.
                    # Finite floats retain their exact binary value; any allowed
                    # approximation must come from the reviewed tolerance.
                    total=sum((Fraction(v) for v in items),Fraction(0))
                    result=abs(total-Fraction(expected))<=Fraction(rule.tolerance)
                elif rule.op=='all_compare':result=all(compare(v,expected,rule.comparator) for v in items)
        except (ValueError,TypeError,OverflowError,KeyError):result='unknown';reason+='; missing, mistyped or out-of-envelope evidence'
        checks.append(check('custom_'+definition.key+'_'+rule.key,result,reason))
    return {**assessed(checks),'verifier_engine':ENGINE,'definition_digest':definition.fingerprint,'qualification':'local_contract_not_expert_validation'}


def calibrate(definition,cases):
    outcomes=[]
    for case in cases:
        observed=evaluate(definition,case.sample)['gate']
        outcomes.append({'name':case.name,'expected':case.expected_gate,'observed':observed,'matched':observed==case.expected_gate})
    missing=evaluate(definition,{})['gate']
    return {'contract_pass':all(r['matched'] for r in outcomes) and missing!='pass','cases':outcomes,'missing_input_gate':missing,
        'false_accepts':sum(r['observed']=='pass' and r['expected']!='pass' for r in outcomes),
        'false_rejects':sum(r['observed']!='pass' and r['expected']=='pass' for r in outcomes),
        'natural_error_calibration':False,'scientific_qualification':False}
