#!/usr/bin/env python3
r"""Cross-catalog referential-integrity validator (AO-ATP-004 Phase 1 / I-1).

Validates that every OpenDEA entity identifier referenced from a catalog
record resolves against the *provided* catalog clones, and that referenced
entities are in a referenceable state. Piloted per AO-ATP-004 §7 on the
BP<->IA input/output bridges (CR-BP-94-EXT-12) and the ISF
`business_alignment` / `executing_components` reference surfaces, but the
walk is generic: any scalar string shaped like an OpenDEA entity id is
treated as a reference.

Rules:
  XREF-001  dangling reference — the id's prefix maps to a PROVIDED
            catalog, but the id is absent from that catalog's index.
            Severity: error.
  XREF-002  reference to a retired entity — the target's state or
            lifecycle_status is retired / deprecated / archived.
            Severity: error.
  XREF-003  reference to a non-active entity — the target's state is
            candidate / research / planned / proposed / draft / in_review,
            or (when no state is declared) its lifecycle_status is
            candidate / planned / proposed / draft / in_review.
            Severity: warning (error under --strict). Production-bound
            assets must not reference these (AO-ATP-004 I-1).
  XREF-004  version-pin drift — a --expect-version repo=version pin does
            not match the target catalog's declared version.
            Severity: error.
  XREF-005  out-of-scope reference — the id is unresolved and its prefix
            maps to a catalog that was NOT provided (or the prefix is
            unknown). Severity: info (error under --require-all).

Referenceability semantics (calibrated against the catalogs' own indexes):
  * CATALOG.yaml `catalog.entities[]` is the authoritative declaration
    when present: its `state` (canonical / retired / ...) takes precedence
    over the record-level `lifecycle_status`. This matters for catalogs
    such as dea-catalog-business-processes, whose canonical records carry
    `lifecycle_status: candidate` while the index declares
    `state: canonical` — admission state wins, so those records are
    referenceable and do NOT raise XREF-003.
  * Catalogs without CATALOG.yaml (e.g. dea-catalog-system-functions) are
    indexed from their records and from `entities/**/index.yaml`
    declaration files (keys `id` / `domain`); there the record-level
    `lifecycle_status` (e.g. `planned`) governs.
  * `entities/**/index.yaml` files and `**/research/` files are
    declarations / non-canonical research material: they are indexed but
    never scanned as reference *sources* (opt in with --include-research
    for research files; index files are always excluded from sources).

Prefix exemptions: `dea:relationship-` ids are record-local relationship
records and are skipped (reported as a count only).

Usage:
  python3 validators/check_cross_catalog_refs.py \
      --work-root /path/to/clones \              # auto-discovers dea-catalog-*
      [--catalog repo=path] \                   # explicit provide/override
      [--source-catalog repo] \                 # restrict source scanning
      [--strict] [--require-all] [--include-research] \
      [--expect-version repo=version] \
      [--json] [--out report.json]

Exit codes: 0 = no error-severity findings, 1 = at least one error.
Offline: fully offline; no network access is performed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: PyYAML is required.\n")
    sys.exit(2)

ID_RE = re.compile(r"^(dea|processes|isf|capabilities):[A-Za-z0-9][A-Za-z0-9:._-]*$")
TOP_KEY_RE = re.compile(r"^(id|lifecycle_status|version):\s*['\"]?([^'\"\n]+?)['\"]?\s*$")

# Advisory prefix -> owning catalog repo map (diagnostics + scope decisions).
# Derived from the CR-013 portfolio register allocations and observed id
# schemes; unknown prefixes are reported as out-of-scope, never guessed.
PREFIX_OWNER = [
    ("dea:data-product-", "dea-catalog-data-products"),
    ("dea:information-asset-", "dea-catalog-information-assets"),
    ("dea:information-system-function-", "dea-catalog-system-functions"),
    ("dea:information-system-component-", "dea-catalog-application-components"),
    ("dea:information-class-", "dea-catalog-information-classes"),
    ("dea:process-", "dea-catalog-business-processes"),
    ("processes:", "dea-catalog-business-processes"),
    ("isf:", "dea-catalog-system-functions"),
    ("capabilities:capability-", "dea-catalog-business-capabilities"),
    ("dea:actor-", "dea-catalog-actors"),
    ("dea:guardrail-", "dea-catalog-guardrails"),
    ("dea:metric-", "dea-catalog-metrics"),
]
EXEMPT_PREFIXES = ("dea:relationship-",)
RETIRED = {"retired", "deprecated", "archived"}
ACTIVE = {"canonical", "active", "approved"}
NON_ACTIVE = {"candidate", "research", "planned", "proposed", "draft", "in_review"}

SEV_ORDER = {"error": 0, "warning": 1, "info": 2}


def owner_for(ref: str) -> str | None:
    for prefix, repo in PREFIX_OWNER:
        if ref.startswith(prefix):
            return repo
    return None


def is_index_file(path: Path) -> bool:
    return path.name in ("index.yaml", "index.yml")


def is_research_path(path: Path) -> bool:
    return "research" in path.parts


def iter_record_files(catalog_dir: Path, for_sources: bool, include_research: bool = False):
    """Yield record files. Sources exclude index files and (by default) research."""
    entities = catalog_dir / "entities"
    if not entities.is_dir():
        return
    files = sorted(entities.rglob("*.yaml")) + sorted(entities.rglob("*.yml"))
    if not include_research:
        files = [p for p in files if not is_research_path(p)]
    if for_sources:
        files = [p for p in files if not is_index_file(p)]
    for path in files:
        yield path
    if for_sources:
        rels = catalog_dir / "relationships"
        if rels.is_dir():
            yield from sorted(rels.rglob("*.yaml"))
            yield from sorted(rels.rglob("*.yml"))


def _scan_record_lines(path: Path) -> dict:
    entry: dict = {"path": str(path)}
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line and line[0] not in (" ", "#", "-"):
                    m = TOP_KEY_RE.match(line.rstrip("\n"))
                    if m:
                        entry[m.group(1)] = m.group(2).strip()
    except OSError:
        pass
    return entry


def _declare_from_index_file(path: Path, index: dict) -> None:
    """Collect declared ids from an index.yaml (keys `id` / `domain`)."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception:
        return

    def visit(node):
        if isinstance(node, dict):
            for key in ("id", "domain"):
                value = node.get(key)
                if isinstance(value, str) and ID_RE.match(value.strip()):
                    entity_id = value.strip()
                    if entity_id not in index:
                        index[entity_id] = {
                            "path": str(path),
                            "lifecycle_status": node.get("lifecycle_status"),
                            "declared_in": "index",
                        }
            for value in node.values():
                visit(value)
        elif isinstance(node, list):
            for value in node:
                visit(value)

    visit(data)


