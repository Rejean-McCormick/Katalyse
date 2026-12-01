# Research Studio — complete target behavior

## Purpose and scope

Transform a coordinated project into a reviewable inquiry, from question to bounded claim. It supports exploratory, observational, experimental and computational studies without pretending they use identical methods.

## Roles and authority

Principal investigator or designated study lead proposes the design; contributors collect evidence; method reviewers assess protocols; ethics authority supplies decisions; independent reviewers assess claims. A project administrator cannot override ethics or manufacture scientific validity.

## End-to-end user journey

Open a Konstruct project; choose study type and question; pin a Kompendio Reference Stack; create hypotheses or exploratory objectives; record a design and comparison criteria; obtain required approval; pin a protocol revision; link runs and deviations; submit claims with counterevidence; pass the result to Validation Studio.

## Interface specification

Study board: question, objectives, type, lead and stage. Design editor: hypothesis matrix, variables, controls, confounders, exclusion and analysis rules. Protocol editor: ordered steps, exact versions, safety gates, review timeline and amendment diff. Evidence matrix: claim rows, supporting/opposing evidence, scope, limitations and missingness. Show exploratory versus confirmatory status and prior registration timestamp; never show a reputation badge as proof.

## Functional services and business invariants

1. Exploratory investigations may have no hypothesis; confirmatory claims must identify the preregistered hypothesis and design revision or explicitly disclose post hoc status.

2. Amendment after data collection creates a new protocol revision and a deviation record; prior data cannot be reassigned to a new preregistration date.

3. No collection starts until required ethics/safety decisions are current and bound to the study and protocol revision.

4. Stopping criteria, sample rationale, variables, controls and exclusions are explicit where applicable; not applicable requires a reason.

5. Claims include uncertainty, counterevidence and scope; observations and causal interpretations are separate.

6. A withdrawn study retains its permitted history; a claim can be contested without rewriting its evidence.

## Native objects, lifecycle and API

All routes are workspace-scoped. The [OpenAPI document](../technical-reference/openapi.json) and [domain catalog](../technical-reference/domain-catalog.json) govern exact shape. All create/transition requests are authorized server-side, revision-guarded and logged; this document does not define a foreign wire protocol.

### `Study`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/studies`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `question` | `text` | required |

| `objective` | `text` | required |

| `study_type` | `enum(exploratory,observational,experimental,computational)` | required |

| `method_rationale` | `text` | required |

| `ethics_required` | `bool` | required |

| `ethics_ref` | `ref` | server/guarded transition |



Allowed transitions: `active → completed`, `active → paused`, `active → withdrawn`, `draft → active`, `draft → withdrawn`, `paused → active`, `paused → withdrawn`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `Hypothesis`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/hypotheses`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `study_id` | `uuid` | required |

| `statement` | `text` | required |

| `falsification_criteria` | `text` | required |

| `prior_evidence_refs` | `refs` | required |



Allowed transitions: `assessed → superseded`, `draft → submitted`, `submitted → assessed`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `Protocol`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/protocols`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `study_id` | `uuid` | required |

| `steps` | `texts` | required |

| `controls` | `text` | required |

| `acceptance_criteria` | `text` | required |

| `resource_refs` | `refs` | required |

| `safety_constraints` | `text` | required |

| `analysis_rules` | `text` | required |



Allowed transitions: `approved → superseded`, `approved → withdrawn`, `draft → in_review`, `in_review → approved`, `in_review → rejected`, `rejected → draft`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `Claim`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/claims`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `statement` | `text` | required |

| `scope_description` | `text` | required |

| `evidence_refs` | `refs` | required |

| `method_refs` | `refs` | required |

| `counterevidence_refs` | `refs` | required |

| `uncertainty` | `text` | required |

| `limitations` | `text` | required |



Allowed transitions: `assessed → retracted`, `assessed → superseded`, `draft → submitted`, `submitted → assessed`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

## Kintsugi assembly and Koali integration

Zotero for bibliography, Etherpad/HedgeDoc for coauthoring, and external preregistration or repositories through reviewed connectors. Kompendio owns the curated reference stack; references are pinned rather than copied as competing canonical assessments.

## Artifact and provenance lifecycle

Question, protocol, preregistration snapshot, ethics decision reference, literature references, deviations, analysis and claim bundles, including null or inconclusive findings.

The capture workflow records the staged digest, rights, local revision and requested Stockage operation. It awaits the canonical receipt before advertising a durable artifact. Any semantic graph is authored by the qualified owner and profile, not by a Studio CRUD route.

## Failure modes and recovery

Approval expires while preparing a study: block start and request renewal. Reviewer rejects method: return a new draft, preserve rejection. A cited source becomes unavailable: show missing evidence and coverage; do not infer falsehood. Conflicting study edits: reject stale revision and show diff.

## Qualification

### QC-01-01 — Confirmatory design

Given: Submit a confirmatory result with a changed protocol after data collection.

Expected: The original pinned protocol remains; the new analysis is labelled post hoc and no preregistration is backdated.

### QC-01-02 — Ethics gate

Given: Attempt to start an applicable study using an expired ethics decision.

Expected: Start is rejected with POLICY_DENIED or APPROVAL_REQUIRED; no run is created.

### QC-01-03 — Null finding

Given: Submit a null claim with an uncertainty interval and competing evidence.

Expected: It remains discoverable to authorized users and review records do not convert it to a positive finding.
