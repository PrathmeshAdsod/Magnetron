"""Read-only contract discovery. No endpoint can register executable extensions."""
from fastapi import APIRouter, Depends

from .harnesses.registry import CATALOG, science_binding
from .science_contracts import CompositionContract, DataRecord, EvaluationPlan, RequirementContract, ScenarioSpec
from .runtime_contracts import InstructionProposal, RuntimeRecipe, SkillManifest


def science_routes(service, identity):
    router = APIRouter(tags=["Scientific contracts; unqualified capabilities"])

    @router.get("/api/harnesses")
    def catalog(who=Depends(identity)):
        return {"schema_version": "harness-catalog-v1", "capability_qualified": False,
            "families": [c.model_dump(mode="json") for c in CATALOG.values()]}

    @router.get("/api/science/schemas")
    def schemas(who=Depends(identity)):
        return {name: contract.model_json_schema() for name, contract in (
            ("requirement-v1", RequirementContract), ("scenario-v1", ScenarioSpec),
            ("data-record-v2", DataRecord), ("evaluation-plan-v1", EvaluationPlan),
            ("composition-v1", CompositionContract),
            ("runtime-skill-v1", SkillManifest), ("runtime-recipe-v1", RuntimeRecipe),
            ("instruction-proposal-v1", InstructionProposal),
        )}

    @router.get("/api/projects/{pid}/science")
    def project_contract(pid: str, who=Depends(identity)):
        with service.sessions() as session:
            project = service._scope(session, who, pid)
            spec = service._latest_spec(session, pid)
            return {"capability": CATALOG[project.family].model_dump(mode="json"),
                "current_binding": science_binding(project.family),
                "requirement": spec.payload.get("science") if spec else None,
                "scientific_qualification": "not_run"}

    @router.get("/api/projects/{pid}/runtime")
    def runtime_catalog(pid: str, who=Depends(identity)):
        with service.sessions() as session:
            project = service._scope(session, who, pid, owner=True)
            spec = service._latest_spec(session, pid)
            return {**service.runtime.describe(pid, project.family, project.mode),
                "requirement_binding": spec.payload.get("runtime") if spec else None}

    return router
