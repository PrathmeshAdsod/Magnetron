"""Validated deployment composition; no credentials, dynamic imports or tools in config."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .artifacts import digest

class StrictConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

class ExecutionPolicy(StrictConfig):
    version: str = "fixture-policy-v3"
    batch_size: int = Field(default=4, ge=1, le=100)
    preview_size: int = Field(default=3, ge=1, le=25)
    maximum_fixture_rows: int = Field(default=100, ge=1, le=1000)
    lease_seconds: int = Field(default=120, ge=5, le=900)
    unit: Literal["fixture_unit"] = "fixture_unit"
    evaluator_version: str = "structural-fixture-v2"

    @property
    def fingerprint(self):
        return digest(self.model_dump())

class DeploymentProfile(StrictConfig):
    environment: Literal["development", "test", "production"] = "development"
    company_name: str = Field(default="Example workspace", min_length=2, max_length=100)
    company_provenance: Literal["fictional_fixture", "owner_verified"] = "fictional_fixture"
    identity_adapter: Literal["fixture", "firebase"] = "fixture"
    provider_adapter: Literal["fixture", "qualified_external"] = "fixture"
    artifact_adapter: Literal["local", "r2"] = "local"
    database_adapter: Literal["sqlite", "postgresql"] = "sqlite"
    seed_fixtures: bool = True
    execution: ExecutionPolicy = Field(default_factory=ExecutionPolicy)

    @model_validator(mode="after")
    def reject_demo_production(self):
        if self.environment == "production":
            if self.company_provenance != "owner_verified" or self.seed_fixtures or self.identity_adapter != "firebase" or self.provider_adapter != "qualified_external" or self.artifact_adapter != "r2" or self.database_adapter != "postgresql":
                raise ValueError("Production rejects fictional company data, fixture identity/providers/seeding and local persistence")
            # A declared adapter name is not implementation/qualification evidence.
            raise ValueError("Production composition is not yet qualified: cloud adapters, identity, PostgreSQL and release review remain required")
        return self

DEFAULT_PROFILE = DeploymentProfile()
