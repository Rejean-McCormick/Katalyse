# Qualified deployment and operational runbook

The target supports composed Konnaxion/Koali Spaces, dedicated institutional Katalyse and restricted-network profiles. All preserve owner authority; a standalone process is not a substitute identity, policy or project authority. Profiles specify exact dependencies, runtime image digests, network policy and admitted capabilities; no unqualified sidecar is enabled.

## Deployment design

Use stateless web/API instances, PostgreSQL transactional metadata, bounded worker queues, isolated compute runners, temporary quarantine storage and disposable search/cache projections. Stockage and owner repositories hold durable artifacts. Separate browser/public endpoints from operator/worker interfaces. Use a reverse proxy with TLS, approved OIDC profile and explicit CSRF/cookie policies. Workload identity distinct from user; secret manager, least privilege and rotation. Restricted deployments can read explicitly permitted local pinned material and perform admitted local operations; no privileged remote effect without owner policy. Record disconnected status and reconcile before resuming remote effects. High-risk instrument actions remain with local owner interlocks and authorization.

## Preflight / release gates

- Verify signed release/admission metadata, pinned dependencies, schema and migration baseline for this greenfield target, SBOM, vulnerability report, license review and exact profile.
- Apply current C0 identity/ports and Koali Spaces descriptor; validate audience and redirect allowlist. Expose no agent endpoint or local path in browser descriptor.
- Verify policy, audit, Stockage/Kristal, project context and required owner adapters against bilateral fixtures. Disabled optional capabilities do not block unrelated functionality, but required dependency failure makes affected capability unavailable.
- Run native unit/integration/security/E2E and cross-owner campaigns; retain real evidence and environment. Check least privilege, cross-scope isolation, unauthorized search and replay. No production claim from source inspection.
- Admit installation through existing Capsule/host contract if selected; activation is distinct from package verification. Record release set and actual profile.

## Runbooks

**Owner outage:** mark affected projection stale and capability unavailable, reject new privileged effects. Continue only explicitly authorized independent work. Preserve staged output within bounded retention; reconcile owner receipt when service returns. Avoid global shutdown for unrelated optional source failures.

**Worker crash:** mark attempt uncertain, check owner scheduler, verify whether effect occurred, reconcile capture. Retry new computation attempt only if safe; no repeated instrument effect. Retain logs with secret and personal data redaction.

**Security incident:** restrict affected workload/scope, revoke or rotate credentials through owner, isolate worker, notify responsible authority, preserve minimized audit evidence. No application-local erasure of security evidence. Reopen only after owner decision and tested mitigation.

**Restore drill:** stop writes, verify backup manifest/digests and authority, restore metadata to isolated environment, re-establish owner refs and verify permissions, replay outbox/inbox with deduplication, rebuild search from authorized sources. Do not restore obsolete access grants as current policy. Verify sample project, capture, run and review before activation. External artifacts remain referenced; report missing dependencies. Record measured RPO/RTO rather than asserting a universal SLA.

**Upgrade/rollback:** admit new profile and migration from current product release; historical pre-greenfield artifacts are not required. Preserve new production histories once deployed. Quiesce effects and pin existing runs to prior assembly. Verify rollback compatibility; restore or forward-fix under approved plan, never rewrite scientific evidence. Record separate release and runtime activation state.

## Observability

Per scope and capability, measure request rate/errors, authorization denial, queue delay, timeouts, uncertain operations, capture latency, stale projection age, dependency availability and resource budget. Correlate through local event, owner receipt and audit reference. No raw restricted content in logs/metrics; support operator access only through scoped policy. Operational alerts do not assert scientific quality. Performance and resilience targets must be agreed for each deployment and tested under load. Default body and paging limits in OpenAPI are local proposals; large scientific bytes use governed streaming/staging paths, not JSON request bodies.
