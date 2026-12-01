# 19 — Architecture decision records

These are product-local target decisions proposed for adoption, not evidence of upstream agreement or Git changes. Supersede a decision by a new ADR with rationale; do not rewrite adopted history. The greenfield policy removes old implementation obligations, not future responsibility for real data.

| ADR | Decision | Rationale / consequence |
|---|---|---|
| KAT-001 | Keep Keen Konnect in Konnaxion | Preserve native administration, EkoH, messaging and Worlds; no extraction. |
| KAT-002 | One Katalyse extension repository | Rich specialized workbench; avoid three redundant products and eight service repos. |
| KAT-003 | Kintsugi is a method, not runtime | Assemblies live with consuming product; no independent Kintsugi repo. |
| KAT-004 | Greenfield | No old artifacts, legacy migrations/routes or compatibility shims; preserve useful knowledge. |
| KAT-005 | Authority stays with object owner | Katalyse owns specialized records; project, reference and custody remain with Keen Konnect. |
| KAT-006 | Modular application | Begin with cohesive app and workers; isolate execution, do not fragment CRUD. |
| KAT-007 | Kristal via Stockage/owner contracts | Do not duplicate logical identity, provenance or release authority. |
| KAT-008 | Konfid/kOA policy enforcement | Fail closed; bridge requires owner adoption, no local production policy substitute. |
| KAT-009 | Corpus rights first | Source-specific admission, platform registry remains Kompendio; no proprietary mirror. |
| KAT-010 | Native vs IK contracts separate | Use IK only for owner-approved cross-boundary interactions. |
| KAT-011 | Independent evidence and review | Build, verification, review, recognition and publication remain distinct. |
| KAT-012 | Capability and dependency separately observed | Evidence and context over scalar rankings; no universal ladder. |
| KAT-013 | Hybrid and composable deployment | Capsule/Spaces integrate by contracts without owning product business state. |
| KAT-014 | Multilingual by representation | Adopt shared kOA policy; six-language initial UI target subject to qualification. |
| KAT-015 | Owner-assigned booking authority | Never dual scheduler truth; physical access separately authorized. |
| KAT-016 | Document completed target, not fabricated readiness | Release proof requires actual qualified code and owners. |

## Alternatives rejected or deferred

Extract Keen Konnect into a standalone repo: rejected for current target because it duplicates or fragments high-level articulation. Separate science, engineering and resource-exchange products: deferred until demonstrated independently deployable business need. Dedicated Kintsugi runtime: rejected because it misrepresents the cross-ecosystem method. Global scientific corpus mirror: rejected because rights, scope, provenance and ownership vary. Microservice per Studio: deferred until measurable independent operational need. Universal scientific reputation or capability score: rejected because evidence, contexts and dimensions differ.
