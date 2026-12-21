# AO-ATP-004 I-0 — Re-base Mapping Specification

| Field | Value |
|---|---|
| Document | AO-ATP-004-I0-rebase-mapping |
| Version | 0.2.0 |
| Status | **Decided** — all open points resolved by owner 2026-12-21 (§6); governs the spec-repo re-base PRs |
| Parent | [AO-ATP-004](./AO-ATP-004-opendea-referenced-agent-operations-implementation-plan.md) §6 I-0, §10–§11 addenda |
| Scope | `agent-profile-management`, `agent-bootstrap-management`, `agent-discovery-card`, `agent-registry`, `agent-conformance` |
| Date | 2026-12-21 |

## 1. Purpose and rules of interpretation

This document is the **governing mapping** for the I-0 re-base approved by the owner
(2026-12-21): every TMF-derived identifier and reference in the agent artifacts is
replaced by an OpenDEA reference. It is the artifact the spec-repo PRs implement;
deviations require a PR comment naming the mapping row.

Rules of interpretation:

1. **Keep field names where the semantics carry over; re-base the value semantics.**
   Renames happen only where the field name itself is TMF-branded (§3).
2. **Every OpenDEA reference carries a catalog reference block** (I-2):
   `{catalog, pinned_version, entity_id, lifecycle_status, role}` — enforced by
   `validators/opendea_refs.py` and resolved by `validators/check_cross_catalog_refs.py` (I-1).
3. **No TMF asset is referenced normatively** (no TMF443/444/445, GB1033, OASF-prefixed
   ids, eTOM, SID, IG1412, TMF Open APIs, ODA). TMF terms appear in this document only
   as *source* labels of the migration — migration documentation is not a normative reference.
4. **Non-TMF external standards are out of I-0 scope and retained**: A2A (card base),
   MCP, WoA/IETF, Sigstore/Rekor, NIST AI RMF. Protocol and integrity machinery is unchanged.
5. **Provenance is preserved, not erased**: each spec keeps one historical note that it
   descends from the corresponding TMF alpha; all *normative* references are removed.
   The `delta-vs-TMF44X.md` annexes are retired into a single migration note per repo.

## 2. Identifier mapping

| Legacy identifier (source label) | OpenDEA target | Owning catalog / host | Status |
|---|---|---|---|
| `TMF-OASF <n>` skill ids | `dea:information-system-function-*` (granular function) | `dea-catalog-system-functions` | decided |
| `TMF-GB1033 F-xxxx` function ids | `capabilities:capability-*` (business capability) or ISF id per semantic fit | `dea-catalog-business-capabilities` / `dea-catalog-system-functions` | decided |
| `EXTENSION-<id>` | No separate extension namespace: new entities are proposed through the owning catalog's evidence-gated CR process; interim ids use the OpenDEA shape with `lifecycle_status: planned/candidate` (flagged non-active by the I-1 gate until admitted) | owning catalog | decided |
| `tmForumApiRef` ("TMF629 v4" style) | `integration_interface_ref` = `dea:IntegrationInterface` id (or information-system-service id) + catalog_ref | `dea-catalog-integration-interfaces` / `dea-catalog-information-system-services` | decided |
| SID `entities` / `format: tmforum-sid` | information-model refs + catalog_ref; label `format: opendea-information-model` | `dea-catalog-information-models` / `dea-catalog-information-assets` | decided OP-4 |
| `etom_process_ref` (e.g. "1.1.1.2 Become Customer") | `business_process_ref` = `processes:*` / `dea:process-*` id + catalog_ref | `dea-catalog-business-processes` | decided; exact ids §4 (OP-6) |
| `bound_business_capability` (GB1022 name) | `capabilities:capability-*` id + catalog_ref | `dea-catalog-business-capabilities` | decided |
| ODP-EL embargo/burden tokens | `dea:guardrail-*` ids + catalog_ref, with enforcement maturity | `dea-catalog-guardrails` | decided |
| IG1412 autonomy L1–L5 + MUI | L1–L5 scale **retained as label**; authority becomes an `autonomy_assessment` block: `{aocl_level, vectors {goal_decisioning, data_veracity, feedback_intelligence}, interaction_model (HITL/HOTL/HOOTL), assessment_ref}` + catalog_ref | `aocl` | decided OP-3 |
| IG1412 8-component agent model | agent-foundry pattern refs + ISF `parent_function` decomposition | `dea-catalog-agent-foundry`, `dea-catalog-system-functions` | decided OP-3 |
| `oda_relationship` (Standalone / Agentified ODA Component / ODA-Adjacent) | `component_relationship` ∈ `standalone \| component-hosted \| component-adjacent` + `executing_component_refs` = `dea:information-system-component-*` ids | `dea-catalog-application-components` | decided OP-5 (rename approved) |
| Extension URIs `https://github.com/tmforum-agents/extensions/*` | `https://github.com/Agentic-Operation/.github/extensions/*` | `Agentic-Operation/.github` (org standards repo; cards are AO assets) | decided OP-1 |
| Spec identities Spec-443/444/445 + `delta-vs-TMF44X.md` annexes | Spec names **kept** for repo/CI continuity (OP-2); annexes retired into one migration note per repo; normative TMF references removed | — | decided OP-2 |

