from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

Family = Literal["Language & Reasoning", "Agents & Computer Use", "Images", "Video", "Audio & Speech", "Tables & Time Series", "Robotics & 3D"]

class ProjectCreate(Contract):
    title: str = Field(min_length=2, max_length=100)
    goal: str = Field(min_length=10, max_length=3000)
    mode: Literal["create", "improve"]
    family: Family = "Language & Reasoning"

class Row(Contract):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    input: str = Field(max_length=20000)
    target: str = Field(max_length=20000)
    category: str = Field(min_length=1, max_length=100)
    group: str = Field(min_length=1, max_length=100)
    split: Literal["development", "qualification", "sealed"]
    quarantined: bool = False

class Diagnose(Contract):
    checkpoint_id: str
    rights_confirmed: Literal[True]
    sample_limit: int = Field(default=500, ge=1, le=5000)
    objective: str = Field(min_length=10, max_length=3000)

class Decision(Contract):
    expected_revision: int = Field(ge=1)
    change_id: str
    decision: Literal["accept", "reject"]

class PlanCheck(Contract):
    expected_revision: int = Field(ge=1)

class FixtureRelease(Contract):
    expected_revision: int = Field(ge=1)
    expected_head: str
    plan_digest: str
    rights_confirmed: Literal[True]
    fixture_only: Literal[True]
    confirm_new_checkpoint: Literal[True]
