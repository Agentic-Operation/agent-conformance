> **Handover copy (OP-7, owner decision 2026-12-21):** file this CR in `technehub-labs/dea-governance`.
> Source files are available in `Agentic-Operation/agent-conformance` PR #6 (`validators/` layout) and staged locally on branch `vibe/phase1-xref-validator-fa51f7` (`registers/` layout).
> Path references below use the `dea-governance` layout (`registers/`, `.github/workflows/`, `docs/reports/`).

# CR-024: Cross-Catalog Referential-Integrity Validator (AO-ATP-004 Phase 1 / I-1)

| Field | Value |
|---|---|
| CR id | CR-024 |
| Owner | Emmanuel A. Otchere |
| Author | TechNeHub Labs — prepared with AI assistance under owner direction; owner review required before merge |
| Reviewer | Emmanuel A. Otchere (pending) |
| Status | Proposed |
| Date | 2026-12-21 |
| Scope | `registers/check_cross_catalog_refs.py`, `registers/test_check_cross_catalog_refs.py`, `.github/workflows/cross-catalog-refs.yml`, `docs/reports/XREF-PILOT-2026-12-21.md`, `change-requests/README.md`, `CHANGELOG.md` |
| Related | AO-ATP-004 (Agentic-Operation/agent-conformance PR #4, merged 2026-12-21) §6 I-1 and §7 Phase 1; CR-013 / CR-014 (portfolio register and reconciler conventions); CR-021 (R6 pin-truth); CR-022 (index-truth verdict: `state: canonical` precedence over record-level `lifecycle_status: candidate`) |

## Objective

Deliver **I-1** of the merged AO-ATP-004 implementation plan: an org-wide,
offline, reusable **cross-catalog referential-integrity validator** plus its
unit tests, a reusable CI workflow, and pilot evidence against the real
catalogs. The validator closes the gap left by the existing per-catalog
gates (which validate each catalog's own records, pointer files and CR
documents) by checking that **entity identifiers referenced across catalog
boundaries actually resolve**, in the pinned catalog versions, to entities
in a referenceable state.

No TMF asset is referenced anywhere in this change; all reference targets
are OpenDEA cardinal catalogs per the AO-ATP-004 principle.

## Rules delivered (XREF-001..005)

| Rule | Severity | Meaning |
|---|---|---|
| XREF-001 | error | dangling reference — id prefix maps to a provided catalog but the id is absent from its index |
| XREF-002 | error | reference to a retired / deprecated / archived target |
| XREF-003 | warning (error under `--strict`) | reference to a non-active target (planned / candidate / proposed / draft / in_review / research) |
| XREF-004 | error | version-pin drift (`--expect-version repo=version` mismatch) |
| XREF-005 | info (error under `--require-all`) | unresolved reference whose target catalog was not provided, or unknown prefix |

## Referenceability semantics (calibrated against the catalogs' own indexes)

1. **CATALOG.yaml `catalog.entities[]` is authoritative when present** — its
   `state` wins over record-level `lifecycle_status`. This implements the
   CR-022 index-truth verdict: BP canonical records carry
   `lifecycle_status: candidate` while the index declares `state: canonical`;
   admission state wins, so those records are referenceable.
2. Catalogs without CATALOG.yaml (e.g. `dea-catalog-system-functions`) are
   indexed from their records and from `entities/**/index.yaml` declaration
   files (keys `id` / `domain`); record-level `lifecycle_status` governs.
3. `entities/**/index.yaml` files are declarations, never reference sources;
   `**/research/` files are excluded from indexing and sources by default
   (`--include-research` opts in).
4. Record-local `dea:relationship-*` ids are exempt from resolution.
5. **Temporal semantics (identity in time).** The rules evaluate references as
   assertions made at reference time against pinned catalog states. Findings on
   a re-run against newer catalog states (XREF-002/003/004) are re-validation
   signals for continued use — they do not retroactively invalidate the
   referencing artifact's rooted identity (`id` + `uuid` + `version` + CID),
   which remains immutable and traceable. References are one-way and embedded
   in the referencing artifact (catalogs never store back-references), resolution
   is as-of-pin, and runtimes never resolve catalog references. See CR-025
   (proposed EGV-013) for the normative statement.

## Pilot evidence

Full report: [`docs/reports/XREF-PILOT-2026-12-21.md`](../docs/reports/XREF-PILOT-2026-12-21.md).
Seven catalog clones provided; sources restricted to the AO-ATP-004 §7 pilot
surfaces (BP↔IA bridges, ISF `business_alignment` / `executing_components`).

- **12,231 entities indexed; 16,724 references checked** in ~19 s, fully offline.
- **83 errors**: 82 XREF-001 dangling references (17 distinct ids, all from
  `dea-catalog-system-functions`: 13 legacy `dea:process-*` ids vs BP's current
  `processes:*` scheme, and 4 ISF function ids with no records) and 1 XREF-002
  (BP `processes:pc-ge-conceive-b5xwpd` references retired
  `processes:process-ge-conceive-e6jx6s`).
- 1,405 XREF-003 warnings (ISF-internal references to `planned` targets) and
  1,929 XREF-005 info (target catalogs not provided in the pilot).
- Calibration removed the initial false-positive classes (BP record-level
  `candidate` noise, research-file references, ISF domain ids): the remaining
  findings are real gaps, with remediation owned by the owning catalogs' CRs.

## Acceptance criteria (AO-ATP-004 §7 Phase 1)

- [x] Validator + reusable CI workflow delivered in `dea-governance/registers` and `.github/workflows`.
- [x] 12 offline unit tests pass (`python3 -m pytest registers/test_check_cross_catalog_refs.py -q`).
- [x] Pilot run against real catalog clones produces a machine-readable report (`--json` / `--out`).
- [x] Gate semantics demonstrated: exit 1 on dangling references, retired targets and pin drift; `--strict` / `--require-all` escalate warnings/info to errors.
- [ ] Per-catalog gate wiring (each catalog calls `cross-catalog-refs.yml`) — follow-up CRs per catalog.
- [ ] Remediation of pilot findings — follow-up CRs in `dea-catalog-system-functions` and `dea-catalog-business-processes`.

## Provenance

Prepared with AI assistance (Mistral Vibe coding session) under the owner's
direction, implementing the merged AO-ATP-004 plan. All findings were verified
against the actual catalog clones listed in the pilot report; no finding is
asserted without a machine-generated reference trail (`source_file`, `field`,
`ref` in the JSON report). Owner review is required before merge per EGV-008
and the repository's authorship cardinal rule.
