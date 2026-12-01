# Application hosting and composition

**Upstream owner:** `Koali-Spaces`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-029 — `docs/02-architecture/01-authority-boundaries.md` | Shell/routing versus owner business state and capability checks. |
| SRC2-030 — `docs/06-surface-layer/01-core-architecture/08-public-descriptor-data-minimization.md` | Public descriptor excludes control/lifecycle endpoints and secrets. |

## Katalyse target adoption

Katalyse contributes owner-controlled route, label, readiness and admitted display capability. Koali Spaces hosts presentation and global navigation but does not acquire project data or permissions. Browser receives only minimal public descriptor; process lifecycle and operator paths stay server-side. Test denied capability, stale session, embedded navigation, independent owner checks, and absence of privileged endpoint in browser descriptor. Host admission and exact descriptor schema require owner qualification.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
