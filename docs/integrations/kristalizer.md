# Identity reconciliation and authoring workflow

**Upstream owner:** `Kristalizer`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-049 — `README.md` | Approval-backed crosswalk and copy-based Kit builds; activation local, no automatic semantic identity creation. |

## Katalyse target adoption

If a scientific corpus needs identity reconciliation, use staged review and independently installed canonical Kit rather than local Katalyse minting. Keep candidate and accepted decision separate; build only authorized copy; publish/activate only through owner. Existing KS is not automatically sufficient evidence. No automatic bulk conversion of Wikidata claims.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
