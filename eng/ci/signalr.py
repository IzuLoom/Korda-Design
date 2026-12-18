"""Check the SignalR contract inventory and documentation references offline."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from checks import local_reference, read, require, schema_check


AREA = Path("docs/signalr")
INDEX = AREA / "contracts/index.json"
SCHEMA = "schemas/signalr-contract-index-v1.schema.json"
SPECS = {
    "SR-ARCH": "contracts/architecture.md",
    "SR-WIRE": "contracts/wire.md",
    "SR-RUN": "contracts/runtime.md",
    "SR-ACK": "contracts/reconnect.md",
    "SR-HTTP": "contracts/transports.md",
    "SR-SPRING": "contracts/spring.md",
    "SR-LAB": "contracts/lab.md",
    "SR-API": "api/java.md",
}
LINK = re.compile(r"\[[^\]\n]*\]\(([^\s)]+)|^ {0,3}\[[^\]\n]+\]:\s+(\S+)", re.MULTILINE)
SOURCE = re.compile(r"https?://(?:github\.com/dotnet/aspnetcore/(?:blob|tree|commit|raw)"
                    r"|raw\.githubusercontent\.com/dotnet/aspnetcore)/([^/#?\s)>]+)", re.I)


def check_header(path, row):
    """Read the contract metadata in a heading, a paragraph or a Markdown table."""
    header = "\n".join(path.read_text(encoding="utf-8").splitlines()[:10])
    header = header.replace("*", "").replace("`", "").replace("|", " ")
    identity = re.search(r"\bSR-[A-Z]+\b", header)
    name = row["id"]
    require(identity and identity[0] == name, f"{name}: missing or mismatched contract ID")
    revision = re.search(r"\brevision\s*:?\s*(\d+)\b", header, re.I)
    require(revision and int(revision[1]) == row["revision"], f"{name}: revision mismatch")
    require(re.search(rf"\b{row['status']}\b", header, re.I), f"{name}: status mismatch")


def references(root, path, text, commit):
    """Check local Markdown destinations and the ASP.NET Core source revision."""
    for revision in SOURCE.findall(text):
        require(revision == commit, f"{path}: unexpected ASP.NET Core revision {revision!r}")
    targets = set()
    for inline, definition in LINK.findall(text):
        href = (inline or definition).strip("<>")
        url = urlsplit(href)
        if url.scheme in ("http", "https", "mailto"):
            continue
        name = unquote(url.path)
        require(not url.scheme and not url.netloc and not name.startswith("/") and "\\" not in name,
                f"{path}: unsafe link {href!r}")
        if not name:
            continue
        target = (root / path.parent / name).resolve()
        require(target.is_relative_to(root) and target.exists(), f"{path}: broken link {href!r}")
        targets.add(target.relative_to(root))
    return targets


def validate(root):
    root = root.resolve()
    local_reference(root, SCHEMA, "SignalR schema")
    local_reference(root, str(INDEX), "SignalR index")
    schema_check(root, SCHEMA, [root / INDEX])
    data = read(root / INDEX)
    rows = data["contracts"]
    by_id = {row["id"]: row for row in rows}
    require(len(by_id) == len(rows), "Duplicate SignalR ID")
    require(by_id.keys() == SPECS.keys(), f"Unexpected SignalR ID set: {by_id.keys() ^ SPECS.keys()}")
    overview = AREA / "README.md"
    local_reference(root, str(overview), "SignalR overview")
    expected = {AREA / name for name in SPECS.values()}
    actual = {p.relative_to(root) for section in ("api", "contracts")
              for p in (root / AREA / section).rglob("*.md")}
    require(actual == expected, f"SignalR specifications differ from inventory: {actual ^ expected}")
    for name, spec in SPECS.items():
        row = by_id[name]
        require(row["spec_path"] == str(AREA / spec), f"{name}: incorrect spec_path")
        local_reference(root, row["spec_path"], name)
        check_header(root / row["spec_path"], row)
    for doc in (root / AREA).rglob("*.md"):
        path = doc.relative_to(root)
        local_reference(root, str(path), "SignalR document")
        targets = references(root, path, doc.read_text(encoding="utf-8"), data["upstream"]["commit"])
        if path == overview:
            require(expected <= targets, f"SignalR overview missing links: {expected - targets}")
    print(f"SignalR contract references valid: {len(rows)} contracts at {data['upstream']['commit']}")


if __name__ == "__main__":
    try:
        validate(Path.cwd())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"SignalR validation failed: {error}", file=sys.stderr)
        raise SystemExit(1)
