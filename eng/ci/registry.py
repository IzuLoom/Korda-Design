"""Additive document types, checks and real references; Python owns routing."""
from dataclasses import dataclass
import json
from pathlib import Path

# Catalogs introduced by the source audit remain required. Removing a whole
# catalog must fail rather than silently return the repository to bootstrap.
REQUIRED_DOCUMENTS: tuple[str, ...] = (
    "docs/mxc/manifests/source-inventory.json",
    "docs/mxc/manifests/native-abi.json",
    "docs/mxc/manifests/api-coverage.json",
    "docs/mxc/manifests/schema-coverage.json",
    "docs/mxc/contracts/index.json",
    "docs/mxc/api/public-api.json",
    "docs/mxc/api/coverage-links.json",
    "schemas/public-api-v1.schema.json",
    "schemas/api-coverage-links-v1.schema.json",
    "schemas/runtime-manifest-v1.schema.json",
    "schemas/expected-runtimes-v1.schema.json",
)


@dataclass(frozen=True)
class Check:
    command: tuple[str, ...]
    requirements: tuple[str, ...] = ()


@dataclass(frozen=True)
class DocumentType:
    checks: tuple[str, ...] = ()
    affects: tuple[str, ...] = ()


@dataclass(frozen=True)
class Registration:
    paths: tuple[str, ...]
    types: tuple[str, ...]


CHECKS = {
    "ci-self-test": Check(("python3", "-m", "unittest", "discover", "-s", "eng/ci/tests", "-v"),
                         ("jsonschema==4.23.0",)),
    "contract-links": Check(("python3", "eng/ci/checks.py", "contract-links")),
    "contract-schema": Check(("python3", "eng/ci/checks.py", "contract-schema"),
                             ("jsonschema==4.23.0",)),
    "manifest-links": Check(("python3", "eng/ci/checks.py", "manifest-links")),
    "manifest-schema": Check(("python3", "eng/ci/checks.py", "manifest-schema"),
                             ("jsonschema==4.23.0",)),
    "public-api": Check(("python3", "eng/ci/checks.py", "public-api")),
    "runtime-schema": Check(("python3", "eng/ci/checks.py", "runtime-schema"),
                            ("jsonschema==4.23.0",)),
    "api-coverage": Check(("python3", "eng/ci/coverage.py"), ("jsonschema==4.23.0",)),
}
TYPES = {
    "prose": DocumentType(),
    "repository-metadata": DocumentType(),
    "contract-index": DocumentType(("contract-schema", "contract-links")),
    "contract-reference": DocumentType(("contract-links",)),
    "contract-schema": DocumentType((), ("contract-index",)),
    "manifest": DocumentType(("manifest-schema", "manifest-links")),
    "manifest-schema": DocumentType((), ("manifest",)),
    "manifest-reference": DocumentType(("manifest-links",)),
    "public-api": DocumentType(("public-api",)),
    "api-reference": DocumentType(("public-api",)),
    "runtime-format-schema": DocumentType(("runtime-schema",)),
    "api-coverage": DocumentType(("api-coverage",)),
    "api-coverage-schema": DocumentType((), ("api-coverage",)),
    "ci-tooling": DocumentType(("ci-self-test",), ("contract-index", "manifest", "public-api", "api-coverage", "runtime-format-schema")),
}
REGISTRATIONS = (
    Registration(("README.md", "AGENTS.md", "CURRENT-PHASE.md", "docs/*.md",
                  "templates/*.md", "eng/ci/*.md"), ("prose",)),
    Registration(("LICENSE", ".gitignore", ".gitattributes"), ("repository-metadata",)),
    Registration(("docs/mxc/contracts/index.json",), ("contract-index",)),
    Registration(("schemas/contract-index-v1.schema.json",), ("contract-schema",)),
    Registration(("docs/mxc/manifests/*.json",), ("manifest",)),
    Registration(("schemas/source-manifest-v1.schema.json",), ("manifest-schema",)),
    Registration(("docs/mxc/api/public-api.json",), ("public-api",)),
    Registration(("schemas/runtime-manifest-v1.schema.json", "schemas/expected-runtimes-v1.schema.json"),
                 ("runtime-format-schema",)),
    Registration(("docs/mxc/api/coverage-links.json",), ("api-coverage",)),
    Registration(("schemas/public-api-v1.schema.json", "schemas/api-coverage-links-v1.schema.json"),
                 ("api-coverage-schema",)),
    Registration(("eng/ci/*.py", "eng/ci/requirements.txt", "eng/ci/merge-ruleset.json",
                  ".github/workflows/*.yml"), ("ci-tooling",)),
)


def reference_registrations(root: Path) -> tuple[Registration, ...]:
    """Surviving consumers select validation when their referenced files change.

    A malformed consumer is checked by its own structured type. No dispatcher or
    workflow changes are required when another consumer type is registered here.
    """
    rows = []
    groups = [(root / "docs/mxc/contracts/index.json", "contracts", "spec_path", "contract-reference"),
              (root / "docs/mxc/api/public-api.json", "symbols", "specification", "api-reference")]
    groups.extend((p, "entries", "specification", "manifest-reference")
                  for p in (root / "docs/mxc/manifests").glob("*.json"))
    for path, collection, field, kind in groups:
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text())
            targets = tuple(sorted({row[field] for row in data.get(collection, [])
                                    if isinstance(row, dict) and isinstance(row.get(field), str)}))
        except (ValueError, TypeError, AttributeError):
            continue
        if targets:
            rows.append(Registration(targets, (kind,)))
    coverage = root / "docs/mxc/api/coverage-links.json"
    if coverage.is_file():
        try:
            data = json.loads(coverage.read_text())
            targets = tuple(sorted({data["public_api"]} | {row["manifest"] for row in data["sources"]}))
            rows.append(Registration(targets, ("api-coverage",)))
        except (ValueError, TypeError, KeyError, AttributeError):
            pass
    return tuple(rows)


REGISTRATIONS += reference_registrations(Path(__file__).resolve().parents[2])


# H1 library documents have one shared structural consumer in this repository.
CHECKS["library-catalog"] = Check(("python3", "eng/ci/libraries.py"), ("jsonschema==4.23.0",))
TYPES["library-catalog"] = DocumentType(("library-catalog",))
REGISTRATIONS += (
    Registration(("docs/libraries/*", "schemas/library-catalog-v1.schema.json",
                  "docs/api/*", "schemas/library-api-v1.schema.json"),
                 ("library-catalog",)),
)
_ci = TYPES["ci-tooling"]
TYPES["ci-tooling"] = DocumentType(_ci.checks, _ci.affects + ("library-catalog",))
