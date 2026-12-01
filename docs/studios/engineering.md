# Engineering Studio — complete target behavior

## Purpose and scope

Maintain traceability from needs and requirements to configurations, simulations and verified designs across disciplines. CAD, CAE and EDA remain owner tools; Katalyse manages their project context, evidence and change lifecycle.

## Roles and authority

Systems lead baselines requirements; designers author models; configuration manager approves controlled revisions; independent verifier records evidence; safety authority approves high-risk use. Only tool owners can mutate native design files through a qualified adapter.

## End-to-end user journey

Create a design from project scope; capture requirements and interfaces; link a native CAD/EDA object; pin configuration and models; compare alternatives; execute a simulation through Data Studio; trace tests to requirements; issue a design revision; hand the pinned configuration to Fabrication Studio.

## Interface specification

Requirements matrix with requirement, rationale, priority, method, linked verification and gap filter. Model workspace shows owner, native version, previews and export formats; unknown units are flagged. Change panel shows impacted requirements, BOMs, runs and verification. Verification board displays pass/fail/inconclusive/not-run by exact baseline; export includes unresolved items.

## Functional services and business invariants

1. Every baseline identifies exact requirement revisions, interface assumptions and configuration references.

2. A requirement is not verified by the existence of a simulation file; a verification case records conditions, criteria, actual findings and evidence.

3. An engineering change identifies affected requirements and invalidates only relevant verification claims; previous releases remain immutable.

4. Native CAD/BIM/EDA identity and editing remain with their tools; imported previews are noncanonical projections.

5. Dimension/unit, coordinate reference, tolerances and material assumptions travel with exports; unsupported format conversions report loss.

6. Safety-critical or regulated design cannot be represented as certified by an internal review alone.

## Native objects, lifecycle and API

All routes are workspace-scoped. The [OpenAPI document](../technical-reference/openapi.json) and [domain catalog](../technical-reference/domain-catalog.json) govern exact shape. All create/transition requests are authorized server-side, revision-guarded and logged; this document does not define a foreign wire protocol.

### `EngineeringDesign`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/designs`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `purpose` | `text` | required |

| `design_ref` | `ref` | required |

| `requirement_baseline` | `refs` | required |

| `configuration` | `ref` | required |

| `interface_constraints` | `text` | required |



Allowed transitions: `active → completed`, `active → paused`, `active → withdrawn`, `draft → active`, `draft → withdrawn`, `paused → active`, `paused → withdrawn`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `Requirement`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/requirements`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `design_id` | `uuid` | required |

| `statement` | `text` | required |

| `rationale` | `text` | required |

| `acceptance_criterion` | `text` | required |

| `priority` | `enum(must,should,could)` | required |

| `verification_method` | `text` | required |



Allowed transitions: `approved → superseded`, `draft → in_review`, `in_review → approved`, `in_review → rejected`, `rejected → draft`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `VerificationCase`

Initial state: `planned`. Collection: `GET/POST /workspaces/{workspace_id}/verification-cases`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `design_id` | `uuid` | required |

| `requirement_refs` | `refs` | required |

| `method` | `text` | required |

| `conditions` | `text` | required |

| `result` | `enum(not_run,pass,fail,inconclusive)` | server/guarded transition |

| `evidence_refs` | `refs` | server/guarded transition |



Allowed transitions: `planned → running`, `reported → reviewed`, `running → aborted`, `running → reported`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

### `DesignChange`

Initial state: `draft`. Collection: `GET/POST /workspaces/{workspace_id}/design-changes`; detail and transition endpoints use the immutable local UUID.

| Field | Type | Create rule |

|---|---|---|

| `design_id` | `uuid` | required |

| `from_revision` | `int` | required |

| `proposed_change` | `text` | required |

| `impact_refs` | `refs` | required |

| `reason` | `text` | required |



Allowed transitions: `approved → applied`, `draft → in_review`, `in_review → approved`, `in_review → rejected`.

Each transition requires exact prior revision and state; sensitive transitions additionally require an owner decision, receipt or verified evidence as specified above. Local changes are proposals, not evidence of external success.

## Kintsugi assembly and Koali integration

FreeCAD, KiCad, OpenSCAD, OpenFOAM, CalculiX, Elmer and ParaView are candidates. Start with pinned export/import and headless or sandboxed execution where allowed; no universal format translator or native CAD rewrite.

## Artifact and provenance lifecycle

Requirement baseline, configuration, CAD exports with units and format, solver input/output, change decision and verification report.

The capture workflow records the staged digest, rights, local revision and requested Stockage operation. It awaits the canonical receipt before advertising a durable artifact. Any semantic graph is authored by the qualified owner and profile, not by a Studio CRUD route.

## Failure modes and recovery

A model export has lost units or assembly structure: quarantine and require explicit conversion review. Solver non-convergence: retain diagnostic result and refuse pass. An upstream baseline changes: mark dependent verification stale, not failed by default.

## Qualification

### QC-02-01 — Stale verification

Given: Apply a design change affecting a verified requirement.

Expected: Old finding remains valid only for its pinned baseline; current verification is marked stale.

### QC-02-02 — Conversion loss

Given: Import a model with unknown units.

Expected: No engineering baseline is approved without explicit resolution; loss report is visible.

### QC-02-03 — Failed solver

Given: Record a nonconverged computation.

Expected: No automatic requirement pass; partial output is labelled diagnostic.
