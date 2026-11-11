"""Data contracts cannot select images, executable flags, tools or resource policy."""
from typing import Literal
from pydantic import Field, StrictBool, field_validator
from .execution_contracts import ExecutionContract
from .science_contracts import Identifier, Sha256


class EvaluationRequest(ExecutionContract):
    checkpoint_id: Identifier
    row_id: Identifier
    record_digest: Sha256
    rights_confirmed: StrictBool
    @field_validator('rights_confirmed')
    @classmethod
    def authorized(cls,v):
        if v is not True: raise ValueError('Local code/media processing rights must be explicit')
        return v


class EvaluationAction(ExecutionContract):
    expected_revision: int=Field(ge=1,strict=True)


class Observation(ExecutionContract):
    criterion: str=Field(pattern=r'^[a-z][a-z0-9_]{1,39}$')
    outcome: Literal['pass','fail','uncertain']
    start_ms: int | None=Field(default=None,ge=0,le=30_000,strict=True)
    end_ms: int | None=Field(default=None,ge=1,le=30_000,strict=True)
    region: tuple[int,int,int,int] | None=Field(default=None,strict=False)
    note: str=Field(min_length=10,max_length=500)


class MediaReview(ExecutionContract):
    result_digest: Sha256
    observations: tuple[Observation,...]=Field(min_length=1,max_length=16,strict=False)
    transcript: str | None=Field(default=None,max_length=3000)
    viewed_original_in_full: StrictBool
    acknowledge_unqualified_review: StrictBool
    @field_validator('viewed_original_in_full','acknowledge_unqualified_review')
    @classmethod
    def explicit(cls,v):
        if v is not True: raise ValueError('Full original review and evidence limits must be acknowledged')
        return v
