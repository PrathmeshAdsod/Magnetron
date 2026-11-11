from typing import Literal
from pydantic import Field,StrictBool,field_validator,model_validator
from .execution_contracts import FixtureConsent,ExecutionContract
from .science_contracts import Identifier,Sha256


class AdditionalRequirement(ExecutionContract):
    key: str=Field(pattern=r'^[a-z][a-z0-9_]{1,39}$')
    description: str=Field(min_length=15,max_length=1000)
    kind: Literal['domain_expert','semantic_judge','formal_privacy','physical_evidence','custom_verifier','cross_modal']
    verifier_key: str | None=Field(default=None,pattern=r'^[a-z][a-z0-9_]{1,29}$')
    @model_validator(mode='after')
    def no_expert_substitution(self):
        if self.verifier_key and self.kind!='custom_verifier':raise ValueError('A declarative local verifier cannot replace expert, semantic, privacy or physical evidence')
        return self


class CampaignStart(FixtureConsent):
    expected_project_revision: int=Field(ge=1,strict=True)
    intended_input: str=Field(min_length=10,max_length=2000)
    intended_output: str=Field(min_length=10,max_length=2000)
    constraints: str=Field(min_length=10,max_length=2000)
    case_ids: tuple[str,...]=Field(default=(),max_length=4,strict=False)
    records_per_case: int=Field(default=2,ge=1,le=2,strict=True)
    additional_requirements: tuple[AdditionalRequirement,...]=Field(default=(),max_length=8,strict=False)
    @field_validator('additional_requirements')
    @classmethod
    def unique(cls,v):
        if len({a.key for a in v})!=len(v): raise ValueError('Distinct requirement keys needed')
        return v


class CampaignAction(ExecutionContract):
    expected_revision: int=Field(ge=1,strict=True)


class CampaignAcceptance(CampaignAction):
    preview_digest: Sha256
    acknowledge_fixture_limits: StrictBool
    @field_validator('acknowledge_fixture_limits')
    @classmethod
    def limits(cls,v):
        if v is not True: raise ValueError('Explicit local fixture limits acknowledgment required')
        return v


class CampaignBuild(CampaignAcceptance):
    local_record_ceiling: int=Field(ge=1,le=100,strict=True)
    fixture_only: StrictBool
    @field_validator('fixture_only')
    @classmethod
    def local(cls,v):
        if v is not True: raise ValueError('No real production grant exists in this composition')
        return v


class CampaignFeedback(CampaignAction):
    scope: Literal['record','category','project']
    subject_id: Identifier
    feedback: str=Field(min_length=15,max_length=2000)
    interpretation: str=Field(min_length=15,max_length=2000)


class CampaignRelease(CampaignAction):
    review_digest: Sha256
    fixture_only: StrictBool
    @field_validator('fixture_only')
    @classmethod
    def local(cls,v):
        if v is not True: raise ValueError('Only local review delivery is available')
        return v
