# Language-independent communication and mathematics

**Upstream owner:** `SemantiK-Architect`. **Adoption status:** target consumer design; production unqualified.

## Source-backed boundary

| Source | Consequence |
|---|---|
| SRC2-021 — `docs/reference/MATHKRISTAL_FORMULA_IR_PROJECTION.md` | Formula IR terminates at ACL; exact anchor and source references; no mathematical truth inference. |
| SRC2-022 — `docs/reference/INFORMATH_MATH_REALIZATION.md` | Math realization is governed by runtime profile. |
| SRC2-023 — `docs/02_ARCHITECTURE_LOCK.md` | Canonical semantic architecture and realization boundaries. |

## Katalyse target adoption

**Consumer sequence.** Use stable concept and statement references in source content; request locale-specific rendering through an admitted SemantiK profile. For mathematical expression, validate external `mathkristal.formula-ir` 1.0.0 through the owner ACL and select the expression. The profile `semantik.mathkristal-formula-ir.communication-projection/1.0` is source-documented: preserve source refs and articulation anchor; use PURE deterministic verbalization or NATURAL only when RuntimeSet releases it. Display formula and semantic reference alongside rendered text. Do not infer proof status, communicative obligations or scientific truth from presentation.

**Acceptance.** A locale switch changes presentation, not identifiers, units, assertions or scope. Reject unsupported mode, free-text field inside Formula IR, unbound variable, or ambiguous expression selection. Verify same assertion reference across rendered languages.

## Required owner packet

Pin source commit, exact schema/profile digest, transport, issuer/subject and workload identity, scope binding, policy obligations, authorized effects, correlation/idempotency, receipt and reconciliation semantics, revocation, version/loss handling and bilateral fixtures. Record owner approval and real execution evidence separately. Until approved, expose a disabled capability with a reason rather than a simulated production success.
