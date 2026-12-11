# Katalyse — Facet source adoption (2026-12-11)

The default local no-build UI adopts the selected Facet 0.8.0 design and
the 0.9.4 shared web family. The authoritative design registry now assigns
Katalyse to facet-web with no appearance scope. The optional React client is
unchanged and remains experimental.

- `frontend/facet/tokens.css` is generated from the official appearance
  registry; `facet-shared.css` is copied without edits. See facet-consumer.json
  for the exact archive and asset digest. No Git revision is asserted.
- `frontend/style.css` adapts host layout to the central tokens; no separate
  palette. The shell, login, navigation, Studio cards, records, tools,
  editor and workbench use the same neutral material and action roles.
- Appearance follows the OS by default, with explicit light/dark preferences.
  Only the appearance preference is persisted, never bearer credentials.
- The original eight Studios, navigation to native records, timeline,
  assemblies and Knowledge loop remain. No API payloads, authentication,
  storage, execution, owner boundary, grants or publication behavior change.
- French workbench labels remain partial. No full locale or browser
  accessibility certification is claimed.

## Qualification

Source integration candidate: verify syntax, exact token provenance,
canonical registry validation, and the isolated browser scripts in the
delivery pack. A full existing pytest suite and browser smoke test on a
temporary SQLite store are separate from source validation. Do not use a live
database or production tokens for the test. The runtime scope remains local
demo. Do not advertise owner transport or production security from UI styling.

## Rollback

Use the installer backup / manifest to restore the pre-adoption files on
both repositories. Generated color artifacts are not manually maintained.
No runtime migration, data conversion or external service is involved.
