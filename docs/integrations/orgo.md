# Operational coordination

**Upstream owner:** `Orgo`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-019 — `docs/Technical-Reference/v3/3-Orgo v3 - Task Case and Workflow Contract.md` | Case/Task/workflow and lifecycle ownership. |
| SRC2-020 — `docs/Technical-Reference/CONTRACTS.md` | Consumer contracts must follow owner definitions. |

## Katalyse target adoption

**Consumer sequence.** A scientific workflow may request an operational Case/Task from Orgo, using an adopted contract. The project retains coordination task references in Konstruct; if the task is Orgo-governed, the Konnaxion task is a read-only projection or link, not a second mutable task. Katalyse binds an experiment, review obligation or fabrication operation to its Orgo reference. Actor assignee and workflow status are obtained from owner; completion means operational completion only, never scientific pass. Escalation, cancellation and reassignment follow the workflow owner's authority.

**Acceptance.** Cancel an Orgo task and observe projection without mutating a competing status. Owner unavailable means stale/unknown; no synthetic completion. Retry task creation once via admitted idempotency contract. A failed verification remains failed even when task closed.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
