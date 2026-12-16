"""Verify the H1 catalog and its direct consumers. No network or product code."""
from __future__ import annotations

import hashlib
import json
from graphlib import TopologicalSorter
from pathlib import Path
import re

from jsonschema import Draft202012Validator

from declarations import units

ROOT = Path(__file__).resolve().parents[2]
AREA = Path("docs/libraries")
KIND = "catalog"
PROFILES = {
    "device-spring-boot-starter": "spring-native",
    "harness-adk": "ai-jvm",
    "harness-spring-boot-starter": "ai-jvm",
    "release-verification-junit": "junit-native",
    "release-gradle-plugin": "gradle-host",
    "bom": "platform",
}
# Removing an entire family must require an explicit scope change.
EXPECTED = frozenset("""
workspace sandbox sandbox-mxc execution-api execution-local execution-sandbox
device-contracts device-client-jdk device-spring-boot-starter execution-device mcp-core
mcp-client mcp-server mcp-device mcp-execution skills harness-api harness-adk
harness-mcp harness-execution harness-spring-boot-starter ci-executor ci-gitlab
release-verification release-verification-junit release-gradle-plugin documents-api
documents-html documents-pdf documents-tika search-api search-sqlite search-lucene
search-pgvector bom
""".split())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate property {key}")
        result[key] = value
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(root, path):
    target = root / path
    require(target.is_file() and target.resolve() == target.absolute(), f"missing or linked {path}")
    return target.read_bytes()


def by_id(rows):
    result = {item["id"]: item for item in rows}
    require(len(result) == len(rows), "duplicate ID")
    return result


def waves(graph, external=()):
    keys = set(graph)
    for owner, deps in graph.items():
        missing = set(deps) - keys - set(external)
        require(not missing, f"{owner}: unknown inputs {sorted(missing)}")
    sorter = TopologicalSorter({k: set(v) & keys for k, v in graph.items()})
    sorter.prepare()
    result = []
    while sorter.is_active():
        batch = sorted(sorter.get_ready())
        result.append(batch)
        sorter.done(*batch)
    return result


def strict_samples(text, key):
    """Reject invalid machine examples and malformed Markdown tables."""
    block = None
    width = None
    for line in text.splitlines():
        if line.startswith("```"):
            if block is None:
                block, buffer = line[3:], []
            else:
                if block in {"json", "jsonl"}:
                    for sample in (buffer if block == "jsonl" else ["\n".join(buffer)]):
                        json.loads(sample, object_pairs_hook=unique)
                block = None
            width = None
        elif block is not None:
            buffer.append(line)
        elif line.startswith("|"):
            count = len(re.findall(r"(?<!\\)\|", line))
            if width is None:
                width = count
            require(count == width, f"{key}: malformed table")
        else:
            width = None
    require(block is None, f"{key}: unclosed example")


def check_docs(root, expected):
    folder = root / AREA
    paths = {p.name for p in folder.iterdir()}
    required = {"README.md", KIND + ".json"} | {k + ".md" for k in expected}
    require(paths == required, f"unclassified or missing packet files {paths ^ required}")
    index = read(root, AREA / "README.md").decode()
    result = {}
    for key, wanted in expected.items():
        data = read(root, AREA / (key + ".md"))
        require(digest(data) == wanted, f"{key}: stale content digest")
        text = data.decode()
        require(text.startswith("# ") and text.count("\n```") % 2 == 0,
                f"{key}: missing heading or unclosed fence")
        require(f"]({key}.md)" in index, f"missing index link for {key}")
        strict_samples(text, key)
        result[key] = text
    for page in [index, *result.values()]:
        for link in re.findall(r"\]\(([^\s)]+)\)", page):
            if link.startswith(("https://", "http://", "#", "mailto:")):
                continue
            path = (folder / link.partition("#")[0]).resolve()
            require(path.is_relative_to(root) and path.exists(), f"broken local link {link}")
    return result


def check_signatures(root, data, nodes):
    area = Path("docs/api")
    blob = read(root, area / "index.json")
    require(digest(blob) == data["apiIndexSha256"], "stale API manifest")
    api = json.loads(blob, object_pairs_hook=unique)
    schema = json.loads(read(root, "schemas/library-api-v1.schema.json"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(api)
    ids = {row["artifact"] for row in api["artifacts"]}
    require(len(ids) == len(api["artifacts"]) and ids == set(nodes) - {"bom"}, "API scope drift")
    paths = {p.name for p in (root / area).iterdir()}
    wanted = {"index.json", "README.md"} | {k + ".md" for k in ids}
    require(paths == wanted, f"unexpected API files: {paths ^ wanted}")
    guide = read(root, area / "README.md").decode()
    strict_samples(guide, "API guide")
    packages = {}
    for record in api["artifacts"]:
        key = record["artifact"]
        path = area / (key + ".md")
        body = read(root, path)
        require(f"]({key}.md)" in guide, f"missing API index link for {key}")
        require(digest(body) == record["sha256"], f"{key}: stale signature digest")
        strict_samples(body.decode(), key)
        names = sorted(units(root / path))
        require(names == record["topLevel"], f"{key}: type inventory drift")
        require(record["classCount"] >= len(names), f"{key}: missing class coverage")
        for name in names:
            package = name.rsplit(".", 1)[0]
            require(packages.setdefault(package, key) == key, f"split package {package}")


def validate(root=ROOT):
    data = json.loads(read(root, AREA / (KIND + ".json")), object_pairs_hook=unique)
    schema = json.loads(read(root, "schemas/library-" + KIND + "-v1.schema.json"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(data)
    external = set(data["existing"])
    units = by_id(data["contracts"])
    waves({k: v["reviewAfter"] for k, v in units.items()})
    docs = check_docs(root, {k: v["sha256"] for k, v in units.items()})
    nodes = by_id(data["artifacts"])
    require(set(nodes) == EXPECTED, f"changed artifact scope {set(nodes) ^ EXPECTED}")
    seen = {"qualification"}
    for name, row in nodes.items():
        require(row["profile"] == PROFILES.get(name, "native"), f"{name}: wrong native policy")
        floor = (None if name == "bom" else 17 if name == "device-contracts"
                 else 21 if name.startswith("release-") else 25)
        require(row["release"] == floor, f"{name}: target floor")
        require(not set(row["public"]).intersection(row["acceptAlso"]), f"{name}: repeated edge")
        require("bom" not in row["public"], "forced BOM")
        for key in row["contracts"]:
            require(key in docs and f"\n## {name}\n" in docs[key], f"{name}: missing contract in {key}")
            seen.add(key)
    require(seen == set(units), "unbound contract")
    waves({k: v["public"] + v["acceptAlso"] for k, v in nodes.items()}, external)
    check_signatures(root, data, nodes)
    return data


if __name__ == "__main__":
    result = validate()
    print(f"Verified {len(result['contracts'])} contracts and {len(result['artifacts'])} artifacts")
