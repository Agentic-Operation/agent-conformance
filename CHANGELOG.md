# Changelog

## [Unreleased]

### Added

- README trust-model alignment section mapping the conformance kit (Context, Evidence & Evaluation) to the Agentic Operations Trust Model (CR-AO-ORG-003).
- `docs/AO-ATP-004-opendea-referenced-agent-operations-implementation-plan.md` — draft implementation plan (AO-ATP-004) for OpenDEA-referenced agent operations; D1–D3 resolved, Phase 1 (I-1 cross-catalog referential-integrity validator) pending plan approval.
- AO-ATP-004 Phase 1 (I-1) delivered: `validators/check_cross_catalog_refs.py` (XREF-001..005 cross-catalog OpenDEA referential-integrity rules) + `tests/test_check_cross_catalog_refs.py` (12 offline tests) + reusable `.github/workflows/cross-catalog-refs.yml` + pilot evidence `docs/XREF-PILOT-2026-12-21.md` (7 catalogs, 12,231 entities indexed, 16,724 references checked; 83 errors — 82 dangling legacy ISF refs across 17 distinct ids + 1 retired BP target). Delivered in this repo per owner redirect (session commit signing refuses technehub-labs repos, HTTP 403); technehub-labs adoption via the CR-024 proposal in `dea-governance`. Plan addendum recorded in AO-ATP-004 §10.

### Changed

- License unified to Apache-2.0 (CR-AO-ORG-002).

### Added (Phase 2 reshape)
- Canonical validators (profile/bootstrap/card lint + triad crosscheck C1-C20), stage-3 runtime
  integrity check, `run-all.sh` end-to-end runner, CI workflow.
