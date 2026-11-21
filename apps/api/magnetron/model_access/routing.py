"""Select one reviewed text route before a private worker reserves money."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal
from typing import Literal

from pydantic import Field

from ..money import amount
from ..scope import DomainError
from ..science_contracts import Identifier, ProjectId, ScientificContract, Sha256
from .registry import RoutePolicy


class ModelRequest(ScientificContract):
    operation_id: Identifier
    project_id: ProjectId
    purpose: Literal["research", "evaluation", "generation"]
    data_class: Literal["authored_public"]
    instruction: str = Field(min_length=10, max_length=6000)
    input: str = Field(min_length=1, max_length=24000)
    maximum_output_tokens: int = Field(ge=1, le=8192)


class RoutePin(ScientificContract):
    route_id: Identifier
    policy_digest: Sha256


Rejection = Literal[
    "unknown_route", "policy_changed", "disabled", "expired",
    "scope_mismatch", "request_limits", "budget",
]


class RouteRejected(DomainError):
    def __init__(self, reason: Rejection, status: int, message: str):
        self.reason = reason
        super().__init__(status, message)


@dataclass(frozen=True)
class RouteSelection:
    route: RoutePolicy | None
    minimum_reservation_micros: int | None
    skipped: tuple[tuple[str, Rejection], ...]


def check_route(
    route: RoutePolicy, request: ModelRequest, *, maximum_micros: int, now: int,
) -> int:
    """Use the same checks for planning and immediately before reservation."""
    scope_error = "Route is not currently enabled/eligible for this task and data scope"
    if not route.enabled:
        raise RouteRejected("disabled", 409, scope_error)
    if route.valid_until <= now:
        raise RouteRejected("expired", 409, scope_error)
    if route.purpose != request.purpose or route.data_class != request.data_class:
        raise RouteRejected("scope_mismatch", 409, scope_error)
    if (
        len(request.input) + len(request.instruction) > route.maximum_input_chars
        or request.maximum_output_tokens > route.maximum_output_tokens
    ):
        raise RouteRejected("request_limits", 422, "Request exceeds reviewed route/context limits")

    # Use the reviewed bound on billable input tokens rather than guessing from characters.
    worst_usd = (
        route.maximum_billable_input_tokens * Decimal(route.input_usd_per_token)
        + request.maximum_output_tokens * Decimal(route.output_usd_per_token)
    )
    worst_micros = int((worst_usd * 1_000_000).to_integral_value(rounding=ROUND_CEILING))
    minimum = max(1, worst_micros + route.maximum_extra_fee_micros)
    if maximum_micros < minimum:
        raise RouteRejected(
            "budget", 409, "Reservation cannot cover the reviewed worst-case route exposure",
        )
    return minimum


def select_route(
    request: ModelRequest,
    reviewed_order: Sequence[RoutePin],
    registry: Mapping[str, RoutePolicy],
    *,
    maximum_micros: int,
    now: int,
) -> RouteSelection:
    """Walk the trusted task recipe's route order. This function performs no I/O."""
    request = ModelRequest.model_validate(request)
    amount(maximum_micros, positive=True)
    pins = tuple(RoutePin.model_validate(pin) for pin in reviewed_order)
    if len({pin.route_id for pin in pins}) != len(pins):
        raise ValueError("A reviewed route order cannot repeat a route ID")

    skipped: list[tuple[str, Rejection]] = []
    for pin in pins:
        route = registry.get(pin.route_id)
        if route is None:
            skipped.append((pin.route_id, "unknown_route"))
            continue
        route = RoutePolicy.model_validate(route)
        if route.id != pin.route_id or route.fingerprint != pin.policy_digest:
            skipped.append((pin.route_id, "policy_changed"))
            continue
        try:
            minimum = check_route(route, request, maximum_micros=maximum_micros, now=now)
        except RouteRejected as error:
            skipped.append((pin.route_id, error.reason))
            continue
        return RouteSelection(route, minimum, tuple(skipped))
    return RouteSelection(None, None, tuple(skipped))
