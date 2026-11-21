# ADR-014 · Route selection inside the private worker

22 November 2026. The text selector and its tests run locally. The provider options below are proposals based on public documentation.

The [OpenRouter pilot](../research/openrouter-pilot-2026-11-22.md) follows this decision with an opt-in local worker, a refreshed shortlist and a capped comparison plan.

## Decision

The task harness supplies a reviewed order of route IDs and policy digests. The private worker uses [Model Access](../../apps/api/magnetron/model_access/routing.py) to pick the first route in that order whose policy still matches, is enabled and current, and fits the request purpose, data class, context, and spend ceiling. This lets the harness prefer the model or recipe that performed best on that task while the shared code enforces operational limits. With no eligible route, the selector returns no selection and a list of reasons for the routes it considered.

The worker boundary is **reviewed task recipe → route selection → project-bound reservation → provider adapter → observed receipt → task evaluation**. The existing invocation engine repeats the same eligibility and worst-case cost checks before it reserves funds. A grant binds the exact route and request to a project. If a provider may have accepted a submission, the engine holds the reservation for reconciliation. Choosing among candidates before submission is separate from a retry after submission.

Keep up to 20 model identities in the reasoning and vision research pool. Several reviewed routes can serve the same identity. Refresh candidates from official model and endpoint catalogs, then pin the reviewed model version and route. A newer release becomes a candidate for comparison and earns its place through task evaluation. OpenAI, Google, Anthropic, DeepSeek, and Moonshot are model authors. The pool can mix commercially hosted proprietary models and open-weight releases with compatible licenses. Availability of weights, license terms, API retention, and downstream training rights are distinct checks. Keep modality-specific endpoints in their own catalog.

For example, a support dataset recipe might prefer a lower-cost model for routine rows after it clears the acceptance threshold for that slice. An ambiguous policy case can have its own reviewed order with a stronger reasoning model first. Research compares model and route pairs explicitly. Rank by task quality and cost per accepted output once there is measured evidence, with latency as an operating constraint.

## Provider options

| Option | Proposed use and evidence |
| --- | --- |
| OpenRouter | First pilot for the existing text adapter. Its documented controls cover provider allowlists, fallback, supported parameters, retention eligibility, and price caps. A base provider slug can match several serving variants. Before activation, confirm the precise endpoint and account routing, request-to-receipt identity mapping, and billing under a capped smoke test. [Provider routing](https://openrouter.ai/docs/guides/routing/provider-selection) · [Model discovery](https://openrouter.ai/docs/guides/overview/models) |
| Together AI | Compare a specific hosted model on a direct Together route. The published serverless catalog includes DeepSeek and Kimi models and reports variant, quantization, context, and parameter support. Create a Together adapter only when there is a concrete comparison to run. Qualify this serving route independently, even when the model name matches one served elsewhere. [Serverless catalog](https://docs.together.ai/docs/serverless/models) |
| Direct model API | Use when an exact version, feature, data agreement, or measured reliability justifies direct integration. Provider-specific IDs and availability can differ across routes. [Claude model IDs](https://platform.claude.com/docs/en/models/overview) |
| Higgsfield | Candidate for separate image and video routes. Its API returns a request ID for an async job. A media worker would persist that ID, poll or verify a webhook, and capture output in private artifact storage for evaluation. Confirm the exact model, media transfer and output access, retention, downstream rights, and price parameters before a pilot. [API overview](https://docs.higgsfield.ai/docs/index.md) · [Request lifecycle](https://docs.higgsfield.ai/docs/concepts/requests.md) |
| Modal or comparable serverless GPUs | Revisit for licensed weights when traffic, custom checkpoints, or a specific serving requirement justify operating inference. Compare GPU time and cold starts with API cost per accepted output. Model Access can target a new adapter if that architecture is approved. [Modal cold starts](https://modal.com/docs/guide/cold-start) |

Examples of separately released open-weight families include [OpenAI gpt-oss](https://openai.com/index/introducing-gpt-oss/) and [Google Gemma](https://gemma.ai/).

## Scope and verification

The new code is an offline text planner plus shared checks in the existing native invocation engine. The twenty-entry discovery snapshot remains historical and disabled. A production worker still needs a trusted source of versioned task route policies and activation approval. Together, direct text providers, and Higgsfield have no new adapters in this increment.

The OpenRouter fixture returns the same provider string that the request allowlists. Real route qualification needs to establish which receipt fields identify the serving variant and how those fields map to the request slug. The public generation metadata example shows a provider display name and upstream request ID. Keep unverified identity on hold for reconciliation. [Generation metadata](https://openrouter.ai/docs/api/api-reference/generations/get-generation)

The existing native invocation signature and grant digest are compatible. The focused local suite passed 15 tests covering stale and missing pins, disabled and expired policies, request limits, insufficient budget, reviewed order, the twenty-entry cap, and selection through a mocked reservation and receipt. The full local API suite passed 447 tests. It skipped 38 checks requiring explicit local container or PostgreSQL opt-in or Windows symbolic-link privileges. Provider activation requires a named account, model and serving endpoint, permitted data scope and terms, spend and attempt ceilings, and sample acceptance criteria.