Identifier shapes are enforced by `validators/opendea_refs.py` (`OPENDEA_ID`,
`GUARDRAIL_ID`, `EXT_NS`); cross-catalog resolution by `validators/check_cross_catalog_refs.py`.

## 3. Field-level mapping (renames)

Default rule: **field names kept, values re-based, `catalog_ref` added**. Renames only
where the name is TMF-branded:

| Current field | Re-based field | Status / notes |
|---|---|---|
| `source_taxonomy` (enum of taxonomy names) | `catalog_ref` (object, I-2 block) | decided — the owning catalog *is* the taxonomy authority |
| `tmForumApiRef` | `integration_interface_ref` | decided — IFI/ISS entity id + catalog_ref |
| `etom_process_ref` | `business_process_ref` | decided — BP entity id + catalog_ref |
| `oda_relationship` | `component_relationship` | decided OP-5 — values `standalone \| component-hosted \| component-adjacent` + `executing_component_refs`; conditional data-contract logic preserved |
| `defaultDataContracts[].format: tmforum-sid` | `format: opendea-information-model` | decided OP-4; `openapi`/`json-schema`/`custom` unchanged |
| `security.deontic_embargoes` / `deontic_burdens`, card `deonticConstraints.embargoes/burdens` | names kept; values become `dea:guardrail-*` refs + catalog_ref | decided — L3+ ≥1-each rule retained; enforcement maturity from GRD record (I-7 linkage) |
| `classification.autonomy_level` | name kept (L1–L5 label); new sibling `autonomy_assessment` block | decided OP-3 |
| `bound_core_task` | name kept; value becomes a BP `processes:*` id + catalog_ref | decided — core tasks §4.1 become BP process references |
| `spec443_profile_ref` / `spec444_bootstrap_ref` | names kept | decided OP-2 — spec names retained |

## 4. Worked-example mapping (loyalty-agent)

The worked examples are re-based in the spec-repo PRs. Target ids below are proposals;
`planned` targets are intentionally flagged non-active by the I-1 gate until the owning
catalog admits them — this demonstrates the Phase 1 machinery working.

| Legacy item (source label) | Proposed OpenDEA target | Status |
|---|---|---|
| `TMF-OASF 3015` loyalty.lifecycle.enrolment | `dea:information-system-function-loyalty-lifecycle-enrolment` (new ISF record, identity-and-access domain) | new-record CR required |
| `TMF-OASF 3016` loyalty.lifecycle.tier_progression | `dea:information-system-function-loyalty-lifecycle-tier-progression` (new ISF record) | new-record CR required |
| `TMF-GB1033 F-1842` redemption.multi_currency.validate | nearest existing: `dea:information-system-function-customer-relationship-management-crm-system-customer-service-marketing-execute-entitlement-validation-on-case` | existing record (planned) — semantic fit to be confirmed by owner in the spec PR |
| `TMF-OASF 3020/3021/2046/2051` (remaining loyalty skills) | new ISF records per skill, or nearest existing ISF/CAP record where semantics fit | new-record CRs required |
| `bound_business_capability: "Customer Data Management"` | `capabilities:capability-customer-management-f3n8wb` | existing, active/canonical |
| `bound_core_task: "Member lifecycle orchestration"` | `processes:process-pr-improve-t6uvan` — *Operate Customer Retention Programs* | proposed OP-6 — confirm in spec PR |
| `bound_core_task: "Real-time redemption validation"` | `processes:process-pr-operate-bbe384` — *Manage Customer Relationship* | proposed OP-6 — confirm in spec PR |
| `etom_process_ref: "1.1.1.2 Become Customer"` | `processes:process-pr-build-nygvw7` — *Build Customer Acquisition Channels* (alternative: `processes:process-pr-activate-6qzuve` — *Onboard Regulated Party Relationship*) | proposed OP-6 — confirm in spec PR |
| `source_taxonomy` values | `catalog_ref` blocks pinning `dea-catalog-system-functions` (declared version 1.3) / `dea-catalog-business-capabilities` (version assigned at spec-PR time from its CATALOG.yaml) | mechanical |
| extension URIs (skill-discovery, environment-instances, model-governance) | same names under `https://github.com/Agentic-Operation/.github/extensions/` | decided OP-1 |