def build_index(catalog_dir: Path, include_research: bool = False) -> dict[str, dict]:
    """Build the entity index: record scan + index.yaml declarations + CATALOG.yaml override."""
    index: dict[str, dict] = {}
    for path in iter_record_files(catalog_dir, for_sources=False, include_research=include_research):
        if is_index_file(path):
            _declare_from_index_file(path, index)
            continue
        entry = _scan_record_lines(path)
        if "id" in entry:
            index.setdefault(entry["id"], entry)

    catalog_yaml = catalog_dir / "CATALOG.yaml"
    if catalog_yaml.is_file():
        try:
            data = yaml.safe_load(catalog_yaml.read_text(encoding="utf-8")) or {}
        except Exception:
            data = {}
        for entry in (data.get("catalog") or {}).get("entities") or []:
            entity_id = entry.get("id")
            if not entity_id:
                continue
            base = index.get(entity_id, {"path": entry.get("path", "")})
            base.update({
                "lifecycle_status": entry.get("lifecycle_status") or base.get("lifecycle_status"),
                "state": entry.get("state"),
                "version": entry.get("version") or base.get("version"),
                "path": entry.get("path") or base.get("path"),
                "declared_in": "CATALOG.yaml",
            })
            index[entity_id] = base
    return index


def classify(entry: dict) -> str:
    """Referenceability class: active | retired | non-active | unknown.

    The catalog index `state` wins over record-level `lifecycle_status`
    (see module docstring); lifecycle is the fallback when no state exists.
    """
    state = (entry.get("state") or "").lower()
    lifecycle = (entry.get("lifecycle_status") or "").lower()
    if state in RETIRED or lifecycle in RETIRED:
        return "retired"
    if state in ACTIVE:
        return "active"
    if state in NON_ACTIVE:
        return "non-active"
    if state:
        return "non-active"
    if lifecycle in ACTIVE:
        return "active"
    if lifecycle in NON_ACTIVE:
        return "non-active"
    if lifecycle:
        return "non-active"
    return "unknown"


