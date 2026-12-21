# AO-ATP-004 I-0 — Re-base Mapping Specification

| Field | Value |
|---|---|
| Document | AO-ATP-004-I0-rebase-mapping |
| Version | 0.1.0 |
| Status | Draft for review — governs the spec-repo re-base PRs |
| Parent | [AO-ATP-004](./AO-ATP-004-opendea-referenced-agent-operations-implementation-plan.md) §6 I-0, §10 delivery addendum |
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

| Legacy identifier (source label) | OpenDEA target | Owning catalog | Shape enforced by |
|---|---|---|---|
| `TMF-OASF <n>` skill ids | `dea:information-system-function-*` (granular function) | `dea-catalog-system-functions` | `opendea_refs.OPENDEA_ID` |
| `TMF-GB1033 F-xxxx` function ids | `capabilities:capability-*` (business capability) or ISF id per semantic fit | `dea-catalog-business-capabilities` / `dea-catalog-system-functions` | `opendea_refs.OPENDEA_ID` |
| `EXTENSION-<id>` | No separate extension namespace: new entities are proposed through the owning catalog's evidence-gated CR process; interim ids use the OpenDEA shape with `lifecycle_status: planned/candidate` (flagged non-active by the I-1 gate until admitted) | owning catalog | I-1 XREF-003 |
| `tmForumApiRef` ("TMF629 v4" style) | `integration_interface_ref` = `dea:IntegrationInterface` id (or information-system-service id) + catalog_ref | `dea-catalog-integration-interfaces` / `dea-catalog-information-system-services` | `opendea_refs` |
| SID `entities` / `format: tmforum-sid` | information-model / information-asset refs + catalog_ref | `dea-catalog-information-models` / `dea-catalog-information-assets` | `opendea_refs` (OP-4) |
| `etom_process_ref` (e.g. "1.1.1.2 Become Customer") | `business_process_ref` = `processes:*` / `dea:process-*` id + catalog_ref | `dea-catalog-business-processes` | `opendea_refs` |
| `bound_business_capability` (GB1022 name) | `capabilities:capability-*` id + catalog_ref | `dea-catalog-business-capabilities` | `opendea_refs` |
| ODP-EL embargo/burden tokens | `dea:guardrail-*` ids + catalog_ref, with enforcement maturity | `dea-catalog-guardrails` | `opendea_refs.GUARDRAIL_ID` |
| IG1412 autonomy L1–L5 + MUI | L1–L5 scale **retained as label**; authority becomes an `autonomy_assessment` block: `{aocl_level, vectors {goal_decisioning, data_veracity, feedback_intelligence}, interaction_model (HITL/HOTL/HOOTL), assessment_ref}` + catalog_ref to `aocl` | `aocl` | mapping review (OP-3) |
| IG1412 8-component agent model | agent-foundry pattern refs + ISF `parent_function` decomposition | `dea-catalog-agent-foundry`, `dea-catalog-system-functions` | OP-3 (owner semantics required — not mechanical) |
| `oda_relationship` (Standalone / Agentified ODA Component / ODA-Adjacent) | `component_relationship` ∈ `standalone \| component-hosted \| component-adjacent` + `executing_component_refs` = `dea:information-system-component-*` ids | `dea-catalog-application-components` | OP-5 (rename decision) |
| Extension URIs `https://github.com/tmforum-agents/extensions/*` | `https://github.com/technehub-labs/dea-catalog-agent-foundry/extensions/*` (proposed) | `dea-catalog-agent-foundry` | OP-1 (ratification) |
| Spec identities Spec-443/444/445 + `delta-vs-TMF44X.md` annexes | Spec names retained for repo/CI continuity (OP-2); annexes retired into one migration note per repo; normative TMF references removed | — | OP-2 |

## 3. Field-level mapping (renames)

Default rule: **field names kept, values re-based, `catalog_ref` added**. Renames only
where the name is TMF-branded:

| Current field | Re-based field | Notes |
|---|---|---|
| `source_taxonomy` (enum of taxonomy names) | `catalog_ref` (object, I-2 block) | Replaces the enum entirely; the owning catalog *is* the taxonomy authority |
| `tmForumApiRef` | `integration_interface_ref` | IFI/ISS entity id + catalog_ref |
| `etom_process_ref` | `business_process_ref` | BP entity id + catalog_ref |
| `oda_relationship` | `component_relationship` | OP-5; conditional logic (data contracts when ≠ standalone) preserved |
| `defaultDataContracts[].format: tmforum-sid` | `format: opendea-information-model` | OP-4; `openapi`/`json-schema`/`custom` unchanged |
| `security.deontic_embargoes` / `deontic_burdens`, card `deonticConstraints.embargoes/burdens` | names kept; values become `dea:guardrail-*` refs + catalog_ref | L3+ ≥1-each rule retained; enforcement maturity from GRD record (I-7 linkage) |
| `classification.autonomy_level` | name kept (L1–L5 label); new sibling `autonomy_assessment` block | OP-3 |
| `bound_core_task` | name kept; value becomes a BP `processes:*` id + catalog_ref | Core tasks §4.1 become BP process references |
| `spec443_profile_ref` / `spec444_bootstrap_ref` | names kept pending OP-2 spec-rename decision | — |

