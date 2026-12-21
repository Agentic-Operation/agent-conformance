# AO-ATP-004 — OpenDEA-Referenced Agent Operations Implementation Plan

| Field | Value |
|---|---|
| Identifier | AO-ATP-004 |
| Title | OpenDEA-Referenced Agent Operations Implementation Plan |
| Version | 0.1.0 |
| Status | Draft for Review |
| Authority | Agentic-Operation |
| Classification | Non-normative planning artefact; no schema, semantics or governance changes by itself |
| Filed in | `Agentic-Operation/agent-conformance` `docs/` (delivery copy; proposed canonical home: `Agentic-Operation/.github` `docs/transformation/`) |
| Parent guidance | [AO-ATP-001](https://github.com/Agentic-Operation/.github/blob/main/docs/transformation/AO-ATP-001-enterprise-architecture-and-service-delivery-transformation-playbook.md) |
| Related register | [AO-ATP-002](https://github.com/Agentic-Operation/.github/blob/main/docs/transformation/AO-ATP-002-cross-programme-integration-and-dependency-register.md) — cross-programme integration and dependency register (Agentic-Operation ↔ AOP ↔ OpenDEA) |
| Conceptual baseline | [AO-CBC-001](https://github.com/Agentic-Operation/.github/blob/main/docs/architecture/AO-CBC-001-conceptual-baseline.md) |
| Assurance baseline | [AO-TM-001](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-TM-001-agentic-operations-trust-model.md), [AO-OAR-001](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-OAR-001-operational-assurance-review.md) |
| Decision record | D1–D3 resolved in review session (see §3) |

## 1. Purpose

This plan closes the gaps identified in the Agentic-Operation ↔ OpenDEA review session
(cross-artifact validation, semantic interoperability, version evolution, deployment
representation, protocol interoperability, governance-to-runtime controls, and the
operational lifecycle) **using only OpenDEA cardinal catalogs as the semantic reference**.
No TMF asset (TMF443/444/445, GB1033, OASF, eTOM, SID, IG1412, TMF Open APIs, ODA) is
referenced by any asset produced under this plan.

It is a planning artefact: it sequences implementations across the `technehub-labs`
(OpenDEA) and `Agentic-Operation` organizations without changing the authority, semantics,
schemas or governance of either programme (per AO-CBC-001 §1).

## 2. Principles and non-goals

- **OpenDEA cardinal catalogs are the sole semantic authority.** Each concept lives in
  exactly one cardinal catalog; consuming assets *reference*, never redefine.
- **Agentic-Operation repositories provide tooling only**: agent instance registry,
  runtime control plane, conformance validators, CI.
- **Non-goals:** no parallel specification triad; no external taxonomy identifiers in
  agent records; external standards appear, if ever, only as informative crosswalks
  (out of scope for this plan).

## 3. Decision resolutions (review session)

- **D1 — Agent instance records live in `Agentic-Operation/agent-registry`**
  (card register/search/versions/verify, `environment-instances`, `/.well-known/woa.json`).
  Their semantic references point to OpenDEA catalog entity IDs.
- **D2 — The runtime control plane is distributed across Agentic-Operation repositories**
  (role table in §5).
- **D3 — Proceed: Phase 1 (cross-catalog referential-integrity validator, I-1) is the
  first implementation**, starting after this plan is reviewed and approved.

## 4. Reference mapping (concept → OpenDEA authoritative catalog)

| Concept | OpenDEA reference (technehub-labs) |
|---|---|
| What an agent does (tasks, scope) | `dea-catalog-business-processes` — `dea:BusinessProcess` (145 canonical L2 processes, intent/ECF-classified, inputs/outputs bridging to information assets) |
| Capabilities | `dea-catalog-business-capabilities` — `CAP` (L3) |
| Granular functions automating processes | `dea-catalog-system-functions` — `dea:InformationSystemFunction` (L5), F2→F4 `parent_function` decomposition, `business_alignment`, `executing_components` |
| Data inputs, SLAs, ownership | `dea-catalog-data-products` — `dea:DataProduct` (L4, SLA-backed, owner/steward, provenance ladder) |
| Information contracts, sensitivity | `dea-catalog-information-assets` — `dea:InformationAsset` (L4) + information-class crosswalks |
| Performers incl. AI agents | `dea-catalog-actors` — `dea:Actor` (L3) |
| Deployable units / runtime placement | `dea-catalog-application-components` — `dea:InformationSystemComponent` (L5) + infrastructure/platform-service catalogs |
| Interaction boundaries / APIs | `dea-catalog-integration-interfaces` — `dea:IntegrationInterface` (L5) + information-system-services |
| Enforceable constraints | `dea-catalog-guardrails` — `dea:Guardrail` (L2), enforcement maturity `advisory \| automated-warn \| automated-block \| platform-enforced` |
| Autonomy maturity, human-interaction model | `aocl` — L1–L5 closed-loop maturity, HITL/HOTL/HOOTL interaction models |
| Agent patterns, platforms, orchestration | `dea-catalog-agent-foundry` (L1 reference catalog, alpha) |
| Entity identity / lifecycle / conformance rules | `dea-governance` (DEA-ID-000, CR-012 EGV-001..012), `dea-metamodel`, `dea-architecture-framework` (OpenDEAM) |

## 5. Agentic-Operation repository roles (D2)

| Repository | Role in this plan |
|---|---|
| **agent-registry** (D1) | System of record for agent instance records, environment instances, WoA discovery; records carry OpenDEA references |
| **agent-rollout-controller** | Deploy / upgrade / rollback / reconfigure / suspend / terminate + per-environment inventory |
| **agent-orchestrator** | Multi-agent control plane; approval/intervention wiring per aocl HITL/HOTL/HOOTL |
| **agent-conformance** (this repo) | Shared validators incl. new catalog-reference checks (C21–C24); `run-all.sh` extended to fetch OpenDEA `CATALOG.yaml` indexes; home of this plan |
| **model-authority** | Model record governance; deprecation → re-validation webhooks (pattern reused for I-9) |
| **tool-mcp-manager** | MCP server/tool binding registration, auth scopes, health |
| **agent-bootstrap-management / agent-profile-management / agent-discovery-card** | Onboarding/scaffolding, profile and discovery-card tooling — subject to I-0 re-basing (§6) |
| **agent-standard-docs / .github** | Published docs; org-level standards, ADRs |

## 6. Implementation register

| ID | Implementation | Owning side |
|---|---|---|
| **I-0** | **Schema re-basing**: replace TMF-derived identifiers in agent artifacts with OpenDEA references — skill IDs (`TMF-OASF`/`TMF-GB1033`) → ISF/CAP entity IDs; `tmForumApiRef` → IFI/ISS references; SID entities → IA IDs; eTOM mappings → BP process IDs; IG1412 L1–L5 → aocl assessment references; ODA components → ISC/APC references; deontic tokens → GRD references | Agentic-Operation: profile/bootstrap/card repos, agent-registry schema, agent-conformance |
| **I-1** | **Cross-catalog referential-integrity validator + reusable CI workflow**: every reference (`source_id`/`target_id`, `enabled_processes`, `realized_capabilities`, `executing_components`, BP↔IA input/output bridges, classification crosswalks) resolves in the *pinned* dependency catalog version, with `lifecycle_status` checks (retired/planned not referenceable for production-bound assets) | technehub-labs: `dea-governance`/`dea-metamodel` tooling; reusable workflow consumed by each catalog's CI (per-catalog gates already exist: schema + `CATALOG.yaml` regenerator strict gate) |
| **I-2** | **Standard catalog reference block** `{catalog, pinned_version, entity_id, lifecycle_status, role}` via CR amending CR-012 | technehub-labs: `dea-governance` |
| **I-3** | **Crosswalk completions** via `relationship-instance.schema.json` (the IA classification-crosswalk pattern): add ISF↔DP, ISF↔IA, Actor↔ISF/BP/CAP, GRD↔ISF/Actor. ISF↔CAP (`realized_capabilities`), ISF↔BP (`enabled_processes`) and BP↔IA (CR-BP-94-EXT-12) already exist. Many-to-one capability mapping is native via ISF `parent_function` F2→F4 | technehub-labs catalogs |
| **I-4** | **Pin enforcement** in CI: consumers pin catalog versions (mirroring each catalog's `dependencies.yaml` / `metamodel-pointer.yaml`); CI fails on pin drift or lifecycle change of a referenced entity | I-1 validator + consuming repos |
| **I-5** | **Agent deployment records** in agent-registry (D1): environment instances referencing ISC/APC components, IFI boundaries, ISS/DP dependencies with the data product's SLA attached | Agentic-Operation: agent-registry |
| **I-6** | **Interface records as IFI entities** with protocol + version + schema references; capability negotiation resolves to the same ISF/CAP IDs across interfaces; fallback rules expressed as GRD records + aocl interaction model. No new protocol specification in catalogs | technehub-labs: integration-interfaces; Agentic-Operation: tool-mcp-manager |
| **I-7** | **Guardrail-driven runtime controls**: governance requirements map to GRD records; maturity-driven minimums (aocl L3+ loops on mission-critical ISFs ⇒ GRD at `automated-block` or `platform-enforced`); approval/intervention controls per aocl HITL/HOTL/HOOTL; policy-as-code bundle pins on deployment records | technehub-labs: guardrails, aocl; Agentic-Operation: orchestrator, rollout-controller |
| **I-8** | **Runtime control-plane endpoints**: deploy / upgrade / rollback / reconfigure / suspend / terminate + per-environment inventory with `lifecycle_state` (active \| canary \| rolled-back \| suspended \| terminated \| retired), synced to registry environment-instances | Agentic-Operation: rollout-controller, orchestrator, agent-registry |
| **I-9** | **Retirement triggers**: an OpenDEA `lifecycle_status` change (retired DP/ISF/IA/GRD/CAP) emits a re-validation webhook for every dependent agent record, using the model-authority webhook pattern; dependency graph built from I-1 resolved references | technehub-labs catalogs → Agentic-Operation: model-authority, agent-conformance |

## 7. Phases and acceptance criteria

| Phase | Content | Acceptance criteria |
|---|---|---|
| **0** | Ratify D1–D3 (resolved, §3); ADRs in `dea-governance` and `Agentic-Operation/.github`; OpenDEAM allocation CRs only if new record types are required | ADRs merged |
| **1** *(first implementation, per D3)* | **I-1** cross-catalog referential-integrity validator + reusable CI workflow, piloted on the BP↔IA input/output bridges (145 processes, CR-BP-94-EXT-12) and ISF `business_alignment`/`executing_components` references | CI fails on dangling references, references to retired/planned entities, and version-pin drift |
| **2** | **I-0** schema re-basing + **I-2** reference-block standard (CR amending CR-012) | agent-registry records validate against OpenDEA references; zero TMF-derived identifiers remain in agent instance records |
| **3** | **I-3** crosswalk completions + **I-4** pin enforcement | new relationships pass I-1; pin drift detected in CI |
| **4** | **I-5/I-6** agent deployment and interface records in agent-registry; **C21–C24** catalog-reference checks in agent-conformance (`crosscheck.py`, `run-all.sh` fetches pinned OpenDEA `CATALOG.yaml` indexes) | `run-all.sh` validates agent records against pinned OpenDEA indexes end-to-end |
| **5** | **I-7/I-8** guardrail-driven runtime controls + control-plane endpoints | suspend/terminate/rollback exercised in conformance tests; GRD maturity minimums enforced at deploy |
| **6** | **I-9** retirement triggers + CR-012 conformance evidence + metrics (`dea-catalog-metrics`) | retiring a catalog entity triggers dependent-agent re-validation end-to-end |

## 8. Review points (to scrutinize before approval)

1. **I-0 touches the Spec-443/444/445 repositories**, which currently embed TMF-derived
   identifiers — confirm whether to re-base them or quarantine them as legacy tooling only.
2. **D1 identity join:** agent-registry records ↔ `dea:Actor` (AI agents) in
   `dea-catalog-actors` — confirm which side is authoritative for identity vs. semantics.
3. **Phase 1 home:** `dea-governance` tooling vs. `dea-metamodel` scripts.
4. **Renames in flight** in technehub-labs (CR-IS-CAT-01 `system-functions` →
   `information-system-functions`; CR-IS-CAT-02 `application-components` →
   `information-system-components`): this plan uses canonical names and tolerates legacy URLs.
5. **Sequencing:** Phase 1 produces the dependency graph that I-4 and I-9 consume; any
   reordering must preserve that dependency.

## 9. Relationship to existing artefacts

- Extends [AO-ATP-002](https://github.com/Agentic-Operation/.github/blob/main/docs/transformation/AO-ATP-002-cross-programme-integration-and-dependency-register.md)
  with an implementation sequence for the OpenDEA-facing dependencies it registers.
- Runtime controls (I-7/I-8) implement the **Intervention and Containment** and
  **Fail Closed Under Uncertainty** invariants of [AO-TM-001](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-TM-001-agentic-operations-trust-model.md).
- Conformance evidence (Phase 6) follows [AO-OAR-001](https://github.com/Agentic-Operation/.github/blob/main/docs/assurance/AO-OAR-001-operational-assurance-review.md)
  and technehub-labs CR-012 (EGV-001..012).

## 10. Delivery addendum (2026-12-21)

- **Phase 1 (I-1) is delivered in this repository** — `validators/check_cross_catalog_refs.py`, `tests/test_check_cross_catalog_refs.py`, `.github/workflows/cross-catalog-refs.yml`, `docs/XREF-PILOT-2026-12-21.md` — rather than in `technehub-labs/dea-governance` as §6/§7 originally proposed: the session's commit-signing service refuses technehub-labs repositories (HTTP 403). Owner decision, 2026-12-21.
- The technehub-labs adoption path is unchanged in substance: **CR-024** (cross-catalog referential-integrity validator) remains proposed for `dea-governance`, and per-catalog gate wiring plus pilot-finding remediation remain follow-up CRs in the owning catalogs.
- Review point 3 (Phase 1 home) is thereby resolved empirically: pilot home = `agent-conformance`; org-wide adoption home = `dea-governance` via CR-024.

## 11. Phase 2a addendum (2026-12-21)

- Owner decision: **full I-0 re-base now** (review point 1 resolved in favour of re-basing rather than quarantining the spec repos).
- Delivered in this PR: the governing **I-0 re-base mapping specification** (`docs/AO-ATP-004-I0-rebase-mapping.md`, incl. worked-example mapping and the §6 decision record resolving OP-1..OP-7) and the **tooling-layer re-base**: new shared `validators/opendea_refs.py` (OpenDEA id shapes, guardrail refs, I-2 catalog reference block, ratified extension namespace — OP-1: `Agentic-Operation/.github` host), re-based `profile_lint.py` / `bootstrap_validate.py` / `card_validate.py`, `crosscheck.py` docstring delegation to the I-1 validator, a transitional `run-all.sh` guard (keyed on `catalog_ref` presence, removed after the spec PRs land), and `tests/test_opendea_refs.py` (13 tests; 25 total with I-1). Technehub-labs handover package (OP-7): `docs/handover/CR-025-proposed-catalog-reference-block-standard.md` + `docs/handover/CR-024-cross-catalog-referential-integrity.md` for owner filing.
- Spec-repo PRs (`agent-profile-management` → `agent-bootstrap-management` → `agent-discovery-card` → `agent-registry`) implement the mapping next; merge ordering and the transition guard are specified in mapping §5.
- I-2 substance (catalog reference block) is embedded in the re-base via `catalog_ref`; the CR-012 amendment for `technehub-labs/dea-governance` is drafted in mapping §2/§3 and awaits owner filing (session signing refuses technehub-labs repos).
