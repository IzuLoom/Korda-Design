#!/usr/bin/env python3
"""Validate maintained design specifications, without executing product probes."""
from pathlib import Path, PurePosixPath
import json
import re
import sys
from registry import REQUIRED_DOCUMENTS


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def safe_path(value, context):
    require(isinstance(value, str) and value and "\\" not in value, f"{context}: invalid path")
    path = PurePosixPath(value)
    require(not path.is_absolute() and ".." not in path.parts, f"{context}: unsafe path {value!r}")
    return path


def local_reference(root, value, context):
    path = safe_path(value, context)
    resolved = (root / path).resolve()
    require(resolved.is_relative_to(root.resolve()) and resolved.is_file(),
            f"{context}: missing or unsafe specification {value!r}")


def schema_check(root, schema_path, documents):
    from jsonschema import Draft202012Validator
    schema = read(root / schema_path)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    count = 0
    for path in documents:
        errors = sorted(validator.iter_errors(read(path)), key=lambda e: str(e.absolute_path))
        require(not errors, f"{path.relative_to(root)}: {errors[0].message if errors else ''}")
        count += 1
    print(f"Schema valid: {schema_path}; {count} current document(s)")


def contract_schema(root):
    index = root / "docs/mxc/contracts/index.json"
    schema_check(root, "schemas/contract-index-v1.schema.json", [index] if index.exists() else [])


def contract_links(root):
    path = root / "docs/mxc/contracts/index.json"
    if not path.exists():
        require(not list((root / "docs/mxc/contracts").glob("MXC-C*.md")), "Missing contract registry for current specifications")
        print("No contract registry present in this foundation increment")
        return
    data = read(path)
    rows = data["contracts"]
    ids = [r["id"] for r in rows]
    require(len(ids) == len(set(ids)), "Duplicate contract ID")
    by_id = {row["id"]: row for row in rows}
    graph = {}
    for row in rows:
        name = row["id"]
        local_reference(root, row["spec_path"], name)
        graph[name] = []
        for dependency in row["dependencies"]:
            target = dependency["id"]
            require(target in by_id, f"{name}: unknown contract dependency {target}")
            require(dependency["version"] == by_id[target]["version"], f"{name}: dependency version mismatch")
            graph[name].append(target)
    visiting, visited = set(), set()

    def visit(name):
        require(name not in visiting, f"Contract dependency cycle at {name}")
        if name in visited:
            return
        visiting.add(name)
        for target in graph[name]:
            visit(target)
        visiting.remove(name)
        visited.add(name)

    for name in graph:
        visit(name)
    print(f"Contract references valid: {len(rows)} contracts")


def manifests(root):
    return sorted((root / "docs/mxc/manifests").glob("*.json"))


def manifest_schema(root):
    schema_check(root, "schemas/source-manifest-v1.schema.json", manifests(root))


def runtime_schema(root):
    # This repository owns the format, never a generated native runtime instance.
    schema_check(root, "schemas/runtime-manifest-v1.schema.json", [])
    schema_check(root, "schemas/expected-runtimes-v1.schema.json", [])


def manifest_links(root):
    baseline = set()
    families = set()
    count = 0
    for path in manifests(root):
        data = read(path)
        families.add(data["document_type"])
        baseline.add((data["upstream"]["repository"], data["upstream"]["tag"], data["upstream"]["commit"]))
        seen = set()
        for row in data["entries"]:
            name = row["id"]
            require(name not in seen, f"{path.name}: duplicate manifest ID {name}")
            seen.add(name)
            for source in row["sources"]:
                safe_path(source["path"], name)
            if "specification" in row:
                local_reference(root, row["specification"], name)
            count += 1
    require(len(baseline) <= 1, "Manifest upstream baselines disagree")
    require(not families or families == {"source_inventory", "native_abi_manifest", "api_coverage", "schema_coverage"},
            "Incomplete source manifest families")
    print(f"Manifest references valid: {count} entries; source claims are not execution evidence")


def public_api(root):
    path = root / "docs/mxc/api/public-api.json"
    if not path.exists():
        print("No public API declaration catalog present in this foundation increment")
        return
    data = read(path)
    require(data.get("schema_version") == 1, "Public API catalog schema_version must be 1")
    require(data.get("implementation_authorized") is False, "Public API catalog cannot authorize implementation")
    require(data.get("upstream_commit") and re.fullmatch(r"[0-9a-f]{40}", data["upstream_commit"]),
            "Public API catalog needs a full upstream SHA")
    policies = data.get("semantic_policies")
    require(isinstance(policies, dict) and policies, "Missing public API semantic policies")
    symbols = data.get("symbols")
    require(isinstance(symbols, list) and symbols, "Empty public API declaration catalog")
    seen = set()
    for row in symbols:
        name = row.get("id")
        require(isinstance(name, str) and name and name not in seen, f"Duplicate or invalid public API symbol {name}")
        seen.add(name)
        require(isinstance(row.get("signature"), str) and row["signature"].strip(), f"{name}: missing exact signature")
        require(row.get("semantic_policy") in policies, f"{name}: unknown semantic policy")
        require(isinstance(row.get("javadoc"), str) and row["javadoc"].strip(), f"{name}: missing Javadoc contract")
        local_reference(root, row["specification"], name)
    print(f"Public API declaration structure valid: {len(symbols)} symbols; consumer compilation is a separate gate")


if __name__ == "__main__":
    checks = {"contract-schema": contract_schema, "contract-links": contract_links,
              "manifest-schema": manifest_schema, "manifest-links": manifest_links,
              "public-api": public_api, "runtime-schema": runtime_schema}
    try:
        require(len(sys.argv) == 2 and sys.argv[1] in checks, "Unknown check")
        for required in REQUIRED_DOCUMENTS:
            local_reference(Path.cwd(), required, "Required document")
        checks[sys.argv[1]](Path.cwd())
    except (ValueError, KeyError, OSError, TypeError) as error:
        print(f"Check failed: {error}", file=sys.stderr)
        raise SystemExit(1)
