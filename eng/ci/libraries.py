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


def check_wire_examples(docs):
    """Rebuild byte assertions from the protocol examples, never from their file hashes."""
    grammar = {
        "device": [("Register", "Registered minimum", "Invoke", "Accepted", "Result"),
                   ("Resume", "Snapshot", "TransferOffer", "TransferReady")],
        "execution-device": [("Output request", "Output response", "Input before storage", "Cancel",
                              "Attach", "Empty page", "Transfer state")],
        "mcp": [("1", "2", "3", "4", "5", "6")],
    }
    checked = 0
    for key, labels in grammar.items():
        page = docs[key]
        examples = re.findall(r"^```jsonl\n(.*?)^```$", page, re.M | re.S)
        fields = re.findall(r"^\| ([^|]+) \| ([0-9]+) \| `?([0-9a-f]{64})`? \|$", page, re.M)
        for names in labels:
            candidates = [block.splitlines() for block in examples if len(block.splitlines()) == len(names)]
            require(len(candidates) == 1, f"{key}: missing or ambiguous examples for {names}")
            pairs = list(zip(names, candidates[0]))
            if names[0] == "Register":
                extra = [name for name, _, _ in fields if name.startswith("Registered extended")]
                require(len(extra) == 1, "missing extended registration")
                suffix = ',"ownerNode":"n1","ownerExpiresMs":"1800000030000"'
                require(suffix in extra[0], "wrong extended registration fields")
                pairs.append((extra[0], candidates[0][1][:-1] + suffix + "}"))
            for label, line in pairs:
                expected = [(int(size), value) for name, size, value in fields if name == label]
                payload = (line + ("\n" if key == "mcp" else "")).encode("utf-8")
                require(expected == [(len(payload), digest(payload))], f"{key}: wire bytes differ for {label}")
                checked += 1


    def framed(parts):
        values = [v.encode("utf-8") if isinstance(v, str) else v for v in parts]
        return b"".join(len(v).to_bytes(4, "big") + v for v in values)

    def literal(name, start):
        blocks = re.findall(r"^```json\n(.*?)^```$", docs[name], re.M | re.S)
        hits = [b[:-1] for b in blocks if b.startswith(start)]
        require(len(hits) == 1, f"{name}: expected a unique {start} example")
        return hits[0]

    def bound(name, value, size):
        require(len(value) == size and digest(value) in docs[name],
                f"{name}: missing fingerprint for {size} byte example")

    import base64
    invoke = literal("execution-device", '{"v":1,"kind":"Invoke"')
    bound("execution-device", invoke.encode(), 462)
    envelope = json.loads(invoke)
    require(digest(framed(["execution/v1", "output", "k9", "e9"])) == envelope["idempotencyKey"],
            "wrong operation key")
    match = re.search(r'^\{.*"kind":"Invoke".*$', docs["device"], re.M)
    require(match is not None, "missing Device invocation")
    for name, size, message in [
        ("execution-device", 128, envelope),
        ("device", 69, json.loads(match[0]))
    ]:
        target = message["target"]
        payload = message["payload"]
        body = base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))
        require(base64.urlsafe_b64encode(body).decode().rstrip("=") == payload, "noncanonical payload")
        if name == "execution-device":
            require(body.decode() in docs[name].splitlines(), "missing verbatim execution body")
        frame = framed(["s1", target["deviceId"], target["applicationId"], target["instanceId"],
                        message["service"], message["methodId"], str(message["version"]), body])
        bound(name, frame, size)
    bound("device", framed(["tenant1", "s1", "k9"]), 23)
    bound("sandbox", literal("sandbox", '{"version":"1.0.0"').encode(), 354)
    manifest = literal("release", '{"releaseId":"rel1"')
    require(digest(b"abc") in manifest, "release: wrong fixture JAR hash")
    bound("release", manifest.encode(), 224)
    bound("release", manifest.replace(digest(b"abc"), digest(b"abd")).encode(), 224)

    parts = json.loads(literal("mcp-bridges", '["mcp-execution/1"'))
    require(len(parts) == 13 and parts[-2] == "0", "bridge: wrong detached marker")
    bound("mcp-bridges", framed(parts), 228)
    bound("mcp-bridges", framed(parts[:-2] + ["1", parts[-1]]), 228)
    reverse = dict(reversed(list(json.loads(parts[-1]).items())))
    bound("mcp-bridges", framed(parts[:-1] + [json.dumps(reverse, separators=(",", ":"))]), 228)
    return checked + 11


