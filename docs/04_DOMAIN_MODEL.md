# 04 — Domain model and lifecycle

All native mutable aggregate roots have opaque UUID, scope, created_at/by, updated_at/by, revision (positive integer), status and retention class. References to external objects include owner, kind, identifier, revision or explicit live-reference semantics, and scope; no foreign database keys across owners. All times are UTC instants with source timezone when relevant. Quantities retain unit, precision and uncertainty; never infer absent values as zero.

## Native aggregate catalog

| Aggregate | Required business fields | Ownership / constraints |
|---|---|---|
| Workspace | project_ref, context_ref, enabled_studios, preferences | Unique per project and scope; project lifecycle stays external |
| Study | workspace, question, objective, method rationale, study type, ethics_ref if needed | A question can have several independent hypotheses and designs |
| Hypothesis | study, statement, falsification criteria, prior evidence_refs | Versioned statement; no truth flag based on review alone |
| Protocol | study/design, steps, required resources, controls, acceptance criteria, safety constraints | Approved revision pinned before run; amendment creates revision |
| Experiment | protocol_revision, operator, planned/actual window, resource_refs | Immutable executed input binding; deviations attached |
| Observation | experiment, timestamp, measured property, value/unit, uncertainty, instrument/calibration ref, source | Append correction instead of silent replacement |
| EngineeringDesign | workspace, purpose, design_ref, requirement_baseline, configuration | External CAD native identity remains with tool |
| Requirement | design, statement, rationale, acceptance criterion, priority, verification method | Trace to evidence and verification cases |
| VerificationCase | requirement_refs, method, conditions, result, evidence_refs | Pass/fail/inconclusive/not-run; review independent |
| FabricationPlan | design_revision, BOM_ref, operations, resources, checks | Pinned bill of materials; substitutions require deviation |
| BuildRun | plan_revision, operator, material lots, process records, inspection, disposition | As-built distinct from as-designed |
| AnalysisPlan | question/design/experiment refs, input set, code/env refs, parameters, metric definitions | No unpinned floating input for reproducibility claim |
| ExecutionRun | plan_revision, assembly_version, attempt, resource budget, inputs, output capture refs | External scheduler may own execution; local record correlates receipt |
| Claim | statement, scope, evidence_refs, method_refs, uncertainty, limitations | Claims not automatically validated by build or reputation |
| Review | subject_revision, reviewer, conflict declaration, criteria, findings, recommendation | Independent actor when required; preserve dissent |
| ReplicationAttempt | original_release_ref, method relationship, independent context, comparison plan, outcome | Exact replay vs independent replication vs adaptation distinguished |
| ResourceOffer | custodian_ref, type, capability, location/remote, access conditions, owner_schedule_ref | No unauthorized inventory copy; owner schedule authoritative |
| AccessRequest | offer_ref, project_ref, purpose, requested interval, constraints, decision_ref | Approval, reservation and physical execution distinct |
| CooperationAgreementRef | parties, signed agreement_ref, terms/version, validity, authorized scopes | Legal source external; local record does not create rights |
| CorpusBinding | source_platform_ref, source_revision, license evidence, retrieval recipe, rights profile | No source authority takeover |
| CaptureIntent | local_subject_revision, staged_output_ref, rights, digest, idempotency | Stockage receipt binds final canonical artifact |
| ReproducibilityManifest | work_revision, input/method/tool/outputs/review refs, rights, omissions | Product-local manifest; not Kristal native schema |
| CapabilityObservation | subject, function, dimension, evidence, context, assessor, date, uncertainty | No scalar global ranking |
| DependencyObservation | subject, function, dependency type, provider, substitutability evidence, date | Independent from capacity observations |

## Lifecycle transitions

| Aggregate | Allowed lifecycle | Guard |
|---|---|---|
| Workspace | active → suspended → active; active/suspended → closed | Owner project context; close retains work under retention rules |
| Study/design | draft → active → completed; active → paused → active; nonterminal → withdrawn | Active baseline and applicable approvals; completed does not imply correct |
| Protocol | draft → in_review → approved or rejected; approved → superseded/withdrawn | Reviewer role, exact revision; amendments form new revision |
| Experiment/build | planned → ready → running → completed/failed/aborted; ready → cancelled | Pinned inputs, operator/lease, safety and resource preflight |
| ExecutionRun | queued → admitted → running → succeeded/failed/cancelled; any active → uncertain → reconciled final | Owner final receipt; succeeded compute not necessarily captured outputs |
| CaptureIntent | staged → submitted → committed/rejected; submitted → uncertain → reconciled | Verify digest and owner receipt, no fake local final |
| Claim | draft → submitted → assessed → superseded/retracted | Findings and competing claims remain accessible if permitted |
| Review | invited → accepted → submitted → finalized; invited/accepted → declined/withdrawn | Conflict disclosure, no self-approval where independent review required |
| Replication | planned → in_progress → reported → reviewed | Comparison criteria pinned before interpretation; negative outcomes preserved |
| AccessRequest | requested → assessed → approved/denied → reserved → active → ended; reserved → cancelled/expired | Custodian/owner receipt, no double reservation, policy recheck |
| Manifest | draft → sealed → submitted → published/denied; published → superseded/retracted | Stockage release receipt; revocation cannot erase scientific history |

Only legal transitions accepted. Repeated identical commands are idempotent; stale revisions return conflict. Immutable facts can have correction links, never destructive update. Status fields are independent: compute, capture, validation, publication, recognition, access and activation must not be compressed into a single “done”.

## Relationship and indexing rules

Workspace 1:N studies/designs/plans; protocol revision 1:N experiments; experiment 1:N observations; analysis plan 1:N execution runs; design N:M requirements and verification cases; claim N:M evidence; release 1:N review and replication references. Scoped foreign keys constrain local relations. Unique constraints cover `(scope, project_ref)`, `(scope, issuer, external_id, kind)`, idempotency keys per actor/command, and revision per aggregate. Use pagination indexes on scope/status/time/id; full-text and vector projections are derived and authorization-filtered. Audit logs contain identifiers and reason codes, not raw restricted measurement or specimen content. Delete/retention semantics follow [security](12_SECURITY.md).


## 2.0 expanded aggregate catalog

The [native domain catalog](technical-reference/domain-catalog.json) and [studio specifications](studios/README.md) supersede abbreviated field/route/lifecycle lists above where they differ. The earlier table remains a conceptual map. Local schema fields are not upstream object definitions; the business owner and qualified interface govern every referenced object. Approved facts are immutable; a correction or successor records its relationship. The catalog is an implementable target for metadata, not a replacement for CAD, laboratory, source or compute-native storage.
