# World scope, context and isolation

**Upstream owner:** `Konnaxion-Worlds`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-031 — `docs/Technical-Reference/Worlds/04_DATA_OWNERSHIP_MATRIX.md` | World data ownership and isolation. |
| SRC2-032 — `docs/Technical-Reference/Worlds/06_RUNTIME_CONTEXT_AND_ROUTING.md` | Explicit runtime context and routing. |
| SRC2-033 — `backend/konnaxion/worlds/services/provisioning.py` | Native Konnaxion app provisioning includes existing Keen Konnect. |

## Katalyse target adoption

Keen Konnect remains native in Konnaxion; do not remove it from World provisioning merely to launch Katalyse. Katalyse receives an explicit owner-verified project and World reference, context/version and policy evidence. Membership and persona are context, not authority to impersonate or bypass access. Distinct Worlds never share local object keys without scope. Native Katalyse state uses scoped local IDs; do not read/write World's schema tables. Test context mismatch, removed membership, stale World release and cross-World search. A signed witness, if adopted, must be verified against issuer, target, freshness and scope; no assumed witness format here.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
