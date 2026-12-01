# Packaging, installed artifact and release admission

**Upstream owner:** `Konnaxion-Capsule-Manager`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-038 — `docs/DOC-23_Capsule_Installed_Artifact_and_Composition_Contract.md` | Product/composition descriptor and artifact lifecycle. |
| SRC2-039 — `docs/BRANCH08_RELEASE_ADMISSION.md` | Release admission gate. |

## Katalyse target adoption

Katalyse is a candidate `product` artifact, not a replacement for Konnaxion or the composition host. Package pinned image/bundle, signed manifest, configuration schema, SBOM and health/readiness, then use existing release admission and installed artifact registry where adopted. A composed application reference does not change business authority. Test rejected signature, wrong digest, independent restore, and denial of activation without required authorization. Do not modify generic Capsule engine unless a concrete gap is established.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
