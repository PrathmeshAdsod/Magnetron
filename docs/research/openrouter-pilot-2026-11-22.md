# OpenRouter pilot and model shortlist

22 November 2026. The shortlist comes from the public OpenRouter model catalog. The two proposed pilot routes also appear in its public endpoint catalog. This establishes listings and quoted prices. Account eligibility, endpoint identity in receipts, input and output limits with billing, rights, and model quality remain to be verified. [Models API](https://openrouter.ai/api/v1/models) · [Endpoint catalog reference](https://openrouter.ai/docs/api/api-reference/endpoints/list-all-endpoints-for-a-model)

| Task to evaluate | Candidates |
| --- | --- |
| Routine extraction and labeling | GPT-6 Luna, Claude Haiku 5.5, DeepSeek V4.1 Flash 1017, MiniMax M3.1 Flash, Inkling 2 Mini |
| Grounded policy responses and long context | GPT-6.2 Sol, Claude Sonnet 5.5, Gemini 4 Hydrogen, Mistral Large 4, Qwen4 Max |
| Hard reasoning and independent review | GPT-6.2 Astra, Claude Fable 5.2, Claude Opus 5.5, DeepSeek V4 Pro 0813, Kimi K3.1 Pro, GLM 5.3 |
| Document vision and media understanding | Gemini 4 Neon, Nemotron 3.5 Super VL, Qwen3.8 Omni Flash, Gemma 4 31B |

The [twenty-entry snapshot](../../config/model_candidates.2026-11-22.json) records exact API IDs, catalog canonical slugs, input and output modalities, quoted token prices and overrides, and reported weights links where available. All entries are disabled research leads. The task group is a proposed evaluation, and catalog prices can differ by endpoint, time or context tier. Keep a low-cost comparator in each experiment even when a newer flagship is available. Document and media understanding produce text for these candidates. Image, audio and video generation require their own endpoint qualification.

## Proposed experiment

**Hypothesis.** GPT-6 Luna can match GPT-6.2 Sol on routine labeling and extraction while reducing inference cost per accepted output by at least 25%. Run the paired comparison before expanding to other hosts or difficult reasoning cases. Sol is a reference arm whose performance will also be measured.

**Scope.** Use only the versioned [authored pilot plan](../../config/openrouter-pilot.2026-11-22.json). The first pair is two smoke calls, one per model. If both pass the operational and content smoke gates, submit twelve more pairs. Six cases cover support priorities including confirmed loss and missing impact. Six cover extracting shipment IDs and dates including missing, provisional and conflicting commitments. Keep prompts, inputs, output limit and rubric identical within a pair. Alternate arm order in the live comparison and use exact checks for each result. The inputs constitute a small authored screening set.

**Route.** Target the OpenAI standard serving route for both models through OpenRouter. The public catalog returned `openai` as the proposed request tag and `OpenAI` as the display name. Before sending, refresh exact versions, service tier, pricing and account data controls. Check that the endpoint meets allowed retention terms and that any output use is permitted. Narrow request routing, require parameter support, disable fallbacks and plugins, set retention flags, and verify account logging settings. A display name alone cannot distinguish all endpoints or tiers. Confirm serving variant and usage attribution from the smoke receipts. [Routing controls](https://openrouter.ai/docs/guides/routing/provider-selection) · [Receipt metadata](https://openrouter.ai/docs/api/api-reference/generations/get-generation) · [Model terms](https://openrouter.ai/terms)

| Arm | Model | Proposed USD ceiling per million input/output tokens | Proposed reservation per call |
| --- | --- | --- | ---: |
| Economy | GPT-6 Luna | $0.20 / $0.75 | $0.002204 |
| Control | GPT-6.2 Sol | $4.00 / $15.00 | $0.025064 |

**Budget.** Proposed maximum is **$0.40 and 26 submissions**, one at a time, within a single approval window, with one attempt per case and arm. Stop after any unknown billing or route outcome. The proposed 4,096 billable input and 512 output token bounds, the larger of the quoted context-tier prices for each arm, and a $0.001 per-call buffer imply $0.027268 for smoke and $0.354484 for the entire run. This is reservation arithmetic using proposed bounds. Establish the input bound, including message framing, and confirm the output cap covers billable reasoning before any submission. If these bounds cannot be verified, hold the pilot and recalculate with a reviewed conservative bound. Use a dedicated, expiring account key with an independent credit cap where available, confirm remaining credit, and cap cumulative admitted exposure. Credit purchases require separate approval. [Key spend controls](https://openrouter.ai/docs/api/api-reference/api-keys/create-keys) · [Pricing and fees](https://openrouter.ai/pricing)

**Decision and stop rules.** Stop on a missing or mismatched identity, changed quote or data terms, timeout of uncertain acceptance, missing usage, over-cap response, content refusal, or failed smoke. Reconcile possible charges before resuming. Score malformed JSON, duplicate keys, missing or extra fields, and wrong answers as failures. Report per-slice exact pass counts, paired disagreements, billed cost including rejects, latency and truncation. Divide total observed cost by accepted outputs, and report no accepted outputs if the denominator is zero. Advance Luna to a larger fresh qualification study only if both arms pass every case, Luna has no missed urgent case or invented date/ID, and Luna lowers cost per accepted output by at least 25%. The small screen gives a reason to run qualification. Promotion requires fresh representative cases, confidence bounds and an agreed acceptance tolerance.

For later orders, use the smallest eligible model that cleared the slice's quality floor, keep retrieved context focused, validate deterministic fields before considering model repair, and escalate only under an independently reviewed policy. Compare retries and escalation costs as part of cost per accepted row. The pilot pins one model per arm so the comparison retains valid attribution.

## Local worker and activation

Run this from `apps/api` on Windows:

```powershell
..\..\.venv\Scripts\python.exe -m magnetron.model_access.pilot_rehearsal
```

The command uses a disposable SQLite workspace, the private worker app and its verifier, deterministic case IDs, exact route/request budget grants, the router, and OpenRouter-shaped HTTP fixtures. It exercises selection through receipt capture and checks each authored response. Replaying a step with the same grant does not create a second attempt. The endpoint is opt-in on the private worker and the customer API has no corresponding route. The mock responses are scripted to exercise checks and cannot measure quality.

The rehearsal captured 26 mock receipts, all 26 structural answer checks passed, and it made zero live inference calls. The targeted model pilot, model access, platform and creation suite passed 65 tests. Production worker composition and a live pilot runner remain gated. Activation requires approval for the OpenRouter workspace/key scope, exact endpoints and reviewed account terms, the authored cases, the operating window and proposed budget. Implement and verify the live composition after that scope is approved. Live results, downstream use rights and savings are unverified.
