# Agent Conformance

Canonical conformance kit for the agent triad (Spec-443 / Spec-444 / Spec-445):

- `validators/` — `profile_lint.py`, `bootstrap_validate.py`, `card_validate.py` (per-artifact),
  `crosscheck.py` (triad joins C1–C20, manifest in agent-profile-management `spec/annexes/cross-check-manifest.md`),
  `check_cross_catalog_refs.py` (AO-ATP-004 I-1: cross-catalog OpenDEA referential-integrity rules XREF-001..005,
  with `tests/` and reusable `.github/workflows/cross-catalog-refs.yml`; pilot report `docs/XREF-PILOT-2026-12-21.md`),
  `opendea_refs.py` (AO-ATP-004 I-0/I-2: shared OpenDEA id shapes, guardrail refs, catalog reference blocks,
  extension namespace; re-base mapping `docs/AO-ATP-004-I0-rebase-mapping.md`)
- `runtime-check/verify_integrity.py` — stage-3 startup integrity check (CID + integrity_wrapper, optional cosign)
- `run-all.sh` — clones the three spec repos and runs validators + pytest suites + cross-check end-to-end
- `ci-templates/` — CI gate template for agent-instance repos

Spec repos run these from their `cross-triad` CI job (checkout of this repo). Validators resolve schemas
via `SPEC44X_SCHEMAS` env vars (set by `run-all.sh` / CI).

Spec repos: agent-profile-management · agent-bootstrap-management · agent-discovery-card · docs: agent-standard-docs
License: Apache-2.0

## Trust model alignment

Trust in Agentic Operations is a contextual, time-bounded, evidence-dependent and revocable decision — not a permanent property of an agent. This kit implements the **Context, Evidence and Evaluation** aspect of the [Agentic Operations Trust Model](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-TM-001-agentic-operations-trust-model.md): the C1–C20 cross-checks, schema validators and stage-3 runtime integrity check produce the decision and outcome evidence that contextual trust evaluation consumes. Conformance evidence supports the trust decision; it is not itself a lifetime trust score. Binding invariant: **Explicit Accountability** — evidence must make every consequential action reconstructable.

Org-level definition: the [trust model section of the organization profile](https://github.com/Agentic-Operation#the-agentic-operations-trust-model) · [AO-TM-001](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-TM-001-agentic-operations-trust-model.md).
