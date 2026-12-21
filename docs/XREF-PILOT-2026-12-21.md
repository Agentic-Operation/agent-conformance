# Cross-Catalog Referential-Integrity Pilot — 2026-12-21

| Field | Value |
|---|---|
| Report id | XREF-PILOT-2026-12-21 |
| Validator | `validators/check_cross_catalog_refs.py` (AO-ATP-004 Phase 1 / I-1) |
| Status | Pilot evidence — findings are real gaps, remediation owned by catalog CRs |
| Date | 2026-12-21 |
| Delivery | Pilot home: `Agentic-Operation/agent-conformance` (owner decision 2026-12-21 — session commit signing refuses technehub-labs repos, HTTP 403). Original home proposal: `technehub-labs/dea-governance` CR-024; adoption there follows via the owner's CR process |
| Source catalogs scanned | `dea-catalog-business-processes`, `dea-catalog-system-functions` (AO-ATP-004 §7 pilot surfaces) |

## 1. Run parameters

Seven catalog clones provided as reference targets; sources restricted to the two
pilot surfaces (BP<->IA bridges per CR-BP-94-EXT-12, ISF `business_alignment` /
`executing_components`). Default severity policy (no `--strict`, no `--require-all`);
research files and index files excluded from source scanning per the validator's
calibration rules.

## 2. Coverage

| Catalog (reference target) | Entities indexed |
|---|---|
| `dea-catalog-application-components` | 1,043 |
| `dea-catalog-business-capabilities` | 43 |
| `dea-catalog-business-processes` | 3,723 |
| `dea-catalog-data-products` | 2,557 |
| `dea-catalog-information-assets` | 4,198 |
| `dea-catalog-information-classes` | 8 |
| `dea-catalog-system-functions` | 659 |

- Entities indexed: **12,231**
- References checked: **16,724** (record-local `dea:relationship-*` ids exempt: 0)
- Reference target classes: {"active": 10687, "retired": 1, "non-active": 1405, "unknown": 2620}

## 3. Findings summary

| Rule | Severity | Count | Meaning |
|---|---|---|---|
| XREF-001 | error | 82 | dangling references (prefix maps to a provided catalog) |
| XREF-002 | error | 1 | reference to a retired/deprecated target |
| XREF-003 | warning | 1405 | reference to a non-active (planned) target |
| XREF-005 | info | 1929 | unresolved; target catalog not provided / unknown prefix |
| **Total errors** | | **83** | gate fails (exit 1) |

## 4. Error detail

### 4.1 XREF-002 — retired target referenced (1)

- `processes:pc-ge-conceive-b5xwpd` (dea-catalog-business-processes, field `processes[0]`) references `processes:process-ge-conceive-e6jx6s`, which is **retired** in `dea-catalog-business-processes`. File: `github__technehub-labs__dea-catalog-business-processes/entities/v1-alpha/ge-conceive/processes-pc-ge-conceive-b5xwpd.yaml`

### 4.2 XREF-001 — dangling references (82 findings, 17 distinct ids, all from `dea-catalog-system-functions`)

| Distinct dangling id | Assessment |
|---|---|
| `dea:information-system-function-authorization` | ISF function referenced but no record exists (catalog still scaffold/planned) |
| `dea:information-system-function-identity-deprovisioning` | ISF function referenced but no record exists (catalog still scaffold/planned) |
| `dea:information-system-function-identity-provisioning` | ISF function referenced but no record exists (catalog still scaffold/planned) |
| `dea:information-system-function-session-management` | ISF function referenced but no record exists (catalog still scaffold/planned) |
| `dea:process-acquire-and-onboard-agents` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-audit-policy-compliance` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-coordinate-collaboration` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-customer-insight-and-retention` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-improve-policy-and-control-framework` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-improve-technology-platforms` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-mobilize-licensed-workforce` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-onboard-regulated-party-relationship` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-operate-financial-reporting-and-disclosure` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-operate-general-ledger` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-operate-service-delivery` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-operate-technology-platforms` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |
| `dea:process-run-accounts-receivable` | legacy `dea:process-*` id scheme (BP now uses `processes:*`) |

- Legacy `dea:process-*` ids: 13 distinct — the ISF scaffold's
  `enabled_processes` references use the legacy id scheme; `dea-catalog-business-processes`
  now mints `processes:*` ids (cf. BP `reconciliation/migration-id-map.yaml`).
  Remediation: ISF migration CR mapping legacy refs to current BP ids.
- ISF function ids without records: 4 distinct — referenced by sibling
  ISF functions but absent from the catalog's records (catalog is scaffold/planned).
  Remediation: ISF population CRs or reference removal.

## 5. Warnings and info (non-blocking in the pilot)

- **XREF-003 (1405)**: all from `dea-catalog-system-functions`;
  ISF records reference sibling functions/domains whose `lifecycle_status` is `planned`.
  True signal per AO-ATP-004 I-1: production-bound assets must not reference planned
  entities. Blocking under `--strict` once ISF population matures.
- **XREF-005 (1929)**: references whose target catalogs
  (metrics, actors, guardrails, ...) were not among the seven provided clones.
  Blocking under `--require-all` when the full portfolio is provided.

## 6. Calibration applied (validated against the catalogs' own records)

1. **CATALOG.yaml `state` precedence** — BP canonical records carry record-level
   `lifecycle_status: candidate` while the index declares `state: canonical`
   (CR-022 index-truth verdict: truthful, not a defect). Admission state wins;
   the pilot's BP internal references therefore raise no XREF-003.
2. **Research files excluded from sources** (BP `research/` candidate universes are
   non-canonical); opt-in via `--include-research`.
3. **`entities/**/index.yaml` declarations indexed** (ISF domain/function ids) and
   never scanned as sources.
4. **Record-local `dea:relationship-*` ids exempt** from resolution.

## 7. Follow-ups (outside this CR)

- Remediation CRs for §4 findings (owning catalogs: ISF, BP).
- Per-catalog gate wiring: call `cross-catalog-refs.yml` from each catalog's CI
  (reusable workflow in this PR); enable `--strict` / `--require-all` per catalog CR.
- AO-ATP-004 Phase 3 (I-4): org-wide pin enforcement building on this validator's
  `--expect-version` surface and the CR-021 R6 pin-truth audit.
