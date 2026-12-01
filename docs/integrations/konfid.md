# Security decision and response boundary

**Upstream owner:** `Konfid`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-011 — `docs/AUTH.md` | Federated identity and independent application sessions; Konfid does not collect passwords. |
| SRC2-012 — `docs/ARCHITECTURE.md` | Security responsibilities and separation. |
| SRC2-013 — `docs/BRANCH08_POLICY_BRIDGE.md` | SPEC_DECISION_REQUIRED for HTTP evaluate versus typed policy interface. |
| SRC2-014 — `docs/THREAT_MODEL.md` | Threat assumptions and response boundaries. |

## Katalyse target adoption

**Consumer sequence.** Resolve issuer/subject and workload identity through admitted identity provider; build canonical operation context (actor, scope, project, object, action, requested purpose). Apply local PEP, obtain current owner policy decision and satisfy obligations before executing an effect. For sensitive actions, require independent approval and verified decision binding. Execution records correlation and redacted evidence with the admitted audit path. Overwatch and response actions remain their owner's controlled capabilities; Katalyse supplies bounded security events, not a competing monitoring authority. On decision expiry, revocation, absent policy/audit or inconsistent receipt, deny new privileged operation and reconcile uncertain effects; local machine safety remains independent.

**Acceptance.** Wrong scope, expired approval, forged actor, replayed receipt, absent policy provider and missing audit sink cannot create a release or reservation. User and workload identities are distinct. Production mapping from Konfid `POST /v1/evaluate` to kOA `IFACE-GOV-POL-001` remains unresolved until both owners adopt the bridge. Do not claim successful production policy evaluation from synthetic tests or implement a local permissive fallback.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
