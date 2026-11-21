# ADR-015 · Scenario recipes and reusable model qualification

22 November 2026. Proposed architecture for review, based on the founder's clarification. The examples describe recipes to evaluate. No model or combination has been qualified by this proposal.

## Where decisions belong

| Layer | Responsibility |
| --- | --- |
| Platform qualification | An internal research program runs separately from customer harness jobs. Compare exact model versions and serving routes on reusable, permitted cases by task, role and difficulty. Publish versioned evidence with applicability, known failures, quality, latency, cost, rights and expiry. Share only evidence whose source and scope allow reuse. |
| Scenario recipe catalog | Match a scenario by harness family, category, subcategory and specific task. Record which inputs, languages, difficulty levels and constraints the evidence covers. Each entry points to qualified recipe versions. A broader recipe can apply when its evidence covers the narrower case. Uncovered cases go to scoped research or hold. |
| Project harness | Interpret the brief, fit a baseline recipe to the project, and check it on representative cases. Reserve an optional, separate, capped share of the approved project budget for targeted experiments. Adapt prompts, context, roles or routing only when there is a specific gap and a comparison that could change the decision. Verify the candidate recipe on fresh cases and preview it before promotion. |
| Private execution worker | Execute the approved recipe's bounded steps. Each model step sends one typed invocation through the existing Model Access package. The worker validates the pinned route, grant, operation identity and receipt, then moves forward according to the recipe and its checks. |

The model pool is a source of candidates. The scenario catalog is where we record which **combination, in which roles, for which task** earned approval. Broad role qualification helps narrow research. The complete combination still needs evidence with its actual handoffs, prompts and checks before it becomes an approved recipe.

```mermaid
flowchart LR
    B[Internal model and recipe qualification] --> C[Reviewed scenario catalog]
    U[Project brief] --> H[Harness selects a baseline]
    C --> H
    H --> P[Project fit check and optional capped research]
    P --> A[Reviewed preview and frozen recipe]
    A --> W[Private worker runs recipe steps]
    W --> E[Evaluation and release checks]
```

## What the recipe pins

Every recipe pins its scenario and applicability, typed step inputs and outputs, exact model and route versions by role, prompt/skill/context and evaluator versions, required evidence, and branch triggers. It also pins limits on calls, retries, revisions and spend. The worker passes bounded artifact references between steps. Branch decisions come from explicit gates such as a deterministic check failing, disagreement, or an unresolved case marked for review. Any candidate change to a model, route, or branch rule gets a new version and an impact check before use. Skill text and model outputs carry no authority to add calls or raise a ceiling.

| Scenario | Example recipe to qualify | Acceptance and cost comparison |
| --- | --- | --- |
| Creative writing → horror → long-form continuity | Gemini drafts from a story bible and a timeline. Check character and timeline constraints. An optional editor reviews chapters flagged for continuity or style problems under a capped branch. | Compare a Gemini-only recipe with targeted editing on fresh story outlines. Check continuity errors and have reviewers score tension and voice blind to the model. Include editing costs and rejected drafts. |
| Mathematics → algebra → proof or counterexample | GPT‑6.2 Sol proposes a solution. Claude Opus solves independently on the approved branch before seeing Sol's result. Apply a deterministic check where feasible and review unsupported proof steps or unresolved disagreements. | Compare Sol alone, Opus alone, both for all cases, and a conditional second solve. Choose based on verified correctness and cost per accepted problem. Agreement alone is insufficient evidence of a proof. |

These are hypotheses about roles and handoffs. Controlled cascade experiments are useful for testing when a second model pays off. Calibrate subjective judges against human review and check for preference and ordering bias. [FrugalGPT](https://arxiv.org/abs/2305.05176) · [MT-Bench judge study](https://arxiv.org/abs/2306.05685)

## Cost, approvals and rollout

Keep platform qualification spend separate from each customer's project. Within an authorized project, allocate distinct ceilings for exploration, preview/qualification, and production. The exploration share is configurable and can be zero when the existing recipe fits. Record the question to answer, the capped attempts, and the stop condition. Keep development feedback separate from fresh qualification and protected release evidence.

Quote a normal per-item estimate from pilot receipts and a worst-case permitted path from versioned rates, bounded inputs/outputs, and maximum step counts. Count both calls when they can execute on the same path. Include evaluators, repairs, retries and discarded outputs. Reserve the bounded exposure before admission and reconcile against receipts, including unknown outcomes. Rates and input bounds need to remain current for the quoted envelope to hold. If a route changes materially or an approved path becomes unavailable, pause the affected work for review. Optimize **cost per accepted output after minimum quality and coverage are met**.

Apply the same lifecycle across the seven harnesses. Each harness owns its scenario taxonomy, input construction, modalities, domain checks and rubrics. The shared platform owns versioning, graph execution, spend and retry enforcement, handoffs, provenance, and approval gates. Measure whether multi-model recipes improve outcome or economics on each task before using them at scale.

## Implementation boundary

[ADR-014](0014-private-worker-model-routing.md) covers one invocation. It remains the mechanism used by a model step inside a recipe. The current runtime recipe describes fixture phases and loads pinned skills. Existing coordination covers scoped local handoffs. An approved multi-model execution recipe and reusable qualification catalog are the missing contracts. The OpenRouter rehearsal covers single-invocation mechanics and can serve as a transport smoke test. Its Luna/Sol comparison is one narrow experiment.

After design review, propose a versioned scenario and qualification contract plus a separate recipe execution schema. Start with the horror and mathematics recipes as offline controls. Verify parallel and conditional branches, project isolation, stale pins, duplicate delivery, budget exhaustion, disagreement holds and zero research allocation. Compare each eventual multi-model recipe with its strongest single-model baseline on matched, fresh cases. Live qualification requires its own named endpoint, permitted inputs, spend and attempt limits. This proposal changes documentation only.
