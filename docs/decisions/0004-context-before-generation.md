# ADR-004 — Project evidence before generation

Date: 7 November 2026. Authority: founder requested initial OpenAI web research, customer documents, bounded RAG and row-gap research. Status: local contract/UI implementation; live search and scientific qualification pending. Existing vendors and landing 01 are preserved.

## Decision and rationale

Make context preparation a required stage before creation research and existing-dataset diagnosis. A project records information needs, jurisdiction/policy scope, effective-as-of date, maximum capture age and retrieval limits. Self-contained tasks require an explicit rationale and zero external information needs. An exemption is not appropriate for tasks that depend on current factual knowledge.

Store immutable source bodies/chunks in the artifact port (local now; private R2 adapter pending), with project-private metadata and snapshot references in PostgreSQL. Use application-owned retrieval inside Cloud Run workers. This keeps access, revocation, lineage and lifecycle within the selected HLD. No new vector database, inference server, OpenAI-hosted vector store, always-on research service or cross-project cache is introduced.

An approved source is eligible for inclusion, not certified true. Review checks authority, rights, jurisdiction, applicable edition/effective dates and conflicts. Private documents and web pages are untrusted data; they cannot grant tools, permissions or budget. Current implementation accepts bounded UTF-8 text/Markdown only. Unknown publication dates remain unknown; entered effective dates are reviewer assertions. It does not infer legal applicability or verify financial facts.

Freeze an immutable evidence snapshot, bind it into creation approvals and improvement plan digests, retrieve bounded chunks for work, and retain exact source digest/character offsets per row. Revocation, expiry, requirement changes or a different current snapshot stop future admission and approval. Completed historical artifacts remain inspectable. Pending new sources do not silently enter an existing run. Historical unfinished workflows without context bindings require renewed research.

Search has a separate owner-approved scope and durable reservation ledger. Equivalent public-query/need gaps within a grant reuse one logical operation. One worker claims an operation, exits its transaction, invokes the adapter, captures a receipt, then settles in a new transaction. Ambiguous outcomes and expired submission leases retain exposure and do not automatically retry. Revocation releases queued work only; late submitted outputs are quarantined. The local composition permits authored fixture searches only, not monetary grants or live calls.

## OpenAI boundary

The native Responses `web_search` adapter lives in the shared model-access package. It accepts an explicitly approved public query plus an allowlist, rather than private source text, a whole row, account details or internal instructions. It requests live access, required search, source metadata and bounded tool/output limits; SDK retries are disabled. A complete, cited research note and provider/model/usage receipt are required. Out-of-scope URLs or incomplete receipts are rejected. Citation offsets refer to the provider's generated note, **not verbatim passages in the original web page**. No arbitrary URL fetcher is implemented.

The adapter is tested using injected Responses-shaped fixtures, not a live SDK/account. It is not wired to the executable composition. `store=False` is a retention setting, not a zero-retention guarantee. Before live activation: qualify an explicit model route, pin/verify its SDK schema and account access, confirm provider data terms, price search/model usage including uncertainty, define monetary reservation/settlement and authorize public query scope/cap. Private document egress needs separate scoped approval.

## Retrieval and scaling

Implemented baseline: at most 20 documents × 24,000 characters per plan; immutable 800-character chunks with 100-character overlap; positive lexical-overlap candidates, deterministic ranking, at most two chunks per source, row-wide top-k and serialized-chunk character cap. Empty candidates or insufficient row-wide coverage hold the work. These are explicit local safety bounds, not scientifically optimal constants or scale benchmarks. No semantic relevance, entailment, contradiction detection, token accuracy or downstream gain has been measured.

Proposed next comparator: PostgreSQL full-text candidates, then hybrid lexical/vector retrieval and reranking only if controlled evaluation demonstrates an improvement. Keep a replaceable retrieval port, use Neon capabilities only after current documentation/availability and cost checks; no vector vendor change is authorized. Move index candidates into PostgreSQL before increasing corpus limits. Use versioned parsers, content hashes and bounded asynchronous jobs. This increment deliberately rejects oversized documents rather than silently truncating them or claiming untested large-corpus capacity.

## Row-gap loop and continuous improvement

Retrieval gap → hold row → public-safe query within a separately approved search grant → queued search → captured research note/source → source review → new evidence snapshot → renewed affected preview/approval → resume bounded work. The local UI exercises this manually with fixture searches; autonomous query planning and resuming paid generation are not implemented. Do not derive a public query automatically from confidential row/document text. Future unattended use requires a reviewed public-query template/disclosure policy and gap budget, never a permission hidden in a runtime skill.

For dataset improvement, preserve the baseline checkpoint, bind diagnosis/check/release to a context snapshot, test proposed row changes against fresh evidence, and deliver a derived checkpoint. Factual corrections, citation refresh and source withdrawal are intervention types to qualify, not already working semantic repair claims. For trading/market prices, web research is not a certified real-time feed: event/observation times, licensed feeds and point-in-time backtest leakage need separate qualification.

## Compatibility, containment and evidence

Migration 0003 adds six project-scoped RLS tables; no original table rewrite or cloud migration. Local SQLite creates only the new tables; disposable PostgreSQL executes the complete migration chain under an effective non-superuser/non-bypass role. Landing lock hashes are checked separately. MLflow receives only allowlisted IDs/digests/status, never query/source/row text. Production profile remains rejected. Readiness, commands and limitations: `../CONTEXT_READINESS.md`; research controls: `../research/context-retrieval.md`.
