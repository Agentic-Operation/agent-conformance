# Changelog

## [Unreleased]

### Added

- README trust-model alignment section mapping the conformance kit (Context, Evidence & Evaluation) to the Agentic Operations Trust Model (CR-AO-ORG-003).
- `docs/AO-ATP-004-opendea-referenced-agent-operations-implementation-plan.md` — draft implementation plan (AO-ATP-004) for OpenDEA-referenced agent operations; D1–D3 resolved, Phase 1 (I-1 cross-catalog referential-integrity validator) pending plan approval.
- AO-ATP-004 Phase 1 (I-1) delivered: `validators/check_cross_catalog_refs.py` (XREF-001..005 cross-catalog OpenDEA referential-integrity rules) + `tests/test_check_cross_catalog_refs.py` (12 offline tests) + reusable `.github/workflows/cross-catalog-refs.yml` + pilot evidence `docs/XREF-PILOT-2026-12-21.md` (7 catalogs, 12,231 entities indexed, 16,724 references checked; 83 errors — 82 dangling legacy ISF refs across 17 distinct ids + 1 retired BP target). Delivered in this repo per owner redirect (session commit signing refuses technehub-labs repos, HTTP 403); technehub-labs adoption via the CR-024 proposal in `dea-governance`. Plan addendum recorded in AO-ATP-004 §10.
- AO-ATP-004 Phase 2a (I-0 tooling re-base, owner decision 2026-12-21): governing mapping spec `docs/AO-ATP-004-I0-rebase-mapping.md` (field-by-field legacy→OpenDEA targets, worked-example mapping, open points OP-1..OP-7, transition/merge ordering); shared `validators/opendea_refs.py` (OpenDEA id shapes, guardrail refs, I-2 catalog reference block, proposed extension namespace); re-based `profile_lint.py` / `bootstrap_validate.py` / `card_validate.py` (OpenDEA-only identifier validation, `catalog_ref` required on skills/bindings, guardrail-shaped deontic tokens, OpenDEA extension namespace); `crosscheck.py` docstring delegation to the I-1 validator; transitional `run-all.sh` guard keyed on `catalog_ref` presence (removed after the spec-repo PRs land); `tests/test_opendea_refs.py` (13 tests; 25 total). Spec-repo PRs implement the mapping next (AO-ATP-004 §11).

### Changed

- License unified to Apache-2.0 (CR-AO-ORG-002).

### Added (Phase 2 reshape)
- Canonical validators (profile/bootstrap/card lint + triad crosscheck C1-C20), stage-3 runtime
  integrity check, `run-all.sh` end-to-end runner, CI workflow.
