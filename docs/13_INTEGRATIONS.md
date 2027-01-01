# 13 — Inter-repository integration and owner adoption

**2026-11-30 — Stable core / recursive return loop:** Keen Konnect remains unchanged as the canonical collaborative core. Katalyse consumes authorized context, performs iterative specialized work, and prepares simplified, structured, evidence-linked results for Konstruct, Stockage and Kompendio. No structural refactor is required. Only explicitly justified missing integration interfaces may be added by their owners. See `docs/foundations/KNOWLEDGE_RETURN_LOOP.md` (repository-relative).

Katalyse consumes owner contracts; it cannot declare a new upstream interface merely by documenting a desired operation. Every production binding requires a named owner, pinned profile/schema/version and digest, authenticated transport, scopes, obligations, failure semantics and bilateral qualification. Local ports below specify intent only. The current source baseline is documented in [sources](20_SOURCES_AND_ADOPTION.md).

| Owner | Required capability / local port | Failure behavior |
|---|---|---|
| Konnaxion / Konstruct | Resolve project, membership and context; submit committed work summary; link back to admin | No fabricated project or local membership grant |
| Worlds | Resolve verified universe/World/release context | Reject stale or mismatched scope; never share owner DB |
| Stockage | Submit capture, resolve artifact revision, request release | Pending until receipt; unavailable not absent |
| Kompendio | Query platform and pinned stacks/charts; propose assessment/reference | Read-only or explicit pending proposal; no alternate registry |
| EkoH | Read authorized contextual expertise signals | Omit unavailable/denied score; no local recomputation |
| Kristal | Validate supported logical refs, materialization and provenance profile | Reject incompatible contract or mark explicit loss; no invented hash identity |
| DaaT | Explicit mapping at adopted IK–Kristal boundary | Reject unadmitted mapping or unsupported semantics |
| Kristall | Owner-defined semantic composition where needed | No general scheduler role or invented semantic identity |
| Konfid / kOA | Scope/decision/obligations, workload identity, audit | Fail closed for sensitive effects; no dev fallback |
| Interaction Kernel | Typed cross-owner interaction where profile adopted | Durable acceptance/final receipt and reconciliation |
| Orgo | Delegate operational process or human coordination as appropriate | No clone of workflow authority; correlate local work |
| SemantiK / diK | Authorized lexical and communication projections | Explicit absent/denied/unavailable, provenance-preserving fallback |
| KonnectED / Ékole / UCKK | Link learning/transmission opportunities and owner-approved handoff | No educational state duplication |
| kOA Spaces | Product discovery and composition | Standalone product remains operable within dependencies |
| Capsule Manager | Package, install, launch and lifecycle metadata | Product owns UX; no admission bypass |
| kOA-Diag / KonnaxionDiag | Qualification observation and assurance evidence | No diagnostic authority over business state |

## IK and Kristal alignment

IK ADR-05 requires owner local commit before a committed event, source-owned immutable exports, ArtifactRef/ExportManifest and no cross-system database writes. IK ADR-07 names DaaT (`daat`) as admission/mapping boundary and describes pinned v7 design above portable v6 state. Existing `kristal.build.request/2.0.0`, `kristal.artifact.ready/2.0.0` and related profiles are not presumed to accept v11-native objects. The Kristal snapshot is an evolving draft baseline; select supported versions and run owner conformance tests. Do not insert v11 fields into v6 payload or silently downgrade. Katalyse-specific IK profiles are not adopted by this document; propose only cross-owner effects that require them, with owners.

## Konfid policy bridge

The supplied Branch 08 source declares `SPEC_DECISION_REQUIRED`: Konfid expects HTTP `POST /v1/evaluate` with `AccessResponse`; kOA Governance Policy Runtime exposes typed `IFACE-GOV-POL-001`/`evaluate_decision`. The production mapping requires an owner-selected adapter, exact schema, action/context mapping, decision/authority correlation, obligations, TTL and fail-closed testing. The Konfid observed ALLOW TTL is strictly within 60 seconds; this does not imply a generic 60-second token for all systems. Do not presume that the HTTP route is exposed by kOA. The bridge remains a release blocker for production paths requiring it, not a Katalyse-local replacement opportunity.

## Contract adoption packet

For each direction, record purpose, owner repo and commit, schema/profile IDs and digests, supported versions, authenticated caller/workload and receiver, target and context, decision/approval obligations, transport, deadlines, bounds, idempotency/fingerprint, accepted vs final response, reconciliation and revocation, local/degraded behavior, examples and bilateral tests. Record downgrade/loss conditions. Store owner adoption record and expiry/review date. Distinguish `PROPOSED`, `OWNER_ADOPTED`, `CONFORMANCE_PASSED`, `LIVE_QUALIFIED`; no advancement from source inspection alone. A disabled adapter fails clearly until admitted.

## Repository coordination

| Repo | Change when adopting target |
|---|---|
| Katalyse | One new canonical product repo, docs, native tests, manifests and integration adapters |
| Konnaxion | Preserve stable Keen Konnect core; consume existing owner services and adopt only necessary context/return interfaces |
| Konnaxion Worlds | Keep Keen Konnect World-scoped; explicit external Katalyse context and isolation tests; no extraction of Keen Konnect tables |
| kOA Digital Ecosystem | C0 inventory, authority/contract maps, OIDC profile, ports, product registration |
| Interaction Kernel | Only genuinely required owner-approved profiles/adapters; no generic CRUD bus |
| kOA-Diag | C0-derived inventory, native validations and bilateral journeys |
| KonnaxionDiag | Extend native Keen Konnect checks, no transfer of entire module assurance |
| Capsule Manager / kOA Spaces | Product descriptor and composition readiness; change generic engine only if contract gap demonstrated |
| Universe Worlds Manager | No change unless product-context configuration actually requires one |
| Kristal, Konfid, DaaT, Kristall, Orgo, SemantiK, diK | Consumer qualification; owner changes only for demonstrated contract gap |

Do not reuse prior standalone Keen Konnect repository registration or routes as a production requirement. Coordinate rename/retirement of the empty candidate repo separately; no GitHub operation is performed by documentation.
