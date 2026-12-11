# Katalyse — first owner context connection (2026-12-11)

C0 recursive return-loop boundaries retained. The Konnaxion project owner
now exposes a minimal read-only project context on the authenticated
World-scoped project detail action `katalyse-context/`. The action rejects
unauthenticated, impersonated and non-human requests, requires project
participation and checks the physical release-domain tables. It returns only
project identity/title/status/update timestamp and World/release identity,
with a deterministic digest. No grant, credential, persona, description,
attachment, team or personal dossier is exported.

The operator's Katalyse CLI `scripts/inspect-konnaxion-context.py` reads that
actual HTTP response under the existing owner browser session, validates
the format and digest, confirms the FakePlant scope and records a local
read-only result. It never transfers a cookie/token into Katalyse itself.
A digest is an integrity check, not a signed receipt or an identity bridge.
The received context is **not admitted** as an operational Katalyse Workspace.
The existing local demonstration principal remains synthetic.

kOADiag runs `scripts/qualify-local.py` with a temporary SQLite database,
public metadata search disabled and isolated environment. Native test evidence
does not qualify the owner chain. Independent real HTTP probe is separate.

Open: bilateral identity/authorization and revocation, exact context binding
to a Katalyse workspace, typed IK profile adoption, reviewed return receipt
and destination acceptance (Konstruct/Stockage/Kompendio), then successor
feedback. Existing IK contracts allow Konnaxion/Orgo, not Katalyse as source.
Do not reuse or widen them implicitly. No changes to multilingual architecture.
