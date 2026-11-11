"""Versioned scientific envelopes. Validation is not rights or quality approval."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .artifacts import digest
from .contracts import Family

Identifier = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$")]
ProjectId = Annotated[str, Field(pattern=r"^[A-Za-z0-9]{1,64}$")]
Sha256 = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Purpose = Literal["development", "calibration", "preview", "qualification", "sealed"]
Modality = Literal["text", "image", "video", "audio", "table", "time_series", "spatial", "code", "tool_trace", "document"]
Role = Literal["learner_input", "target", "reference", "annotation", "trace"]
Outcome = Literal["pass", "fail", "unknown", "error"]


class ScientificContract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True, str_strip_whitespace=True, revalidate_instances="always")

    @property
    def fingerprint(self):
        return digest(self.model_dump(mode="json"))


class VersionRef(ScientificContract):
    id: Identifier
    version: str = Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    digest: Sha256


class RequirementContract(ScientificContract):
    schema_version: Literal["requirement-v1"] = "requirement-v1"
    project_id: ProjectId
    family: Family
    consumer_task: str = Field(min_length=10, max_length=3000)
    legitimate_input: str = Field(min_length=10, max_length=3000)
    target_semantics: str = Field(min_length=10, max_length=3000)
    constraints: str = Field(min_length=10, max_length=3000)
    coverage: tuple[Identifier, ...] = Field(min_length=1, max_length=30, strict=False)
    intended_use: Literal["authored_fixture_only", "training_data", "evaluation_data"]
    rights_basis: VersionRef

    @model_validator(mode="after")
    def unique_coverage(self):
        if len(set(self.coverage)) != len(self.coverage):
            raise ValueError("Coverage keys must be unique")
        return self


class ScenarioSpec(ScientificContract):
    schema_version: Literal["scenario-v1"] = "scenario-v1"
    id: Identifier
    project_id: ProjectId
    family: Family
    requirement_digest: Sha256
    partition: Purpose
    group_ids: tuple[Identifier, ...] = Field(min_length=1, max_length=30, strict=False)
    legitimate_input_boundary: str = Field(min_length=10, max_length=3000)
    answerability: Literal["answerable", "unanswerable", "clarification_required", "unknown"]
    oracle: VersionRef | None

    @model_validator(mode="after")
    def oracle_required(self):
        if len(set(self.group_ids)) != len(self.group_ids):
            raise ValueError("Scenario groups must be unique")
        if self.answerability != "unknown" and self.oracle is None:
            raise ValueError("An answerability label needs a pinned oracle, including abstention tasks")
        return self


class ArtifactRef(ScientificContract):
    project_id: ProjectId
    key: str = Field(min_length=3, max_length=300, pattern=r"^[A-Za-z0-9][A-Za-z0-9/_.-]+$")
    digest: Sha256
    byte_size: int = Field(ge=1, le=10_000_000_000)
    media_type: str = Field(pattern=r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")
    purpose: Purpose
    rights_basis: VersionRef

    @model_validator(mode="after")
    def scoped_key(self):
        if not self.key.startswith(self.project_id + "/") or any(p in {"", ".", ".."} for p in self.key.split("/")):
            raise ValueError("Artifact key must remain inside its project")
        return self


class TextSpan(ScientificContract):
    kind: Literal["text_span"] = "text_span"
    start: int = Field(ge=0)
    end: int = Field(ge=1)
    unit: Literal["utf8_byte", "unicode_codepoint"]

    @model_validator(mode="after")
    def ordered(self):
        if self.end <= self.start:
            raise ValueError("Text interval must be nonempty and ordered")
        return self


class TimeSpan(ScientificContract):
    kind: Literal["time_span"] = "time_span"
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=1)

    @model_validator(mode="after")
    def ordered(self):
        if self.end_ms <= self.start_ms:
            raise ValueError("Time interval must be nonempty and ordered")
        return self


class ImageRegion(ScientificContract):
    kind: Literal["image_region"] = "image_region"
    page: int | None = Field(default=None, ge=1)
    x: float = Field(ge=0, lt=1, allow_inf_nan=False)
    y: float = Field(ge=0, lt=1, allow_inf_nan=False)
    width: float = Field(gt=0, le=1, allow_inf_nan=False)
    height: float = Field(gt=0, le=1, allow_inf_nan=False)

    @model_validator(mode="after")
    def bounded(self):
        if self.x + self.width > 1 or self.y + self.height > 1:
            raise ValueError("Normalized region must fit inside the image/page")
        return self


Locator = Annotated[TextSpan | TimeSpan | ImageRegion, Field(discriminator="kind")]


class SpatialFrame(ScientificContract):
    id: Identifier
    dimension: Literal[2, 3]
    distance_unit: Literal["m", "cm", "mm"]
    convention: str = Field(min_length=10, max_length=500)


class TextPart(ScientificContract):
    kind: Literal["text"] = "text"
    id: Identifier
    role: Role
    text: str = Field(min_length=1, max_length=20000)


class ArtifactPart(ScientificContract):
    kind: Literal["artifact"] = "artifact"
    id: Identifier
    role: Role
    modality: Modality
    artifact: ArtifactRef
    locator: Locator | None = None
    frame: SpatialFrame | None = None

    @model_validator(mode="after")
    def representation(self):
        media = self.artifact.media_type
        prefixes = {"image": "image/", "video": "video/", "audio": "audio/"}
        if self.modality in prefixes and not media.startswith(prefixes[self.modality]):
            raise ValueError("Declared modality and media type disagree")
        structured = {
            "table": {"text/csv", "text/tab-separated-values", "application/json", "application/vnd.apache.parquet"},
            "time_series": {"text/csv", "application/json", "application/vnd.apache.parquet"},
            "spatial": {"application/vnd.magnetron.spatial+json", "model/gltf+json", "model/gltf-binary", "model/obj"},
            "tool_trace": {"application/json", "application/x-ndjson"},
        }
        if self.modality in structured and media not in structured[self.modality]:
            raise ValueError("Structured modality needs a declared supported representation")
        if self.modality == "code" and not (media.startswith("text/") or media == "application/json"):
            raise ValueError("Code needs a textual or structured representation")
        if self.modality == "text":
            raise ValueError("Use an inline text part or a document artifact")
        if self.modality == "spatial" and self.frame is None:
            raise ValueError("Spatial artifacts need an explicit coordinate frame")
        if self.modality != "spatial" and self.frame is not None:
            raise ValueError("Coordinate frame belongs to a spatial artifact")
        if isinstance(self.locator, TimeSpan) and self.modality not in {"audio", "video", "time_series"}:
            raise ValueError("Time interval requires a temporal modality")
        if isinstance(self.locator, ImageRegion) and self.modality not in {"image", "document"}:
            raise ValueError("Region requires an image or document")
        if isinstance(self.locator, TextSpan) and self.modality not in {"document", "code", "tool_trace"}:
            raise ValueError("Text offsets require a textual artifact")
        return self


Part = Annotated[TextPart | ArtifactPart, Field(discriminator="kind")]


class DataRecord(ScientificContract):
    schema_version: Literal["data-record-v2"] = "data-record-v2"
    project_id: ProjectId
    id: Identifier
    family: Family
    scenario_id: Identifier
    requirement_digest: Sha256
    recipe: VersionRef
    partition: Purpose
    group_ids: tuple[Identifier, ...] = Field(min_length=1, max_length=30, strict=False)
    coverage: tuple[str, ...] = Field(min_length=1, max_length=30, strict=False)
    origin: Literal["authored_fixture", "generated", "transformed", "recorded"]
    parts: tuple[Part, ...] = Field(min_length=2, max_length=100, strict=False)

    @model_validator(mode="after")
    def boundaries(self):
        if len({p.id for p in self.parts}) != len(self.parts) or len(set(self.group_ids)) != len(self.group_ids):
            raise ValueError("Part and group identifiers must be unique")
        if any(not c or len(c) > 100 for c in self.coverage) or len(set(self.coverage)) != len(self.coverage):
            raise ValueError("Coverage needs unique nonempty slices")
        roles = {p.role for p in self.parts}
        if not {"learner_input", "target"}.issubset(roles):
            raise ValueError("Records need distinct learner input and target parts")
        for part in self.parts:
            if isinstance(part, ArtifactPart) and (part.artifact.project_id != self.project_id or part.artifact.purpose != self.partition):
                raise ValueError("Artifact project/purpose must match the record; protected evidence cannot be repurposed")
        required = {"Images": {"image"}, "Video": {"video"}, "Audio & Speech": {"audio"}, "Tables & Time Series": {"table", "time_series"}, "Robotics & 3D": {"spatial"}}
        visible = {p.modality for p in self.parts if isinstance(p, ArtifactPart) and p.role in {"learner_input", "target"}}
        if self.family in required and not required[self.family].intersection(visible):
            raise ValueError("Family requires a typed modality artifact, not only a text description")
        return self

    def learner_inputs(self):
        # This is a projection, not an access grant. Caller must enforce purpose access.
        return tuple(p for p in self.parts if p.role == "learner_input")


class CheckSpec(ScientificContract):
    key: Identifier
    scope: Literal["record", "dataset", "composition"]
    method: Literal["deterministic", "model", "human", "unavailable"]
    evaluator: VersionRef
    mandatory: bool = True


class EvaluationPlan(ScientificContract):
    schema_version: Literal["evaluation-plan-v1"] = "evaluation-plan-v1"
    id: Identifier
    version: str = Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    purpose: Literal["fixture_mechanics", "capability_qualification"]
    checks: tuple[CheckSpec, ...] = Field(min_length=1, max_length=100, strict=False)

    @model_validator(mode="after")
    def unique_checks(self):
        if len({c.key for c in self.checks}) != len(self.checks) or not any(c.mandatory for c in self.checks):
            raise ValueError("Evaluation needs unique checks and at least one mandatory check")
        if len({c.scope for c in self.checks}) != 1:
            raise ValueError("Record, dataset and composition evaluation need separate plans")
        return self


class Finding(ScientificContract):
    project_id: ProjectId
    subject_digest: Sha256
    check_key: Identifier
    evaluator: VersionRef
    outcome: Outcome
    reason_code: Identifier
    evidence: tuple[ArtifactRef, ...] = Field(default=(), max_length=30, strict=False)


class EvaluationDecision(ScientificContract):
    project_id: ProjectId
    partition: Purpose
    subject_scope: Literal["record", "dataset", "composition"]
    subject_digest: Sha256
    plan_digest: Sha256
    outcome: Outcome
    gate: Literal["pass", "hold", "fail"]
    missing_checks: tuple[Identifier, ...] = Field(strict=False)
    failed_mandatory: tuple[Identifier, ...] = Field(strict=False)
    findings: tuple[Finding, ...] = Field(strict=False)
    # An aggregation is evidence, never permission or proof of a qualified family.
    capability_qualified: Literal[False] = False


class EvaluationSubject(ScientificContract):
    project_id: ProjectId
    digest: Sha256
    partition: Purpose
    scope: Literal["record", "dataset", "composition"]


class PartRef(ScientificContract):
    record_id: Identifier
    record_digest: Sha256
    part_id: Identifier


class AlignmentLink(ScientificContract):
    id: Identifier
    source: PartRef
    target: PartRef
    relation: Literal["temporal_alignment", "entity_correspondence", "spatial_transform", "derivation", "support"]
    evidence: tuple[ArtifactRef, ...] = Field(default=(), max_length=30, strict=False)


class CompositionContract(ScientificContract):
    schema_version: Literal["composition-v1"] = "composition-v1"
    project_id: ProjectId
    partition: Purpose
    requirement_digest: Sha256
    records: tuple[DataRecord, ...] = Field(min_length=2, max_length=16, strict=False)
    links: tuple[AlignmentLink, ...] = Field(min_length=1, max_length=128, strict=False)
    evaluation_plan: EvaluationPlan

    @model_validator(mode="after")
    def aligned_scope(self):
        records = {r.id: r for r in self.records}
        if len(records) != len(self.records) or len({link.id for link in self.links}) != len(self.links):
            raise ValueError("Composition record/link identities must be unique")
        if any(r.project_id != self.project_id or r.partition != self.partition or r.requirement_digest != self.requirement_digest for r in self.records):
            raise ValueError("Composition components must share project, purpose and requirement")
        graph = {key: set() for key in records}
        for link in self.links:
            if link.source.record_id == link.target.record_id:
                raise ValueError("Composition links must connect distinct records")
            for endpoint in (link.source, link.target):
                component = records.get(endpoint.record_id)
                if component is None or endpoint.record_digest != component.fingerprint or endpoint.part_id not in {p.id for p in component.parts}:
                    raise ValueError("Alignment endpoint must pin an existing record and part")
            if any(e.project_id != self.project_id or e.purpose != self.partition for e in link.evidence):
                raise ValueError("Alignment evidence has a different project/purpose")
            graph[link.source.record_id].add(link.target.record_id)
            graph[link.target.record_id].add(link.source.record_id)
        visited, pending = set(), [next(iter(records))]
        while pending:
            key = pending.pop()
            if key not in visited:
                visited.add(key)
                pending.extend(graph[key] - visited)
        if visited != set(records):
            raise ValueError("Every composition component needs a connected alignment obligation")
        if not any(c.scope == "composition" and c.mandatory for c in self.evaluation_plan.checks):
            raise ValueError("Passing components cannot replace mandatory composition evaluation")
        return self
