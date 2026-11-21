"""Local model research worker. All completion requests use an in-process fixture."""

from dataclasses import dataclass
import json
from pathlib import Path
import time
from typing import Literal

import httpx
from pydantic import Field, model_validator

from ..artifacts import digest
from ..scope import DomainError
from ..science_contracts import Identifier, ProjectId, ScientificContract, Sha256
from .native import ModelAccessEngine, NativeChatTransport, invocation_binding
from .registry import RoutePolicy, candidate_pool
from .routing import ModelRequest, RoutePin, select_route

Arm = Literal["economy", "control"]
Task = Literal["smoke", "prioritize", "extract"]
ARMS = ("economy", "control")
PLAN_PATH = Path(__file__).resolve().parents[4] / "config/openrouter-pilot.2026-11-22.json"


class PilotArm(ScientificContract):
    model_id: str
    canonical_slug: str
    provider_tag: str
    provider_display_name: str
    input_usd_per_token_ceiling: str
    output_usd_per_token_ceiling: str


class PilotCase(ScientificContract):
    id: Identifier
    task: Task
    input: str = Field(min_length=1, max_length=1200)
    expected: dict[str, str | None]


class PilotPlan(ScientificContract):
    schema_version: Literal["openrouter-pilot-v1"]
    status: Literal["mock_only"]
    source: Literal["https://openrouter.ai/docs/api/api-reference/endpoints/list-all-endpoints-for-a-model"]
    ceiling_micros: int = Field(ge=1, le=400_000)
    maximum_input_tokens_proposed: int = Field(ge=1, le=4096)
    maximum_output_tokens: int = Field(ge=1, le=512)
    fee_buffer_micros_per_call: int = Field(ge=0, le=1000)
    arms: dict[Arm, PilotArm]
    instructions: dict[Task, str]
    cases: tuple[PilotCase, ...] = Field(strict=False)

    @model_validator(mode="after")
    def complete_plan(self):
        if set(self.arms) != set(ARMS) or set(self.instructions) != {"smoke", "prioritize", "extract"}:
            raise ValueError("Pilot needs both comparison arms and all three task instructions")
        if len({case.id for case in self.cases}) != 13 or len(self.cases) != 13:
            raise ValueError("Pilot needs thirteen distinct authored cases")
        if [case.task for case in self.cases] != ["smoke"] + ["prioritize"] * 6 + ["extract"] * 6:
            raise ValueError("Pilot starts with smoke, then runs two paired task slices")
        return self


class ModelPilotStep(ScientificContract):
    project_id: ProjectId
    principal_id: Identifier
    plan_digest: Sha256
    case_id: Identifier
    arm: Arm
    grant_id: Identifier


@dataclass(frozen=True)
class PreparedAttempt:
    request: ModelRequest
    route: RoutePolicy
    minimum_micros: int

    @property
    def binding_digest(self) -> str:
        return invocation_binding(self.route, self.request)


def load_plan() -> PilotPlan:
    plan = PilotPlan.model_validate_json(PLAN_PATH.read_bytes())
    candidates = {item["id"]: item["canonical_slug_reported"] for item in candidate_pool()["candidates"]}
    if any(candidates.get(arm.model_id) != arm.canonical_slug for arm in plan.arms.values()):
        raise ValueError("Pilot model version differs from the discovery snapshot")
    return plan


def exact_json_answer(text: str, expected: dict) -> bool:
    def unique_object(pairs):
        value = dict(pairs)
        if len(value) != len(pairs):
            raise ValueError("Duplicate output key")
        return value

    try:
        return json.loads(text, object_pairs_hook=unique_object) == expected
    except (ValueError, RecursionError):
        return False


