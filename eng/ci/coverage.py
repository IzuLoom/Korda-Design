#!/usr/bin/env python3
"""Check exact source-to-public-design coverage; no product implementation runs."""
from collections import Counter
from pathlib import Path
import sys

from checks import local_reference, read, require, schema_check
from registry import REQUIRED_DOCUMENTS

API = "docs/mxc/api/public-api.json"
LINKS = "docs/mxc/api/coverage-links.json"
SOURCES = {"docs/mxc/manifests/api-coverage.json",
           "docs/mxc/manifests/schema-coverage.json",
           "docs/mxc/manifests/native-abi.json"}


def validate(root):
    for path in REQUIRED_DOCUMENTS:
        local_reference(root, path, "Required document")
    schema_check(root, "schemas/public-api-v1.schema.json", [])
    schema_check(root, "schemas/api-coverage-links-v1.schema.json", [])
    if not (root / LINKS).exists():
        print("No source-to-Java coverage catalog in this bootstrap fixture")
        return
    schema_check(root, "schemas/public-api-v1.schema.json", [root / API])
    schema_check(root, "schemas/api-coverage-links-v1.schema.json", [root / LINKS])
    api, coverage = read(root / API), read(root / LINKS)
    require(coverage["public_api"] == API, "Unexpected public API target")
    require(api["upstream_commit"] == coverage["upstream_commit"], "API/coverage upstream mismatch")
    declared = [row["manifest"] for row in coverage["sources"]]
    require(set(declared) == SOURCES and len(declared) == len(SOURCES), "Incomplete or duplicate source set")
    expected = set()
    for source in coverage["sources"]:
        local_reference(root, source["manifest"], "Coverage source")
        data = read(root / source["manifest"])
        require(data["upstream"]["commit"] == api["upstream_commit"], "Source/API upstream mismatch")
        ids = [row["id"] for row in data["entries"]]
        require(len(ids) == len(set(ids)) == source["count"], "Source row count/identity mismatch")
        expected.update((source["manifest"], name) for name in ids)
    symbols = {row["id"]: row for row in api["symbols"]}
    require(len(symbols) == len(api["symbols"]), "Duplicate public symbol")
    types = {row["id"] for row in api["symbols"] if row["kind"] == "type"}
    require(api["counts"] == {"types": len(types), "symbols": len(symbols)}, "Public declaration counts disagree")
    inverse = {name: set() for name in symbols}
    actual = set()
    for row in coverage["entries"]:
        key = row["source_manifest"], row["source_id"]
        require(key in expected and key not in actual, f"Unknown or duplicate source coverage: {key}")
        actual.add(key)
        require(row["disposition"] != "public_api" or row["java_symbols"], "Public disposition has no Java symbol")
        for name in row["java_symbols"]:
            require(name in symbols, f"Unknown Java coverage target: {name}")
            inverse[name].add(key)
    require(actual == expected, f"Incomplete source coverage: {len(expected - actual)} missing rows")
    require(dict(Counter(row["disposition"] for row in coverage["entries"])) == coverage["counts"],
            "Disposition counts disagree")
    for name, row in symbols.items():
        require(row["owner"] in types, f"Missing declaring public type: {name}")
        require(row["semantic_policy"] in api["semantic_policies"], f"Unknown semantic policy: {name}")
        local_reference(root, row["specification"], name)
        sources = {(source["manifest"], source["id"]) for source in row["source_ids"]}
        require(len(sources) == len(row["source_ids"]), f"Duplicate symbol source: {name}")
        require(sources == inverse[name], f"Source/Java reverse references disagree: {name}")
        require((row["origin"] == "upstream_mapped") == bool(sources), f"Incorrect origin label: {name}")
    print(f"Exact design coverage valid: {len(actual)} source rows; {len(types)} types; {len(symbols)} symbols")
    print("Task/gate existence is checked by Plan against this exact merged Design commit")


if __name__ == "__main__":
    try:
        validate(Path.cwd())
    except (ValueError, KeyError, OSError, TypeError) as error:
        print(f"Check failed: {error}", file=sys.stderr)
        raise SystemExit(1)
