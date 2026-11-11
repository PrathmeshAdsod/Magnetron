import hashlib
import json
import math
from pathlib import Path
from typing import Literal
from pydantic import Field, JsonValue, model_validator
from ..artifacts import canonical, digest
from ..science_contracts import ArtifactRef, Family, Identifier, ProjectId, Purpose, ScientificContract, VersionRef


class EvidenceNeed(ScientificContract):
    key: str=Field(pattern=r'^[a-z][a-z0-9_-]{0,39}$')
    query: str=Field(min_length=10,max_length=500)
    claim: str=Field(min_length=10,max_length=1000)


class WorkRecord(ScientificContract):
    schema_version: Literal['semantic-record-v1']='semantic-record-v1'
    id: Identifier
    project_id: ProjectId
    family: Family
    case_id: str=Field(pattern=r'^[LAIVUTR][1-4]$')
    group_ids: tuple[Identifier,...]=Field(min_length=1,max_length=8,strict=False)
    partition: Purpose
    inputs: dict[str,JsonValue]
    target: dict[str,JsonValue]
    artifacts: dict[str,ArtifactRef]=Field(default_factory=dict,max_length=8)
    reference: dict[str,JsonValue]=Field(default_factory=dict)
    reference_class: Literal['authored_fixture','owner_annotation','published_reference','none']='none'
    evidence_needs: tuple[EvidenceNeed,...]=Field(default=(),max_length=8,strict=False)
    origin: Literal['authored_fixture','owner_supplied']
    quarantined: bool=False

    @model_validator(mode='after')
    def bounded(self):
        if len(set(self.group_ids))!=len(self.group_ids): raise ValueError('Duplicate dependence groups')
        if len({n.key for n in self.evidence_needs})!=len(self.evidence_needs): raise ValueError('Duplicate row information needs')
        for value in (self.inputs,self.target,self.reference):
            if len(canonical(value))>32000: raise ValueError('Task component exceeds the bounded input contract')
            def visit(item,depth=0):
                if depth>10: raise ValueError('Task nesting exceeds policy')
                if isinstance(item,dict):
                    if len(item)>100: raise ValueError('Too many task fields')
                    for key,v in item.items():
                        if len(key)>100: raise ValueError('Task key exceeds policy')
                        visit(v,depth+1)
                elif isinstance(item,list):
                    if len(item)>512: raise ValueError('Task list exceeds policy')
                    for v in item: visit(v,depth+1)
                elif isinstance(item,float) and not math.isfinite(item): raise ValueError('Non-finite task value')
            visit(value)
        if any(a.project_id!=self.project_id or a.purpose!=self.partition for a in self.artifacts.values()):
            raise ValueError('Artifact project/purpose differs from record')
        return self

    def learner(self):
        # The only prompt/consumer-input boundary. Never include target/reference.
        return {'task':self.inputs,'artifacts':{k:v.model_dump(mode='json') for k,v in self.artifacts.items()}}


def check(key,outcome,reason,mandatory=True):
    if isinstance(outcome,bool): outcome='pass' if outcome else 'fail'
    if outcome not in {'pass','fail','unknown','error'} or type(mandatory) is not bool:
        raise ValueError('Invalid evaluator verdict; missing or malformed evidence cannot pass')
    return {'key':key,'outcome':outcome,'reason':reason,'mandatory':mandatory}


def assessed(checks,repair=None):
    if not checks or len({c['key'] for c in checks})!=len(checks) or not any(c['mandatory'] for c in checks):
        raise ValueError('An evaluation needs distinct mandatory checks')
    for c in checks: check(c['key'],c['outcome'],c['reason'],c['mandatory'])
    hard=[c['outcome'] for c in checks if c['mandatory']]
    gate='fail' if 'fail' in hard else 'hold' if any(v in {'unknown','error'} for v in hard) else 'pass'
    return {'gate':gate,'checks':checks,'repair':repair,'capability_qualified':False,
        'scope':'Explicit local task contract only; generalization and downstream utility unmeasured'}


def exact(key,target,expected,reason):
    return assessed([check(key,same(target,expected),reason)],expected)


def same(left,right):
    # Python equality aliases bool/int and int/float. Declared JSON types matter.
    return canonical(left)==canonical(right)


def unknown(key,reason,checks=()):
    return assessed([*checks,check(key,'unknown',reason)])


def number(value):
    if type(value) not in (int,float) or not math.isfinite(value): raise ValueError('Expected a finite number')
    return value


def asset(store,pid,partition,raw,mime):
    key,sha=store.put_bytes(pid,raw,mime)
    return ArtifactRef(project_id=pid,key=key,digest=sha,byte_size=len(raw),media_type=mime,purpose=partition,
        rights_basis=VersionRef(id='authored-local-assets',version='1.0.0',digest=digest('Magnetron authored local data; not a production rights grant')))


def read(store,record,name):
    ref=record.artifacts[name]
    raw=store.read_bytes(record.project_id,ref.key,ref.digest)
    if len(raw)!=ref.byte_size: raise ValueError('Artifact size differs')
    return raw


def version(module):
    return hashlib.sha256(Path(module).read_bytes()).hexdigest()
