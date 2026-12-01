# Cross-owner interactions and receipts

**Upstream owner:** `Interaction-Kernel`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-015 — `docs/adrs/ADR-IK-05-operational-state-artifact-boundary.md` | Owner commit, immutable export and artifact reference; no cross-owner writes. |
| SRC2-016 — `docs/adrs/ADR-IK-07-daat-kristal-v7-boundary.md` | DaaT front of Kristal/Kristall; v7 design and portable v6 surface. |
| SRC2-017 — `contracts/profiles/index.json` | Catalog of present profiles, not a Katalyse profile. |
| SRC2-018 — `docs/security-authority.md` | Authority is not owned by IK. |

## Katalyse target adoption

**Consumer sequence.** Native Katalyse CRUD stays local. For an actual cross-owner effect, resolve the adopted profile from IK registry, pin payload schema and supported version, resolve caller and receiver policy, and create a durable intent. Owner commits and emits verified receipt/reference. Correlate with local revision and deduplicate; do not expose uncommitted state as final. If response is lost, query/reconcile using the adopted owner contract. IK does not grant access or own the business object.

**Acceptance.** Duplicate delivery produces one owner effect; mismatch fingerprint fails; missing/unadopted profile blocks; transport receipt does not imply owner commit. `kristal.build.request/2.0.0`, `kristal.artifact.ready/2.0.0`, and other existing profiles are not enlarged to contain v11-native content. New project-context or capture profiles are proposed only after owner review and exact schema fixtures.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