class LocalModelPilot:
    def __init__(self, sessions, artifacts):
        with sessions() as session:
            if session.get_bind().dialect.name != "sqlite":
                raise ValueError("The authored pilot requires local SQLite")
        self.sessions = sessions
        self.artifacts = artifacts
        self.plan = load_plan()
        self.plan_digest = self.plan.fingerprint
        self.cases = {case.id: case for case in self.plan.cases}
        self.routes = {
            arm: RoutePolicy(
                id=arm, model_id=f"magnetron-fixture/{arm}", enabled=True,
                endpoint="https://openrouter.ai/api/v1/chat/completions",
                provider_allowlist=("local-fixture",), purpose="research",
                data_class="authored_public", eligibility_review=digest("local-mock-only"),
                price_review=self.plan_digest, maximum_input_chars=1600,
                maximum_billable_input_tokens=self.plan.maximum_input_tokens_proposed,
                maximum_output_tokens=self.plan.maximum_output_tokens,
                maximum_extra_fee_micros=self.plan.fee_buffer_micros_per_call,
                input_usd_per_token=self.plan.arms[arm].input_usd_per_token_ceiling,
                output_usd_per_token=self.plan.arms[arm].output_usd_per_token_ceiling,
                valid_until=4_102_444_800,  # 2100, for authored local fixtures only.
            )
            for arm in ARMS
        }
        self.cost_by_arm = {arm: self.prepare("fixture", self.plan.cases[0].id, arm).minimum_micros for arm in ARMS}
        self.total_exposure_micros = len(self.cases) * sum(self.cost_by_arm.values())
        if self.total_exposure_micros > self.plan.ceiling_micros:
            raise ValueError("The full paired pilot exceeds the proposed ceiling")

    def prepare(self, project_id: str, case_id: str, arm: Arm) -> PreparedAttempt:
        case = self.cases.get(case_id)
        if case is None:
            raise DomainError(404, "Authored pilot case not found")
        route = self.routes[arm]
        request = ModelRequest(
            project_id=project_id, purpose="research", data_class="authored_public",
            operation_id=digest([project_id, self.plan_digest, case_id, arm]),
            instruction=self.plan.instructions[case.task], input=case.input,
            maximum_output_tokens=self.plan.maximum_output_tokens,
        )
        decision = select_route(
            request, [RoutePin(route_id=arm, policy_digest=route.fingerprint)], self.routes,
            maximum_micros=self.plan.ceiling_micros, now=int(time.time()),
        )
        if decision.route is None or decision.minimum_reservation_micros is None:
            raise DomainError(409, "Pinned pilot arm cannot cover this case")
        return PreparedAttempt(request, decision.route, decision.minimum_reservation_micros)

    def step(self, body: ModelPilotStep) -> dict:
        if body.plan_digest != self.plan_digest:
            raise DomainError(409, "Pilot plan digest differs from the worker plan")
        attempt = self.prepare(body.project_id, body.case_id, body.arm)
        case = self.cases[body.case_id]

        def simulated_completion(http_request: httpx.Request) -> httpx.Response:
            sent = json.loads(http_request.content)
            if sent["model"] != attempt.route.model_id or sent["messages"] != [
                {"role": "system", "content": attempt.request.instruction},
                {"role": "user", "content": case.input},
            ]:
                raise ValueError("Outbound fixture differs from the pinned inputs")
            return httpx.Response(200, json={
                "id": attempt.request.operation_id,
                "model": attempt.route.model_id,
                "provider": "local-fixture",
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(case.expected)}}],
                "usage": {"prompt_tokens": 8, "completion_tokens": 8, "cost": "0"},
            })

        with httpx.Client(transport=httpx.MockTransport(simulated_completion), trust_env=False) as client:
            engine = ModelAccessEngine(
                self.sessions, self.artifacts, NativeChatTransport(client, lambda: "authored-fixture-credential"),
            )
            receipt = engine.invoke(
                body.principal_id, attempt.route, attempt.request,
                grant_id=body.grant_id, maximum_micros=attempt.minimum_micros,
            )
        response = {
            **receipt, "operation_id": attempt.request.operation_id,
            "evidence_class": "authored_mock_only", "live_inference_calls": 0,
            "case_id": body.case_id, "arm": body.arm, "plan_digest": self.plan_digest,
        }
        if receipt["status"] == "captured_unqualified":
            raw = self.artifacts.read_bytes(body.project_id, receipt["artifact_key"], receipt["receipt_digest"])
            response["fixture_check_passed"] = exact_json_answer(
                json.loads(raw)["choices"][0]["message"]["content"], case.expected,
            )
        return response
