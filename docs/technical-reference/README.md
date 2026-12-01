# Native technical reference (2.0 target)

The [domain catalog](domain-catalog.json) defines the aggregate names, fields, initial states and legal transition pairs. [OpenAPI 3.1](openapi.json) is the native HTTP wire contract. Studio pages are explanatory projections with additional business guards. Neither file defines upstream contracts. JSON Schema shape checks are necessary but never sufficient for authorization, scientific validity or owner verification.

## Transaction and revision semantics

The server derives identity, scope, workspace ownership and authoritative references. Clients do not supply server-managed attributes at creation. A transition requests a change: the handler selects the legal transition, evaluates its guard, verifies any decision or receipt against the owner and exact operation, applies only permitted fields for that transition, validates the resulting entity and commits the new revision plus outbox entry atomically. A receipt reference is not evidence until resolved and verified. A client cannot set `succeeded`, `published`, `reserved`, `committed` or an approval merely by choosing an allowed target state. Owner-effect transitions execute through a durable intent; the API may return a conflict or reconciliation-required response until the verified receipt is available. No automatic retry of an uncertain privileged effect.

Revision endpoints allow editing only draft/pre-execution fields; approved, executed, sealed, observed, reviewed and released records cannot be mutated. A successor is created as a new object or revision through the approved workflow and explicitly linked to its predecessor; a measurement correction uses `corrects_id`. A transition may set result fields only for the designated actor/owner and when the business evidence matches. Never allow a generic unrestricted PATCH or server-side mass assignment. `changes` is a bounded proposal, not permission; reject forbidden field changes. Foreign identity fields are never rewritten on an existing object. Lists hide undisclosable objects and redact according to policy; cursor binds scope, query, authorization context and stable ordering. `If-Match` is the quoted local revision. Idempotency keys are scoped to authenticated actor/workload, operation, target and canonical request hash. Same key + different fingerprint gives 409. Store receipt and decision refs, not secret bearer material.

All collection routes are workspace scoped except workspace discovery and admitted assembly summaries. The v1 narrative API routes in the first draft were exploratory; this OpenAPI replaces those examples (greenfield, no compatibility aliases). A workspace ID is not proof of project membership. On every query and command, resolve the current project/World context and applicable policy. The external source remains the authority for live context and revocation.

## Storage reference

PostgreSQL is the proposed transactional store for native metadata. Use `workspace`, `aggregate_head`, `aggregate_revision`, `relation`, `idempotency_record`, `operation_intent`, `outbox`, `inbox_dedup`, `owner_reference`, `access_projection`, `assembly_admission` and `capture_staging` tables or equivalent normalized domain tables. The aggregate revision record is append-only except lawful retention handling. The head points to an immutable revision with a unique `(scope, aggregate_id, revision)` key; update using compare-and-swap. Scope participates in every local FK and unique key. `owner_reference` has owner/kind/id/scope/binding/revision/digest; never foreign-key into another repo's database. Per-entity fields and required status are specified in the catalog; normalized tables or validated JSONB are a design choice only if constraints and index behavior are equivalent. Observations and custody events use append-only records. Outbox delivery is at least once; consumers deduplicate by event ID and detect conflicting hashes. Read models are disposable and permission-filtered.

## Native events

The OpenAPI NativeEvent object is a minimal local committed timeline event, not an IK envelope. Event kinds are created, revised and transitioned; they are emitted after the local commit. Include only references and correlation IDs; sensitive payload stays in owner-controlled records. External publication uses only owner-adopted IK profiles. Internal notification delivery is not scientific validation. A stale projected head cannot authorize an operation.

## Validation layers

1. Transport: UTF-8 JSON, bounded body, authenticated identity, CSRF for browser write, rate limits.
2. Schema: exact fields, enums, UUIDs, timestamps, bounded arrays and refs.
3. Semantic: local relation, scope, time windows, uncertainty/units, required pinned inputs, model state, immutability.
4. Authority: actor rights, current World/project context, decision obligations, safety/ethics, verified owner receipt.
5. Persistence: revision comparison, idempotency, transaction and outbox. No HTTP success before commit.

Native schema examples are design fixtures, not evidence of live deployment.
