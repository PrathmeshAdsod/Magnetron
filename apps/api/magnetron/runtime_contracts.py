"""Instruction-package data; execution permissions and spend remain platform-owned."""
from typing import Annotated, Literal

from pydantic import Field, model_validator

from .contracts import Family
from .science_contracts import ArtifactRef, Identifier, ProjectId, Purpose, ScientificContract, Sha256, VersionRef

Phase = Literal["interpretation", "context", "research", "evaluation", "improvement", "production"]
PackagePath = Annotated[str, Field(min_length=1, max_length=200, pattern=r"^[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*$")]


class PackageFile(ScientificContract):
    path: PackagePath
    digest: Sha256
    byte_size: int = Field(ge=1, le=32768)

    @model_validator(mode="after")
    def portable_markdown(self):
        reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
        if not self.path.endswith(".md") or any(p in {".", ".."} or p.endswith(".") or p.split(".")[0].upper() in reserved for p in self.path.split("/")):
            raise ValueError("Package content must use portable Markdown file paths")
        return self


class ReferenceSection(ScientificContract):
    id: Identifier
    file: PackageFile
    start_line: int = Field(ge=1, le=10000)
    end_line: int = Field(ge=1, le=10000)
    section_digest: Sha256

    @model_validator(mode="after")
    def interval(self):
        if self.end_line < self.start_line:
            raise ValueError("Reference section must have an ordered line interval")
        return self


class SkillManifest(ScientificContract):
    schema_version: Literal["runtime-skill-v1"] = "runtime-skill-v1"
    id: Identifier
    version: str = Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    description: str = Field(min_length=10, max_length=500)
    provenance: Literal["repository_authored_seed", "project_private"]
    usage_basis: Literal["owner_authored_internal", "project_scoped_review_required"]
    evidence_status: Literal["authored_unqualified"] = "authored_unqualified"
    families: tuple[Family, ...] = Field(min_length=1, max_length=7, strict=False)
    phases: tuple[Phase, ...] = Field(min_length=1, max_length=6, strict=False)
    purposes: tuple[Purpose, ...] = Field(min_length=1, max_length=5, strict=False)
    input_schema: VersionRef
    output_schema: VersionRef
    instructions: PackageFile
    references: tuple[ReferenceSection, ...] = Field(default=(), max_length=16, strict=False)

    @model_validator(mode="after")
    def unique_metadata(self):
        for values in (self.families, self.phases, self.purposes, tuple(r.id for r in self.references)):
            if len(set(values)) != len(values):
                raise ValueError("Package applicability and reference identities must be unique")
        files = {}
        for file in (self.instructions, *(r.file for r in self.references)):
            if file.path in files and files[file.path] != file:
                raise ValueError("A file cannot have contradictory identities")
            files[file.path] = file
        if self.instructions.path != "SKILL.md":
            raise ValueError("Instruction entry point must be SKILL.md")
        return self


class InstructionProposal(ScientificContract):
    """Planning output interface; this data cannot authorize mutations or tools."""
    schema_version: Literal["instruction-proposal-v1"] = "instruction-proposal-v1"
    project_id: ProjectId
    purpose: Purpose
    requirement_digest: Sha256
    kind: Literal["interpretation", "context", "research", "evaluation", "improvement", "assurance"]
    summary: str = Field(min_length=10, max_length=3000)
    unresolved: tuple[Annotated[str, Field(min_length=1, max_length=1000)], ...] = Field(default=(), max_length=20, strict=False)
    evidence: tuple[ArtifactRef, ...] = Field(default=(), max_length=30, strict=False)
    authority: Literal["proposal_only"] = "proposal_only"

    @model_validator(mode="after")
    def evidence_scope(self):
        if any(e.project_id != self.project_id or e.purpose != self.purpose for e in self.evidence):
            raise ValueError("Instruction proposals cannot borrow evidence from another project/purpose")
        return self


class SkillReview(ScientificContract):
    """Trusted registration, kept outside the instruction package."""
    package: VersionRef
    scope: Literal["shared_authored", "project_private"]
    project_id: ProjectId | None = None
    status: Literal["reviewed_fixture", "revoked"]
    review_revision: int = Field(ge=1)
    families: tuple[Family, ...] = Field(min_length=1, max_length=7, strict=False)
    phases: tuple[Phase, ...] = Field(min_length=1, max_length=6, strict=False)
    purposes: tuple[Purpose, ...] = Field(min_length=1, max_length=5, strict=False)

    @model_validator(mode="after")
    def scoped(self):
        if (self.scope == "project_private") != (self.project_id is not None):
            raise ValueError("Private review requires exactly one project; shared review cannot name a project")
        return self


