# Fabrication Studio — complete target behavior

## Purpose and scope

Transform an approved design into an as-built configuration with traceable materials, operations, substitutions and inspection. Physical work remains under local operator and machine safety authority.

## Roles and authority

Planner creates process plan; inventory custodian owns material stock; fabricator performs operations; inspector verifies; authorized change approver accepts substitutions and dispositions.

## End-to-end user journey

Pin engineering design and BOM; select material lots and fabrication route; confirm equipment and operator authorization; perform work steps; record actual materials and process values; inspect against criteria; record rework or scrap; assemble an as-built pack and compare with as-designed baseline.

## Interface specification

BOM view with native item identifiers, revision and quantity units. Routing board with dependencies, work instructions, equipment and work-order references. Build traveler records actual lots, operator and evidence. Inspection view separates rework, accepted deviation and rejected part; no completed build badge without disposition.

## Functional services and business invariants

1. BOM, instructions and tolerances are version-pinned; a floating procurement link is insufficient for reproducibility.

2. Inventory reservations and stock movements stay with inventory owner; Katalyse correlates receipts and cannot independently decrement the same stock.

3. Substitution records equivalence evidence and authorized change decision before acceptance; as-built differs from as-designed.

4. Work instructions with dangerous operations require local safety review; generic Katalyse automation cannot bypass a machine interlock.

5. Inspections bind to as-built lot and criteria; failed or inconclusive inspections cannot be relabelled pass by completing a task.

6. Rework creates a new operation record and disposition; preserve rejected lots and cost/quantity context.

## Native objects, lifecycle and API

All routes are workspace-scoped. The [OpenAPI document](../technical-reference/openapi.json) and [domain catalog](../technical-reference/domain-catalog.json) govern exact shape. All create/transition requests are authorized server-side, revision-guarded and logged; this document does not define a foreign wire protocol.

### `FabricationPlan`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/fabrication-plans`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `design_ref` | `ref` | required |

| `bom_ref` | `ref` | required |

| `operations` | `texts` | required |

| `resource_refs` | `refs` | required |

| `checks` | `texts` | required |



Allowed transitions: `approved → superseded`, `draft → in_review`, `in_review → approved`, `in_review → rejected`, `rejected → draft`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `BuildRun`

Initial state: `planned`. Collection: `GET/POST /workspaces/{workspace_id}/builds`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `plan_id` | `uuid` | required |

| `plan_revision` | `int` | required |

| `operator_ref` | `ref` | required |

| `material_refs` | `refs` | required |

| `process_records` | `refs` | server/guarded transition |

| `inspection_refs` | `refs` | server/guarded transition |



Allowed transitions: `planned → cancelled`, `planned → ready`, `ready → cancelled`, `ready → running`, `running → aborted`, `running → completed`, `running → failed`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `Inspection`

Initial state: `recorded`. Collection: `GET/POST /workspaces/{workspace_id}/inspections`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `build_id` | `uuid` | required |

| `criterion` | `text` | required |

| `actual` | `text` | required |

| `result` | `enum(pass,fail,inconclusive)` | required |

| `evidence_refs` | `refs` | required |



Allowed transitions: `recorded → reviewed`, `reviewed → superseded`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `Substitution`

Initial state: `proposed`. Collection: `GET/POST /workspaces/{workspace_id}/substitutions`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `build_id` | `uuid` | required |

| `original_ref` | `ref` | required |

| `replacement_ref` | `ref` | required |

| `rationale` | `text` | required |

| `evidence_refs` | `refs` | required |



Allowed transitions: `approved → applied`, `proposed → approved`, `proposed → rejected`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

## Kintsugi assembly and Koali integration

InvenTree as candidate BOM/inventory owner, Part-DB optional; CAD/CAM tools supply exports; firmware/recipes stored by forge; physical equipment adapters only for approved capabilities.

## Artifact and provenance lifecycle

Pinned BOM, material lot references, process route, operator evidence, inspection findings, as-built configuration and release manifest.

The capture workflow records the staged digest, rights, local revision and requested Stockage operation. It awaits the canonical receipt before advertising a durable artifact. Any semantic graph is authored by the qualified owner and profile, not by a Studio CRUD route.

## Failure modes and recovery

Inventory reservation times out: state is uncertain until owner lookup. Material shortage: block ready or record authorized substitution. Inspection failure: quarantine affected lot and document rework or rejection.

## Qualification

### QC-04-01 — Material substitution

Given: Try to accept an unapproved substitute.

Expected: As-built release is blocked until approved or explicitly rejected.

### QC-04-02 — Duplicate inventory effect

Given: Retry after a reservation timeout.

Expected: Exactly one reservation or explicit reconciliation; no second stock decrement.

### QC-04-03 — Failed inspection

Given: Finish an operation with failed inspection.

Expected: Build disposition is not accepted; rework or rejection is visible.
