from typing import Literal
import math
import json
from pydantic import Field,JsonValue,model_validator,StrictBool
from .execution_contracts import ExecutionContract
from .science_contracts import Family,Sha256
from .artifacts import canonical,digest


def finite_json(value,limit):
    try:encoded=json.dumps(value,ensure_ascii=False,allow_nan=False)
    except (ValueError,TypeError,OverflowError,RecursionError):raise ValueError('Verifier data must be finite standard JSON') from None
    if len(encoded.encode())>limit:raise ValueError('Verifier JSON byte ceiling')


class VerifierRule(ExecutionContract):
    key: str=Field(pattern=r'^[a-z][a-z0-9_]{1,29}$')
    description: str=Field(min_length=10,max_length=300)
    op: Literal['exists','type','equals','not_equals','one_of','range','length','compare','contains','unique','sum_equals','all_compare']
    path: tuple[str,...]=Field(min_length=1,max_length=8,strict=False)
    expected: JsonValue=None
    other_path: tuple[str,...] | None=Field(default=None,min_length=1,max_length=8,strict=False)
    field: tuple[str,...]=Field(default=(),max_length=7,strict=False)
    comparator: Literal['eq','ne','lt','le','gt','ge']='eq'
    tolerance: float=Field(default=0,ge=0,le=1,allow_inf_nan=False)
    @model_validator(mode='after')
    def bounded(self):
        if any(not 1<=len(v)<=80 for path in [self.path,self.other_path or (),self.field] for v in path):raise ValueError('Bounded literal path segments required')
        finite_json(self.expected,2000)
        if self.other_path==self.path:raise ValueError('Self-comparisons cannot calibrate a meaningful check')
        if self.op=='type' and self.expected not in ['string','number','integer','boolean','object','array','null']:raise ValueError('Declared JSON type required')
        if self.op in {'range','length'}:
            if not isinstance(self.expected,list) or len(self.expected)!=2 or any(not (type(v) is int or (type(v) is float and math.isfinite(v))) for v in self.expected) or self.expected[0]>self.expected[1]:raise ValueError('Ordered finite [minimum,maximum] required')
        if self.op=='one_of' and (not isinstance(self.expected,list) or not 1<=len(self.expected)<=40):raise ValueError('Bounded allowed values required')
        if self.op=='compare' and self.other_path is None:raise ValueError('Comparison needs a second authorized path')
        if self.op in {'sum_equals','all_compare'} and not self.field:raise ValueError('Aggregation requires an explicit relative field')
        return self


class VerifierDefinition(ExecutionContract):
    key: str=Field(pattern=r'^[a-z][a-z0-9_]{1,29}$')
    title: str=Field(min_length=5,max_length=150)
    rationale: str=Field(min_length=20,max_length=1500)
    family: Family
    case_ids: tuple[str,...]=Field(min_length=1,max_length=4,strict=False)
    scope: Literal['row','dataset']
    rules: tuple[VerifierRule,...]=Field(min_length=1,max_length=24,strict=False)
    claim_scope: Literal['local_contract']='local_contract'
    @property
    def fingerprint(self):return digest(self.model_dump(mode='json'))
    @model_validator(mode='after')
    def scope_rules(self):
        prefixes={'Language & Reasoning':'L','Agents & Computer Use':'A','Images':'I','Video':'V','Audio & Speech':'U','Tables & Time Series':'T','Robotics & 3D':'R'}
        if len(set(self.case_ids))!=len(self.case_ids) or any(c not in {prefixes[self.family]+str(i) for i in range(1,5)} for c in self.case_ids):raise ValueError('Case coverage must stay inside the project family')
        if len({r.key for r in self.rules})!=len(self.rules):raise ValueError('Unique verifier rule keys required')
        roots={'input','target','artifacts'} if self.scope=='row' else {'rows'}
        if any(path[0] not in roots for r in self.rules for path in [r.path,*([r.other_path] if r.other_path else [])]):raise ValueError('Only consumer input, target, asset metadata or visible dataset rows may be inspected')
        return self


class CalibrationCase(ExecutionContract):
    name: str=Field(min_length=3,max_length=80)
    sample: dict[str,JsonValue]
    expected_gate: Literal['pass','fail','hold']
    rationale: str=Field(min_length=15,max_length=300)
    @model_validator(mode='after')
    def bounded(self):
        finite_json(self.sample,64000)
        return self


class VerifierRegister(ExecutionContract):
    definition: VerifierDefinition
    calibration: tuple[CalibrationCase,...]=Field(min_length=3,max_length=12,strict=False)
    rights_confirmed: StrictBool
    @model_validator(mode='after')
    def explicit(self):
        if not self.rights_confirmed or not {'pass','fail'}<={c.expected_gate for c in self.calibration}:raise ValueError('Explicit local rights plus valid and substantive error controls required')
        if len({c.name for c in self.calibration})!=len(self.calibration):raise ValueError('Unique calibration example names')
        return self


class VerifierReview(ExecutionContract):
    expected_revision: int=Field(ge=1,strict=True)
    definition_digest: Sha256
    decision: Literal['activate','retire','reject']
    rationale: str=Field(min_length=20,max_length=1500)
    acknowledge_local_limits: StrictBool
    @model_validator(mode='after')
    def explicit(self):
        if not self.acknowledge_local_limits:raise ValueError('Acknowledge local criteria are not expert/scientific qualification')
        return self


class VerifierProbe(ExecutionContract):
    sample: dict[str,JsonValue]
    @model_validator(mode='after')
    def bounded(self):
        finite_json(self.sample,64000)
        return self
