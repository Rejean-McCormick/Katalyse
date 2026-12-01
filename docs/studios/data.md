# Data Studio — complete target behavior

## Purpose and scope

Provide isolated analytical execution and reproducible computational workflows. The scheduler owns execution facts; Katalyse owns the scientific plan and local correlation record.

## Roles and authority

Analyst declares inputs and code; compute operator sets quotas and runtime; data steward approves source access; reviewer verifies derivations and output rights. Users cannot grant themselves elevated worker credentials.

## End-to-end user journey

Select permitted inputs from Stockage or source custodian; pin data and method; choose admitted assembly/environment; declare parameters, random seeds and resource budget; queue isolated run; capture logs and outputs; reconcile owner receipt; compare results and submit derivation for Kristal-compatible preservation.

## Interface specification

Notebook editor opens qualified tool session; show assembly version, input bindings and persistence status. Run queue shows attempt, progress, quota, cancellation and uncertainty. Results panel shows output digest, capture state, logs with redaction, reproducibility class and environment diff. Compare runs by inputs, code, configuration and metrics, not filename.

## Functional services and business invariants

1. Exact-input rule includes code, dependencies, schemas, data snapshots, seeds, relevant locale and external dependencies; mutable network data prevents strong deterministic claims.

2. Default worker has no host credentials, no cross-tenant mounts and denied egress except declared allowlist; input read-only and output staging isolated.

3. Successful compute and durable capture are distinct; only verified receipt proves committed output.

4. Retry creates a distinct attempt and cannot replay external effects without reconciliation.

5. Reproducibility claim states byte/logical/best-effort/non-deterministic profile; comparison tolerance must be declared before interpreting outputs.

6. Interactive notebook state is not a release until ordered execution and declared environment are recorded; secret values never included in manifests.

## Native objects, lifecycle and API

All routes are workspace-scoped. The [OpenAPI document](../technical-reference/openapi.json) and [domain catalog](../technical-reference/domain-catalog.json) govern exact shape. All create/transition requests are authorized server-side, revision-guarded and logged; this document does not define a foreign wire protocol.

### `AnalysisPlan`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/analysis-plans`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `question_ref` | `ref` | required |

| `input_refs` | `refs` | required |

| `code_ref` | `ref` | required |

| `environment_ref` | `ref` | required |

| `parameters` | `object` | required |

| `metric_definitions` | `texts` | required |

| `reproducibility` | `enum(logical,byte,best_effort,non_deterministic)` | required |

| `seed` | `int` | optional |



Allowed transitions: `approved → superseded`, `draft → in_review`, `in_review → approved`, `in_review → rejected`, `rejected → draft`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `ExecutionRun`

Initial state: `queued`. Collection: `GET/POST /workspaces/{workspace_id}/runs`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `plan_id` | `uuid` | required |

| `plan_revision` | `int` | required |

| `assembly_ref` | `ref` | required |

| `attempt` | `int` | server/guarded transition |

| `cpu_seconds` | `int` | required |

| `memory_bytes` | `int` | required |

| `output_refs` | `refs` | server/guarded transition |

| `runner_receipt` | `ref` | server/guarded transition |



Allowed transitions: `admitted → running`, `admitted → uncertain`, `queued → admitted`, `queued → cancelled`, `running → cancelled`, `running → failed`, `running → succeeded`, `running → uncertain`, `uncertain → cancelled`, `uncertain → failed`, `uncertain → succeeded`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `RunComparison`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/run-comparisons`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `run_refs` | `refs` | required |

| `comparison_method` | `text` | required |

| `tolerance` | `text` | required |

| `findings` | `text` | required |



Allowed transitions: `draft → reported`, `reported → reviewed`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

## Kintsugi assembly and Koali integration

JupyterHub/JupyterLab, Python/R/Julia, Galaxy or Nextflow candidates; Gitea/Forgejo pins code; OpenSearch indexes authorized metadata. Container image digest and runner profile are qualification inputs.

## Artifact and provenance lifecycle

Analysis plan, environment lock, scheduler receipt, code/input commitments, parameters, output artifacts, resource use, limitations and derivation graph.

The capture workflow records the staged digest, rights, local revision and requested Stockage operation. It awaits the canonical receipt before advertising a durable artifact. Any semantic graph is authored by the qualified owner and profile, not by a Studio CRUD route.

## Failure modes and recovery

Worker dies: mark uncertain, reconcile scheduler, then retry if safe. Quota exceeded: report resource limit without claiming scientific failure. Output capture fails: retain quarantine staging within retention and retry capture only. Revoked source permission: stop new reads and prevent unauthorized output exposure.

## Qualification

### QC-05-01 — Undeclared network dependency

Given: Attempt strong reproducibility with a mutable unpinned network input.

Expected: Strong claim rejected; explicit weaker profile or pinned input required.

### QC-05-02 — Worker isolation

Given: Try cross-tenant read from worker.

Expected: Denied, no content exposed, minimized audit event.

### QC-05-03 — Capture failure

Given: Complete compute while Stockage is unavailable.

Expected: Compute succeeds but capture remains pending; no published manifest or ready claim.
