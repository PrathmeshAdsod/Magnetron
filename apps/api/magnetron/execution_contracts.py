from typing import Literal
from pydantic import Field, StrictBool, field_validator
from .contracts import Contract

class ExecutionContract(Contract):
    model_config = {"extra": "forbid", "strict": True, "str_strip_whitespace": True}

class SpecInput(ExecutionContract):
    expected_project_revision: int = Field(ge=1)
    intended_input: str = Field(min_length=10, max_length=3000)
    intended_output: str = Field(min_length=10, max_length=3000)
    constraints: str = Field(min_length=10, max_length=3000)
    quantity: int = Field(ge=1, le=10000)
    export_format: Literal["json", "jsonl"] = "jsonl"
    coverage: list[str] = Field(min_length=1, max_length=30)

    @field_validator("coverage")
    @classmethod
    def coverage_is_valid(cls, value):
        items = [item.strip() for item in value]
        if any(not item or len(item) > 100 for item in items) or len(set(items)) != len(items):
            raise ValueError("Coverage needs unique nonempty slices of at most 100 characters")
        return items

class FixtureConsent(ExecutionContract):
    fixture_only: StrictBool
    rights_confirmed: StrictBool

    @field_validator("fixture_only", "rights_confirmed")
    @classmethod
    def consent_required(cls, value):
        if value is not True:
            raise ValueError("Explicit fixture-only confirmation is required")
        return value

class ResearchAuthorization(FixtureConsent):
    spec_id: str = Field(min_length=1, max_length=64)
    spec_digest: str = Field(min_length=64, max_length=64)
    ceiling: int = Field(ge=1, le=1000000)

class WorkflowRevision(ExecutionContract):
    expected_revision: int = Field(ge=1)

class DirectionAcceptance(WorkflowRevision):
    preview_digest: str = Field(min_length=64, max_length=64)

class ProductionAuthorization(FixtureConsent):
    expected_revision: int = Field(ge=1)
    preview_digest: str = Field(min_length=64, max_length=64)
    ceiling: int = Field(ge=1, le=1000000)

class WorkerStep(ExecutionContract):
    operation_id: str = Field(min_length=1, max_length=64)
