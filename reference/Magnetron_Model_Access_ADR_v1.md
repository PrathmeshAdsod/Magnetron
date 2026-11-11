# Magnetron — Model Access & Execution Architecture

**Decision record:** ADR-MODEL-001, revision 1  
**Prepared:** 7 November 2026  
**Status:** Recommended implementation decision; not a deployed or experimentally qualified system.

## 1. Context and scope

The current launch product is synthetic-data research, generation, evaluation, customer sample review, approved production, and dataset/evidence delivery across seven data-harness families. Training/compression and simulation runtimes are deferred; their future interfaces remain in the larger architecture. Magnetron does not operate customers' applications or application-level agent swarms.

Launch constraints: external model APIs only; no self-hosted weights or GPUs; minimal idle infrastructure; GCP Cloud Run/Cloud Tasks; Neon PostgreSQL; R2 artifacts; Firebase Authentication; portable application contracts. These later decisions supersede the earlier AWS/Temporal/Clerk deployment proposals. No new paid service, credits purchase, or infrastructure provisioning is authorized by this document.

## 2. Decision

Build a **Magnetron-owned Model Access & Execution Layer**. This is a logical gateway plus a durable invocation engine, deployed inside private, on-demand execution workers. Do not deploy a separate general-purpose inference proxy or model-serving server at launch.

The application owns registry, qualification policy, routing decisions, authorization, spend reservations, invocation lifecycle, evidence, and dataset-release rules. External providers own model inference. A supported SDK may translate requests, but must not become the owner of Magnetron's business policy.

A centralized HTTP gateway can also scale to zero. It is rejected initially because our own execution workers can share a package without an extra network hop, not because every gateway requires an always-running machine.

## 3. Logical flow

```text
Browser -- Firebase identity --> Magnetron control API (Cloud Run)
                                      |
                           PostgreSQL command + outbox
                                      |
                         Dispatcher -> Cloud Tasks
                                      |
                       Private execution workers
                  [Model Access package + adapters]
                        /       |       |       \
                 OpenRouter     HF    direct    fal/Replicate
                  -> host     -> host   host     async jobs
                        \       |       |       /
                         Results / provider receipts
                                      |
                          Artifact capture into R2
                                      |
                  Independent evaluation + release policy
```

One request uses one selected external access route. Do not ordinarily chain OpenRouter through Hugging Face or send every request to every aggregator. A library such as LiteLLM adds no network hop by itself; a remote proxy does.

All model calls, including planner and judge calls, pass through the same authorization and accounting contract. Generation and protected evaluation use separate worker identities/data permissions even when they share implementation code.

## 4. Responsibilities

| Component | Owns | Must not own |
|---|---|---|
| Research controller | Experiments, candidate recipes, interpretation of measurements | Provider credentials, changes to spend limits, sealed evaluation access |
| Catalog/route registry | Models, serving endpoints, access routes, qualification and policy versions | Automatic production approval based on catalog presence |
| Admission/policy | Purpose, rights, privacy, allowed endpoints, parameter compatibility, budget | Creative quality judgments |
| Scheduler | Fairness, provider quotas, execution dispatch | Unapproved model substitution |
| Execution adapter | Validated translation, provider calls, receipts, result/status parsing | Business acceptance criteria |
| Invocation ledger | Logical operations, attempts, costs, reservations, recovery state | Fabricated actual cost or upstream identity |
| Evaluation/release | Quality evidence and independent release requirements | Lowering thresholds to finish an order |

These are modules, not seven required microservices.

## 5. Identity: four different objects

1. **Model identity:** family/name, requested version or alias, declared modalities.
2. **Serving endpoint:** actual host/deployment, known revision/precision/region, supported features.
3. **Access route:** direct API or intermediary path, billing account, access method, restrictions.
4. **Recipe snapshot:** prompts/program, context construction, sampling, revision/selection rules, evaluation references.

Store requested and observed values separately. Unknown serving revisions, quantization, or regions remain unknown. Never infer a weight checksum from a public model name. Mutable aliases do not provide exact reproduction guarantees.

Two routes to the same serving host are not independent outage protection. Two hosts serving the same model are not necessarily independent creative sources or judges. Track shared failure domains and model families where known.

## 6. Catalog admission and qualification

Import provider metadata as untrusted candidate data. Catalog descriptions cannot alter permissions or execute tools. Track source and retrieval time for prices, capabilities and terms.

A route progresses through discovered, configured, smoke-tested, purpose-eligible, task-qualified, and enabled. Suspension can occur independently of historical successful evaluations. These statuses are scoped by task, tenant/data policy and intended use, not a universal label of 'approved model'.

