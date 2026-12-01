# 03 — Architecture and authoritative ownership

**2026-11-30 — Stable core / recursive return loop:** Keen Konnect remains unchanged as the canonical collaborative core. Katalyse consumes authorized context, performs iterative specialized work, and prepares simplified, structured, evidence-linked results for Konstruct, Stockage and Kompendio. No structural refactor is required. Only explicitly justified missing integration interfaces may be added by their owners. See `docs/foundations/KNOWLEDGE_RETURN_LOOP.md` (repository-relative).

```mermaid
flowchart TD
  U[User / institution] --> K[Konnaxion: Keen Konnect administration]
  U --> W[Katalyse workbench]
  K <-->|Verified project context and owner APIs| W
  W --> S[Eight Studios / domain services]
  S --> DB[(Katalyse operational DB)]
  S --> J[Execution coordinator and outbox]
  J --> A[Kintsugi assembly adapters]
  A --> T[Admitted tools / corpora / institution resources]
  S --> ST[Stockage: artifact custody]
  ST --> KR[Kristal: logical artifact contracts]
  S --> KP[Kompendio: platform registry]
  S --> P[Konfid / kOA authorization boundary]
  J --> IK[Interaction Kernel: adopted profiles]
  IK --> O[External effect owners]
```

Arrows are logical dependencies, not universal direct network calls. IK is a distributed interoperability protocol, not a broker of all local CRUD. DaaT provides explicit admission and mapping where an adopted IK–Kristal contract requires it, not source acquisition, corpus normalization or semantic authority. Kristall owns its semantic composition surface, not general scheduling.

## Authority allocation

| Object or decision | Canonical owner | Katalyse representation |
|---|---|---|
| User identity / trust | kOA Identity & Trust / adopted IdP | Verified issuer/subject binding |
| World/release / persona and membership | Konnaxion Worlds | Scoped contextual reference |
| EkoH ratings and visibility | EkoH | Authorized contextual projection; never a new score |
| Project, project members, high-level tasks | Konstruct | ProjectContext, deep link, read-only projection |
| Resource custody, version binding, project release | Stockage | Pending/committed capture receipt and refs |
| Platform, assessment, chart, reference stack/pack | Kompendio | Versioned links; propose through owner API |
| Logical artifact / semantic state | Kristal owner contract | Validated reference/commitment, materialization link |
| Study, experiment, design, fabrication run, analysis, review | Katalyse | Native canonical state |
| Native notebook/CAD/LIMS object | Declared tool or Katalyse per assembly | Mapping and pinned snapshot, no bidirectional field ambiguity |
| Booking / resource operation | Designated resource custodian or scheduler | Request and owner receipt; Katalyse local booking only when explicitly assigned owner |
| Authorization decision / audit | Konfid / kOA according to adopted authority map | Local PEP, correlation, minimized evidence |
| Operational workflow | Orgo when delegated | Local domain state and owner refs, no cloned workflow engine |
| Corpus source | Source publisher | Rights-scoped projection or licensed snapshot |

## Application shape

One modular application: web frontend, API, transactional PostgreSQL metadata store, async worker pool/outbox, private transient scratch, search projections, adapter supervisor and observability. Python/Django/DRF and TypeScript web UI are proposed local stack decisions, not upstream requirements. A worker execution environment is not an API process; untrusted workloads have no host or shared service credentials. Storage custody is provided by Stockage; Katalyse scratch is temporary, quota-limited and not publication authority. Search is authorized at query and hydration. Cross-owner reads use pinned references or owner APIs, never shared ORM or cross-database writes.

## Context flow

1. User authenticates to adopted IdP; Katalyse validates session locally.
2. User opens a project from Keen Konnect or an authorized deep link. Katalyse obtains verified owner reference and current project access context. A URL parameter is not proof of membership.
3. Local workspace is created idempotently for the project and scope; no second project is created.
4. User performs work; local PEP enforces policy and revision guards. Work can produce local results or delegate to an admitted tool.
5. Result is captured through Stockage with owner receipt and Kristal semantics when applicable. Local outputs remain pending until acknowledged.
6. Project timeline receives scoped committed facts, through adopted owner interfaces. Review and release remain separate actions.
7. Recipients access results by authorized references or portable bundles with rights and dependencies verified.

## Isolation and degradation

Scope includes tenant, universe/World and WorldRelease where applicable, project, actor and resource revision. A context switch clears subscriptions, cached permissions, job selection and search scope. Local work already authorized may continue only according to approved lease/session policy. If project authority or policy is unavailable, new sensitive writes, exports, releases and cross-institution access fail closed; read-only authorized snapshots may be shown as stale. Do not fabricate membership, identity, final success or scientific absence. Reconnect and reconcile owner state before resuming privileged work.

## Repository layout

```text
Katalyse/
  README.md / AGENTS.md / koali.integration.json
  docs/                         # canonical specification
  backend/katalyse/{core,workspace,research,engineering,laboratory,fabrication,data,validation,exploration,exchange,observatory,integrations,api}/
  frontend/                     # one application shell + Studios
  contracts/                    # native contracts and owner pins
  toolchains/{manifests,adapters,profiles}/
  corpora/{registry,manifests,adapters,licenses}/
  tests/{unit,integration,conformance,security,e2e}/
  deployment/{local,hosted,institutional}/
```

New repository is greenfield. The earlier standalone Keen Konnect documentation is historical design input, not an adopted extraction decision. Neither existing Konnaxion business modules nor their data are removed as part of creating Katalyse.
