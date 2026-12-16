"""Type-check H1 documentation. Never execute a declaration or resolve product dependencies."""
from __future__ import annotations

import argparse
import concurrent.futures
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FENCE = re.compile(r"^```java\n(.*?)^```[ \t]*$", re.M | re.S)
PACKAGE = re.compile(r"^package (io\.github\.izuloom\.korda(?:\.[a-z][a-z0-9_]*)+);", re.M)
TYPE = re.compile(r"^public\s+(?:(?:abstract|sealed|non-sealed|final|strictfp)\s+)*"
                  r"(?:class|interface|record|enum|@interface)\s+([a-zA-Z_$][\w$]*)", re.M)
HOSTS = {"release-verification-junit": "JUNIT_API_PATH",
         "release-gradle-plugin": "GRADLE_API_PATH", "mcp-server": "SERVLET_API_PATH"}


def units(path):
    text = path.read_text(encoding="utf-8")
    result = {}
    for number, block in enumerate(FENCE.findall(text), 1):
        pkg = PACKAGE.findall(block)
        decl = TYPE.findall(block)
        if len(pkg) != 1 or len(decl) != 1:
            raise ValueError(f"{path}:{number}: require one package and one public type")
        name = pkg[0] + "." + decl[0]
        if name in result:
            raise ValueError(f"{path}:{number}: duplicate {name}")
        result[name] = block
    if not result or len(result) != text.count("```java\n"):
        raise ValueError(f"{path}: missing or unclosed Java declarations")
    return result


def probe(key, item, doc, work, javac, listings=None):
    root = work / key
    out = root / "bin"
    out.mkdir(parents=True)
    sources = []
    for name, block in units(doc).items():
        f = root / "src" / (name.replace(".", "/") + ".java")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(block)
        sources.append(str(f))
    cp = [str(work / name / "bin") for name in item["public"] if name != "mxc"]
    if key in HOSTS:
        cp.append(os.environ[HOSTS[key]])
    command = [javac, "-J-Xmx256m", "-proc:none", "-encoding", "UTF-8", "-parameters",
               "--release", str(item["release"]), "--class-path", os.pathsep.join(cp) or str(out),
               "--source-path", str(out), "-d", str(out), *sources]
    subprocess.run(command, check=True, cwd=work)
    paths = sorted(str(path) for path in out.rglob("*.class"))
    javap = str(Path(javac).with_name("javap"))
    listing = subprocess.check_output(
        [javap, "-J-Xmx160m", "-public", "-constants", "-s", *paths],
        text=True, cwd=work)
    lines = [line.strip() for line in listing.splitlines()
             if line.strip() and not line.startswith("Compiled from")]
    normalized = ("\n".join(lines) + "\n").encode("utf-8")
    snapshot = sha256(normalized).hexdigest()
    if listings is not None:
        with (listings / (key + ".abi")).open("xb") as stream:
            stream.write(normalized)
    return {"artifact": key, "sha256": sha256(doc.read_bytes()).hexdigest(),
            "abiSha256": snapshot, "classCount": len(paths),
            "publicMemberCount": sum(line.startswith("descriptor:") for line in lines),
            "topLevel": sorted(units(doc))}


def run(artifacts, folder, work, javac, on_success, jobs, listings=None):
    pending = {a["id"]: a for a in artifacts if a["id"] != "bom"}
    complete = {"mxc"}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        active = {}
        while pending or active:
            for name, item in list(pending.items()):
                if set(item["public"]) <= complete:
                    doc = folder / (name + ".md")
                    active[pool.submit(probe, name, item, doc, work, javac, listings)] = name
                    del pending[name]
            if not active:
                raise ValueError(f"unresolved or cyclic declarations {sorted(pending)}")
            done, _ = concurrent.futures.wait(active, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                name = active.pop(future)
                on_success(future.result())
                complete.add(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--javac", required=True, help="absolute path to the JDK 27 compiler")
    parser.add_argument("--jobs", type=int, default=3, choices=range(1, 9))
    parser.add_argument("--listings", type=Path, help="new external scratch directory for normalized ABI listings")
    args = parser.parse_args()
    if args.listings is not None:
        args.listings = args.listings.resolve()
        if args.listings.is_relative_to(ROOT):
            parser.error("use a fresh directory outside the Design checkout")
        args.listings.mkdir(mode=0o700, parents=False, exist_ok=False)
    catalog = json.loads((ROOT / "docs/libraries/catalog.json").read_text())
    index = json.loads((ROOT / "docs/api/index.json").read_text())
    items = {entry["artifact"]: entry for entry in index["artifacts"]}

    def verify(result):
        name = result["artifact"]
        expected = items.pop(name)
        for field, value in result.items():
            if expected[field] != value:
                raise ValueError(f"{name}: {field} mismatch, expected {expected[field]}, saw {value}")
        print(f"{name}: {len(result['topLevel'])} types, {result['publicMemberCount']} descriptors")

    with tempfile.TemporaryDirectory() as scratch:
        run(catalog["artifacts"], ROOT / "docs/api", Path(scratch), args.javac, verify, args.jobs, args.listings)
    if items:
        raise ValueError(f"unverified declarations: {sorted(items)}")
