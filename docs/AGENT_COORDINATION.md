# Internal decisions, delegation and handoffs

8 November 2026. Current execution is **compiled local role workers**, with no LLM or provider call. The roles share a trusted application and database. Their data views and actions are restricted in code; this is not a claim of process isolation, independent cloud identities or adversarial security certification.

```mermaid
flowchart TD
  O[Owner: outcome and source scope] --> P[Planner: pinned brief and finite task graph]
  P --> C[Calibrator: authored gold and error controls]
  C --> G[Generator: legitimate input and bounded context]
  G -->|immutable candidate handoff| E[Evaluator: reconstruct task and checks]
  E --> V[Preview: outcomes and unresolved holds]
  V --> A[Owner: accept direction]
  A --> B[Owner: separate local batch scope]
  B --> G2[Generate and evaluate fresh local candidates]
  G2 --> R[Release checker: qualification and dataset checks]
  R --> Q[Owner: exact review approval]
  Q --> R2[Independent recheck]
  R2 --> D[Immutable checkpoint and review delivery]
  D --> I[Improvement: reviewed changes and fresh audits]
```

The arrows show the lifecycle. Allowed delegation edges are narrower: planner to calibrator/generator/release checker; generator to evaluator for the candidate it actually produced. Evaluators, calibrators and release checkers cannot delegate. No role can grant spending or production release. Customers describe results and review samples; they do not manage swarms or hand us their application workflows.

| Role | Receives and decides | Cannot do |
|---|---|---|
| Planner | Approved brief, source binding, case coverage; compiled proposal of a bounded graph | Change owner scope, tools, budget or protected evaluation purpose |
| Calibrator | Its authored control construction seed and declared evaluator contract; control outcome counts | Turn authored controls into empirical expert calibration or release authority |
| Generator | Its task input pack, bounded reviewed chunks, its private construction seed and opaque exact-input exclusion signatures | Read other task results, protected answers, the shared canonical campaign state, or approve its own output |
| Evaluator | Immutable candidate from its actual parent; declared checks and permitted evaluator reference | Change candidate purpose/case, accept missing evidence, edit the source or order generation |
| Release checker | Frozen candidate, protected qualification evidence, coverage and integrity checks | Show protected bodies to the generator, evaluate sealed controls for optimization, or release without current owner approval |
| Platform policy | Current membership, versions, leases, attempts, idempotency, source status and checkpoint CAS | Infer permission from a prompt, skill, web page or model output |

Every task envelope names project/campaign, role/kind, parent digest, approved binding, case, partition and digest-pinned artifact references. Cross-project references, unproduced candidate references, changed purposes and excessive delegation depth are rejected. Source text is data. Runtime skills are reviewed versioned instructions; their effectiveness is unmeasured and they cannot add executable privileges.

Decisions save role, action, brief rationale, parent/task/output digests and policy identity. Public timelines omit private construction seeds and protected answer locations. A future model may propose a strategy or candidate; deterministic policy must still admit it and independent checks must evaluate it. A model's confidence or another agent's agreement cannot replace evidence.

## Failure and concurrency behavior

One step claims a revision-bound 90-second lease, executes outside the database claim transaction, and commits only if its token, owner, source, evaluator and phase remain current. Two attempts per task and a 200-task ceiling bound local execution. A held/expired task requires explicit recovery; an active lease cannot be stolen. Cancellation invalidates late output. SQLite revision checks and disposable PostgreSQL restricted-role/concurrency tests cover local engineering behavior. No permanent polling worker or automatic restored-job activation exists.

Mandatory fail/unknown/error stops advancement. Feedback invalidates direction and requires renewed research. A changed brief/source/evaluator/runtime invalidates work. Per-project input history prevents exact recycling across renewed workflows, with explicit history/distribution ceilings. A released checkpoint uses current-head compare-and-swap and is compatible with the improvement workbench. Same-account projects remain isolated; account-wide shared context is deferred.

## Distributed production boundary

Later Cloud Tasks/Jobs workers need verified OIDC identities and role-specific execution composition, durable dispatch/reconciliation, global capacity and spend reservations, private artifact access, provider receipt handling and crash/timeout/load drills. Existing SDK seams and local tests are foundations for that work. They are not deployed multi-agent infrastructure. No message bus, vendor switch, self-hosted inference or model-swarm performance claim is introduced here.
