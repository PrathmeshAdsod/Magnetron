"""Candidate discovery and reviewed route eligibility are separate objects."""
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Literal
from pydantic import Field, model_validator
from ..science_contracts import Identifier, ScientificContract, Sha256


class RoutePolicy(ScientificContract):
    id: Identifier
    model_id: str = Field(min_length=3,max_length=150,pattern=r'^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$')
    endpoint: Literal['https://openrouter.ai/api/v1/chat/completions']
    provider_allowlist: tuple[str,...] = Field(min_length=1,max_length=5,strict=False)
    purpose: Literal['research','evaluation','generation']
    data_class: Literal['authored_public']
    enabled: bool = False
    eligibility_review: Sha256
    price_review: Sha256
    task_qualification: Sha256 | None = None
    maximum_input_chars: int = Field(ge=100,le=24000)
    maximum_output_tokens: int = Field(ge=1,le=8192)
    maximum_billable_input_tokens: int = Field(ge=1,le=2_000_000)
    input_usd_per_token: str = Field(pattern=r'^\d+(?:\.\d{1,12})?$')
    output_usd_per_token: str = Field(pattern=r'^\d+(?:\.\d{1,12})?$')
    maximum_extra_fee_micros: int = Field(ge=0,le=1_000_000)
    valid_until: int = Field(ge=1)

    @model_validator(mode='after')
    def scope(self):
        if len(set(self.provider_allowlist))!=len(self.provider_allowlist) or any(not p or len(p)>100 for p in self.provider_allowlist): raise ValueError('Provider allowlist must be unique and explicit')
        if self.purpose=='generation' and self.task_qualification is None: raise ValueError('Production generation needs task qualification evidence')
        return self


def candidate_pool(path=None):
    path=Path(path) if path else Path(__file__).resolve().parents[4]/'config/model_candidates.2026-11-07.json'
    value=json.loads(path.read_text(encoding='utf-8'))
    candidates = value.get("candidates")
    if (
        value.get("schema_version") != "model-candidate-pool-v1"
        or value.get("pool_target") != 20
        or not isinstance(candidates, list)
        or len(candidates) != 20
        or len({candidate["id"] for candidate in candidates}) != 20
    ):
        raise ValueError("Candidate catalog is incomplete or malformed")
    if any(candidate.get("enabled") is not False or candidate.get("state") != "discovered"
           for candidate in candidates):
        raise ValueError("Discovery snapshot cannot enable executable routes")
    return value
