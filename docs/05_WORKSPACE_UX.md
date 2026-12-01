# 05 — Unified workspace and product experience

The shell exposes a project switcher, scoped breadcrumbs, eight Studio tabs, activity inbox, artifact/reference panels, search and a command palette. All actions occur under a visible project and World context, where applicable. Konnaxion is the administration surface for teams, roles, direct messages and EkoH. Katalyse deep-links to those owner surfaces and returns with preserved context. No second direct message system or EkoH scoring UI.

## Navigation (native target routes)

| Route | Surface |
|---|---|
| `/` | Authorized recent workspaces and launch links |
| `/workspaces/:id` | Overview, milestones, active runs, evidence gaps |
| `/workspaces/:id/research` | Study, hypotheses, protocols |
| `/workspaces/:id/engineering` | Requirements, designs, verification |
| `/workspaces/:id/laboratory` | Experiments, observations, instrument context |
| `/workspaces/:id/fabrication` | Plans, BOM, builds and inspections |
| `/workspaces/:id/data` | Analysis, notebooks, runs and outputs |
| `/workspaces/:id/validation` | Claims, review, replication and releases |
| `/workspaces/:id/explore` | Sources, queries, evidence capture |
| `/workspaces/:id/exchange` | Offers, requests, reservations |
| `/workspaces/:id/capabilities` | Capability/dependency trajectories |
| `/settings/assemblies` | Authorized assembly administration |

Native routes are fresh, not redirects or compatibility aliases. Deep links resolve scope server-side; denied/not found follows disclosure policy. UI cannot serve as policy enforcement. Each Studio uses shared entity header (revision, state, owner, scope), action bar, evidence panel, revision timeline and access status. Structured fields precede optional free text. Unsaved drafts have explicit save/discard and conflict handling; optimistic UI never portrays pending external effect as final.

## Workbench behavior

- On entry, resolve actor, context and current owner project reference; display read-only project summary and a link to administer in Keen Konnect.
- Studio enablement indicates unavailable, disabled by policy, not configured or available; do not hide configuration errors as empty data.
- Tool pane shows owner, version, run state, license/access, and how to capture result. Isolated tools launch with scoped short-lived session, approved origin and sandbox configuration; avoid embedding if security contract fails.
- Evidence sidebar attaches exact artifact revision or source citation; distinguish link from authorized snapshot. User can preview the capture plan before sending to Stockage.
- Timeline merges authorized local committed events and owner receipts; marks source and stale state. Direct chat remains Konnaxion; comments attached to work/review are scoped domain records.
- Search returns source, revision, language, access mode, relevance basis, verification date and limitations; no private content leakage via snippets/counts/facets.
- Accessible keyboard navigation, screen-reader labels, focus management, contrast, reduced-motion setting, responsive tables and alternative data representations are required. Target WCAG 2.2 AA with documented test evidence (no claim of certification).

## High-risk UX

Confirm release, export, external reservation, destructive draft removal, expensive job, and any irreversible effect using exact target, scope and consequences. Display policy-required approval and expiry. No default opt-in to public release or external sharing. Show pending/cancel-requested/uncertain distinctly. Error messages carry stable reason code, localized text and safe recovery path. Do not surface secrets, full policy internals or private corpus text in error diagnostics.

## End-to-end journey

Create project in Konstruct → open workbench → choose Studio → pin references from Kompendio → create versioned work → execute admitted tool → verify Stockage capture → submit claim/review → prepare release manifest → authorized publication → independent replication → capability observations. The user can navigate backward without changing pinned historical inputs.
