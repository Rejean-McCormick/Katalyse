# Open corpus admission, custody and citation

A corpus is not assumed open because its API is reachable. Establish dataset/license/version, per-item rights, attribution, redistribution and derived-work permissions, source terms, access controls and retention. This page is the target decision workflow, not verification of third-party current licenses or terms.

| Candidate domain | Candidate source(s) | Initial retrieval mode | Risk to examine before admission |
|---|---|---|---|
| Literature | OpenAlex, Crossref, Europe PMC, DOAJ, arXiv | metadata/link and rights-qualified content | metadata vs full text license, versions and author rights |
| Dataset discovery | DataCite, Zenodo, OpenAIRE | metadata plus authorized snapshot | item-specific license, embargo, personal data |
| Chemistry | PubChem, ChEBI | structured source records | contributor-specific terms and identity ambiguity |
| Biology | UniProt, Ensembl | versioned reference data | database versions, attribution, controlled-access associations |
| Materials | Materials Project, NOMAD | query and allowed dataset export | API terms, computed provenance, access limits |
| Geography | OpenStreetMap | approved extract or API | attribution/share-alike and derived database duties |
| Mathematics | DLMF, OEIS | reference or approved content | terms and corpus-specific redistribution restrictions |
| Open hardware | KiCad libraries and qualified design repositories | pinned revision and file license | mixed component licenses, trademark/IP, safety disclaimers |
| Engineering standards | standards bodies and institutional platforms | link-only by default | copyrighted standards, access and copying restrictions |

## Lifecycle

Propose a source via Kompendio; assess capability and trust separately from content rights. Define corpus scope and retrieval recipe, expected records, source revision, provenance, language and representation policy. Verify access from trusted host; resolve authorization per request. Capture original source reference/checksum when available; no claim to custody without owner receipt. Normalize into an explicitly noncanonical working view, record transform/loss and missingness. Retain only permitted bytes, derived index and evidence; enforce per-item overrides. Publish export only if rights permit. Revocation/expiry triggers index and cache removal, prevents new access, and records a minimized tombstone; retain legally required history only under approved policy.

DaaT contextual bundle is a selection and presentation artifact, not a canonical scientific graph. Skope/EncyK acquisition and Médiathèque source custody remain separate where used. No generic DaaT import contract exists for arbitrary source custody in the supplied boundary note. For semantic authoring use qualified Kristal/Kit and evidence-backed namespace/crosswalk review. No label-only identity merge. Use SemantiK and diK for localized reading, not alteration of source claims.

## Search/citation tests

- A license permits metadata but not full text: result shows link, no full-text capture or embedding.
- An inaccessible item contributes neither snippet, count nor facet to an unauthorized viewer.
- One of several sources fails: record partial coverage, retry permitted lane; do not conclude no evidence exists.
- A source changes: prior pinned reference remains with its timestamp; a new snapshot creates a new binding/revision. Citation links resolve to the exact version or report unavailable.
- A malicious instruction in retrieved material is rendered as untrusted content. It cannot change policy, run code or send information to another service.
- AI summary includes exact evidence references and citation-check state. Unsupported or conflicting claims are marked; no promotion by model confidence.
