# Changelog

## [Unreleased]

### Added

- README trust-model alignment section mapping the conformance kit (Context, Evidence & Evaluation) to the Agentic Operations Trust Model (CR-AO-ORG-003).
- `docs/AO-ATP-004-opendea-referenced-agent-operations-implementation-plan.md` — draft implementation plan (AO-ATP-004) for OpenDEA-referenced agent operations; D1–D3 resolved, Phase 1 (I-1 cross-catalog referential-integrity validator) pending plan approval.
- AO-ATP-004 Phase 1 (I-1) delivered: `validators/check_cross_catalog_refs.py` (XREF-001..005 cross-catalog OpenDEA referential-integrity rules) + `tests/test_check_cross_catalog_refs.py` (12 offline tests) + reusable `.github/workflows/cross-catalog-refs.yml` + pilot evidence `docs/XREF-PILOT-2026-12-21.md` (7 catalogs, 12,231 entities indexed, 16,724 references checked; 83 errors — 82 dangling legacy ISF refs across 17 distinct ids + 1 retired BP target). Delivered in this repo per owner redirect (session commit signing refuses technehub-labs repos, HTTP 403); technehub-labs adoption via the CR-024 proposal in `dea-governance`. Plan addendum recorded in AO-ATP-004 §10.
- AO-ATP-004 Phase 2a (I-0 tooling re-base, owner decision 2026-12-21): governing mapping spec `docs/AO-ATP-004-I0-rebase-mapping.md` (field-by-field legacy→OpenDEA targets, worked-example mapping, transition/merge ordering) — **updated to v0.2.0 with the §6 decision record**: all open points OP-1..OP-7 decided by the owner 2026-12-21 (OP-1 extension namespace = `Agentic-Operation/.github/extensions/`; OP-2 spec names kept; OP-3 aocl `autonomy_assessment` + agent-foundry patterns; OP-4 `opendea-information-model`; OP-5 `component_relationship` rename approved; OP-6 BP ids proposed in mapping §4; OP-7 owner files the technehub-labs side). Technehub-labs handover package added: `docs/handover/CR-025-proposed-catalog-reference-block-standard.md` (CR-012 amendment draft) and `docs/handover/CR-024-cross-catalog-referential-integrity.md` (CR-024 adoption copy); `validators/opendea_refs.py` `EXT_NS` ratified accordingly.

### Changed

- **Handover docs: temporal semantics made explicit** (owner direction, 2026-12-22): CR-025 (proposed EGV-013) now states that a reference block is a historical assertion as of the referencing artifact's content identifier — upstream change triggers re-validation of continued use and does not retroactively invalidate rooted identity; references are one-way and embedded, resolution is as-of-pin, and runtimes never resolve catalog references. CR-024's referenceability semantics gained the matching item 5. Ready for owner filing in `technehub-labs/dea-governance`.
- **AO-ATP-004 I-0 transition complete** (2026-12-22): the `run-all.sh` transition guard is removed now that all three spec-repo re-base PRs have merged (agent-profile-management#8, agent-bootstrap-management#7, agent-discovery-card#7) — the per-artifact gates (profile_lint / bootstrap_validate / card_validate) now run unconditionally, and the header comment updated to C1–C24. Verified end-to-end against the merged `main` branches: all three validators OK, stage-3 integrity verified, 23 spec-repo tests passed, crosscheck all joins pass (`ALL TRIAD CHECKS PASSED`). Also in this cycle: OP-5 erratum (#7) applied the `component_relationship` rename to the canonical `card_validate.py` + test fixtures.
- License unified to Apache-2.0 (CR-AO-ORG-002).

### Added (Phase 2 reshape)
- Canonical validators (profile/bootstrap/card lint + triad crosscheck C1-C20), stage-3 runtime
  integrity check, `run-all.sh` end-to-end runner, CI workflow.
