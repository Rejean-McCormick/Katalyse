# 17 — Deployment, operation and release assurance

Katalyse supports a hosted profile and institution-managed deployment, with integrated launch from Konnaxion and optional kOA Spaces composition. Product identity and local runtime are independent of the composition host; functional work still depends on authorized owner services for project context and artifact custody. The target is not a disconnected clone of Keen Konnect.

## Runtime profiles

| Profile | Services / constraints |
|---|---|
| Local development | API/UI, PostgreSQL, worker, fake owner adapters, small test corpus; no real effects, explicit test mode |
| Hosted | TLS gateway, API/UI, PostgreSQL, bounded workers, approved cache/search, private scratch, real identity/policy/audit and owner services |
| Institutional | Same contracts; institutional IdP/policy, storage custody, local compute and rights-restricted corpora, approved egress |
| Restricted connectivity | Authorized snapshots and previously permitted local operations only; no fabricated identity, membership or cross-owner receipt |

Configuration includes owner endpoints/versions, issuer/audience, workload identity refs, scope mapping, resource quotas, scratch retention, allowed assembly and corpus profiles, log policy, health/readiness, public origin and trusted embed origins. No secrets in manifests. Ports are allocated by C0 registry and qualified, not invented here. Use isolated development test credentials and disable production fallback.

## Operational lifecycle

Build immutable image/packages with dependency lock, SBOM, source revision and measured digests. Run native unit/integration/security/e2e tests and bilateral conformance. Package descriptor as `product` if admitted to Capsule Manager, with public integration manifest, entrypoints, capabilities and dependencies following owner contract. Capsule manages presence/install/launch, not Katalyse work state or UI. kOA Spaces consumes public contributions, not private state. Admission uses independent assurance and real host measurement where applicable; signing trust roots and release policy are owner decisions. Install/stage, verify dependencies, apply new migrations, initialize test or production profile, check readiness, activate with owner authorization. Rollback to compatible release/state with tested recovery plan; no history rewrite.

## Health and observability

Local health checks process liveness; readiness verifies local DB/outbox and required profile configuration. Report dependency status separately (owner unavailable vs local fault), per-feature degradation and last verified timestamp. Metrics: request duration/errors, denied scopes, queue age, retry/dead-letter count, run resources, uncertain operations, capture latency, search freshness, storage/scratch usage and adapter version. Logs structured with correlation and redaction; traces link owner interactions without exposing raw data. SLOs defined per deployment with workload and budget, measured rather than claimed. Capacity planning tests representative dataset sizes, concurrent jobs and search load; quotas cap abuse.

## Backup/restore and incident response

Back up operational DB, revisions, outbox/inbox and configs without plaintext secrets; owner Stockage backups are separately coordinated and evidenced. Restore drills recover references and reconcile pending operations, validate authorization anew, and verify artifact accessibility and exact revisions; do not reissue ambiguous effects. Define RPO/RTO per deployment and prove restoration under realistic failures. Incidents: detect → classify → contain under delegated authority → preserve minimized evidence → notify appropriate institutional owners → reconcile and recover → review. Konfid/kOA govern cross-system response. Security events and research corrections are separate. Revoke compromised credentials, invalidate cached permissions and quarantine affected assemblies. Runbooks record operator, action, scope, receipt and recovery verification.

## Release gate

A release is eligible only when source revision, dependencies, schemas, qualified assemblies, configuration and host measurement are bound to evidence; blockers are explicit and signed owner decision where required. KonnaxionDiag strict release verification distinguishes verdict, authorization, Agent admission and actual activation; no successful local verifier alone proves deployment. kOA-Diag observes and correlates evidence, never grants product authority. Production is not asserted by documentation, unit tests or a successful ZIP build.
