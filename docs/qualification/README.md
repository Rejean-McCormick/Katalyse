# 18 — Qualification and acceptance

Qualification is scoped evidence on exact source revision, deployment profile, owner versions and measured artifacts. This catalog defines completed-system behavior, not test results. No test below has been executed against a Katalyse implementation by this documentation exercise. Each test records fixture identity, expected/actual outcome, logs/receipts, environment digest, actor scope, timestamp, reviewer and verdict. Use PASS, FAIL, BLOCKED, NOT_RUN, NOT_APPLICABLE (with justified scope); never collapse unavailable owner evidence into pass.

## Evidence ladder

1. Native unit tests: state guards, schema, ownership and pure transformations.
2. Integration: PostgreSQL transaction/outbox, isolated worker, adapter fixtures, scoped read models.
3. Bilateral conformance: pinned actual owner schemas and implementations, negative cases, authenticated receipts.
4. Security and privacy: tenant/World isolation, revocation, sandbox, supply chain, export, recovery.
5. End-to-end product journey: actual authorized project context, capture, review and independent reproduction.
6. Operational/host qualification: measured release, admission, restore, load, failure injection and profile readiness.

Local tests do not prove bilateral or live behavior. Mocked services are clearly labeled; test fixtures use synthetic or permitted public data. kOA-Diag observes native and cross-owner evidence; KonnaxionDiag retains its applicable product assurance. Owner adoption and release authorization remain separate from testing.

## Requirements traceability

See [requirements.json](requirements.json) and [cases.json](cases.json). Every requirement maps to at least one acceptance case; cases below are design obligations. Native tests and integration fixtures must trace to the same IDs. No full system qualified if mandatory case is failed, blocked or not run in required profile.

