# Kristal logical artifacts and identity

**Upstream owner:** `Kristal-Framework`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-001 — `VERSION` | Baseline is 11.0.0-draft.4, not a production certification. |
| SRC2-002 — `VALIDATION_DRAFT4.md` | Local suite and synthetic diK cross-test do not qualify actual diK scale or whole ecosystem. |
| SRC2-003 — `docs/03_CORE_INVARIANTS.md` | Separate logical artifact, representation, validation and recognition. |
| SRC2-004 — `docs/09_DERIVATIONS_AND_REPRODUCIBILITY.md` | Exact inputs, parameters, transform and environment; derivation is computational not epistemic. |
| SRC2-005 — `spec/v11/01-core-spec/kristal-v11-core-spec.md` | Namespace-scoped KQ/KP/KA/KS; labels and external Q/P distinct; accepted crosswalk required. |

## Katalyse target adoption

**Consumer sequence.** Stage a file or structured result in Stockage with its local subject revision, classification, media type and digest. Resolve the admitted logical artifact/profile through the Stockage/Kristal owner; record representation and logical commitments separately. If a graph is required, submit an authoring proposal with source references and typed claims; authoring Kit validates namespace, registry, provenance, graph and crosswalk. The consumer records owner receipt and explicit profile version; it never generates canonical KQ/KP/KA/KS itself. Read the verified materialization only under current access policy. A recompressed file may change bytes without a logical revision; a new measurement or changed meaning requires a new logical revision. Preserve distinct build receipt, validation report, recognition decision and publication/activation state. Derivation tracks code, input commitments and environment; epistemic provenance tracks sources, authority, evidence and uncertainty. Partial availability returns a coverage state rather than a negative assertion.

**Acceptance.** Import an artifact twice with different packaging but identical verified logical commitment; preserve identity. Reject cross-namespace equality and a label-only exactMatch. Change one input and verify affected descendants are identified without rewriting previous state. Test v6/v7 wire path and v11 semantic profile separately; a supported read profile is not permission to write v11. Block unsupported profile or implicit downgrade. Owner adoption required for exact schema set, authoring and activation route, receipt and policy.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
