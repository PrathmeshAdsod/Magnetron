"""Explicit trusted-module routing. No customer code or dynamic import path."""
from copy import deepcopy
from pathlib import Path
import hashlib
import subprocess
from . import agents, audio, images, language, spatial, tables, video
from .common import WorkRecord, assessed, check
from ..artifacts import digest

MODULES=(language,agents,images,video,audio,tables,spatial)
BY_CASE={key:module for module in MODULES for key in module.CASES}
ENGINE_DIGEST=digest({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob('*.py'))})


def catalog(family=None):
    return [{'id':key,'family':module.FAMILY,'title':details[0],'support_envelope':details[1],
        'casebook_coverage':'partial_local_contract','capability_qualified':False,'implementation_digest':ENGINE_DIGEST}
        for module in MODULES for key,details in module.CASES.items() if family is None or family==module.FAMILY]


def construct(case_id,seed,pid,partition,store):
    if type(seed) is not int or not 0<=seed<=999999 or partition not in {'development','preview','qualification','sealed'}:
        raise ValueError('Outside local construction scope')
    module=BY_CASE[case_id]
    task=module.build(case_id,seed,pid,partition,store)
    return WorkRecord(id=f'{case_id}-{seed}-{partition}',project_id=pid,family=module.FAMILY,case_id=case_id,
        group_ids=(f'{case_id}-source-{seed}',),partition=partition,origin='authored_fixture',reference_class='authored_fixture',**task)


def evaluate(record,store):
    record=WorkRecord.model_validate(record)
    module=BY_CASE.get(record.case_id)
    if module is None or record.family!=module.FAMILY: raise ValueError('Case/family mismatch')
    try:
        for name,ref in record.artifacts.items():
            raw=store.read_bytes(record.project_id,ref.key,ref.digest)
            if len(raw)!=ref.byte_size: raise ValueError('Artifact byte count differs')
        result=module.evaluate(record,store)
        if record.inputs.get('free_text_requires_judgment'):
            result=assessed([*result['checks'],check('free_text_meaning','unknown','No eligible semantic judge is composed for unconstrained prose')])
        return {**result,'evaluator_digest':ENGINE_DIGEST,'record_digest':record.fingerprint}
    except (KeyError,TypeError,ValueError,OverflowError,OSError,RuntimeError,subprocess.SubprocessError) as error:
        return {**assessed([check('evaluator_execution','error','Malformed, missing, out-of-envelope or corrupt evidence; no pass inferred')]),
            'evaluator_digest':ENGINE_DIGEST,'record_digest':record.fingerprint}


def corrupt(record):
    target=deepcopy(record.target)
    # A deliberately unsupported material claim tests every task's output contract.
    target['unsupported_extra_claim']='This was independently verified in the real world.'
    return WorkRecord.model_validate({**record.model_dump(mode='json'),'target':target})


def protected_groups(records):
    return {group for r in records if r.partition not in {'development','preview'} for group in r.group_ids}


def visible(record,protected):
    return record.partition in {'development','preview'} and not set(record.group_ids)&protected