Purpose eligibility covers source permissions, delivery, intended downstream training, privacy, location, retention and contract constraints. Unknown eligibility blocks confidential/production use pending review. A marketplace listing or model license alone does not settle all endpoint terms.

Research may compare qualified candidates within its authorized exploration budget. Production uses a versioned routing policy; new experiments do not automatically update active orders.

## 7. Routing rules

Routing has three layers:

- **Scientific selection:** the research harness identifies suitable model/recipe combinations by task category.
- **Policy enforcement:** remove options that violate rights, privacy, capability, approval or budget constraints.
- **Execution selection:** among allowed, qualified routes, consider availability, deadline, quota, price and cost per accepted result.

The runtime must not ask an LLM to invent a new provider choice for every production call. It executes the approved rules.

For OpenRouter, explicitly configure the allowed provider set and parameter-support requirements. Disable uncontrolled provider/model fallback during controlled experiments. Production fallback is allowed only within the qualified policy and must be recorded. An ordered preference alone must not be mistaken for strict pinning.

For Hugging Face production experiments, explicitly choose the provider when the contract requires known routing; do not rely on `provider="auto"` for an experiment claimed to use a fixed serving route.

Independent routes to the same nominal model require qualification before substituting for each other. Never count a fallback result as evidence for the endpoint that failed.

## 8. Request and result contracts

Use a typed common envelope with modality-specific schemas. Do not force all work into chat messages.

**InvocationSpec:** internal tenant/project/operation/sample-slot IDs; phase; purpose; recipe and policy versions; route/capability; input artifact references; task-specific parameters; requested execution mode; deadline; spend authorization; maximum attempts.

**ProviderReceipt:** logical operation and attempt; adapter/version; requested and observed model/endpoint; remote job ID when available; status; raw usage; estimated/reported/reconciled costs; timestamps; sanitized errors; artifact references; information that remains unverified.

Supported operation families include text, vision input, image generation/editing, audio generation/transcription, video, embeddings/reranking, and structured/3D artifacts as individually qualified. Tables and agent trajectories can also depend on deterministic tools and validators rather than a generative endpoint for every step.

Adapter capabilities explicitly declare support for synchronous response, remote asynchronous submission, polling, webhook verification, cancellation, native idempotency, batch processing and provider-specific extensions. Unsupported capabilities fail validation; adapters must not silently drop required parameters.

Suggested adapter methods: validate_request, estimate_cost, invoke or submit, get_status, fetch_result, cancel where supported, verify_webhook where supported, normalize_receipt. Catalog enumeration is optional; not every provider exposes it.

## 9. Durable invocation lifecycle

Persist a logical operation before paid work. An operation can have several attempts, but only one logical dataset sample slot.

```text
REQUESTED -> RESERVED -> DISPATCHED -> CLAIMED -> SUBMITTING
                                      |             |
                                      |             +-> PROVIDER_PENDING
                                      |                        |
                                      +------------------------+-> RESULT_CAPTURED
                                                                       |
                                                            EVALUATION_PENDING
                                                                       |
                                                        ACCEPTED / REJECTED / REVIEW
```

Transport states additionally include retry scheduled, outcome unknown, failed, cancel requested and canceled. Successful provider execution and dataset acceptance are separate facts.

Admission transaction: validate actor/policy, reserve estimated bounded exposure, create operation and outbox entry. No remote API call occurs inside a database transaction.

Dispatcher creates a deterministically identified Cloud Task then marks the outbox delivery. Consumers remain duplicate-safe even when task-name deduplication is unavailable or expired. A recovery path scans undispatched/stale operations; the outbox is not self-executing.

Worker claims an execution lease, rechecks current cancellation/eligibility and uses attempt-level uniqueness. A lease expiration is not proof that a remote provider stopped processing.

Persist result artifacts before exposing durable references. Unreferenced uploaded artifacts are quarantined and collected later. Unique constraints and compare-and-set transitions prevent duplicate counting and stale completions from changing accepted state.

## 10. Two execution modes

### Short synchronous calls

Cloud Tasks invokes a private Cloud Run worker. It completes one bounded invocation or microbatch, stores durable outcomes and acknowledges. Use deadlines shorter than the task limit with time for persistence. Do not put an entire 10,000-record order in one HTTP request.

Do not acknowledge then continue with an in-process background thread. Under request-based billing, reliable work must finish within the active request or be handed to another durable execution unit.

### Remote asynchronous calls

Submit once, store provider job ID and receipt, then let the worker exit. Provider inference runs without a Magnetron process kept alive solely to wait.

A provider webhook reaches a small public callback boundary. Verify its signature according to that provider, authenticate its relationship to a known account/job, store the event durably and acknowledge promptly. Deduplicate callback IDs/job terminal transitions. Unknown but authenticated early callbacks go into a restricted unmatched inbox for correlation; do not guess the customer.

