from typing import Literal
from pydantic import Field, StrictBool, field_validator, model_validator
from .advanced.common import WorkRecord
from .execution_contracts import ExecutionContract, FixtureConsent
from .science_contracts import Identifier, Sha256


class FixtureDataset(FixtureConsent):
    seeds_per_case: int=Field(default=2,ge=1,le=3,strict=True)
    seed: int=Field(default=20,ge=0,le=900000,strict=True)
    include_defects: StrictBool=True
    case_ids: tuple[str,...]=Field(default=(),max_length=4,strict=False)


class ImportDataset(ExecutionContract):
    records: tuple[WorkRecord,...]=Field(min_length=1,max_length=1000,strict=False)
    rights_confirmed: StrictBool
    origin: Literal['owner_supplied']
    expected_head: Identifier | None=None
    @field_validator('rights_confirmed')
    @classmethod
    def rights(cls,v):
        if v is not True: raise ValueError('Explicit local processing rights are required')
        return v


class SemanticDiagnosis(ExecutionContract):
    checkpoint_id: Identifier
    expected_digest: Sha256
    objective: str=Field(min_length=20,max_length=2000)
    sample_limit: int=Field(default=100,ge=1,le=500,strict=True)
    coverage_cases: tuple[str,...]=Field(default=(),max_length=4,strict=False)
    allow_authored_additions: StrictBool=False
    rights_confirmed: StrictBool
    @field_validator('rights_confirmed')
    @classmethod
    def rights(cls,v):
        if v is not True: raise ValueError('Explicit local processing rights are required')
        return v


class SemanticDecision(ExecutionContract):
    expected_revision: int=Field(ge=1,strict=True)
    proposal_id: Identifier
    decision: Literal['accept','reject']


class SemanticAction(ExecutionContract):
    expected_revision: int=Field(ge=1,strict=True)


class SemanticApproval(SemanticAction):
    candidate_digest: Sha256
    acknowledge_local_limits: StrictBool
    @field_validator('acknowledge_local_limits')
    @classmethod
    def limits(cls,v):
        if v is not True: raise ValueError('Explicit acknowledgement of local evidence limits is required')
        return v


class SemanticRelease(SemanticApproval):
    expected_head: Identifier
    fixture_only: StrictBool
    @field_validator('fixture_only')
    @classmethod
    def local_only(cls,v):
        if v is not True: raise ValueError('This composition permits local review checkpoints only, not production release')
        return v


class TargetProposal(SemanticAction):
    kind: Literal['update','remove','quarantine','add']
    row_id: Identifier
    before_digest: Sha256 | None=None
    after: WorkRecord | None=None
    reason: str=Field(min_length=20,max_length=1000)
    @model_validator(mode='after')
    def payload(self):
        if (self.kind in {'update','add'})!=(self.after is not None): raise ValueError('Add/update needs an exact candidate; removal/quarantine does not')
        if self.kind!='add' and self.before_digest is None: raise ValueError('Existing-record changes require exact preconditions')
        return self


class GroundingReview(ExecutionContract):
    checkpoint_id: Identifier
    row_id: Identifier
    record_digest: Sha256
    snapshot_id: Identifier
    need_key: str=Field(pattern=r'^[a-z][a-z0-9_-]{0,39}$')
    source_id: Identifier
    source_digest: Sha256
    chunk_id: str=Field(min_length=3,max_length=150)
    exact_quote: str=Field(min_length=10,max_length=1500)
    relation: Literal['supports','contradicts','unresolved']
    rationale: str=Field(min_length=20,max_length=1000)
    confirm_owner_annotation: StrictBool
    @field_validator('confirm_owner_annotation')
    @classmethod
    def explicit(cls,v):
        if v is not True: raise ValueError('Explicit owner-annotation confirmation is required; this is not independent expert qualification')
        return v


class LocalAssetUpload(ExecutionContract):
    data_base64: str=Field(min_length=4,max_length=2_800_000)
    media_type: Literal['image/png','image/jpeg','image/webp','audio/wav','audio/flac','audio/mpeg','audio/ogg','video/mp4','video/webm','application/json','application/vnd.magnetron.spatial+json']
    partition: Literal['development','preview','qualification','sealed']
    rights_confirmed: StrictBool
    @field_validator('rights_confirmed')
    @classmethod
    def authorized(cls,v):
        if v is not True: raise ValueError('Explicit local asset processing rights are required')
        return v


class FreshLocalControls(FixtureConsent):
    expected_head: Identifier
    expected_digest: Sha256
    seed: int=Field(default=4500,ge=0,le=900000,strict=True)
