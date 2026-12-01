# 07 — Kintsugi assembly methodology

Kintsugi is the method of assembling multiple open-source technologies and/or corpora into a coherent environment. It is not a service, product, module or independent repository. Katalyse keeps assembly manifests, adapters and conformance tests in its own repository. The original Keen Konnect integration specification supplies the five integration contracts; these remain applicable to every admitted assembly.

## Five mandatory contracts

| Contract | Required behavior | Evidence |
|---|---|---|
| Identity & Access | Verified identity, scoped workload, roles/permissions mapped without widening | Negative role tests, revocation test, session isolation |
| Canonical IDs | Stable owner mapping, explicit field ownership, no dual truth | Round trip identity, conflict and revision tests |
| Events | Attributed, correlated change records; commit before committed event | Duplicate, replay, failure and outbox tests |
| Artifact | Capture important outputs through Stockage; logical/byte identity separate | Exact artifact receipt, missing data and format test |
| Portability | Export manifest, dependencies, rights, versions and usable import path | Clean environment reconstruction and denied export test |

Annex isolated open-source services when feasible; mimic a pattern natively when integration would introduce unacceptable dual truth, licensing, fragmentation or operational risk. External reference remains an option when the contracts cannot be met. Embedding a UI is not integration by itself.

## Assembly lifecycle

Candidate → assessed → approved for controlled test → qualified for a stated profile → admitted → suspended → retired. Promotion requires owner-approved version/digest, license and redistribution assessment, threat model, resource bounds, data path, identity mapping, artifact capture, export and recovery evidence. Retiring a version does not invalidate historical artifacts; reconstruction reports availability and substitute/loss conditions. Upgrade creates a new manifest revision and requalification; never substitute a floating tag silently.

Each assembly manifest names maintainers, source repository, distribution/license evidence, pinned image/package digest, interface/adapter versions, field authority, capabilities, limits, network destinations, supported profiles, required secrets by reference, artifact formats, failure and recovery behavior and qualification evidence. No credentials in Git or the manifest. Supply-chain review includes dependencies, SBOM, signatures when available, vulnerabilities, provenance, legal terms and compatibility of combined distribution. License identifiers alone do not prove redistribution permission. Explicit credit appears in About, exports and source notices as required.

## Toolchain profiles (candidate catalog, not admitted packages)

| Lane | Primary candidate | Alternatives / boundaries |
|---|---|---|
| Notebooks | JupyterLab/JupyterHub | R/Python/Julia environments pinned separately |
| Statistical computation | R/Python/SciPy | Julia; no unsandboxed arbitrary execution |
| Scientific workflow | Nextflow | Galaxy; owner scheduler receipts |
| Mechanical design | FreeCAD | OpenSCAD; export integration not CAD rewrite |
| EDA | KiCad | Native project and exchange formats |
| Simulation | OpenFOAM | Elmer, CalculiX; verify solver assumptions |
| Visualization | ParaView | Admitted viewer and safe formats |
| Lab notebook | eLabFTW | openBIS; field ownership required |
| BOM / inventory | InvenTree | Part-DB opt-in after license review |
| GIS | QGIS | GRASS GIS; CRS and rights preserved |
| Bibliography | Zotero | Export/citation adapter |
| Data repository | Dataverse | InvenioRDM; publication explicit |
| Journal publication | Open Journal Systems | External owner retains editorial workflow |
| Forge | Gitea | Forgejo; source revision pins |
| Collaborative documents | Etherpad | HedgeDoc; capture snapshots to Stockage |
| Search | PostgreSQL FTS | OpenSearch optional projection, not authority |
| Physical object substrate | Stockage-selected S3-compatible service | SeaweedFS, Ceph, MinIO candidates; Katalyse does not own durable repository |

## Execution boundary

Adapter preflight resolves scope, policy decision, exact version, resources, input refs and network permissions. Native owner receives a bounded operation and returns accepted/running/final state or receipt. Worker stages output in private scratch; verifies size, format, hash and rights; submits capture to Stockage; reconciles owner receipt. Cleanup occurs after successful capture or approved retention timeout; untrusted output stays quarantined until safe. Cancellation is requested, then confirmed; unknown outcomes require owner reconciliation. No blind retry of physical or non-idempotent effects.

## Assembly selection rule

Admit the smallest sufficient set per profile. Hosted and institutional deployments use the same domain contracts but can choose different qualified providers. Avoid integrating tools merely because they exist. Every assembly must improve a real workflow or reduce a verified implementation cost while preserving user experience and owner autonomy.