Dispatch finalization after the durable callback. Use bounded, backoff-based polling as a recovery path for missing callbacks or providers without webhook support. Poll scheduling is durable, not a sleeping worker loop.

Capture remote files into private artifact storage before their provider retention window closes. A provider URL is not our durable dataset artifact. Validate fetch destination, redirects, media type and size; protect against SSRF and oversized outputs.

Cloud Run Jobs are reserved for bounded work that genuinely needs longer execution, such as significant local processing. Do not launch a job merely to wait for an external media API.

## 11. Retry ownership and ambiguous outcomes

The invocation engine owns the billable-attempt budget and semantic retry decisions. Disable redundant SDK retries/fallbacks where possible; document unavoidable upstream behavior. Queue redelivery resumes an operation, not automatically creates a new provider call.

- Rate limit: schedule delayed retry honoring known provider signals and global quota.
- Invalid/unsupported input: fail validation; do not repeatedly call the provider.
- Low-quality output: research/curation decision; not an HTTP retry.
- Refusal: assess task and policy; never bypass safety/legal requirements by arbitrary fallback.
- Timeout after submission: outcome unknown; reconcile using remote job ID/idempotency/lookup if available.
- Cancellation: request upstream cancellation if supported, stop new work, retain possible cost exposure and quarantine late results.

Local idempotency does not guarantee exactly-once external billing. When the provider has neither idempotency nor retrievable operation identity, ambiguous submission may require manual resolution or an explicitly authorized duplicate-risk attempt. Never claim stronger semantics than the provider supports.

## 12. Budget and quota controls

Use transactional PostgreSQL accounting for per-project, tenant and provider/account spending exposure. Start without a permanently running Redis limiter. Bound worker concurrency and Cloud Tasks dispatch; use shared database leases/reservations for constraints that span instances and routes.

Reserve cost using known input/output limits or model-specific units. Record estimate, provider-reported usage and billing reconciliation separately. Include judge calls, rejected generations, repair attempts, intermediary fees and network/storage work. A free allowance is contingent quota, not a permanent zero-price contract.

A timeout is not zero spend. Do not free reserved exposure solely because the worker lease expired. No unbounded-cost route is production-eligible without an enforceable limit or explicit bounded-risk authorization.

Rate-limit scopes are separate from model identities: shared credentials may make several routes consume the same allowance. Prevent retries from multiplying across Cloud Tasks, SDKs and aggregators.

Do not buy credits across a large catalog before demand exists. Compare routes by accepted output, latency, reliability and integration burden, not headline token price alone.

## 13. Security, state, observability and privacy

Firebase authenticates humans to the public API. PostgreSQL owns business permissions. Cloud Tasks invokes private workers with service-account identity; callbacks have their own authentication design and are not treated as customer Firebase sessions.

Provider keys stay in managed secrets accessible only to scoped execution identities. Never expose them in the browser, research-agent context, traces or third-party error messages. Untrusted plugins do not receive them or unrestricted network access.

Generation and evaluation permissions are separate. Restricted evaluation content is not made available to research through shared logs or a common cache.

Metadata belongs in PostgreSQL; payloads and artifacts in private R2. Observability records operation, attempt, policy, recipe, endpoint, usage, cost, latency and error dimensions. Sensitive prompts/results have separate controlled storage and retention rather than automatic telemetry export.

Cache only where purpose and rights permit. Reusing a receipt for retry recovery is different from reusing a generated record as a new independent sample. Default to tenant-scoped caches; cache hits do not create independent research evidence.

## 14. Scale-to-zero and portability

Cloud Run API/execution services use minimum instances zero, bounded maximum instances and request-based billing for request-scoped work. No standalone gateway VM, hosted model, Redis cluster, permanent workflow poller or database per harness.

One shared package is used only by approved execution workers. Trusted research controllers submit contracts, not unrestricted provider calls. PostgreSQL state and application-owned transitions survive queue/provider changes.

A scheduled orphan/outbox recovery pass is still necessary. It creates small usage and may wake a suspended database. Use bounded/event-driven recovery where practical and choose the safety-net cadence explicitly; do not advertise literal zero idle cost or run minute-by-minute health queries that prevent database suspension.

Retain OCI containers, PostgreSQL migrations, S3-compatible artifact contracts, JSON schemas and provider-independent internal IDs. Keep GCP queue/IAM and provider SDK details in adapters. Migration requires testing and sometimes requalification; it is not free or automatic.

Measure cross-cloud latency/egress for Neon/R2. Region selection and large-media movement remain deployment qualification decisions.

## 15. Build versus reuse

