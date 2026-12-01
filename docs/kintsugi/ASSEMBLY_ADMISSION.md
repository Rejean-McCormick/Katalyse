# Kintsugi assembly admission and lifecycle

Kintsugi is the ecosystem-wide practice of assembling technologies and corpora under explicit contracts. It is not a runtime product or a new repository. The supplied v1 specification defines annex vs mimic, one coherent experience, no dual truth, reproducible release and hybrid operation. The completed target uses a manifest and reviewed admission decision per assembly. No third-party version/license is declared approved by this document; pinning and qualification are release prerequisites.

## Selection rule

Start from required capability and owner boundary. Compare native implementation cost, supported interfaces, identity and access, artifact export, portability, license obligations, operations, isolation, update policy, data formats, failure behavior and accessibility. Use reference-only when no execution is needed. Connector when owner retains runtime and contract. Annex when an isolated open-source service provides useful mature capability. Embed only if browser sandbox and policy are satisfied. Mimic the pattern natively when annex creates dual truth, unsuitable UX or unacceptable license/security burden. A candidate's popularity is not admission evidence.

## Candidate assemblies by capability

| Capability | Initial candidate(s) | Authority to preserve | First integration proof |
|---|---|---|---|
| BOM/inventory | InvenTree; optional Part-DB | inventory owner, stock transaction | reserve/export pinned BOM; retry cannot double-decrement |
| Search | OpenSearch | owner source permissions; derived index only | denied query reveals no counts/snippets; rebuild from permitted source |
| Collaborative notes | Etherpad; optional HedgeDoc | tool document and Stockage snapshot | SSO, edit conflict, exact captured revision |
| Storage | SeaweedFS; optional Ceph/MinIO | Stockage custody and Kristal logical ref | large upload, digest, access revocation, restore |
| Forge | Gitea; optional Forgejo | code owner | pin commit, restricted repository, release capture |
| CAD/EDA | FreeCAD, OpenSCAD, KiCad | native design owner | export with units, topology and source version |
| Compute | JupyterHub/JupyterLab, R/Python/Julia | execution owner and environment | isolated run, resource budget, reproducibility class |
| Workflow | Galaxy/Nextflow | execution engine | pinned plan, cancel, owner receipt and output capture |
| Simulation | OpenFOAM, Elmer, CalculiX | solver and configuration | nonconvergence never becomes verification pass |
| Visualization | ParaView, QGIS, GRASS GIS | source model/data, projection only | unit/coordinate handling and exact export source |
| Lab | eLabFTW/openBIS | ELN/LIMS or sample custodian | access, custody, calibration/deviation trace |
| Bibliography | Zotero | citation/source records | export citation with exact source ref, avoid duplicate assessment |
| Repository | Dataverse/InvenioRDM | dataset/publication owner | restricted export, PID receipt, embargo |
| Journal | Open Journal Systems | editorial and publication authority | submission/revision, receipt, retraction link |

Candidate rows are design proposals, not online verification or package selection. InvenTree/OpenSearch/Etherpad/SeaweedFS/Gitea are the supplied builder v1 defaults; specialized rows are proposed extensions. Actual deployment can select alternatives after review. Do not annex a second system with write authority over the same objects.

## Five mandatory contracts

1. Identity and access: OIDC/workload credentials where supported, role mapping, scoped resource grants, session expiry and revocation; no shared administrator credential. Verify tool enforces access on its own routes.
2. Canonical IDs: mapping `(owner, scope, native id, kind)` to consumer reference; immutable revisions and explicit live references. No copy of authoritative object with independent edits.
3. Events: source event or export receipt with exact subject, revision, timestamp, operation correlation and deduplication. No inferred completion from UI event.
4. Artifacts: typed output selection, staged digest, format, source commitment, provenance, rights, owner capture receipt. Loss and omissions explicit. Build state separate from durable capture.
5. Portability: documented export/import with manifest, formats and schema versions, dependencies, license/attribution, rights and verification. Test offline/other permitted deployment; unavailable source stays a dependency, not fabricated content.

## Manifest and promotion

Use the native assembly schema in `../contracts/assembly-manifest.schema.json` as baseline. Each candidate starts disabled. Review exact upstream release/image digest, license text and distribution obligations, CVE assessment, dependency lock, data ownership, user/workload identity flow, egress, storage, resource limits, supported operations, health and version compatibility. Pin all components in the deployment profile, record adoption decision and bilateral test evidence. Promote only after conformance; suspend on revoked permission or material security finding. Updating an assembly creates a new reviewed manifest and does not change old run bindings. Rollback reactivates an admitted version without rewriting history. Untrusted plugin input cannot execute in the host process.

## Failure and operational contract

Distinguish unsupported capability, disabled profile, unreachable owner, timeout/uncertain effect, authorization denial, quota, schema mismatch, data loss, and security quarantine. Read-only queries may retry with bounded backoff. Effect retries require idempotency or verified owner reconciliation. No degraded allow on privileged effects. Circuit breakers scoped per owner; surface stale results with timestamp. Record correlation and minimized evidence, not secret payload. Service account scopes and secrets are rotated independently. Exit code alone is never validation.
