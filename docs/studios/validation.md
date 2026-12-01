# Validation Studio — complete target behavior

## Purpose and scope

Manage independent methodological review, technical verification, replication, dispute and publication readiness. Recognition is not truth; review is not a replacement for evidence.

## Roles and authority

Submitter proposes claim; review coordinator appoints qualified reviewer using disclosed contextual expertise; reviewer declares conflicts; publication authority decides release; independent replication team chooses its own method. EkoH scores are advisory only.

## End-to-end user journey

Select immutable claim/release; choose review criteria and independence rules; invite reviewers; record conflicts, findings and dissent; request revision or report inconclusive; design independent replication with comparison criteria; publish or retract through owner-authorized pipeline; preserve prior evidence and visibility policy.

## Interface specification

Review queue with subject revision, reviewer roles, conflict flag and due state. Evidence viewer provides permitted source access and unavailable evidence markers. Replication comparison displays original method, exact replay vs independent replication vs adaptation, comparison rule, uncertainty and outcome. Publication panel shows separate review, recognition, capture and release states.

## Functional services and business invariants

1. Reviewer cannot independently approve own work when policy requires independence; conflicts are recorded and handled before assessment.

2. Reviews bind to immutable subject revision and explicit criteria. Dissent and negative findings remain visible to permitted audience.

3. Exact replay tests repeatability of a computation; independent replication tests a claim in a separate context; adaptation changes conditions. Do not conflate them.

4. Publication requires separate authority and rights; build/validation/recognition are independent status dimensions.

5. Corrections and retractions create explicit linked records; no silent erasure or replacement of released history.

6. Smart Vote may offer plural advisory readings, not peer-review verdict or scientific truth.

## Native objects, lifecycle and API

All routes are workspace-scoped. The [OpenAPI document](../technical-reference/openapi.json) and [domain catalog](../technical-reference/domain-catalog.json) govern exact shape. All create/transition requests are authorized server-side, revision-guarded and logged; this document does not define a foreign wire protocol.

### `Review`

Initial state: `invited`. Collection: `GET/POST /workspaces/{workspace_id}/reviews`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `subject_ref` | `ref` | required |

| `reviewer_ref` | `ref` | required |

| `conflict_declaration` | `text` | required |

| `criteria` | `texts` | required |

| `findings` | `text` | server/guarded transition |

| `recommendation` | `enum(accept,revise,reject,inconclusive)` | server/guarded transition |



Allowed transitions: `accepted → submitted`, `accepted → withdrawn`, `invited → accepted`, `invited → declined`, `submitted → finalized`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `ReplicationAttempt`

Initial state: `planned`. Collection: `GET/POST /workspaces/{workspace_id}/replications`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `original_release_ref` | `ref` | required |

| `method_relation` | `enum(exact_replay,independent,adaptation)` | required |

| `context_description` | `text` | required |

| `comparison_plan` | `text` | required |

| `outcome` | `text` | server/guarded transition |

| `evidence_refs` | `refs` | server/guarded transition |



Allowed transitions: `in_progress → reported`, `planned → in_progress`, `reported → reviewed`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `ReproducibilityManifest`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/manifests`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `work_ref` | `ref` | required |

| `input_refs` | `refs` | required |

| `method_refs` | `refs` | required |

| `tool_refs` | `refs` | required |

| `output_refs` | `refs` | required |

| `review_refs` | `refs` | server/guarded transition |

| `rights` | `text` | required |

| `omissions` | `texts` | required |



Allowed transitions: `draft → sealed`, `published → retracted`, `published → superseded`, `sealed → submitted`, `submitted → denied`, `submitted → published`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `Dispute`

Initial state: `open`. Collection: `GET/POST /workspaces/{workspace_id}/disputes`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `subject_ref` | `ref` | required |

| `reason` | `text` | required |

| `counterevidence_refs` | `refs` | required |

| `disposition` | `text` | server/guarded transition |



Allowed transitions: `in_review → inconclusive`, `in_review → resolved`, `open → in_review`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

## Kintsugi assembly and Koali integration

Open Journal Systems and external repositories candidates for publication; DOI registration through authorized provider, not generated by Katalyse. Kristal preserves distinction between epistemic and build provenance.

## Artifact and provenance lifecycle

Review rubric, disclosures, findings, dissent, replication plan/result, recognition record, publication/retraction receipt.

The capture workflow records the staged digest, rights, local revision and requested Stockage operation. It awaits the canonical receipt before advertising a durable artifact. Any semantic graph is authored by the qualified owner and profile, not by a Studio CRUD route.

## Failure modes and recovery

Reviewer withdraws or conflicts: reassign without erasing prior findings. Evidence access revoked: suspend review if necessary and label gap. Publication receipt uncertain: reconcile without issuing a second DOI or release.

## Qualification

### QC-06-01 — Self approval

Given: Submit review of own claim under independent-review policy.

Expected: Approval denied; conflict and reason retained.

### QC-06-02 — Inconclusive replication

Given: Report replication outside declared tolerance with insufficient evidence.

Expected: Result remains inconclusive or failed according to criteria, never auto-confirmed.

### QC-06-03 — Retraction

Given: Retract a previously published claim.

Expected: Publication state changes through owner receipt; original permitted evidence remains linked.