Reuse a pinned, tested LiteLLM SDK transport for supported short text/vision calls where its feature/error/usage mappings meet our tests. Use native adapters for media lifecycle and special features. Do not initially deploy LiteLLM Proxy, its routing policy, and another Magnetron HTTP proxy in series.

Our investment is in qualified policies, experiments, approvals, accounting and evidence—not replicating every vendor SDK. Direct calls and aggregator calls remain parallel routes. Hugging Face Inference Providers is not the same as provisioning dedicated Inference Endpoints. Modal/custom model deployments remain outside the API-only initial architecture.

Start connector implementation with one text aggregation path, one direct route for comparison, and a native asynchronous media path. Add HF/Replicate/other direct providers when a supported capability, economics, privacy or reliability requires them. This is integration order, not a reduction of the seven-harness launch scope. Every advertised capability still requires a qualified execution path.

## 16. Repository boundaries

```text
packages/contracts/model_access/
packages/model_access/registry/
packages/model_access/policy/
packages/model_access/routing/
packages/model_access/accounting/
packages/model_access/lifecycle/
packages/model_access/adapters/{text_transport,openrouter,huggingface,fal,replicate,direct}/
workers/execution/
workers/evaluation/
apps/control_api/
tests/model_access/{contracts,provider_fixtures,failure_injection,paid_smoke}/
```

No provider SDK imports inside vertical harness logic. Shared envelopes and error semantics are contract-tested. Deployment artifacts pin dependency versions; package updates require regression tests. Do not let agents install arbitrary dependencies into production workers.

## 17. Acceptance gates before paid production

These are required tests, not tests executed for this document:

1. Duplicate Cloud Tasks delivery does not increase sample count or blindly resubmit a known completed operation.
2. Crash after provider acceptance but before local receipt produces an explicit unknown outcome and bounded recovery.
3. Concurrent requests cannot all reserve the same remaining budget.
4. An aggregator serving an unexpected endpoint is detected or explicitly marked unverifiable and handled by policy.
5. Unsupported required generation parameters fail before spend.
6. Forged, replayed, duplicate, and early webhooks cannot attach output to another tenant or release a dataset.
7. Worker exit after async submission does not lose continuation; missed callback invokes bounded recovery.
8. Expiring media outputs are captured durably; failed ingestion does not count as successful delivery.
9. Policy revocation/cancellation stops new dispatch and handles already-running calls without false refund claims.
10. A provider fallback is recorded under its real route and cannot contaminate the failed route's experiment results.
11. Evaluator error is not pass; model-call success is not dataset acceptance.
12. Development uses fake-provider fixtures; paid smoke tests require explicit caps and authorized secrets.
13. Moving a fixture operation to a second transport preserves task/output contracts and identifies differences requiring requalification.
14. No periodic health task unintentionally prevents compute/database suspension without a documented operational reason.

## 18. When to extract a separate gateway service

Reconsider a standalone internal HTTP gateway when independent applications/languages need a single runtime endpoint, centralized key brokerage is necessary beyond existing workers, external customer inference becomes an approved product, or measured operations justify a separately scaled service.

Extract behind the existing contracts; do not change customer project semantics. Self-hosted inference is a separate later decision and is not implied by gateway extraction.

## 19. Sources checked

Official documentation informs provider/platform behavior, not proof of Magnetron's performance. Prices and model suitability are intentionally not asserted here.

- OpenRouter provider selection: https://openrouter.ai/docs/guides/routing/provider-selection
- OpenRouter failover behavior: https://openrouter.ai/blog/insights/reliability-failover/
- Hugging Face Inference Providers: https://huggingface.co/docs/inference-providers/en/index
- LiteLLM Python SDK: https://docs.litellm.ai/docs/python_sdk
- fal asynchronous queue: https://fal.ai/docs/documentation/model-apis/inference/queue
- Replicate webhooks: https://replicate.com/docs/topics/webhooks
- Replicate webhook verification: https://replicate.com/docs/topics/webhooks/verify-webhook
- Cloud Tasks duplicate execution: https://docs.cloud.google.com/tasks/docs/common-pitfalls
- Cloud Run with Cloud Tasks: https://docs.cloud.google.com/run/docs/triggering/using-tasks
- Cloud Run billing behavior: https://docs.cloud.google.com/run/docs/configuring/billing-settings
- Cloud Run background work guidance: https://docs.cloud.google.com/run/docs/tips/general
- Cloud Run service-to-service authentication: https://docs.cloud.google.com/run/docs/authenticating/service-to-service

## Final decision

**Centralize policies and evidence. Execute through small, scale-to-zero workers. Rent inference from qualified external routes. Do not build a general-purpose model-serving business to deliver Magnetron's data product.**
