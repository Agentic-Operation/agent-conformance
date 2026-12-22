# CR-025 (proposed): Catalog Reference Block Standard — amendment to CR-012

> **Handover copy (OP-7, owner decision 2026-12-21):** file this amendment in `technehub-labs/dea-governance` as a CR amending CR-012 (Org-Wide General Entity Governance Standard). Drafted in `Agentic-Operation/agent-conformance` PR #6 (`docs/AO-ATP-004-I0-rebase-mapping.md` §2/§3); the session's commit signing refuses technehub-labs repos (HTTP 403), so filing is owner-side.

| Field | Value |
|---|---|
| CR id | CR-025 (proposed number; next after CR-024) |
| Owner | Emmanuel A. Otchere |
| Author | TechNeHub Labs — prepared with AI assistance under owner direction; owner review required before merge |
| Reviewer | Emmanuel A. Otchere (pending) |
| Status | Proposed |
| Date | 2026-12-21 |
| Amends | CR-012 (Org-Wide General Entity Governance Standard, EGV-001..012) |
| Related | AO-ATP-004 (Agentic-Operation/agent-conformance PR #4, merged) §6 I-2; CR-024 (I-1 validator); CR-021 (R6 pin-truth) |

## Objective

Add a normative **catalog reference block** requirement to CR-012: every reference
from one OpenDEA catalog record (or consuming asset) to an entity owned by another
catalog must carry a machine-checkable reference block, so that cross-catalog
references are resolvable, version-pinned and lifecycle-aware by construction.

## Proposed normative text (new EGV-013)

**EGV-013 — Catalog reference block.** Any reference to an entity owned by a
catalog other than the referencing record's owning catalog MUST be expressed as a
reference block with exactly these required keys:

| Key | Type | Rule |
|---|---|---|
| `catalog` | string | Owning repository name (`dea-catalog-*`, `dea-governance`, `dea-metamodel`, `dea-architecture-framework`, `dea-metaframework`, `aocl`) |
| `pinned_version` | string | Declared version of the owning catalog at reference time (from its `CATALOG.yaml` / index / `VERSION`); drift is a conformance failure |
| `entity_id` | string | OpenDEA entity id shape (`dea:*` / `processes:*` / `isf:*` / `capabilities:*`) |
| `lifecycle_status` | string | Target lifecycle state at reference time; `retired`/`deprecated` targets are non-conformant references, `planned`/`candidate` targets are non-conformant for production-bound assets |
| `role` | string | One of: `skill`, `capability`, `process`, `data`, `information`, `interface`, `component`, `guardrail`, `model`, `assessment` |

Referenceability follows the owning catalog's index `state` where declared
(`canonical` admission wins over record-level `lifecycle_status`, per the CR-022
index-truth verdict); otherwise the record-level `lifecycle_status` governs.

**Temporal semantics (identity in time).** A reference block is a **historical
assertion as of the referencing artifact's content identifier**: it records what
was referenced, in which catalog, at which pinned version, in which lifecycle
state, when the referencing artifact was rooted (`id` + `uuid` + `version` +
CID). Consequently:

1. **Upstream change does not retroactively invalidate the referencing
   artifact's rooted identity.** A catalog revision, retirement or re-id upstream
   cannot rewrite a reference already frozen into a content-addressed artifact;
   the original linkage remains traceable from the artifact itself.
2. **Upstream change triggers re-validation of continued use, not identity
   breakage.** Re-running the CR-024 gate against newer catalog states surfaces
   XREF-002/003/004 findings, which are re-validation signals for continued
   operation (and may require re-certification), not defects in the rooted
   artifact's identity.
3. **References are one-way and embedded.** The block travels inside the
   referencing artifact; owning catalogs never store back-references to
   consuming assets. "Which assets reference this entity?" is answered by
   scanning artifacts, not by upstream state — no hard link in either direction.
4. **Resolution is as-of-pin; runtime never resolves references.** Validation
   resolves a block against the pinned catalog state (historical resolution);
   a deployed runtime must not resolve catalog references at all, so upstream
   outages or changes cannot affect a running agent.

Enforcement: the cross-catalog referential-integrity validator (CR-024,
`check_cross_catalog_refs.py`, rules XREF-001..005) is the reference
implementation; per-catalog CI gates call the reusable workflow. Pin enforcement
extends the CR-021 R6 pin-truth audit to catalog-to-catalog pins.

## Background

Phase 1 of AO-ATP-004 (merged PR #4/#5 in Agentic-Operation/agent-conformance)
piloted the validator against seven real catalogs: 12,231 entities indexed,
16,724 references checked, 83 genuine errors (82 dangling legacy references in
`dea-catalog-system-functions`, 1 retired target referenced in
`dea-catalog-business-processes`). The pilot demonstrated that reference
integrity cannot be assured by per-catalog gates alone; EGV-013 makes the
reference block the portable, machine-checkable unit that closes the gap.

## Acceptance criteria

- [ ] CR filed and accepted in `technehub-labs/dea-governance` with this text (or owner-amended).
- [ ] CR-024 validator adopted in `dea-governance/registers` (handover copy: `docs/handover/CR-024-cross-catalog-referential-integrity.md` in Agentic-Operation/agent-conformance PR #6).
- [ ] At least one catalog CI gate calls the reusable workflow (pilot: `dea-catalog-business-processes`).
- [ ] Pilot findings remediated via owning-catalog CRs (ISF legacy-id migration; BP retired-reference fix).
