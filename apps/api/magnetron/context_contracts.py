from datetime import date
from zoneinfo import ZoneInfo,ZoneInfoNotFoundError
import re
from typing import Literal
from pydantic import Field, StrictBool, field_validator, model_validator
from .execution_contracts import ExecutionContract

class ContextNeed(ExecutionContract):
    key: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,39}$")
    question: str = Field(min_length=10, max_length=500)

class PlanInput(ExecutionContract):
    expected_sequence: int = Field(ge=0)
    mode: Literal["grounded", "self_contained"] = "grounded"
    rationale: str = Field(min_length=20, max_length=1500)
    needs: list[ContextNeed] = Field(max_length=15)
    jurisdiction: str = Field(min_length=2, max_length=150)
    as_of: str
    timezone: str=Field(default='UTC',min_length=2,max_length=80)
    max_age_hours: int = Field(ge=1, le=87600)
    top_k: int = Field(ge=1, le=8, default=4)
    context_chars: int = Field(ge=1000, le=12000, default=4000)
    allowed_domains: list[str] = Field(max_length=20, default_factory=list)
    retrieval_aliases: list[list[str]]=Field(default_factory=list,max_length=12)

    @field_validator('retrieval_aliases')
    @classmethod
    def bounded_aliases(cls,value):
        if any(not 2<=len(group)<=6 or any(not isinstance(v,str) or not 2<=len(v)<=80 for v in group) or len(set(group))!=len(group) for group in value):
            raise ValueError('Aliases require 2–6 unique explicit phrases per group, each 2–80 characters')
        return value

    @field_validator("as_of")
    @classmethod
    def iso_date(cls, value):
        date.fromisoformat(value)
        return value

    @field_validator('timezone')
    @classmethod
    def known_timezone(cls,value):
        try:ZoneInfo(value)
        except (ValueError,ZoneInfoNotFoundError):raise ValueError('Use an explicit installed IANA timezone') from None
        return value

    @field_validator("allowed_domains")
    @classmethod
    def domains(cls, value):
        if len(set(value)) != len(value) or any(not re.fullmatch(r"(?=.{4,253}$)[a-z0-9]+(?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9]+(?:[a-z0-9-]*[a-z0-9])?)+", v) for v in value):
            raise ValueError("Use unique lowercase public domain names without URL paths")
        return value

    @model_validator(mode="after")
    def appropriate_scope(self):
        if len({n.key for n in self.needs}) != len(self.needs):
            raise ValueError("Need keys must be unique")
        if self.mode == "grounded" and not self.needs:
            raise ValueError("Grounded tasks need at least one information requirement")
        if self.mode == "self_contained" and self.needs:
            raise ValueError("Self-contained tasks must explicitly have no external factual needs")
        return self

class Confirmed(ExecutionContract):
    @field_validator("rights_confirmed", "fixture_only", "public_query_confirmed", check_fields=False)
    @classmethod
    def explicitly_true(cls, value):
        if value is not True: raise ValueError("Explicit scoped confirmation is required")
        return value

class DocumentInput(Confirmed):
    plan_id: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=3, max_length=200)
    text: str = Field(min_length=20, max_length=24000)
    need_keys: list[str] = Field(min_length=1, max_length=15)
    jurisdiction: str = Field(min_length=2, max_length=150)
    effective_from: str
    effective_to: str | None = None
    rights_confirmed: StrictBool

    @field_validator("effective_from", "effective_to")
    @classmethod
    def dates(cls, v):
        if v is not None: date.fromisoformat(v)
        return v

    @model_validator(mode="after")
    def period(self):
        if self.effective_to and self.effective_to < self.effective_from:
            raise ValueError("Effective period is inverted")
        if "\x00" in self.text: raise ValueError("Binary documents are not supported")
        return self

class SourceReview(ExecutionContract):
    decision: Literal["approve", "quarantine", "revoke"]
    reason: str = Field(min_length=10, max_length=500)
    confirm_original_review: StrictBool=False


class OriginalDocumentInput(DocumentInput):
    text: str = Field(min_length=20,max_length=200000)
    format: Literal['text','html']
    source_uri: str | None = Field(default=None,max_length=2000)

    @field_validator('source_uri')
    @classmethod
    def source_reference(cls,value):
        if value is not None:
            from urllib.parse import urlsplit
            parts=urlsplit(value)
            if parts.scheme!='https' or not parts.hostname or parts.username or parts.password: raise ValueError('Source URI is metadata only and must be an HTTPS reference')
        return value

class FreezeContext(ExecutionContract):
    plan_id: str = Field(min_length=1, max_length=64)
    expected_snapshot_sequence: int = Field(ge=0)

class RetrievalInput(ExecutionContract):
    snapshot_id: str = Field(min_length=1, max_length=64)
    need_key: str = Field(min_length=1, max_length=40)
    query: str = Field(min_length=3, max_length=1000)

class SearchAuthorization(Confirmed):
    plan_id: str = Field(min_length=1, max_length=64)
    ceiling: int = Field(ge=1, le=20)
    allow_row_gaps: bool = False
    fixture_only: StrictBool

class SearchInput(Confirmed):
    grant_id: str = Field(min_length=1, max_length=64)
    need_key: str = Field(min_length=1, max_length=40)
    public_query: str = Field(min_length=10, max_length=500)
    public_query_confirmed: StrictBool
    row_reference: str | None = Field(default=None, min_length=1, max_length=80)
