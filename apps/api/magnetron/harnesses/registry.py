"""Server-owned, source-pinned catalog. No dynamic imports or customer registration."""
import hashlib
from pathlib import Path
from types import MappingProxyType
from typing import Literal
from platform import python_version

import pydantic
from pydantic import Field

from ..artifacts import digest
from ..science_contracts import Family, RequirementContract, ScientificContract, VersionRef
from .language import FIXTURE_PLAN


class HarnessCapability(ScientificContract):
    family: Family
    version: Literal["1.0.0"] = "1.0.0"
    record_schema: Literal["data-record-v2"] = "data-record-v2"
    availability: Literal["contract_only", "fixture_only"]
    capability_qualified: Literal[False] = False
    # `availability` and `record_schema` retain the original data-record-v2 bridge.
    # The bounded seven-family local lifecycle has its own explicit record format.
    local_workflow_available: Literal[True] = True
    local_workflow_record_schema: Literal['semantic-record-v1'] = 'semantic-record-v1'
    acceptance_cases: tuple[str, ...] = Field(strict=False)
    required_evaluation: tuple[str, ...] = Field(strict=False)
    limitations: tuple[str, ...] = Field(strict=False)


_entries = (
    ("Language & Reasoning", "L", ("task_correctness", "source_support", "instruction_fidelity", "coverage")),
    ("Agents & Computer Use", "A", ("state_transition", "policy_compliance", "tool_trace", "behavioral_correctness")),
    ("Images", "I", ("observed_contents", "relations", "annotation_alignment", "rights")),
    ("Video", "V", ("temporal_order", "identity_continuity", "event_grounding", "alignment")),
    ("Audio & Speech", "U", ("semantic_fidelity", "speaker_attribution", "temporal_alignment", "audibility")),
    ("Tables & Time Series", "T", ("relational_constraints", "point_in_time", "utility", "privacy")),
    ("Robotics & 3D", "R", ("coordinate_frames", "calibration", "observability", "spatial_constraints")),
)
CATALOG = MappingProxyType({family: HarnessCapability(family=family,
    availability="fixture_only" if prefix == "L" else "contract_only",
    acceptance_cases=tuple(f"{prefix}{i}" for i in range(1, 5)), required_evaluation=checks,
    limitations=("No scientific capability qualification or production grant", "Legacy authored text bridge; richer local workflows are separate" if prefix == "L" else "Live family endpoints and scientifically calibrated evaluators pending"))
    for family, prefix, checks in _entries})

# Pin the executable contract/aggregation/bridge/catalog sources, not a mutable label.
_root = Path(__file__).resolve().parents[1]
ENGINE_DIGEST = digest({"sources": {name: hashlib.sha256((_root / name).read_bytes()).hexdigest() for name in (
    "science_contracts.py", "evaluation.py", "contracts.py", "artifacts.py", "ports.py", "improvement.py", "execution.py",
    "harnesses/language.py", "harnesses/registry.py", "runtime_contracts.py", "runtime_loader.py", "runtime_catalog.py",
)}, "python": python_version(), "pydantic": pydantic.__version__})


def science_binding(family):
    capability = CATALOG[family]
    return {"schema_version": "science-binding-v1", "harness_digest": capability.fingerprint,
        "implementation_digest": ENGINE_DIGEST, "record_schema": capability.record_schema,
        "evaluator_plan_digest": FIXTURE_PLAN.fingerprint if family == "Language & Reasoning" else None}


def bind_legacy_requirement(project_id, payload):
    # Existing customer-readable coverage labels remain compatible; stable IDs are derived.
    requirement = RequirementContract(project_id=project_id, family=payload["family"], consumer_task=payload["goal"],
        legitimate_input=payload["intended_input"], target_semantics=payload["intended_output"], constraints=payload["constraints"],
        coverage=tuple("slice-" + digest(c)[:20] for c in payload["coverage"]), intended_use="authored_fixture_only",
        rights_basis=VersionRef(id="authored-fixture-rights", version="1.0.0", digest=digest("authored-fixtures-only-v1")))
    return {**science_binding(payload["family"]), "requirement": requirement.model_dump(mode="json"), "requirement_digest": requirement.fingerprint}
