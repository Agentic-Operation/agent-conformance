#!/usr/bin/env python3
"""Agent profile linter — CI stage 2 validator (AO-ATP-004 I-0: OpenDEA references only).

Usage: profile_lint.py <profile.json> [more.json ...]
Exit 0 = conformant; exit 1 = violations listed on stderr.
"""
import json
import os
import re
import sys

import opendea_refs as refs  # noqa: E402  (shared OpenDEA reference primitives)

UUID_V4 = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", re.I)
LEVELS = ["L1", "L2", "L3", "L4", "L5"]


def lint(doc, errors):
    ident = ["id", "uuid", "version", "provider"]
    for k in ident:
        if k not in doc:
            errors.append(f"identity: missing {k}")
    if "uuid" in doc and not UUID_V4.match(doc["uuid"]):
        errors.append("identity: uuid is not UUID v4")
    if "content_identifier_cid" in doc and not re.match(r"^sha256:[a-f0-9]{64}$", doc["content_identifier_cid"]):
        errors.append("identity: content_identifier_cid must be sha256:<64 hex>")

    c = doc.get("classification", {})
    lvl = c.get("autonomy_level")
    if lvl not in LEVELS:
        errors.append("classification: autonomy_level must be L1..L5")
    if c.get("agency_class") == "Non-Agentic AI" and lvl in ("L3", "L4", "L5"):
        errors.append("classification: Non-Agentic AI cannot exceed L2")
    comp = doc.get("components", {})
    if c.get("agency_class") == "Agentic AI":
        for mod, evidence in (("reasoning_module", "sub_functions"), ("planning_module", "logic_structure")):
            m = comp.get(mod) or {}
            if not m.get("present"):
                errors.append(f"classification: Agentic AI requires an active {mod} ([M] §3.1)")
            elif not m.get(evidence):
                errors.append(f"classification: {mod} present but stub — missing {evidence} evidence (§3.1 activeness)")
        lm = comp.get("learning_module")
        learning_cond = (c.get("intelligence_class") in ("Learning", "Utility-Based Learning")
                         or bool(doc.get("learning_metrics")))
        if lm is None:
            errors.append("classification: Agentic AI must declare learning_module (§3.1): present, or present:false with justification")
        elif learning_cond and not lm.get("present"):
            errors.append("classification: Learning Module [M-cond] required (intelligence_class or §9.2 metrics) but absent")
        elif not lm.get("present") and not str(lm.get("justification") or "").strip():
            errors.append("classification: absent Learning Module requires a non-empty justification (§3.1)")
    if c.get("automation_role") == "Orchestrator Agent":
        if doc.get("coordination", {}).get("posture") != "Orchestrates other agents":
            errors.append("classification: Orchestrator Agent requires coordination posture 'Orchestrates other agents'")
    sec = doc.get("security", {})
    if sec.get("impact_radius") == "High" and lvl == "L1":
        errors.append("security: impact_radius High at L1 is a structural inconsistency")
    if lvl in ("L3", "L4", "L5"):
        if not sec.get("deontic_embargoes") or not sec.get("deontic_burdens"):
            errors.append("security: >=1 embargo and >=1 burden required at L3+ (guardrail refs)")
    for token in list(sec.get("deontic_embargoes", [])) + list(sec.get("deontic_burdens", [])):
        refs.validate_guardrail_ref(token, errors, "security.deontic_constraints")

    tasks = set(doc.get("core_tasks", []))
    skills = doc.get("skills", [])
    bound = set()
    for s in skills:
        refs.validate_entity_id(s.get("id", ""), errors, "skills[].id")
        refs.validate_catalog_ref(s.get("catalog_ref"), errors, f"skills[{s.get('id')}].catalog_ref")
        if s.get("bound_core_task") not in tasks:
            errors.append(f"skills: {s.get('id')} bound to unknown core task {s.get('bound_core_task')!r}")
        bound.add(s.get("bound_core_task"))
    for t in tasks:
        if t not in bound:
            errors.append(f"core_tasks: task {t!r} has no skill bound")

    outs = doc.get("executive_summary_outcomes", [])
    if len(outs) != 3:
        errors.append("executive_summary_outcomes: exactly 3 outcomes required")

    lm = doc.get("components", {}).get("learning_module", {})
    if lm.get("present") and not doc.get("learning_metrics"):
        errors.append("learning: Learning Module present but no learning_metrics")
    for m in doc.get("learning_metrics", []):
        if "model_id" not in m or "model_version" not in m:
            errors.append(f"learning: metric {m.get('metric')!r} missing model_id/model_version [EXT]")

    coord = doc.get("coordination", {})
    if coord.get("posture") not in (None, "Solo") and "topology" not in coord:
        errors.append("coordination: non-Solo posture requires topology block [EXT §6.4]")
    if coord.get("posture") == "Solo":
        pass
    topo = coord.get("topology")
    if topo:
        if topo.get("pattern") == "hierarchy" and not topo.get("orchestrator"):
            errors.append("topology: hierarchy requires orchestrator")
        if c.get("automation_role") == "Orchestrator Agent" and topo.get("pattern") != "hierarchy":
            errors.append("topology: Orchestrator Agent should declare a hierarchy")

    if c.get("mobility") == "Cross-Environment" and not doc.get("environment_prerequisites"):
        errors.append("deployment: Cross-Environment mobility requires environment_prerequisites [EXT §10.1a]")
    if lvl in ("L3", "L4", "L5") and not doc.get("maintenance", {}).get("autonomy_case_ref"):
        errors.append("maintenance: autonomy_case_ref required at L3+")


def validate_schema(doc, path, errors):
    try:
        import jsonschema
        schema = json.load(open(os.environ.get("SPEC443_SCHEMAS", "schemas") + "/profile.schema.json"))
        jsonschema.validate(doc, schema)
    except ImportError:
        pass
    except Exception as e:  # noqa: BLE001
        errors.append(f"schema: {e}")


def main():
    paths = sys.argv[1:]
    if not paths:
        print(__doc__)
        return 2
    failed = False
    for p in paths:
        errors = []
        doc = json.load(open(p))
        lint(doc, errors)
        validate_schema(doc, p, errors)
        if errors:
            failed = True
            for e in errors:
                print(f"{p}: {e}", file=sys.stderr)
        else:
            print(f"{p}: OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
