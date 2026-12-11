# Katalyse 0.3.0 — Recursive Knowledge Return Workbench

**2026-11-30 — Stable core / recursive return loop:** Keen Konnect remains unchanged as the canonical collaborative core. Katalyse consumes authorized context, performs iterative specialized work, and prepares simplified, structured, evidence-linked results for Konstruct, Stockage and Kompendio. No structural refactor is required. Only explicitly justified missing integration interfaces may be added by their owners. See `docs/foundations/KNOWLEDGE_RETURN_LOOP.md` (repository-relative).

**From distributed knowledge to collective capability.**

Katalyse is the rich research, engineering and innovation extension of Keen Konnect within Konnaxion. Eight Studios share a scoped workbench. Kintsugi is the methodology for assembling open-source technologies and corpora, not a product or repository. Konnaxion retains Konstruct, Stockage and Kompendio. See [the canonical target](docs/README.md) and [implementation status](IMPLEMENTATION_STATUS.md).

## Run on Windows

Python 3.11+ (3.12 recommended). From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[test]"
$env:KATALYSE_DATABASE_URL = 'sqlite:///./katalyse-v02.db'
.\scripts\start-demo.ps1
```

On Linux/macOS:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e '.[test]'
export KATALYSE_DATABASE_URL=sqlite:///./katalyse-v02.db
sh scripts/start-demo.sh
```

Open **http://127.0.0.1:8000**. The startup script runs both the API and the separate job worker. Enter the generated researcher or reviewer token from the terminal, create a demo workspace, open a Studio, choose a specialized tool, load its input sample, submit and refresh its job history. The native aggregate editor is below the specialized tools. For a previous v0.1 database, use a new filename as above; this greenfield build does not migrate old data. The archive contains no database or secrets.

## Optional React/TypeScript client

The no-build UI is the default and has all local workbench controls. A second client is provided as source under `frontend/react`. Build it before starting the server:

```sh
cd frontend/react
npm install
npm run build
```

Then open http://127.0.0.1:8000/workbench/ (restart the server after building). This client is not yet compiled or browser-qualified. Use the default UI if npm installation or compilation fails. The French language selector covers selected workbench controls/studio labels only; not a complete translation.

## API and execution

- `/api/docs`: merged native and supplemental API contract (190 operations: 172 native + 17 workbench + 1 IK inspection). Additional utility routes remain outside the published merged contract.
- `/api/workbench/v1/tools`: 27 tools with runnable input samples. 26 local tools and one opt-in public metadata search tool with two providers.
- `/api/workbench/v1/assemblies`: installed package and connector inventory, not upstream admission evidence.
- `/api/integrations/v1/ik-profiles`: exact source-locked upstream profile inventory.
- `python -m katalyse.worker`: standalone worker; `--once` processes at most one job. Run with the same database and demo mode as the API.
- `python scripts/verify-working-pack.py path.zip`: verifies manifest integrity without trusting contents.

The Docker Compose development profile uses PostgreSQL with separate API and worker containers. Supply the database password, SQLAlchemy URL, demo tokens and cursor secret via the environment. PostgreSQL and Docker deployment have not been executed in this delivery. For concurrent schema initialization, start the API first and initialize schema before starting additional workers. Do not expose this demo to the public Internet.

## Public metadata connectors

Crossref and Europe PMC are opt-in. Set `KATALYSE_ALLOW_PUBLIC_SEARCH=1` on the worker, set an appropriate `KATALYSE_SEARCH_CONTACT` for Crossref, restart, and explicitly confirm the query is public in the tool input. The connector sends the query to the named external provider. It does not download full text, make licensing decisions or publish metadata. Use only nonconfidential search terms. Public connectivity was unavailable in the build environment, so live requests were not qualified.

## Source layout

- `backend/katalyse/studios/`: domain-specific computations and format exporters.
- `backend/katalyse/jobs.py`, `worker.py`: persisted queue, leases, isolated fixed-function processing, bounded input/output and fenced results.
- `backend/katalyse/workbench.py`: local corpus import/search/citation, working notes, and portable working packs.
- `backend/katalyse/integrations/`, `contracts/upstream/`: read-only pinned upstream profile evidence.
- `frontend/`: no-build UI and optional React client source.
- `docs/`: v2.0 target and incremental implementation notes.

## Safety and authority boundary

This is a greenfield development implementation, not a production-qualified release. Local notes, corpora, jobs and export packs are working copies; no canonical Stockage or Kristal admission is asserted. Demo principals are synthetic and cannot represent production users. External owner effects fail closed. Never put confidential research, identifiable participant data, production secrets or hazardous equipment behind this build. Fixed numerical functions run in bounded processes, not a security sandbox for arbitrary code. See status for unimplemented features and validation limits.

```sh
pytest -q
node --check frontend/app.js
node --check frontend/workbench.js
```

## Knowledge loop

Open **Knowledge loop** in the default UI after creating a workspace. Start an intention, use the Studios, select evidence IDs, prepare destination proposals, sign in as the independent reviewer, review the exact digest and download the JSON return candidate. It is not dispatched to Keen Konnect. Use the reviewed cycle ID to start a successor. [Canonical loop specification](docs/foundations/KNOWLEDGE_RETURN_LOOP.md).


## Facet adoption candidate — 2026-12-11

The default no-build UI uses the kOA Facet web family. See [adoption note](docs/implementation/FACET_ADOPTION_2026-12-11.md). The React client remains experimental; all backend boundaries and startup instructions are unchanged.