class SkillSelection(ScientificContract):
    package: VersionRef
    reference_ids: tuple[Identifier, ...] = Field(default=(), max_length=8, strict=False)

    @model_validator(mode="after")
    def unique_sections(self):
        if len(set(self.reference_ids)) != len(self.reference_ids):
            raise ValueError("Selected references must be unique")
        return self


class ExtensionDescriptor(ScientificContract):
    ref: VersionRef
    handler: Literal["fixture_policy_v2"]
    family: Literal["Language & Reasoning"] = "Language & Reasoning"
    phases: tuple[Literal["research", "production"], ...] = Field(min_length=1, max_length=2, strict=False)
    evidence_status: Literal["fixture_only"] = "fixture_only"


class RecipeStage(ScientificContract):
    phase: Literal["research", "production"]
    extension: VersionRef
    skills: tuple[SkillSelection, ...] = Field(min_length=1, max_length=4, strict=False)

    @model_validator(mode="after")
    def unique_skills(self):
        if len({s.package.id for s in self.skills}) != len(self.skills):
            raise ValueError("Recipe stage cannot include a skill twice or mix its versions")
        return self


class RuntimeRecipe(ScientificContract):
    schema_version: Literal["runtime-recipe-v1"] = "runtime-recipe-v1"
    id: Identifier
    version: str = Field(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")
    family: Family
    mode: Literal["create", "improve"]
    project_id: ProjectId | None = None
    stages: tuple[RecipeStage, ...] = Field(min_length=2, max_length=2, strict=False)
    evidence_status: Literal["fixture_only"] = "fixture_only"

    @model_validator(mode="after")
    def complete(self):
        if {s.phase for s in self.stages} != {"research", "production"}:
            raise ValueError("Fixture recipe needs exactly one research and one production stage")
        return self

    @property
    def ref(self):
        return VersionRef(id=self.id, version=self.version, digest=self.fingerprint)


class RuntimePolicy(ScientificContract):
    """Trusted platform configuration. Monetary authorization is a separate ledger."""
    version: Literal["fixture-runtime-policy-v1"] = "fixture-runtime-policy-v1"
    allowed_extensions: tuple[VersionRef, ...] = Field(max_length=8, strict=False)
    allowed_purposes: tuple[Literal["development"], ...] = Field(min_length=1, max_length=1, strict=False)
    max_skills: int = Field(default=3, ge=1, le=4)
    max_references: int = Field(default=4, ge=0, le=8)
    max_instruction_bytes: int = Field(default=16000, ge=1, le=32768)
    max_reference_bytes: int = Field(default=8000, ge=0, le=32768)
    max_total_bytes: int = Field(default=24000, ge=1, le=65536)


class LoadContext(ScientificContract):
    project_id: ProjectId
    family: Family
    mode: Literal["create", "improve"]
    phase: Phase
    purpose: Purpose
    requirement_digest: Sha256


class LoadedReference(ScientificContract):
    model_config = {**ScientificContract.model_config, "str_strip_whitespace": False}
    id: Identifier
    path: PackagePath
    file_digest: Sha256
    start_line: int
    end_line: int
    digest: Sha256
    text: str = Field(min_length=1, max_length=32768)


class LoadedSkill(ScientificContract):
    model_config = {**ScientificContract.model_config, "str_strip_whitespace": False}
    package: VersionRef
    review_digest: Sha256
    instruction_digest: Sha256
    instructions: str = Field(min_length=1, max_length=32768)
    references: tuple[LoadedReference, ...] = Field(max_length=8, strict=False)


class LoadedPhase(ScientificContract):
    schema_version: Literal["runtime-phase-v1"] = "runtime-phase-v1"
    context: LoadContext
    recipe: VersionRef
    policy_digest: Sha256
    extension: VersionRef
    skills: tuple[LoadedSkill, ...] = Field(min_length=1, max_length=4, strict=False)
    content_bytes: int = Field(ge=1, le=65536)
    evidence_status: Literal["loaded_instructions_not_measured_improvement"] = "loaded_instructions_not_measured_improvement"

    def audit(self):
        return {"schema_version": "runtime-audit-v1", "project_id": self.context.project_id,
            "phase": self.context.phase, "purpose": self.context.purpose, "recipe": self.recipe.model_dump(mode="json"),
            "policy_digest": self.policy_digest, "extension": self.extension.model_dump(mode="json"),
            "pack_digest": self.fingerprint, "content_bytes": self.content_bytes,
            "skills": [{"package": s.package.model_dump(mode="json"), "review_digest": s.review_digest,
                "instruction_digest": s.instruction_digest,
                "references": [{k: v for k, v in r.model_dump().items() if k != "text"} for r in s.references]} for s in self.skills],
            "evidence_status": self.evidence_status}
