# Recursive knowledge transformation and return loop

**User-decided architecture — 2026-11-30.** Supersedes any previous recommendation to refactor, extract or replace Keen Konnect. The stable core is consumed, never reconstructed. Katalyse is an appendix, not a second coordination core. Greenfield applies to Katalyse alone.

## System target

Keen Konnect supplies an authorized project/context, intention, team references, resource access and Kompendio references. Katalyse explores, researches, designs, experiments, produces, analyzes, validates and synthesizes using any applicable Studios and Kintsugi assemblies. The path is iterative and need not visit all Studios. Each cycle yields a concise, structured, evidence-linked proposal addressed to the existing owners. A return can generate a new intention. Neither Katalyse nor C0 forces any core mutation.

| Destination | Candidate output | Authority gate |
|---|---|---|
| Konstruct | Progress, milestones, findings, options, recommended next actions | Project owner decides; Orgo remains owner of operational work where applicable. |
| Stockage | Deliverable and reproducibility dossier proposals, exact evidence references | Owner admits artifact and returns capture receipt; Kristal owns logical identity and provenance semantics. |
| Kompendio | Platform-level assessment, reference/chart/stack/pack enrichment proposals | Existing review/admission rules; no arbitrary corpus ingestion into Kompendio. |

A simplified projection must preserve meaningful uncertainty, counterevidence, limitations, applicability and source paths. It is not a canonical assertion, publication, approval, or action. Detailed work remains accessible only under its owner permissions. Missing evidence is not negative evidence. The same evidence may inform multiple destinations; the destination owner alone accepts or rejects its proposal. An acknowledged delivery is not acceptance; acceptance is not execution or scientific validation.

## Native implementation v0.3.0

The workbench implements local cycle intake, selected evidence, preparation, review, export and recursive successors. The existing workspace owner port resolves a project and context; the pinned workspace revision and reference digest bind the intention. In demo mode, these are synthetic references, not a mandate from live Konnaxion. Intentions are entered locally. Existing jobs, notes, corpora and native entities remain the working sources; cycles do not replace their authorities. Operators choose evidence explicitly, optionally generate a deterministic evidence-linked draft (counts, labels and bounded numerical job outputs, not scientific interpretations), author summaries and destination-specific proposals, and declare disclosure review. Evidence is resolved under scope and owner policy; note revisions, native aggregate revisions, immutable corpus references and completed job results are bound to a digest. Note changes invalidate export conservatively. Corpus and note export flags are required; external metadata jobs are excluded. Native evidence and jobs require local owner authorization; demo policy is not production authorization. No underlying source bytes are automatically included in the candidate. User-entered summaries may contain confidential information and must be reviewed separately.

State machine: `working -> prepared -> reviewed` or `prepared -> changes_requested -> prepared`. Reviewed candidates are immutable; a successor can reference the previous digest, without claiming external acceptance. Independent reviewer identity (different from author, reviewer role) and exact digest are required. Optimistic revision checks protect writes. Idempotency applies to intake; history is immutable. Return candidate export rechecks selected evidence and permissions. The candidate is always `not_dispatched`, `owner_acceptance=false`, `canonical_artifact=false`. Scientific validation is not implied by review. No external delivery, remote acceptance or automatic feedback is implemented. Local review is a disclosure and projection gate only.

### Runtime API

Base `/api/workbench/v1/workspaces/{wid}/cycles`: GET list, POST intake (Idempotency-Key). GET `/{id}`, POST `/{id}/draft` (read-only draft computation), POST `/{id}/prepare` and `/{id}/review` (If-Match quoted revision), GET `/{id}/return-package`, GET `/{id}/history`. Live OpenAPI exposes typed requests. Workbench navigation: Knowledge loop. All methods require authenticated context. There is no transport retry or receipt endpoint pretending to be an owner. A future adopted dispatch must use exact owner contract, scope, idempotency and digest, with independent receipt verification and reconciliation. A denied or ambiguous effect cannot advance owner state. Feedback must bind verified owner receipts before representing a new owner-driven cycle. The local successor is a human-entered next intention only.

## Upstream interface evidence and adoption

Supplied `Konnaxion_Code_snapshot(8).zip`: `backend/konnaxion/keenkonnect/api_views.py` defines Project, ProjectResource, ProjectTask, ProjectMessage and other viewsets; `serializers.py` applies resource upload and URL constraints, project binding and school-related redaction. The ProjectTask viewset explicitly rejects school-project task writes (Orgo authority). Existing CRUD does not by itself establish an admitted Katalyse return protocol, identity federation, immutable receipt or Kompendio publication endpoint. Reuse observed interfaces where qualified; only add targeted missing owner interfaces if justified. Katalyse must not automatically POST to public-read or owner-only CRUD endpoints using local demo tokens. The owner must decide the exact contract and allowed projection audience.

## Qualification gates

Local tests verify scope denial, intake replay, no export before review, disclosure gate, author review rejection, stale revision rejection, reviewed candidate export, successor link and stale-evidence rejection. Production gates: exact upstream revision, owner identity and membership mapping, source rights and confidentiality, per-destination owner consent, partial failure and receipt reconciliation, tamper rejection, revoked-context denial and new intention linked to verified feedback. C0 records these dependencies and does not certify them.
