# 09 — Artifact custody, Kristal and reproducibility

Stockage is the Keen Konnect repository and custody authority. Katalyse produces specialized work, local execution metadata and capture intents; it does not maintain a second durable artifact repository. Kristal Framework supplies logical artifact/state, identity, commitment, provenance, materialization and composition contracts under adopted owner profiles. A file hash does not define logical identity. Katalyse uses admitted Kristal references rather than creating a competing canonical semantic model.

## Capture protocol (logical sequence, not upstream wire schema)

1. Bind local work revision, input refs, producing actor/tool, rights and expected capture target. Stage outputs in isolated scratch; scan, check type/size and calculate byte digest.
2. Resolve project access and policy obligations, then submit idempotent capture intent to Stockage by its adopted interface. Data can stream to an authorized staging path; no permanent public URLs or direct cross-owner DB writes.
3. Stockage verifies custody metadata and bytes. When logical Kristal semantics are required, use owner-supported artifact/state profile and exact commitments; any DaaT mapping is explicit and reports losses. Keep source-native shape where appropriate.
4. Verify authoritative receipt and bind local output to canonical artifact/revision, representation and rights. Until receipt is verified, show pending or uncertain, never published.
5. Commit local binding and evidence, emit correlated committed event and release scratch only after successful reconciliation/retention rule.

Raw data, processed data, code, model, design, notebook, methods, observations, references and review evidence can be captured independently. Source capture and epistemic claim are separate links. An artifact can have multiple physical representations, each with format, digest and location policy; re-encoding/repacking is not automatically a logical revision. Restore creates explicit head change, not history rewrite. Access revocation affects resolution/custody, not a false claim that artifact never existed.

## Reproducibility manifest (Katalyse-native document, not a Kristal schema)

```json
{
  "schema": "katalyse.reproducibility/1.0",
  "work_ref": "local-work-revision-reference",
  "project_ref": "owner-project-reference",
  "inputs": [{"artifact_ref": "owner-revision-reference", "role": "dataset"}],
  "method_ref": "approved-protocol-revision",
  "environment": {"assembly_ref": "qualified-assembly-revision", "image_digest": "sha256:<measured-digest>"},
  "parameters": {"random_seed": 42},
  "outputs": [{"artifact_ref": "owner-output-revision", "role": "result"}],
  "reference_pack_ref": "kompendio-versioned-pack",
  "verification_refs": [],
  "rights_profile_ref": "approved-rights-profile",
  "omissions": [],
  "limitations": ["Illustrative values, not runtime evidence"]
}
```

A manifest records method, input, environment, toolchain, output, deviations, uncertainty, references, rights, missing dependencies and verification. Sealing validates completeness and exact bindings; no assumption that all dependencies are redistributable. Katalyse submits it to Stockage as a release proposal, not a competing Release Pack or Reference Pack authority. Optional export mappings (e.g. RO-Crate or provenance interchange) must be separately qualified and preserve native semantics; external format is not canonical identity.

## Reproduction levels

- Inspectable: method, evidence and limitations can be examined with authorized access.
- Replayable: pinned inputs/code/environment can be re-executed; output matches declared tolerances.
- Independently replicated: independent actors repeat the research method with declared variations and compare results.
- Adapted: work is extended to a different context with explicit differences, not described as exact replication.

No level is granted automatically. Evidence records who attempted it, scope, environment, comparison rules, deviations and failures. Unavailable input, permission denial, incompatible version and failed scientific outcome remain distinct. A publication, technical pass or checksum is not scientific recognition.

## Data retention and correction

Record immutable revision bindings; correction adds a new revision and relationship to predecessor. Legal erasure or restriction can remove prohibited bytes or access while retaining lawful minimal tombstones; no immutable design overrides privacy law or legitimate retention policy. Retraction preserves permitted history and prevents misleading current views. Large data is streamed/chunked via Stockage-supported profiles; local UI reports quotas and transfer progress. Do not carry historical Keen Konnect file-size defaults as universal limits without owner adoption.