| Case | Scenario | Fixture | Action | Expected result |
|---|---|---|---|---|
| Q01 | Project authority | Two launches with same verified project | Open workspace twice; attempt local membership change | One workspace; owner remains authoritative; mutation denied |
| Q02 | Cross-scope isolation | Two tenants and two WorldReleases | Attempt direct ID, list, subscription, capture and export from wrong scope | No resource or metadata leak; owner context verified |
| Q03 | Unified workspace | Project with all Studios enabled | Switch among eight Studios and back to admin | Same project reference, context and linked revisions; no duplicated project |
| Q04 | Protocol amendments | Approved protocol revision 1 | Amend and run revision 2; inspect earlier run | Old run pins v1; v2 has review and reason |
| Q05 | Engineering traceability | Two requirements and design revisions | Run verification; revise design | Old evidence remains linked; missing/new verification explicit |
| Q06 | Laboratory trace | Authorized synthetic experiment | Record observation, deviation and correction; attempt unapproved start | Original retained; correction linked; unsafe/unapproved start blocked |
| Q07 | Fabrication trace | Design and BOM pinned | Record lot substitution, build and failed inspection | As-built differs explicitly; failure retained |
| Q08 | Computational replay | Small open synthetic dataset and pinned environment | Run twice in clean environment | Outputs within declared tolerance; input/tool digests recorded |
| Q09 | Unknown execution outcome | Admitted test scheduler | Inject timeout after owner commit; retry and reconcile | One effect; final only on verified receipt |
| Q10 | Independent review | Claim v1 and conflicting reviewer | Attempt self-approval; independent review; revise claim | Self-approval denied when required; review pinned to v1 |
| Q11 | Negative replication | Published test manifest and independent attempt | Produce incompatible result under declared comparison | Separate evidence and outcome; original not overwritten |
| Q12 | Corpus access isolation | Allowed and denied sources | Query, snippets, facets and result hydration across scopes | No denied text/count leak; explicit status |
| Q13 | Rights withdrawal | Previously admitted corpus snapshot | Revoke redistribution; attempt export and reindex | Restricted bytes excluded; lawful provenance retained |
| Q14 | Booking conflict | Exclusive resource and two requests | Concurrent reservation requests | Only one confirmed owner receipt; other conflict |
| Q15 | Revocation at execution | Approved reservation then access revoked | Attempt start and hazardous effect without custodian authorization | Blocked; booking does not override policy or safety |
| Q16 | Representation vs identity | Owner-approved logical artifact with two representations | Repack and compare commitments | Byte digest may change; logical identity preserved under owner contract |
| Q17 | Incompatible artifact profile | Portable v6 profile and unsupported native extension | Attempt transfer without mapping, then qualified mapping if supported | Unsupported rejected; any permitted mapping explicitly records loss |
| Q18 | Assembly admission | Candidate without license/identity evidence | Attempt admission then qualify fixture | Unqualified disabled; admitted only under exact profile/digest |
| Q19 | Portability | Sealed manifest with restricted dependency | Export/import into isolated receiver | Permitted contents verify; missing/denied explicit; no false replay claim |
| Q20 | Capability trajectory | Baseline and follow-up evidence with growing dependency | Record observations, missing dimension and disruption | Separate vectors; no inferred inverse or scalar; missing not zero |
| Q21 | Policy and cache revocation | Authorized projection then revoked decision | Read stale cache; policy outage; attempt export | No new sensitive action; invalidated projection and safe status |
| Q22 | Sandbox and ethical gates | Untrusted test job and missing required approval | Attempt host access, unauthorized network and prohibited run | No host/secret leakage; approval and bounds enforced |
| Q23 | Commit/outbox atomicity | Fault injection and repeated command | Rollback local mutation; replay same/different payload | No committed event on rollback; one effect; conflict on differing payload |
| Q24 | Bilateral profile qualification | Pinned owner contract assets | Run valid/invalid/stale cases against both sides and real staging transport | Exact digest, scope and receipt match; no implicit schema translation |
| Q25 | Multilingual invariance | Six UI locale fixtures and semantic fallback cases | Change locale, test missing/denied/no-nb/nn and export | Stable IDs/revision/policy; correct fallback/source provenance |
| Q26 | Release and activation | Signed test release set and measured host fixture | Tamper image or expiry; try activation without admission | Denied; verdict, authorization, admission and activation distinct |
| Q27 | Restore and recovery | Backup with pending capture and stale authorization | Restore and reconcile with Stockage | No reissued side effect; fresh authorization; exact refs verified |
| Q28 | Vertical scientific slice | Two authorized teams and synthetic open dataset | Discover, pin, research, run, capture, review, release, replay | End-to-end owner receipts, reproducibility and independent review evidence |
| Q29 | Institutional resilience | Two institutions and explicit sharing agreement | Disconnect one owner; continue permitted work; reconnect and reconfigure | No fabricated access; local permitted work and explicit terminal dependencies |
| Q30 | Native command schema | Valid command and malformed variants | Validate missing/extra fields, unknown action, stale revision | Invalid rejected before effect; valid guarded transition only |

## Full-product demonstration

Use a benign, synthetic or open-data water-treatment design study (not a claim of real-world potable-water safety). In Konnaxion, create team/project and pin Kompendio references; open Katalyse, write protocol and engineering requirements, run small analysis on synthetic measurements, attach design/BOM and simulated build evidence, capture artifacts via Stockage/Kristal, complete independent review, produce manifest and authorized release, have second institution replay and report limitations, then record capability/dependency observations. Test wrong-World access, revoked resource grant, failed capture, unsupported profile, unavailable dependency, denied export and recovery. Do not build hazardous equipment or use real personal data in qualification fixtures. A successful demonstration shows an articulated workflow, not a validated purification technology or universal capacity improvement.

## Release exit criteria

All required cases pass for declared profile; actual owner profiles adopted and pinned; no unresolved critical security/rights/ethics blocker; operator and restore runbooks tested; SBOM and release evidence bound to measured artifact; source/version/host scope documented. Accessibility, locale and load evidence are per supported surface. Any exception requires an explicitly authorized scope and cannot waive mandatory security/owner constraints. Release, publication, recognition and activation are recorded independently.


## 2.0 detailed suite

The additional [requirements](studio-requirements.json) and [cases](studio-cases.json) specify studio-specific and cross-cutting tests, with Given/When/Then, evidence obligations and NOT_RUN state. The original suite remains as high-level acceptance coverage; where overlapping, execute both intent and detailed case or record an explicit coverage equivalence. Native tests may use fake owners only to verify local guard and failure behavior. Bilateral tests require the exact owner profile and fixture; live production claims require real deployment qualification. No test is marked passed merely because a document or schema exists.
