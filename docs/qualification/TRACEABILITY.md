# Expanded acceptance traceability

| Requirement | Case | Area | Expected behavior |
|---|---|---|---|
| KAT2-01-01 | QC-01-01 | research | The original pinned protocol remains; the new analysis is labelled post hoc and no preregistration is backdated. |
| KAT2-01-02 | QC-01-02 | research | Start is rejected with POLICY_DENIED or APPROVAL_REQUIRED; no run is created. |
| KAT2-01-03 | QC-01-03 | research | It remains discoverable to authorized users and review records do not convert it to a positive finding. |
| KAT2-02-01 | QC-02-01 | engineering | Old finding remains valid only for its pinned baseline; current verification is marked stale. |
| KAT2-02-02 | QC-02-02 | engineering | No engineering baseline is approved without explicit resolution; loss report is visible. |
| KAT2-02-03 | QC-02-03 | engineering | No automatic requirement pass; partial output is labelled diagnostic. |
| KAT2-03-01 | QC-03-01 | laboratory | Run cannot become ready; exact failing prerequisite is displayed. |
| KAT2-03-02 | QC-03-02 | laboratory | Original and correction remain linked, and downstream analyses pin the chosen revision. |
| KAT2-03-03 | QC-03-03 | laboratory | Uncertain status is explicit; reconcile before retry and do not fabricate measurements. |
| KAT2-04-01 | QC-04-01 | fabrication | As-built release is blocked until approved or explicitly rejected. |
| KAT2-04-02 | QC-04-02 | fabrication | Exactly one reservation or explicit reconciliation; no second stock decrement. |
| KAT2-04-03 | QC-04-03 | fabrication | Build disposition is not accepted; rework or rejection is visible. |
| KAT2-05-01 | QC-05-01 | data | Strong claim rejected; explicit weaker profile or pinned input required. |
| KAT2-05-02 | QC-05-02 | data | Denied, no content exposed, minimized audit event. |
| KAT2-05-03 | QC-05-03 | data | Compute succeeds but capture remains pending; no published manifest or ready claim. |
| KAT2-06-01 | QC-06-01 | validation | Approval denied; conflict and reason retained. |
| KAT2-06-02 | QC-06-02 | validation | Result remains inconclusive or failed according to criteria, never auto-confirmed. |
| KAT2-06-03 | QC-06-03 | validation | Publication state changes through owner receipt; original permitted evidence remains linked. |
| KAT2-07-01 | QC-07-01 | explorer | Two sources remain visible; the third is marked unavailable and coverage is partial. |
| KAT2-07-02 | QC-07-02 | explorer | No result, count, snippet or facet reveals it. |
| KAT2-07-03 | QC-07-03 | explorer | No merge or exactMatch; reviewer sees distinct namespaces and evidence. |
| KAT2-08-01 | QC-08-01 | exchange | Owner confirms at most one reservation; other receives conflict or alternate offer. |
| KAT2-08-02 | QC-08-02 | exchange | Current authorization fails, reservation alone cannot grant access. |
| KAT2-08-03 | QC-08-03 | exchange | Missingness shown, not zero; no aggregate rank or automatic causal claim. |
| KAT2-C-01 | QC-C-01 | cross-cutting | All workspace, event, search, capture, and owner references remain scope-bound; unauthorized records and counts undisclosed. |
| KAT2-C-02 | QC-C-02 | cross-cutting | 409 IDEMPOTENCY_CONFLICT; original record unchanged. |
| KAT2-C-03 | QC-C-03 | cross-cutting | One commit, one 409; diff/reload available; no lost update. |
| KAT2-C-04 | QC-C-04 | cross-cutting | New privileged effect denied; session/cache invalidated per adopted contract; no cross-owner rights inferred. |
| KAT2-C-05 | QC-C-05 | cross-cutting | Reject transition; no durable artifact advertised. |
| KAT2-C-06 | QC-C-06 | cross-cutting | Each context is independently verified; no automatic authority merge. |
| KAT2-C-07 | QC-C-07 | cross-cutting | Konnaxion/Katalyse cannot independently edit task status; link to owner. |
| KAT2-C-08 | QC-C-08 | cross-cutting | Logical identity unchanged when verified, new representation distinguished. |
| KAT2-C-09 | QC-C-09 | cross-cutting | Reject semantic authoring; explicit reviewable crosswalk only. |
| KAT2-C-10 | QC-C-10 | cross-cutting | No published/committed status until verified owner receipt. |
| KAT2-C-11 | QC-C-11 | cross-cutting | Fail closed; no permissive fallback. |
| KAT2-C-12 | QC-C-12 | cross-cutting | Integrity verified; coverage partial; no claimed complete reproducibility. |
| KAT2-C-13 | QC-C-13 | cross-cutting | Descriptor contains only safe presentation fields; privileged endpoint not exposed. |
| KAT2-C-14 | QC-C-14 | cross-cutting | Current policy verified; stale grants not restored; outbox replay deduplicated. |
| KAT2-C-15 | QC-C-15 | cross-cutting | Evidence retained; report contradicting hypothesis; no forced positive score. |
