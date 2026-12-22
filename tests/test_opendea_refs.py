"""Tests for the AO-ATP-004 I-0 tooling re-base (OpenDEA reference primitives).

Covers the shared opendea_refs module (identifier shapes, guardrail refs,
catalog reference blocks) and the re-based per-artifact validators:
OpenDEA-shaped documents pass, legacy-shaped identifiers and missing
catalog_ref blocks fail, the extension namespace is OpenDEA-only, and
deontic tokens must be guardrail refs. Schema validation is stubbed out
(monkeypatched) — these tests target the structural rules.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "validators"))

import opendea_refs as refs  # noqa: E402
import bootstrap_validate  # noqa: E402
import card_validate  # noqa: E402
import profile_lint  # noqa: E402

CATALOG_REF = {"catalog": "dea-catalog-system-functions", "pinned_version": "1.3",
               "entity_id": "dea:information-system-function-insight-generation",
               "lifecycle_status": "planned", "role": "skill"}


def test_opendea_id_accepts_opendea_shapes():
    errors = []
    for value in ["dea:information-system-function-insight-generation",
                  "processes:process-pv-improve-27r7r7",
                  "isf:domain:analytics-and-decision-support",
                  "capabilities:capability-customer-management-f3n8wb"]:
        refs.validate_entity_id(value, errors, "test")
    assert errors == []


def test_opendea_id_rejects_non_opendea_shapes():
    errors = []
    for value in ["legacy-skill-3015", "F-1842", "EXTENSION-foo", "skill 3015", 42, None]:
        refs.validate_entity_id(value, errors, "test")
    assert len(errors) == 6


def test_guardrail_ref_shape():
    errors = []
    refs.validate_guardrail_ref("dea:guardrail-no-irreversible-actions", errors, "t")
    refs.validate_guardrail_ref("plain-token", errors, "t")
    assert len(errors) == 1


def test_catalog_ref_valid():
    errors = []
    refs.validate_catalog_ref(dict(CATALOG_REF), errors, "t")
    assert errors == []


def test_catalog_ref_missing_keys_and_bad_values():
    errors = []
    refs.validate_catalog_ref({"catalog": "not-a-repo", "role": "wizard", "entity_id": "legacy-1"}, errors, "t")
    msgs = " ".join(errors)
    assert "pinned_version" in msgs and "lifecycle_status" in msgs
    assert "not a known OpenDEA repo name" in msgs
    assert "not in" in msgs  # role vocabulary
    assert "not an OpenDEA entity id" in msgs


def _profile(skill_id="dea:information-system-function-insight-generation", with_ref=True):
    skill = {"id": skill_id, "name": "insight", "bound_core_task": "Member lifecycle orchestration"}
    if with_ref:
        skill["catalog_ref"] = dict(CATALOG_REF, entity_id=skill_id)
    return {
        "id": "loyalty-management-agent-v1",
        "uuid": "9e3b2f5d-1111-4111-8111-111111111111",
        "version": "1.0.0",
        "provider": "loyalty-platform-team",
        "classification": {"autonomy_level": "L2", "agency_class": "Agentic AI",
                           "automation_role": "Worker Agent", "mobility": "Static",
                           "component_relationship": "standalone"},
        "core_tasks": ["Member lifecycle orchestration"],
        "skills": [skill],
        "security": {"impact_radius": "Low"},
        "executive_summary_outcomes": ["o1", "o2", "o3"],
        "coordination": {"posture": "Solo"},
        "components": {"learning_module": {"present": False}},
        "maintenance": {},
    }


def test_profile_lint_accepts_opendea_profile(monkeypatch):
    monkeypatch.setattr(profile_lint, "validate_schema", lambda doc, path, errors: None)
    errors = []
    profile_lint.lint(_profile(), errors)
    assert errors == [], errors


def test_profile_lint_rejects_legacy_skill_id_and_missing_ref(monkeypatch):
    monkeypatch.setattr(profile_lint, "validate_schema", lambda doc, path, errors: None)
    errors = []
    profile_lint.lint(_profile(skill_id="legacy-skill-3015", with_ref=False), errors)
    msgs = " ".join(errors)
    assert "not an OpenDEA entity id" in msgs
    assert "catalog_ref" in msgs


def test_profile_lint_guardrail_shape_at_l3(monkeypatch):
    monkeypatch.setattr(profile_lint, "validate_schema", lambda doc, path, errors: None)
    doc = _profile()
    doc["classification"]["autonomy_level"] = "L3"
    doc["security"]["deontic_embargoes"] = ["dea:guardrail-no-irreversible-actions"]
    doc["security"]["deontic_burdens"] = ["plain-token"]
    doc["maintenance"]["autonomy_case_ref"] = "https://grc.example.com/autonomy-cases/x"
    errors = []
    profile_lint.lint(doc, errors)
    assert any("guardrail ref" in e for e in errors)
    assert not any(">=1 embargo" in e for e in errors)


def _bootstrap(skill_id="dea:information-system-function-insight-generation", with_ref=True):
    binding = {"skill_id": skill_id, "bound_core_task": "Member lifecycle orchestration",
               "implementation": {"adapter": "python_function"}}
    if with_ref:
        binding["catalog_ref"] = dict(CATALOG_REF, entity_id=skill_id)
    return {"bootstrap_profile": {
        "id": "loyalty-management-agent-v1-bootstrap",
        "uuid": "9e3b2f5d-1111-4111-8111-111111111111",
        "version": "1.0.0",
        "provider": "loyalty-platform-team",
        "generation": {"target_framework": "langgraph"},
        "skill_bindings": [binding],
        "model_bindings": [],
        "mcp_servers": [],
        "tool_bindings": {},
        "deployment": {"target_platform": "kubernetes"},
        "environments": [],
        "inventory": [],
        "validation": {"failure_policy": "fail_commit"},
        "lifecycle_hooks": {"pre_deploy": [{"script": "sign.sh"}],
                            "post_bootstrap": [{"script": "autonomy_case.py"}]},
    }}


def test_bootstrap_validate_accepts_opendea_binding():
    errors = []
    bootstrap_validate.validate(_bootstrap(), errors)
    assert errors == [], errors


def test_bootstrap_validate_rejects_legacy_id():
    errors = []
    bootstrap_validate.validate(_bootstrap(skill_id="legacy-skill-3015", with_ref=False), errors)
    msgs = " ".join(errors)
    assert "not an OpenDEA entity id" in msgs
    assert "catalog_ref" in msgs


def _card(extension_uri=None, skill_id="dea:information-system-function-insight-generation"):
    ext = {"uri": extension_uri or (refs.EXT_NS + "environment-instances/v1"),
           "params": {"environments": [
               {"environment": "dev", "instance_id": "i-dev"},
               {"environment": "stage", "instance_id": "i-stage"},
               {"environment": "prod", "instance_id": "i-prod"}]}}
    return {
        "id": "loyalty-management-agent-v1-card",
        "name": "Loyalty Management Agent",
        "description": "d",
        "version": "1.0.0",
        "uuid": "9e3b2f5d-1111-4111-8111-111111111111",
        "url": "https://agents.example.com/loyalty",
        "provider": {"organization": "loyalty-platform-team"},
        "classification": {"autonomy_level": "L2", "agency_class": "Agentic AI",
                           "mobility": "Cross-Environment", "component_relationship": "standalone"},
        "capabilities": {},
        "authentication": {},
        "defaultInputModes": ["application/json"],
        "defaultOutputModes": ["application/json"],
        "skills": [{"id": skill_id, "name": "insight", "description": "d",
                    "bound_core_task": "Member lifecycle orchestration",
                    "catalog_ref": dict(CATALOG_REF, entity_id=skill_id)}],
        "impactRadius": "low",
        "deploymentStatus": "approved",
        "lastUpdated": "2026-12-21T00:00:00Z",
        "spec443_profile_ref": "https://example.com/profiles/loyalty.json",
        "content_identifier_cid": "sha256:" + "a" * 64,
        "integrity_wrapper": {"signature_type": "keyless", "issuer": "https://issuer.example.com",
                              "transparency_log": "https://rekor.example.com"},
        "extensions": [ext],
    }


def test_card_validate_accepts_opendea_card(monkeypatch):
    monkeypatch.setattr(card_validate, "validate_schema", lambda doc, errors: None)
    errors = []
    card_validate.validate(_card(), errors)
    assert errors == [], errors


def test_card_validate_rejects_foreign_extension_namespace(monkeypatch):
    monkeypatch.setattr(card_validate, "validate_schema", lambda doc, errors: None)
    errors = []
    card_validate.validate(_card(extension_uri="https://example.com/extensions/environment-instances/v1"), errors)
    assert any("outside OpenDEA extension namespace" in e for e in errors)


def test_card_validate_guardrail_shape_at_l3(monkeypatch):
    monkeypatch.setattr(card_validate, "validate_schema", lambda doc, errors: None)
    doc = _card()
    doc["classification"]["autonomy_level"] = "L3"
    doc["autonomyCaseRef"] = "https://grc.example.com/autonomy-cases/x"
    doc["deonticConstraints"] = {"embargoes": ["dea:guardrail-no-irreversible-actions"],
                                 "burdens": ["plain-token"]}
    errors = []
    card_validate.validate(doc, errors)
    assert any("guardrail ref" in e for e in errors)
