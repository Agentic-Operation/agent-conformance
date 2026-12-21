#!/usr/bin/env python3
"""Shared OpenDEA reference primitives (AO-ATP-004 I-0 re-base / I-2 reference block).

Single source for the identifier shapes, the extension namespace and the
catalog reference block used by the per-artifact validators. Legacy
TMF-derived identifier shapes are intentionally not accepted anywhere;
catalog-reference resolution itself is enforced by check_cross_catalog_refs.py
(AO-ATP-004 I-1, rules XREF-001..005).

The extension namespace is ratified by the owner (2026-12-21, mapping OP-1):
agent-card extensions are hosted under the Agentic-Operation org standards repo,
since cards are Agentic-Operation assets.
"""

from __future__ import annotations

import re

# OpenDEA entity id shapes (shared with check_cross_catalog_refs.py ID_RE).
OPENDEA_ID = re.compile(r"^(dea|processes|isf|capabilities):[A-Za-z0-9][A-Za-z0-9:._-]*$")
GUARDRAIL_ID = re.compile(r"^dea:guardrail-[A-Za-z0-9-]+$")

# Ratified OpenDEA extension namespace for agent cards (mapping OP-1, 2026-12-21).
EXT_NS = "https://github.com/Agentic-Operation/.github/extensions/"
SKILL_DISCOVERY_URI = EXT_NS + "skill-discovery/v1"

# AO-ATP-004 I-2 catalog reference block.
CATALOG_REF_KEYS = ("catalog", "pinned_version", "entity_id", "lifecycle_status", "role")
CATALOG_RE = re.compile(r"^(dea-catalog-[a-z0-9-]+|dea-governance|dea-metamodel|dea-architecture-framework|dea-metaframework|aocl)$")
ROLES = {"skill", "capability", "process", "data", "information", "interface",
         "component", "guardrail", "model", "assessment"}


def validate_entity_id(value, errors, where):
    """Every capability/skill/reference id must be an OpenDEA entity id."""
    if not isinstance(value, str) or not OPENDEA_ID.match(value):
        errors.append(
            f"{where}: {value!r} is not an OpenDEA entity id "
            "(expected dea:* / processes:* / isf:* / capabilities:*; legacy taxonomy ids are not valid)"
        )


def validate_guardrail_ref(value, errors, where):
    """Deontic embargo/burden tokens are guardrail refs (dea-catalog-guardrails)."""
    if not isinstance(value, str) or not GUARDRAIL_ID.match(value):
        errors.append(f"{where}: {value!r} is not a guardrail ref (expected dea:guardrail-*)")


def validate_catalog_ref(ref, errors, where):
    """I-2 catalog reference block: provenance + version pin for every OpenDEA reference."""
    if not isinstance(ref, dict):
        errors.append(f"{where}: catalog_ref must be an object with keys {list(CATALOG_REF_KEYS)}")
        return
    for key in CATALOG_REF_KEYS:
        if key not in ref or ref[key] in (None, ""):
            errors.append(f"{where}: catalog_ref missing '{key}'")
    if "catalog" in ref and not CATALOG_RE.match(str(ref["catalog"])):
        errors.append(f"{where}: catalog_ref.catalog {ref['catalog']!r} is not a known OpenDEA repo name")
    if "entity_id" in ref:
        validate_entity_id(ref["entity_id"], errors, f"{where}.entity_id")
    if "role" in ref and ref["role"] not in ROLES:
        errors.append(f"{where}: catalog_ref.role {ref['role']!r} not in {sorted(ROLES)}")
