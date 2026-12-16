# Katalyse — workbench shell and workflow refactor

Baseline: `znapshot_Katalyse_12151607.zip` plus the installed `Katalyse-KeyFlow-UI-20261215.zip`. This patch changes the default no-build frontend only. It leaves the backend, database, OpenAPI, native catalog, owner adapters, React prototype, local launcher and named workspace creation unchanged. Existing KeyFlow and generated Facet assets are prerequisites, not replaced.

## Experience

- Compact responsive shell with visible workspace selection, explicit Studio availability, and separate workspace overview, knowledge loop, local runs, native activity, artifact/workspace settings and assemblies.
- Overview shows actual counts from accessible lists (up to 200 cycles and 100 jobs), the selected workspace state, enabled Studio entry points, and the most recently updated cycles among the returned records. An unavailable list is distinguished from zero results. It does not infer owner acceptance, validation or external effects.
- Studio panes load independently: records, tools and execution history, working notes, local corpus (Explorer), and existing evidence/engineering/capability projections where supported. Record browser uses a type selector, loaded-record search, status filter, pagination, contextual revisions and valid-from-state transitions. Workspace settings load the selected workspace rather than listing unrelated workspaces. Record title opens the immutable read view.
- Tool parameters remain KeyFlow-based with expert JSON and explicit public-query confirmation. Execution history is separated from input editing; nested results are rendered on disclosure. Tool catalog is cached for the in-memory login session only. Notes and corpus imports now also use structured KeyFlow forms; export rights still require explicit review.
- Knowledge loop selects one cycle at a time. Evidence lists load only for a working/changes-requested cycle. Existing exact-revision evidence, review digest, return package and local rights checks remain intact. No dispatch to Keen Konnect is added.
- A new route context isolates stale async responses and carries its workspace through actions. Native commands continue to send Idempotency-Key and If-Match; no client status can bypass server policy. Native modal edits prompt before discard. Unsaved working fields prompt before navigation, refresh or workspace change. These are client-side protections, not stored drafts.
- Color, type and spacing use existing Facet roles; light/dark theme stays with the existing appearance script. Existing `frontend/facet/logo-k.svg` is used when present, with a simple K fallback if absent. No original logo asset was supplied in the snapshot, so none is manufactured or overwritten. The existing partial English/French workbench control is retained; the shell itself is English.

## Files

- `frontend/shell-model.js`: pure presentation metadata and route/status helpers.
- `frontend/app.js`: shell, authenticated API transport, view router, overview and activity. No render monkey-patches.
- `frontend/records.js`: native record browser and KeyFlow command dialog.
- `frontend/workbench.js`: scoped local tool, note, corpus and assembly panes.
- `frontend/loop.js`: cycle selector and structured workflow.
- `frontend/index.html` and `frontend/workbench-shell.css`: responsive application shell, panels and controls using existing Facet theme.

## Test evidence

Run from repo root with Node.js 20+:

```sh
node --test tests/ui/structured-forms.test.mjs tests/ui/shell-navigation.test.mjs
```

113 tests passed: 103 prior KeyFlow tests (including 34 native create fixtures, 27 tool samples and 149 transition branches) and 10 new UI navigation tests using an in-memory DOM and mocked API. The new tests verify route-specific fetches, overview counters, tool and note payloads, native creation and revision preconditions, stale responses, cycle selection, selected workspace scope, unsaved-edit guard, all-runs listing and denied-versus-empty behavior. Changed JavaScript passes `node --check`; HTML IDs and static script/style references are checked. ZIP member hashes are verified.

No real-browser/visual screenshot qualification or live API end-to-end execution is claimed: the build environment lacks a working browser binary and SQLAlchemy. No performance benchmark is claimed; route-specific request reduction is demonstrated in tests. The Windows installer is based on the previously successful install pattern, but the new installer has not been run on Windows in this environment. A local post-install smoke test should cover workspace creation, switching, one create/revision, a local run, a note, a cycle, narrow layout and light/dark appearance.
