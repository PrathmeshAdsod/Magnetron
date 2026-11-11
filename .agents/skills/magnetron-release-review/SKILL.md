---
name: magnetron-release-review
description: "Review Magnetron changes for evidence, tenant safety, production assurance, and honest readiness. Use before merging risky changes or qualifying a capability/release; does not authorize external deployment."
---


# Independent readiness review
## Inputs
Change set, applicable tests, approval/policy versions, evidence manifests, usage/cost records, claimed readiness.
## Procedure
1. Trace every claimed capability to implemented behavior and current evidence. Distinguish planned, mocked, integration-tested, measured and qualified.
2. Check separation of generator/evaluator/release authority and current tenant/project permissions.
3. Test stale approval, duplicate records, budget concurrency, evaluator failures, compromised callback, policy revocation, and late canceled output where applicable.
4. Verify artifact integrity, coverage/audit state, qualified counts, provenance, rights and limitations. Unknown evidence remains unknown; failed gates cannot be averaged away.
5. Check architecture independence from deferred training/simulation services and paid-test defaults.
6. Report blockers and supporting evidence. Release approval and external publishing remain explicit authorized actions.
## Outputs
Readiness matrix, test evidence, unresolved risks, approve-to-next-internal-gate or hold recommendation.
## Stop / failure conditions
No pass for an unrun test, fabricated statistic, or unavailable provider. A green unit suite does not establish data quality or commercial readiness.
## References
Read `references/readiness-record.md` and the package acceptance plan.
