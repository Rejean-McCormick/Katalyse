# 16 — Multilingual architecture

Follow the shared kOA multilingual target contract. Language is representation, not identity. Katalyse separates UI locale, semantic knowledge/term language, original source language, and grammatical/editorial realization. IDs, revisions, calculations, permissions and error codes remain stable across locale changes.

## Language profiles

Ecosystem profiles are 6 (`fr en es it fi de`), 14 (those six plus `nl sv da no nn et af pt`), 80 (configurable set) and All Languages. `mul` is outside quota; `nb` is an auxiliary code for `no`, `nn` is distinct. Katalyse local target is a six-language UI baseline, expandable to 14/80 by independently qualified surface. Knowledge exploration may consume other languages when contract, rights and resources permit. English documentation does not certify an English UI. Every locale requires actual translation, validation, layout and accessibility evidence; no automatic claim of coverage.

Use UTF-8, BCP 47 application locale, direction-aware UI, locale formatting for dates/numbers/units, source precision unchanged, original spelling and writing system retained. Product labels belong in local i18n resources; do not create a rival semantic dictionary. diK lexical lookup retains identity/revision, requested/effective language, mode, provenance, value type, status and rights. Resolve preferred exact label → permitted variant (including no/nb; mul only when generic applicable) → English fallback shown in italics on non-English display → explicit absence. English fallback is never persisted as local translation. Aliases/descriptions do not become preferred labels by convenience.

Distinguish missing lexical entry, noncompiled resource, denied access, I/O unavailable and logical absence. Structured measurements, dates, coordinates, refs, `novalue`/`somevalue` render by type, not invented words. Full text/phrase realization uses authorized SemantiK/GF/Spek projection where applicable; lexical fallback does not apply to entire documents. Missing required realization blocks publication or appears explicitly unavailable. Attested, curated, reconstructed, candidate and generated texts remain distinct; do not merge homographs. Cache key pins semantic identity/revision, locale, policy, scope and dictionary revision. Public/offline views use authorized minimized immutable projection, never private source DB access.

## Acceptance

Test locale switches without identity/revision/auth change, source-language provenance in citation/export, correct no/nb and nn handling, fallback typography, missing vs denied status, plural/format/RTL layouts, keyboard/screen reader and stable numerical calculations. Test each language/profile independently. Contract tests alone do not certify a language or release.