def walk_scalars(node, path=""):
    """Yield (path, value) for every scalar string in a YAML node."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk_scalars(v, f"{path}.{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_scalars(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


def extract_references(record, source_file: Path, source_repo: str):
    """Yield reference dicts for every id-shaped scalar except the record's own id."""
    own_id = record.get("id") if isinstance(record, dict) else None
    label = own_id or source_file.name
    for path, value in walk_scalars(record):
        if path == "id" and value == own_id:
            continue
        ref = value.strip()
        if not ID_RE.match(ref) or ref == own_id:
            continue
        yield {
            "source_repo": source_repo,
            "source_file": str(source_file),
            "source_record": label,
            "field": path,
            "ref": ref,
        }


def declared_version(catalog_dir: Path) -> str | None:
    """Best-effort declared version: CATALOG.yaml -> domain index -> VERSION file."""
    catalog_yaml = catalog_dir / "CATALOG.yaml"
    if catalog_yaml.is_file():
        try:
            data = yaml.safe_load(catalog_yaml.read_text(encoding="utf-8")) or {}
            ver = (data.get("catalog") or {}).get("version")
            if ver:
                return str(ver)
        except Exception:
            pass
    for index_yaml in sorted(catalog_dir.glob("entities/*/index.yaml")):
        try:
            data = yaml.safe_load(index_yaml.read_text(encoding="utf-8")) or {}
            if data.get("version"):
                return str(data["version"])
        except Exception:
            continue
    version_file = catalog_dir / "VERSION"
    if version_file.is_file():
        return version_file.read_text(encoding="utf-8").strip()
    return None


