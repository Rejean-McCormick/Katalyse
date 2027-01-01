# Native Keen Konnect security and release assurance

**Upstream owner:** `KonnaxionDiag`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-043 — `docs/BRANCH08_STRICT_RELEASE_VERIFICATION.md` | Strict verification boundary. |
| SRC2-044 — `profiles/security/levels/s04_app_production.py` | Existing checks reference native Keen Konnect code. |

## Katalyse target adoption

Retain Keen Konnect checks inside KonnaxionDiag, adapt them to greenfield implementation and permissions. Katalyse native tests cover its own boundaries; kOA-Diag orchestrates ecosystem scenarios. Do not move existing Konnaxion controls merely because the extension exists. Validate security gate against actual implementation and no fake pass when a path disappears.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
