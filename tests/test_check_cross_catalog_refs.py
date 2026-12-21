"""Unit tests for the cross-catalog referential-integrity validator (AO-ATP-004 I-1).

Offline: builds synthetic catalog trees under tmp_path and drives main()
against them. Covers the XREF-001..005 rule set: happy-path resolution,
dangling references, retired/deprecated targets, non-active targets
(warning vs --strict), out-of-scope prefixes (info vs --require-all),
version-pin drift, internal parent resolution, the record-local
relationship exemption, CATALOG.yaml state precedence over record-level
lifecycle_status, research-file exclusion, and index.yaml declarations.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "validators"))

from check_cross_catalog_refs import main  # noqa: E402


def make_catalog(root: Path, repo: str, records: list[dict], version: str | None = None,
                 index_entries: list[dict] | None = None,
                 extra_files: dict[str, object] | None = None) -> Path:
    catalog = root / repo
    shard = catalog / "entities" / "v1-alpha" / "x"
    shard.mkdir(parents=True)
    for i, record in enumerate(records):
        (shard / f"rec-{i}.yaml").write_text(yaml.safe_dump(record), encoding="utf-8")
    if version is not None or index_entries is not None:
        catalog_doc: dict = {"catalog": {"abbreviation": "T"}}
        if version is not None:
            catalog_doc["catalog"]["version"] = version
        if index_entries is not None:
            catalog_doc["catalog"]["entities"] = index_entries
        (catalog / "CATALOG.yaml").write_text(yaml.safe_dump(catalog_doc), encoding="utf-8")
    for rel_path, doc in (extra_files or {}).items():
        path = catalog / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    return catalog


def run_ok(capsys, argv) -> tuple[int, dict]:
    code = main(argv + ["--json"])
    report = json.loads(capsys.readouterr().out)
    return code, report


def test_cross_catalog_reference_resolves(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-business-processes", [
        {"id": "processes:process-x", "lifecycle_status": "active",
         "enabled_processes": ["dea:information-asset-y"]},
    ])
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "active"},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0, report["findings"]
    assert report["references_checked"] == 1
    assert report["ok"] is True


def test_dangling_reference_fails(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-business-processes", [
        {"id": "processes:process-x", "lifecycle_status": "active",
         "enabled_processes": ["dea:information-asset-missing"]},
    ])
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "active"},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 1
    assert any(f["rule"] == "XREF-001" and f["severity"] == "error"
               for f in report["findings"])


def test_retired_target_fails(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-business-processes", [
        {"id": "processes:process-x", "lifecycle_status": "active",
         "enabled_processes": ["dea:information-asset-y"]},
    ])
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "retired"},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 1
    assert any(f["rule"] == "XREF-002" for f in report["findings"])


def test_deprecated_target_fails(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-business-processes", [
        {"id": "processes:process-x", "lifecycle_status": "active",
         "enabled_processes": ["dea:information-asset-y"]},
    ])
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "deprecated"},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 1
    assert any(f["rule"] == "XREF-002" for f in report["findings"])


def test_planned_target_warns_unless_strict(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-business-processes", [
        {"id": "processes:process-x", "lifecycle_status": "active",
         "enabled_processes": ["dea:information-asset-y"]},
    ])
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "planned"},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0
    assert any(f["rule"] == "XREF-003" and f["severity"] == "warning"
               for f in report["findings"])

    code, report = run_ok(capsys, ["--work-root", str(tmp_path), "--strict"])
    assert code == 1
    assert any(f["rule"] == "XREF-003" and f["severity"] == "error"
               for f in report["findings"])


def test_catalog_index_state_overrides_record_lifecycle(tmp_path, capsys):
    """BP semantics: record says `candidate`, CATALOG.yaml says `state: canonical`.

    Admission state wins: the reference is referenceable and raises no XREF-003.
    """
    make_catalog(tmp_path, "dea-catalog-business-processes", [
        {"id": "processes:process-x", "lifecycle_status": "active",
         "enabled_processes": ["dea:information-asset-y"]},
    ])
    make_catalog(
        tmp_path, "dea-catalog-information-assets",
        [{"id": "dea:information-asset-y", "lifecycle_status": "candidate"}],
        index_entries=[{"id": "dea:information-asset-y", "state": "canonical",
                        "lifecycle_status": "candidate",
                        "path": "entities/v1-alpha/x/rec-0.yaml"}],
    )
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0, report["findings"]
    assert not any(f["rule"] == "XREF-003" for f in report["findings"])
    assert report["reference_target_classes"]["active"] == 1


def test_out_of_scope_prefix_info_unless_require_all(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "active",
         "evidence": {"sources": [{"reference": "dea:metric-anti-fraud"}]}},
    ])
    # dea-catalog-metrics is a known owner but is not provided.
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0
    assert any(f["rule"] == "XREF-005" and f["severity"] == "info"
               for f in report["findings"])

    code, report = run_ok(capsys, ["--work-root", str(tmp_path), "--require-all"])
    assert code == 1
    assert any(f["rule"] == "XREF-005" and f["severity"] == "error"
               for f in report["findings"])


def test_pin_drift_fails_and_match_passes(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "active"},
    ], version="1.0.0")
    code, report = run_ok(capsys, [
        "--work-root", str(tmp_path),
        "--expect-version", "dea-catalog-information-assets=2.0.0",
    ])
    assert code == 1
    assert any(f["rule"] == "XREF-004" and f["severity"] == "error"
               for f in report["findings"])

    code, report = run_ok(capsys, [
        "--work-root", str(tmp_path),
        "--expect-version", "dea-catalog-information-assets=1.0.0",
    ])
    assert code == 0, report["findings"]


def test_internal_parent_reference_resolves(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-system-functions", [
        {"id": "dea:information-system-function-parent", "lifecycle_status": "active"},
        {"id": "dea:information-system-function-leaf", "lifecycle_status": "active",
         "parent_function": "dea:information-system-function-parent"},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0, report["findings"]
    assert report["references_checked"] == 1


def test_record_local_relationship_ids_are_exempt(tmp_path, capsys):
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "active",
         "relationships": [{"id": "dea:relationship-y-classification",
                            "target_id": "dea:relationship-z-classification"}]},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0, report["findings"]
    assert report["exempt_relationship_refs"] == 2
    assert report["references_checked"] == 0


def test_research_files_excluded_from_sources_by_default(tmp_path, capsys):
    make_catalog(
        tmp_path, "dea-catalog-business-processes",
        [{"id": "processes:process-x", "lifecycle_status": "active"}],
        extra_files={"entities/v1-alpha/x/research/candidates.yaml": [
            {"ref": "dea:information-asset-ghost"},
        ]},
    )
    make_catalog(tmp_path, "dea-catalog-information-assets", [
        {"id": "dea:information-asset-y", "lifecycle_status": "active"},
    ])
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0, report["findings"]
    assert report["references_checked"] == 0

    code, report = run_ok(capsys, ["--work-root", str(tmp_path), "--include-research"])
    assert code == 1
    assert any(f["rule"] == "XREF-001" for f in report["findings"])


def test_index_yaml_declarations_resolve_and_are_not_sources(tmp_path, capsys):
    """ISF layout: domain/function ids live in index.yaml declaration files.

    Declarations must resolve references; index files must not be scanned as
    reference sources (a `parent` key inside an index file is not a declaration).
    """
    make_catalog(
        tmp_path, "dea-catalog-system-functions",
        [{"id": "dea:information-system-function-src", "lifecycle_status": "active",
          "functional_domain": "isf:domain-x",
          "parent_function": "dea:information-system-function-f"}],
        extra_files={
            "entities/v1-alpha/index.yaml": {
                "catalog": "dea-catalog-information-system-functions",
                "version": "1.3",
                "domains": [{"id": "isf:domain-x", "lifecycle_status": "planned"}],
            },
            "entities/v1-alpha/domains/d/index.yaml": {
                "domain": "isf:domain-y",
                "functions": [{"id": "dea:information-system-function-f",
                               "lifecycle_status": "planned",
                               "parent": "dea:information-system-function-ghost"}],
            },
        },
    )
    code, report = run_ok(capsys, ["--work-root", str(tmp_path)])
    assert code == 0, report["findings"]
    assert not any(f["rule"] == "XREF-001" for f in report["findings"])
    assert report["references_checked"] == 2
    # Both targets are declared `planned` with no catalog state -> non-active warnings.
    assert any(f["rule"] == "XREF-003" and f["severity"] == "warning"
               for f in report["findings"])
