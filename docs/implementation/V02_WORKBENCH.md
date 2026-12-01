# 0.2 Workbench — implemented contract notes

This supplemental implementation layer does not change the v2.0 target domain model. The original native API is still served under `/api/v1`. New operational working-copy API endpoints live under `/api/workbench/v1` and have typed request schemas in `backend/katalyse/workbench_api.py`. The merged OpenAPI is exposed at `/api/openapi.json`. `GET /api/workbench/v1/tools` is the runtime tool catalog. Job submission accepts `tool`, `input`, and optionally `{kind,id,revision}` as `subject`. `Idempotency-Key` is required. Native subject access is checked and the immutable revision fingerprint is recorded and rechecked before work begins. A linked result is still not evidence admission or Stockage capture.

Jobs move queued → running → succeeded/failed, or queued/running → cancelled. A 90-second lease can be reclaimed; at most two attempts are allowed. A fixed-function child process has a 45-second wall-clock bound. The lease token fences a stale or cancelled result. Cancellation suppresses commitment, not necessarily immediate process termination. Results record input/output digests and package versions. No untrusted shell, code strings or arbitrary URLs are accepted. The bounded pipeline uses declared step identifiers and output paths; it disallows recursion and public metadata calls, checks each Studio's access, and rejects cycles. A retry may repeat a public metadata read. An institutional resource request cannot be submitted as a local job.

Notes are working drafts with immutable revision history, `If-Match` concurrency and explicit export declaration. Imported text documents have source, revision, attribution, rights evidence, license and explicit processing permission. Scope and Studio access are checked for reads and writes. Search is lexical, ranks local authorized working copies, and preserves source and excerpt offsets; an exact quote match is not proof of scientific support. Local imports do not become canonical CorpusBindings. Pack export is explicit object selection and contains digests; a verifier checks sizes and file hashes without extracting or executing contents. Pack format `katalyse.local-working-pack/1` is intentionally not Kristal or Stockage.

## Public metadata references

- Crossref REST API: https://www.crossref.org/documentation/retrieve-metadata/rest-api/ and https://api.crossref.org/
- Europe PMC REST service: https://europepmc.org/RestfulWebService

These are public metadata search adapters, with fixed HTTPS endpoints, bounded query/result size, explicit opt-in, disabled redirects and timeout. No full text, user-provided URL or data-mirroring service. Rights are not inferred. Real network tests remain outstanding.

## Source boundaries

The exact supplied IK profile and schema bytes under `contracts/upstream/interaction-kernel/` are a read-only evidence lock. No approval, production signature or consumer adoption is asserted. The profile inventory checks hashes before displaying profiles. Portable Kristal build requests still target v6 and list Konnaxion/Orgo, not Katalyse. External authority operations remain disabled. The implementation preserves the existing greenfield decision and never introduces a second Keen Konnect.
