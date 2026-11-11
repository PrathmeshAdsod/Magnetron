"""Bounded data-only loader. No imports, scripts, URLs, provider calls or spend."""
import hashlib
import json
import os
from pathlib import Path
import stat
from types import MappingProxyType

from .artifacts import digest
from .runtime_contracts import (ExtensionDescriptor, LoadContext, LoadedPhase, LoadedReference, LoadedSkill,
    InstructionProposal, RuntimePolicy, RuntimeRecipe, SkillManifest, SkillReview, SkillSelection)
from .science_contracts import RequirementContract, VersionRef

CONTRACT_REFS = MappingProxyType({key: VersionRef(id=key, version="1.0.0", digest=digest(schema.model_json_schema())) for key, schema in (
    ("requirement-v1", RequirementContract), ("instruction-proposal-v1", InstructionProposal),
)})


class RuntimeLoadError(ValueError):
    pass


def _json(data):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise RuntimeLoadError("Duplicate JSON key in runtime metadata")
            result[key] = value
        return result
    def invalid(_):
        raise RuntimeLoadError("Non-finite JSON value in runtime metadata")
    return json.loads(data, object_pairs_hook=unique, parse_constant=invalid)


class RuntimeRegistry:
    def __init__(self, root, reviews, recipes, extensions, policy):
        self.root = Path(root).absolute()
        if self.root.is_symlink() or self.root.is_junction() or not self.root.is_dir():
            raise RuntimeLoadError("Runtime root must be a trusted ordinary deployment directory")
        self.root = self.root.resolve(strict=True)
        self.policy = RuntimePolicy.model_validate(policy)
        reviewed = [SkillReview.model_validate(r) for r in reviews]
        if len({(r.project_id, r.package.id, r.package.version) for r in reviewed}) != len(reviewed):
            raise RuntimeLoadError("Duplicate runtime package version registration")
        self.reviews = MappingProxyType({(r.project_id, r.package.id, r.package.version): r for r in reviewed})
        candidates = [RuntimeRecipe.model_validate(r) for r in recipes]
        if len({(r.project_id, r.family, r.mode) for r in candidates}) != len(candidates):
            raise RuntimeLoadError("Ambiguous active runtime recipe")
        self.recipes = MappingProxyType({(r.project_id, r.family, r.mode): r for r in candidates})
        implementations = [ExtensionDescriptor.model_validate(e) for e in extensions]
        if len({e.ref.id for e in implementations}) != len(implementations):
            raise RuntimeLoadError("Duplicate executable extension registration")
        self.extensions = MappingProxyType({e.ref.id: e for e in implementations})

    def _read(self, key, expected_digest, expected_size=None):
        # All paths originate in a digest-pinned registration/manifest, never a request.
        parts = key.split("/")
        if not parts or any(not p or p in {".", ".."} or not all(c.isascii() and (c.isalnum() or c in "_.-") for c in p) for p in parts):
            raise RuntimeLoadError("Invalid runtime package path")
        path = self.root
        try:
            for part in parts:
                path = path / part
                if path.is_symlink() or path.is_junction():
                    raise RuntimeLoadError("Linked runtime content is not admitted")
            if not path.resolve(strict=True).is_relative_to(self.root):
                raise RuntimeLoadError("Runtime package escaped its deployment root")
            before = path.lstat()
            if not stat.S_ISREG(before.st_mode) or not 1 <= before.st_size <= 32768 or (expected_size is not None and before.st_size != expected_size):
                raise RuntimeLoadError("Runtime file type or size differs from its pin")
            with path.open("rb") as handle:
                info = os.fstat(handle.fileno())
                if not stat.S_ISREG(info.st_mode) or not 1 <= info.st_size <= 32768 or (expected_size is not None and info.st_size != expected_size):
                    raise RuntimeLoadError("Runtime file type or size differs from its pin")
                data = handle.read(32769)
            if len(data) > 32768 or hashlib.sha256(data).hexdigest() != expected_digest:
                raise RuntimeLoadError("Runtime content digest differs from its reviewed pin")
            if data.startswith(b"\xef\xbb\xbf") or b"\x00" in data:
                raise RuntimeLoadError("Runtime content must be plain UTF-8 without BOM or NUL")
            data.decode("utf-8", errors="strict")
            return data
        except (OSError, RuntimeError, UnicodeError) as error:
            raise RuntimeLoadError("Runtime content is unavailable or not plain UTF-8") from error

    def _manifest(self, selection, context):
        selection = SkillSelection.model_validate(selection)
        context = LoadContext.model_validate(context)
        review = self._review(selection, context.project_id)
        if review is None or review.package != selection.package or review.status != "reviewed_fixture":
            raise RuntimeLoadError("Runtime package is not currently reviewed at this exact version/digest")
        if review.project_id is not None and review.project_id != context.project_id:
            raise RuntimeLoadError("Runtime package belongs to a different project")
        if context.purpose not in self.policy.allowed_purposes or context.purpose not in review.purposes or context.family not in review.families or context.phase not in review.phases:
            raise RuntimeLoadError("Platform review does not permit this family, phase or purpose")
        prefix = (f"projects/{review.project_id}/" if review.project_id else "") + f"{review.package.id}/{review.package.version}/"
        manifest = SkillManifest.model_validate(_json(self._read(prefix + "manifest.json", review.package.digest)))
        if manifest.id != review.package.id or manifest.version != review.package.version:
            raise RuntimeLoadError("Package identity differs from the reviewed registration")
        if review.scope == "shared_authored" and (manifest.provenance != "repository_authored_seed" or manifest.usage_basis != "owner_authored_internal"):
            raise RuntimeLoadError("Private client content cannot enter the shared authored registry")
        if context.family not in manifest.families or context.phase not in manifest.phases or context.purpose not in manifest.purposes:
            raise RuntimeLoadError("Skill applicability does not cover this task")
        if any(CONTRACT_REFS.get(ref.id) != ref for ref in (manifest.input_schema, manifest.output_schema)):
            raise RuntimeLoadError("Skill declares an unknown or incompatible interface schema")
        return review, manifest, prefix

    def load_skill(self, selection, context):
        try:
            review, manifest, prefix = self._manifest(selection, context)
            selection = SkillSelection.model_validate(selection)
            if len(selection.reference_ids) > self.policy.max_references:
                raise RuntimeLoadError("Selected references exceed platform policy")
            data = self._read(prefix + manifest.instructions.path, manifest.instructions.digest, manifest.instructions.byte_size)
            available = {r.id: r for r in manifest.references}
            refs = []
            for key in selection.reference_ids:
                if key not in available:
                    raise RuntimeLoadError("Recipe requested an undeclared reference section")
                ref = available[key]
                raw = self._read(prefix + ref.file.path, ref.file.digest, ref.file.byte_size)
                lines = raw.splitlines(keepends=True)
                if ref.end_line > len(lines):
                    raise RuntimeLoadError("Reference line interval exceeds its pinned file")
                section = b"".join(lines[ref.start_line - 1:ref.end_line])
                if hashlib.sha256(section).hexdigest() != ref.section_digest or not section:
                    raise RuntimeLoadError("Reference section differs from its pin")
                refs.append(LoadedReference(id=ref.id, path=ref.file.path, file_digest=ref.file.digest,
                    start_line=ref.start_line, end_line=ref.end_line, digest=ref.section_digest, text=section.decode("utf-8")))
            ref_bytes = sum(len(r.text.encode("utf-8")) for r in refs)
            if len(data) > self.policy.max_instruction_bytes or ref_bytes > self.policy.max_reference_bytes or len(data) + ref_bytes > self.policy.max_total_bytes:
                raise RuntimeLoadError("Loaded skill exceeds platform instruction/context limits")
            return LoadedSkill(package=review.package, review_digest=review.fingerprint,
                instruction_digest=manifest.instructions.digest, instructions=data.decode("utf-8"), references=tuple(refs))
        except (ValueError, RecursionError) as error:
            if isinstance(error, RuntimeLoadError):
                raise
            raise RuntimeLoadError("Runtime package failed contract validation") from error

    def _review(self, selection, project_id):
        return self.reviews.get((project_id, selection.package.id, selection.package.version)) or self.reviews.get((None, selection.package.id, selection.package.version))

    def recipe_for(self, context):
        context = LoadContext.model_validate(context)
        recipe = self.recipes.get((context.project_id, context.family, context.mode)) or self.recipes.get((None, context.family, context.mode))
        if recipe is None:
            raise RuntimeLoadError("No reviewed executable recipe for this family and task mode")
        return recipe

    def has_recipe(self, project_id, family, mode):
        return (project_id, family, mode) in self.recipes or (None, family, mode) in self.recipes

    def describe(self, project_id, family, mode):
        visible = [r for r in self.reviews.values() if (r.project_id is None or r.project_id == project_id) and family in r.families]
        recipe = self.recipes.get((project_id, family, mode)) or self.recipes.get((None, family, mode))
        return {"schema_version": "runtime-catalog-v1", "skills": [r.model_dump(mode="json") for r in visible],
            "recipe": recipe.model_dump(mode="json") if recipe else None, "policy_digest": self.policy.fingerprint,
            "capability_qualified": False, "permissions_and_spend": "external_platform_authority"}

    def prepare(self, context, expected_binding=None):
        context = LoadContext.model_validate(context)
        recipe = self.recipe_for(context)
        stage = next((s for s in recipe.stages if s.phase == context.phase), None)
        if stage is None:
            raise RuntimeLoadError("Recipe has no stage for the requested phase")
        extension = self.extensions.get(stage.extension.id)
        if extension is None or extension.ref != stage.extension or extension.ref not in self.policy.allowed_extensions or context.family != extension.family or context.phase not in extension.phases:
            raise RuntimeLoadError("Executable extension is not permitted by platform policy")
        if context.purpose not in self.policy.allowed_purposes or len(stage.skills) > self.policy.max_skills:
            raise RuntimeLoadError("Runtime phase exceeds its platform scope/skill limit")
        if sum(len(s.reference_ids) for s in stage.skills) > self.policy.max_references:
            raise RuntimeLoadError("Runtime phase exceeds its selected-reference limit")
        skills = tuple(self.load_skill(s, context) for s in stage.skills)
        instruction_bytes = sum(len(s.instructions.encode("utf-8")) for s in skills)
        reference_bytes = sum(len(r.text.encode("utf-8")) for s in skills for r in s.references)
        if instruction_bytes > self.policy.max_instruction_bytes or reference_bytes > self.policy.max_reference_bytes or instruction_bytes + reference_bytes > self.policy.max_total_bytes:
            raise RuntimeLoadError("Runtime phase exceeds platform instruction/context byte limits")
        binding = self.binding(context)
        if expected_binding is not None and binding != expected_binding:
            raise RuntimeLoadError("Recipe, review or platform policy changed after authorization")
        return LoadedPhase(context=context, recipe=recipe.ref, policy_digest=self.policy.fingerprint, extension=extension.ref,
            skills=skills, content_bytes=instruction_bytes + reference_bytes)

    def binding(self, context):
        context = LoadContext.model_validate(context)
        recipe = self.recipe_for(context)
        reviews = []
        for stage in recipe.stages:
            for selection in stage.skills:
                review = self._review(selection, context.project_id)
                if review is None or review.package != selection.package or review.status != "reviewed_fixture" or (review.project_id is not None and review.project_id != context.project_id):
                    raise RuntimeLoadError("Recipe contains a missing, revoked or differently scoped package")
                reviews.append(review.fingerprint)
        return {"schema_version": "runtime-binding-v1", "project_id": context.project_id, "family": context.family,
            "mode": context.mode, "recipe": recipe.model_dump(mode="json"), "recipe_digest": recipe.fingerprint,
            "review_digests": sorted(set(reviews)), "policy_digest": self.policy.fingerprint}

    def verified_binding(self, context):
        context = LoadContext.model_validate(context)
        binding = self.binding(context)
        for stage in self.recipe_for(context).stages:
            stage_context = LoadContext.model_validate({**context.model_dump(), "phase": stage.phase})
            self.prepare(stage_context, binding)
        return binding
