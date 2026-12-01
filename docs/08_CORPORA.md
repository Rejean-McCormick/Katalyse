# 08 — Corpus exploration, reference intelligence and rights

Kompendio is the platform-level registry and trust layer: ReferencePlatform, CapabilityMatrix, Assessment, ReferenceChart, ReferenceStack, ReferencePack, Dispute/Revalidation. Katalyse Knowledge Explorer consumes those references and enables authorized exploration of content. It does not maintain a rival directory, overwrite platform assessments, or crawl internal pages indiscriminately. Kristal structures admitted knowledge under owner contracts; DaaT does not become a corpus acquisition or normalization pipeline.

## Source modes

| Mode | Content behavior |
|---|---|
| Reference | Canonical URL and owner metadata; no copy |
| Federated query | Bounded external API request; response subject to provider conditions |
| Licensed snapshot | Exact permitted corpus version, manifest, checksum and retention |
| Evidence capture | Minimal authorized excerpt/export stored by Stockage |
| Local assembly | Rights-compatible corpus subset and transformations with provenance |
| Restricted projection | Authorized minimized view; no underlying restricted dataset exposure |

A source may support several modes. Access model, license, terms, redistribution, attribution, permitted processing, retention, derivative rights, geographic restrictions and revocation/update procedures are recorded per source and dataset/version; no blanket inference from the platform name. Unknown rights default to reference-only unless an owner grants specific permission. An API key is not permission to republish data.

## Candidate source registry

| Domain | Candidate sources | Special concern |
|---|---|---|
| Scholarly metadata | OpenAlex, Crossref, DataCite | Metadata and full text rights differ |
| Preprints/publications | arXiv, Europe PMC, DOAJ, CORE | Article-level license and withdrawn versions |
| Research datasets | Zenodo, OpenAIRE | Dataset license, embargo, access restrictions |
| Chemistry | PubChem, ChEBI | Source attribution, dataset conditions |
| Biology | UniProt, Ensembl | Versioned release, species/reference assembly |
| Materials | Materials Project, NOMAD | API terms, computed vs measured properties |
| Geography | OpenStreetMap | Database license obligations, attribution, privacy |
| Energy | Open Energy Platform | Dataset-specific rights and units |
| Mathematics | OEIS, DLMF | Terms and source-specific redistribution |
| Electronics/hardware | KiCad libraries and admitted open design corpora | Design, symbol and footprint license; revision |

These names are unverified candidates, not a vetted rights catalog or included datasets. Every admission records source evidence and review date. No proprietary corpus mirroring.

## Ingestion and retrieval

Resolve Kompendio platform and rights decision; fetch only authorized fields or snapshot; validate shape/encoding, checksum when available and source version; normalize as derived records with original values and transform version; classify sensitivity; index per scope; record citation/provenance, access rules and retention. Untrusted corpus text is content, never operational instructions. Reject malformed archives, executable payloads and hidden secrets. Use rate limits, bounded retries, cursor checkpoints and explicit partial status. Query adapters report coverage and limitations; search results distinguish unavailable, unauthorized, no match and partial results.

## Evidence and trust

A citation includes source URI/identifier, title when available, issuer, source revision/date, retrieval instant, location/locator, language, license evidence, transformation and optional artifact ref. Assertions in ReferenceChart follow Kompendio's evidence-first fail-closed review; published charts are immutable versions. Katalyse may submit a review proposal to the owner but never promote its own search result to Trusted. Source credibility, relevance, correctness and legal reuse are separate dimensions. Conflicting sources remain distinct; generated summaries clearly identify generation and sources; no unsupported citation invention.

## Corpus lifecycle and portability

Register → assess rights → admit scoped version → retrieve/index → revalidate → suspend/retire. Revocation invalidates access and cached projections; retain permitted historical provenance without republishing forbidden content. Export includes manifest and permitted bytes only; pointers to unavailable or restricted data list access requirements without revealing sensitive metadata. Imports verify rights, digest, format and scope before indexing. Corpus cache rebuild does not create a new logical artifact revision unless underlying logical content changed under Kristal rules.
