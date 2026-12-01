# 15 — Persistence, execution and consistency

Katalyse stores its mutable operational records in PostgreSQL and retains externally owned state by scoped reference. Start with one application database and modular service boundaries, plus async workers. Schema migrations begin at a new baseline; no historical Keen Konnect migrations/routes/data are imported. Konnaxion continues to own its own schema. New production migrations are forward-reviewed, backed up and tested normally.

## Storage classes

Transactional tables: domain aggregates, immutable revisions, reference bindings, state transitions, idempotency, outbox/inbox, execution and capture receipts, access/delegation correlations. Scratch: encrypted or institution-approved transient output staging with leases, quotas and garbage collection. Durable artifact bytes: Stockage, never a duplicate primary Katalyse bucket. Index/cache: derived, partitioned by scope and access policy version, rebuildable. Secrets: workload credential store, never serialized into artifacts, source control, event payloads or run logs.

## Transaction pattern

On command: resolve authenticated actor and scope; validate schema, revision and policy; acquire aggregate lock or compare-and-swap; apply legal transition; write minimal evidence and outbox in the same DB transaction. On rollback no committed fact event is emitted. Workers claim outbox using lease and bounded retry; deduplicate inbound by `(issuer, event_id)` and verify payload/profile. Unknown remote outcome triggers owner query/reconciliation; external effect not executed twice on ambiguous timeout. Receipt verification is separate from command acceptance. A committed owner effect followed by local DB failure is repaired by receipt replay, not by reissuing side effect. Dead-letter work carries correlation and operator-safe reason; manual replay rechecks policy and revision.

## Job execution

ExecutionPlan pins input refs, assembly, environment, command template, parameter schema, budgets and network/data constraints. Admission enforces per-tenant concurrent runs, CPU/memory/time/storage quotas and resource availability. Workers use isolated execution identity and ephemeral scratch; no root/host socket by default; network deny-by-default unless explicitly permitted. Capture stdout/stderr with bounded size and redaction. Record attempt, timestamps, scheduler ID, final status, exit reason, resource usage, output refs and nondeterminism. Cancellation is cooperative request plus confirmed termination; fail safe when owner status unknown. Expired decision or revoked access stops new privileged actions; running work follows explicitly adopted revocation obligations. Use specialized scheduler for distributed compute; Katalyse coordinates, does not rebuild HPC scheduling.

## Read models and search

Index only permitted fields; namespace by tenant/project/WorldRelease. Include policy/projection version and freshness. Recheck object permissions on result hydration, and prevent leaks via snippets, counts and facets. Invalidation on access change; rebuild without changing logical revision. Pagination uses stable ordering `(time,id)` and scoped cursor; stale cursor requires restart. Cache unavailable and denied as separate states, never as empty/false.

## Recovery

Run periodic reconciliation of pending captures, scheduler operations, outbox leases and owner receipts. Retry transient idempotent operations with bounded exponential backoff and jitter; do not retry denial, invalid schema or unqualified adapter. Document repair authority and evidence. Orphan scratch is deleted only after capture/retention reconciliation. Restore DB and outbox consistently; re-establish owner refs and reject stale authority before replay. Never restore a historical allow decision as current permission.
