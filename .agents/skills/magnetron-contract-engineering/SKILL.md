---
name: magnetron-contract-engineering
description: "Implement Magnetron contracts and bounded platform changes under the current GCP/API-only HLD. Use for backend, identity, queues, adapters, migrations, and architecture change review."
---


# Contract-aware implementation
## Inputs
Current decisions, relevant domain specifications, work package, repository state, acceptance tests.
## Procedure
1. Inspect existing guidance/code and record the smallest intended change. Reconcile old AWS/Temporal/Clerk references with current decisions.
2. Identify authority, permission, versioning, retry, and migration implications before editing.
3. Use typed schemas and ports. Keep provider SDKs in model-access adapters; no direct cross-harness private writes.
4. Implement negative cases alongside success: tenant isolation, duplicate delivery, stale approval, budget races, ambiguous remote outcomes, cancellation, and partial artifacts.
5. Run relevant local tests without paid providers. Report actual commands and blocked/unrun checks.
6. Record consequential decisions and change impact. Propose approval-requiring changes before acting.
## Outputs
Bounded code diff, contracts/migrations, tests/results, updated decision record, remaining risks.
## Stop / failure conditions
No paid infrastructure or destructive migration without authorization. An SDK convenience cannot bypass policy. Do not call fake data a real provider integration.
## References
Read `references/change-record.md`. Keep the root guidance and current decisions authoritative within project documents.
