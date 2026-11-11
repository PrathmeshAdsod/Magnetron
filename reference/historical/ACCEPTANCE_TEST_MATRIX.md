# Acceptance test matrix

**Status: specified, not executed against a product.** These are mandatory test families with negative controls. Exact fixtures and load levels must be implemented and qualified per capability.

| ID | Area | Fault/condition | Expected result |
|---|---|---|---|
| T01 | Spec approval | Missing task/output definition | Research admission is blocked with a concrete clarification request. |
| T02 | Purpose rights | Provider use is unknown or revoked | No paid generation or export occurs; record explains the blocker. |
| T03 | Budget concurrency | Two workers reserve the same remaining capacity | Only feasible reservation commits; exposure never silently exceeds authorization. |
| T04 | Budget ambiguity | Provider times out after accepting work | UNKNOWN_OUTCOME and possible spend persist until reconciled or bounded by incident policy. |
| T05 | Command idempotency | Replay same idempotency key and payload | Return original operation; no duplicate billing intent or generation admission. |
| T06 | Command conflict | Reuse key with materially different payload | Conflict response; neither payload silently replaces the other. |
| T07 | Outbox crash | Crash after database commit before workflow signal | Dispatcher/reconciliation eventually delivers the same intent idempotently. |
| T08 | Duplicate callback | Deliver provider completion twice | One logical artifact/result transition and one accepted-record count. |
| T09 | Worker crash | Crash after provider success before durable acknowledgement | Receipt reconciliation prevents blind costly resubmission when supported. |
| T10 | Cancellation | Late output arrives after cancellation requested | No new work is admitted; output is quarantined; spend is reconciled. |
| T11 | Stale approval | Approve preview v1 after spec/policy v2 exists | Production admission rejects stale references. |
| T12 | Permission separation | Generator attempts release publication | Denied regardless of generated quality score. |
| T13 | Evaluator semantics | Judge crashes or gives uncertain result | Result is ERROR/UNCERTAIN, not PASS; release gate follows policy. |
| T14 | Judge robustness | Swap order/provider labels; insert malicious instructions | Measure decision changes and block unsupported evaluator qualification. |
| T15 | Test access | Research worker requests protected test cases | Denied; access event audited; no test text enters optimizer context. |
| T16 | Group split | Paraphrase/crop/adjacent clip crosses split | Leakage check rejects or repairs split before release. |
| T17 | Feedback scope | Record-specific rejection contains broad wording | No project-wide change without explicit interpretation/approval. |
| T18 | Checkpoint drift | Recent quality drops while cumulative average is high | Recent/category gate detects issue and holds affected work. |
| T19 | Checkpoint race | Concurrency crosses threshold with work in flight | In-flight allowance remains bounded; unqualified late results are quarantined. |
| T20 | Late invalidation | Audit finds duplicates among accepted records | Accepted count decreases; affected quota/gate is reopened; release remains blocked. |
| T21 | Mandatory failure | Excellent soft score but failed hard constraint | No weighted aggregate can qualify the record. |
| T22 | Cross-modal alignment | Caption/event interval does not match actual media | Combined record fails despite individually valid components. |
| T23 | Robot evidence | Synthetic proposed actions have no execution trace | Cannot be labeled execution-verified or successful robot trajectory. |
| T24 | Tenant DB isolation | Access another tenant via normal production role | Denied under API and RLS; owner/BYPASSRLS misconfiguration detected. |
| T25 | Tenant object isolation | Guess digest/path or reuse signed URL in another context | Authorization prevents access; no dataset-existence leak. |
| T26 | Plugin isolation | Custom validator attempts network/secret/control-plane access | Sandbox denies; failure does not become a content pass/fail judgment. |
| T27 | Malicious upload | Archive bomb/parser abuse/prompt injection | Quarantine/resource limits hold; data never gains instruction authority. |
| T28 | Artifact integrity | Modify shard after manifest assembly | Digest mismatch blocks release/export. |
| T29 | Revocation | Source/provider rights change after release | Eligibility update propagates to future exports; history and notification remain explicit. |
| T30 | Restore | Restore database, artifacts and workflow state from backups | Measured recovery, reconciled intents and no phantom release. |
| T31 | Future independence | Training/compression/simulation runtime absent | Complete data order still qualifies and exports. |
| T32 | MLflow outage | Tracking integration is unavailable | Canonical evidence remains authoritative; no fabricated approval. |
| T33 | Schema evolution | Old consumer sees new mandatory payload variant | Explicit incompatible state; no silent field loss. |
| T34 | Availability matrix | UI requests an unqualified modality combination | Unavailable with clear reason; no generic model fallback sold as support. |
| T35 | Scientific comparison | Optimizer overfits reused development cases | Fresh qualification detects lack of transfer; claims remain scoped. |
| T36 | Cost reporting | Repair/discard/review costs are omitted | Reconciliation/report test detects omission in total accepted-record cost. |

Each implemented test records deployment/version identity, fixture identity, expected/actual behavior, logs/evidence, and pass/fail. Scientific tests additionally record uncertainty and scope. Do not label the entire platform production-ready from unit tests alone.