def run(args) -> dict:
    catalogs: dict[str, Path] = {}
    if args.work_root:
        root = Path(args.work_root)
        for child in sorted(root.iterdir()):
            if child.is_dir() and child.name.startswith("dea-catalog-"):
                catalogs[child.name] = child
    for spec in args.catalog or []:
        repo, _, path = spec.partition("=")
        catalogs[repo] = Path(path)

    indexes = {repo: build_index(path, args.include_research) for repo, path in catalogs.items()}
    union: dict[str, tuple[str, dict]] = {}
    for repo, index in indexes.items():
        for entity_id, entry in index.items():
            union.setdefault(entity_id, (repo, entry))

    sources = set(args.source_catalog or []) or set(catalogs)
    findings: list[dict] = []
    exempt_count = 0
    ref_count = 0
    class_counts = {"active": 0, "retired": 0, "non-active": 0, "unknown": 0}

    def add(rule, severity, message, **extra):
        findings.append({"rule": rule, "severity": severity, "message": message, **extra})

    for repo in sorted(sources):
        catalog_dir = catalogs.get(repo)
        if catalog_dir is None:
            add("XREF-005", "info", f"source catalog {repo} not provided; skipped")
            continue
        for path in iter_record_files(catalog_dir, for_sources=True,
                                      include_research=args.include_research):
            try:
                record = yaml.safe_load(path.read_text(encoding="utf-8"))
            except Exception as exc:
                add("XREF-001", "warning", f"{repo}: unparseable record {path}: {exc}")
                continue
            if not isinstance(record, (dict, list)):
                continue
            for ref_doc in extract_references(record, path, repo):
                ref = ref_doc["ref"]
                if ref.startswith(EXEMPT_PREFIXES):
                    exempt_count += 1
                    continue
                ref_count += 1
                if ref in union:
                    target_repo, entry = union[ref]
                    klass = classify(entry)
                    class_counts[klass] += 1
                    if klass == "retired":
                        add("XREF-002", "error",
                            f"{repo} {ref_doc['source_record']} -> {ref} is retired "
                            f"(in {target_repo})", **ref_doc)
                    elif klass == "non-active":
                        sev = "error" if args.strict else "warning"
                        status = entry.get("state") or entry.get("lifecycle_status") or "unknown"
                        add("XREF-003", sev,
                            f"{repo} {ref_doc['source_record']} -> {ref} is {status} "
                            f"(in {target_repo})", **ref_doc)
                    continue
                owner = owner_for(ref)
                if owner and owner in catalogs:
                    add("XREF-001", "error",
                        f"{repo} {ref_doc['source_record']} -> {ref} dangling "
                        f"(expected in {owner})", **ref_doc)
                else:
                    sev = "error" if args.require_all else "info"
                    note = f"target catalog {owner} not provided" if owner else "unknown prefix"
                    add("XREF-005", sev,
                        f"{repo} {ref_doc['source_record']} -> {ref} unresolved: {note}",
                        **ref_doc)

    for spec in args.expect_version or []:
        repo, _, expected = spec.partition("=")
        catalog_dir = catalogs.get(repo)
        if catalog_dir is None:
            add("XREF-004", "error", f"pin check: catalog {repo} not provided")
            continue
        actual = declared_version(catalog_dir)
        if actual is None:
            add("XREF-004", "warning", f"pin check: {repo} declares no version; cannot verify {expected}")
        elif actual != expected:
            add("XREF-004", "error",
                f"pin drift: {repo} declares {actual}, expected {expected}")

    errors = [f for f in findings if f["severity"] == "error"]
    report = {
        "catalogs": {repo: {"entities": len(indexes[repo]), "path": str(catalogs[repo])}
                     for repo in sorted(catalogs)},
        "sources_scanned": sorted(sources),
        "references_checked": ref_count,
        "reference_target_classes": class_counts,
        "exempt_relationship_refs": exempt_count,
        "findings": sorted(findings, key=lambda f: (SEV_ORDER[f["severity"]], f["rule"])),
        "error_count": len(errors),
        "ok": not errors,
    }
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--work-root", help="directory containing dea-catalog-* clones")
    parser.add_argument("--catalog", action="append", metavar="REPO=PATH",
                        help="provide or override a catalog clone (repeatable)")
    parser.add_argument("--source-catalog", action="append", metavar="REPO",
                        help="restrict source scanning to these catalogs (repeatable)")
    parser.add_argument("--strict", action="store_true",
                        help="treat XREF-003 (non-active targets) as errors")
    parser.add_argument("--require-all", action="store_true",
                        help="treat XREF-005 (out-of-scope targets) as errors")
    parser.add_argument("--include-research", action="store_true",
                        help="also scan research/ files as reference sources and index them")
    parser.add_argument("--expect-version", action="append", metavar="REPO=VERSION",
                        help="assert a catalog's declared version (repeatable)")
    parser.add_argument("--json", action="store_true", help="emit the full report as JSON")
    parser.add_argument("--out", help="write the JSON report to this path")
    args = parser.parse_args(argv)

    if not args.work_root and not args.catalog:
        parser.error("provide --work-root and/or at least one --catalog REPO=PATH")

    report = run(args)
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"catalogs indexed : {len(report['catalogs'])} "
              f"({sum(c['entities'] for c in report['catalogs'].values())} entities)")
        print(f"references checked: {report['references_checked']} "
              f"({report['exempt_relationship_refs']} record-local relationship ids exempt)")
        print(f"target classes: {report['reference_target_classes']}")
        for finding in report["findings"][:50]:
            print(f"[{finding['severity']}] {finding['rule']}: {finding['message']}")
        if len(report["findings"]) > 50:
            print(f"... {len(report['findings']) - 50} more findings (use --json for the full report)")
        print(f"errors: {report['error_count']} -> {'PASS' if report['ok'] else 'FAIL'}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
