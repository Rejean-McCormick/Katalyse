# 12 — Security, research ethics and governance

Katalyse is a policy enforcement participant, not a competing identity provider, Konfid replacement or system-wide governance authority. Konfid and kOA owners retain their adopted decision, audit and enforcement responsibilities. Katalyse validates every request locally and enforces scoped decisions and obligations. The production bridge between Konfid and kOA must be qualified by its owners; local development policy cannot substitute for production authorization.

## Subjects and permissions

Roles are local capability labels, not automatically granted authorities: workspace participant, researcher, engineer, lab operator, reviewer, custodian, assembly administrator, institutional coordinator, auditor. Project membership and EkoH remain owner-controlled. Permissions are action/resource/scope-specific (read work, create revision, run tool, capture, review, reserve, approve, export, publish, manage assembly). Role mapping is deny-by-default. World membership, EkoH, API key, booking or UI visibility alone does not grant a permission. Sensitive operations require scoped decision, bounded validity, applicable human approval, exact revision and recheck at effect boundary. Konfid access approval is not necessarily permission to execute a different action.

| Threat | Required mitigation | Qualification evidence |
|---|---|---|
| Cross-tenant/World IDOR | Scope-aware lookups, PEP, isolation in DB/cache/queues/search/media | Negative direct-ID, list, websocket, export tests |
| Confused deputy / stale delegation | Verify issuer/audience, actor/workload, scope, expiry and correlation | Expired/forged/widened delegation rejected |
| Tool sandbox escape | Isolated job identity, read-only image, limits, no host mounts/socket, network allowlist | Malicious job cannot access host or unrelated data |
| Corpus prompt/content injection | Treat input as data; no automatic commands; sanitize rendering | Adversarial content cannot trigger effect |
| Malicious artifacts | Quarantine, type/size validation, malware scan, safe preview, archive bounds | Traversal/bomb/executable test |
| Supply-chain drift | Pin digests, review SBOM, signed release/owner evidence | Mutated image/manifest denied |
| Policy outage | Deny new sensitive actions; bounded previously allowed reads only | No development fallback or forged success |
| Replay / duplicate effects | Idempotency, fingerprint, durable outbox, reconciliation | Same key different payload denied; no repeat effect |
| Privacy leaks | Minimize logs, redact secrets, scoped analytics, controlled export | No private text in logs/search counts/error body |
| Insider misuse | Separation of duties, independent review, scoped audit, revocation | Self-approval/erase-evidence attempts denied |

## Research data and ethics

Default private workspace artifacts, explicit sharing and public release. Data classification: public, internal, confidential, restricted (local target taxonomy; map to owner policy). Handle personal/sensitive research data only with applicable legal basis, ethics approval/consent, access agreement and documented retention. Avoid claiming legal compliance by software configuration alone. Human/animal research, sensitive specimens, hazardous laboratory work and dual-use activities require external authorized governance, trained operators and explicit safety gates. No autonomous hazardous actuation or guidance substituted for institutional procedures. Confidential data stays in owner-approved residency and compute boundary; use minimized projections and approved de-identification when applicable. Embargo expiry does not silently authorize publication.

## Enforcement and evidence

Authenticate actor and workload; validate request scope and state; resolve applicable decision; verify obligations and approval; perform permitted action; commit minimized evidence and correlation. Audit records include actor/workload refs, action, resource/revision, decision/approval refs, timestamp, reason and outcome, not raw scientific data or secrets. Separate local atomic event from Audit Broker receipt and reconciliation. Security response uses owner-approved Konfid/kOA workflows; local containment (disable session, quarantine, cancel queued job) only within delegated authority. Emergency local admin recovery is protected, audited and tested; never fabricate identity. Existing valid sessions can operate under local session policy; new SSO may fail cleanly. Federated-only tenant policy still requires controlled administrative recovery.

## Retention and access revocation

Recheck at use, not only at launch; revoke session/token and invalidate projections on policy change; terminate or isolate jobs as permitted by owner. Scoped exports require affirmative access and redistribution rights. Erasure/restriction follows legal and institutional obligations, with lawful minimal audit/tombstone references. No user can identify, authorize, approve, execute and erase proof of a critical action alone. Incident runbooks and release evidence are in [operations](17_OPERATIONS.md) and [qualification](qualification/README.md).