## 4. Worked-example mapping (loyalty-agent)

The worked examples are re-based in the spec-repo PRs. Target ids below are proposals;
`planned` targets are intentionally flagged non-active by the I-1 gate until the owning
catalog admits them — this demonstrates the Phase 1 machinery working.

| Legacy skill (source label) | Proposed OpenDEA target | Status |
|---|---|---|
| `TMF-OASF 3015` loyalty.lifecycle.enrolment | `dea:information-system-function-loyalty-lifecycle-enrolment` (new ISF record, identity-and-access domain) | new-record CR required |
| `TMF-OASF 3016` loyalty.lifecycle.tier_progression | `dea:information-system-function-loyalty-lifecycle-tier-progression` (new ISF record) | new-record CR required |
| `TMF-GB1033 F-1842` redemption.multi_currency.validate | nearest existing: `dea:information-system-function-customer-relationship-management-crm-system-customer-service-marketing-execute-entitlement-validation-on-case` | existing record (planned) — semantic fit to be confirmed by owner |
| `TMF-OASF 3020/3021/2046/2051` (remaining loyalty skills) | new ISF records per skill, or nearest existing ISF/CAP record where semantics fit | new-record CRs required |
| `bound_business_capability: "Customer Data Management"` | `capabilities:capability-customer-management-f3n8wb` | existing, active/canonical |
| `etom_process_ref: "1.1.1.2 Become Customer"` | BP L2 process record id (exact `processes:*` id assigned in the spec PR from the BP catalog) | OP-6 |
| `source_taxonomy` values | `catalog_ref` blocks pinning `dea-catalog-system-functions` (declared version 1.3) / `dea-catalog-business-capabilities` (version assigned at spec-PR time from its CATALOG.yaml) | mechanical |
| extension URIs (skill-discovery, environment-instances, model-governance) | same names under the proposed OpenDEA extension namespace | OP-1 |

## 5. Transition and merge ordering

1. This mapping + the tooling re-base (agent-conformance PR) land first; `run-all.sh`
   carries a **transition guard** (keyed on the presence of `catalog_ref` blocks, no
   legacy tokens) that skips per-artifact gates while the cloned spec examples are not
   yet re-based. The guard is removed by a follow-up PR once all spec PRs have merged.
2. Spec-repo PRs land in order: `agent-profile-management` → `agent-bootstrap-management`
   → `agent-discovery-card` → `agent-registry` (registry tests are decoupled from the
   remote example and use a self-contained OpenDEA fixture, so they are order-independent).
3. Each spec PR re-bases: `spec/SPEC-44X.md`, `schemas/*.json` (identifier patterns),
   `examples/loyalty-agent/*`, `conformance-kit/` validator copies, `docs/`, README,
   CHANGELOG, and retires the `delta-vs-TMF44X.md` annex into a migration note.
4. Cross-repo CI (`cross-triad` jobs, `run-all.sh`) is green again only after all spec
   PRs have merged; intermediate states are expected and documented in each PR.

## 6. Open points (owner decisions required)

- **OP-1** Extension namespace ratification: proposed `https://github.com/technehub-labs/dea-catalog-agent-foundry/extensions/` — confirmed in `validators/opendea_refs.py` as `EXT_NS`; change here if the owner prefers another host.
- **OP-2** Spec renames: keep `Spec-443/444/445` names and `SPEC44X_SCHEMAS` env vars for continuity, or rename to OpenDEA-native names (repo names, CI vars, field names like `spec443_profile_ref` all affected). This mapping keeps names; renaming is a separate CR.
- **OP-3** IG1412 component model and autonomy semantics: the `autonomy_assessment` block shape and the replacement for the 8-component model need owner semantics — not mechanical; proposed for a dedicated review before the profile-spec PR.
- **OP-4** SID replacement label: `format: opendea-information-model` vs `opendea-information-asset` (structure vs consumption form — the IA catalog distinguishes these).
- **OP-5** `oda_relationship` → `component_relationship` rename and value vocabulary.
- **OP-6** Exact BP process ids for the worked example's `business_process_ref` values.
- **OP-7** I-2 CR-012 amendment filing in `technehub-labs/dea-governance` — the session's commit signing refuses technehub-labs repos (HTTP 403); the amendment text is drafted in §2/§3 of this document and must be filed by the owner.

## 7. Verification plan (per repo PR)

- `python3 -m pytest tests/ -q` in agent-conformance (25 tests: I-1 + I-0 primitives).
- Per-artifact validators pass on the re-based worked examples; legacy-shaped ids fail
  with the new messages (covered by `tests/test_opendea_refs.py`).
- `run-all.sh` end-to-end green after all spec PRs merge; transition guard removed.
- `grep` for legacy identifier tokens in code/schemas/examples returns only migration
  documentation (this file, plan documents, migration notes).