def check_effects(text):
    """Exhaust the documented one-effect abstraction, including loss before and after launch."""
    import collections
    samples = re.findall(r"^```json\n(.*?)^```$", text, re.M | re.S)
    models = [json.loads(raw, object_pairs_hook=unique) for raw in samples]
    selected = [m for m in models if isinstance(m, dict) and m.get("model") == "int-effect-1"]
    require(len(selected) == 1, "missing or duplicate effect model")
    steps = selected[0]["steps"]
    expected = set("reserve approve consume submit admit launch record clean inspect finish "
                   "revoke hostCrash drop targetCrash".split())
    require(len(steps) == len(expected) and {s[0] for s in steps} == expected, "unexpected transitions")
    rules = [(name, set(needs), set(denies), set(add), set(remove))
             for name, needs, denies, add, remove in steps]
    # Revocation also drops volatile rights. Require the independent authorization
    # guard at each new crossing, even if that other defense masks a missing guard.
    for name, _, denies, _, _ in rules:
        if name in {"reserve", "approve", "consume", "submit", "admit", "launch", "finish"}:
            require("revoked" in denies, f"missing revocation check at {name}")
    initial = frozenset()
    queue = collections.deque([(initial, ())])
    visited = {initial}
    fired = set()
    proofs = set()
    edges = 0
    while queue:
        state, trace = queue.popleft()
        for name, needs, denies, add, remove in rules:
            if not needs <= state or state & denies:
                continue
            after = (state | add) - remove
            path = " -> ".join((*trace, name))
            require(len(visited) <= 4096, "effect state bound")
            for action, marker in (("consume", "intent"), ("submit", "sent"), ("launch", "launched")):
                if name == action:
                    require(marker not in state and marker in after, "repeated effect: " + path)
                    require("revoked" not in state, "stale authorization: " + path)
            for result, prerequisites in {
                "approved": {"reserved"}, "intent": {"approved"}, "sent": {"intent"},
                "targetIntent": {"sent"}, "launched": {"targetIntent"},
                "receipt": {"launched"}, "projected": {"receipt"}, "cleaned": {"receipt"},
                "accepted": {"projected", "cleaned"},
            }.items():
                require(result not in after or prerequisites <= after, "effect order: " + path)
            require(not {"lostProof", "receipt"} <= after, "fabricated evidence: " + path)
            require(not {"dropped", "targetIntent"} <= after, "redelivery: " + path)
            require(not {"hostLost", "sendRight"} <= after, "send after restart: " + path)
            require(not {"targetLost", "launchRight"} <= after, "launch after restart: " + path)
            require(name != "finish" or "revoked" not in state, "revoked acceptance: " + path)
            if "accepted" in after:
                proofs.add("accepted")
            if "lostProof" in after:
                proofs.add("unknown-after" if "launched" in after else "unknown-before")
            if "dropped" in after:
                proofs.add("dropped")
            fired.add(name)
            edges += 1
            if after not in visited:
                visited.add(after)
                queue.append((after, (*trace, name)))
    require(fired == expected and len(proofs) == 4, "unreachable recovery or positive case")
    return len(visited), edges


def check_journal(text):
    """Reproduce the small reverse-arrival fixture independently of runtime evidence."""
    blocks = re.findall(r"^```jsonl\n(.*?)^```$", text, re.M | re.S)
    require(len(blocks) == 1, "expected one journal vector")
    lines = blocks[0].splitlines()
    require(len(lines) == 4, "wrong journal size")
    prior = bytes(32)
    sizes = []
    records = []
    for line in lines:
        obj = json.loads(line, object_pairs_hook=unique)
        body = line.encode("ascii")
        require(line == json.dumps(obj, sort_keys=True, separators=(",", ":")), "noncanonical frame")
        prior = hashlib.sha256(prior + len(body).to_bytes(4, "big") + body).digest()
        sizes.append(len(body))
        records.append(obj)
    head, b, a, tail = records
    require(head == {"assignment": "1" * 64, "run": "q1", "version": 1} and
            tail == {"expected": 2, "received": 2, "verdict": "PASS"}, "wrong fixture boundary")
    require(b["id"] == "b" and a["id"] == "a" and b["parents"] == ["a"] and not a["parents"]
            and a["seq"] == b["seq"] == 1 and a["role"] != b["role"], "wrong causal structure")
    require(tuple(TopologicalSorter({r["id"]: r["parents"] for r in (b, a)}).static_order())
            == ("a", "b"), "wrong topological order")
    total = sum(sizes) + 36 * len(sizes)
    summary = (f"Journal body bytes `{','.join(map(str, sizes))}`. Total bytes `{total}`. "
               f"Terminal SHA-256 `{prior.hex()}`. Replay order `a,b`.")
    require(text.count(summary) == 1, "wrong journal framing or digest")
    return total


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
    check_wire_examples(docs)
    require(check_journal(docs["qualification"]) == 639, "changed journal vector")
    for name, doc in docs.items():
        require(doc.count("\n## Implementation decisions\n") == 1, f"{name}: missing decisions")
    require(check_effects(docs["qualification"]) == (54, 93), "review effect graph change")
    return data


if __name__ == "__main__":
    result = validate()
    print(f"Verified {len(result['contracts'])} contracts and {len(result['artifacts'])} artifacts")