All proposed BP targets are record-level `candidate` but index-level `state: canonical`
(CR-022 index-truth verdict), so they are referenceable under the I-1 classifier.

## 5. Transition and merge ordering

1. This mapping + the tooling re-base (agent-conformance PR #6) land first; `run-all.sh`
   carries a **transition guard** (keyed on the presence of `catalog_ref` blocks, no
   legacy tokens) that skips per-artifact gates while the cloned spec examples are not
   yet re-based. The guard is removed by a follow-up PR once all spec PRs have merged.
2. Spec-repo PRs land in order: `agent-profile-management` → `agent-bootstrap-management`
   → `agent-discovery-card` → `agent-registry` (registry PR #5 is already decoupled from
   the remote example via a self-contained OpenDEA fixture, so it is order-independent
   apart from depending on the re-based `card_validate`).
3. Each spec PR re-bases: `spec/SPEC-44X.md`, `schemas/*.json` (identifier patterns),
   `examples/loyalty-agent/*`, `conformance-kit/` validator copies, `docs/`, README,
   CHANGELOG, and retires the `delta-vs-TMF44X.md` annex into a migration note.
4. Cross-repo CI (`cross-triad` jobs, `run-all.sh`) is green again only after all spec
   PRs have merged; intermediate states are expected and documented in each PR.

## 6. Decision record (2026-12-21)

All open points decided by the owner in review session:

| OP | Decision | Implementation |
|---|---|---|
| OP-1 | Extension namespace host = **Agentic-Operation** (`https://github.com/Agentic-Operation/.github/extensions/`) | `validators/opendea_refs.py` `EXT_NS`; registry fixture; spec PRs |
| OP-2 | **Keep** Spec-443/444/445 names, `SPEC44X_SCHEMAS` env vars, `spec44X_*_ref` fields | no rename in this programme; separate CR if ever desired |
| OP-3 | IG1412 replaced by **aocl `autonomy_assessment` block** (L1–L5 label retained; vectors + HITL/HOTL/HOOTL + assessment_ref) and **agent-foundry patterns + ISF `parent_function` decomposition** for the component model | profile-spec PR implements; shape as §2 |
| OP-4 | SID label = **`opendea-information-model`** | card spec + schema PR |
| OP-5 | **Rename approved**: `component_relationship` ∈ `standalone \| component-hosted \| component-adjacent` + `executing_component_refs` | all three spec PRs + validators |
| OP-6 | Validator proposes BP ids (§4); owner confirms in the spec PR | spec PRs carry the confirmation request |
| OP-7 | **Owner files** the technehub-labs side: CR-025 (CR-012 amendment, reference-block standard) and CR-024 adoption | handover package: `docs/handover/CR-025-proposed-catalog-reference-block-standard.md`, `docs/handover/CR-024-cross-catalog-referential-integrity.md` (this repo, PR #6) |

## 7. Verification plan (per repo PR)

- `python3 -m pytest tests/ -q` in agent-conformance (25 tests: I-1 + I-0 primitives).
- Per-artifact validators pass on the re-based worked examples; legacy-shaped ids fail
  with the new messages (covered by `tests/test_opendea_refs.py`).
- `run-all.sh` end-to-end green after all spec PRs merge; transition guard removed.
- `grep` for legacy identifier tokens in code/schemas/examples returns only migration
  documentation (this file, plan documents, pilot report, handover package).
