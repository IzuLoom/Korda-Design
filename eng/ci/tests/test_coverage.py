"""Small formal-document fixtures exercise coverage through real Git events."""
import unittest

import test_ci

API = test_ci.API
LINKS = "docs/mxc/api/coverage-links.json"
SOURCES = ["docs/mxc/manifests/api-coverage.json", "docs/mxc/manifests/schema-coverage.json",
           "docs/mxc/manifests/native-abi.json"]


class CoverageCI(unittest.TestCase):
    def setUp(self):
        self.f = test_ci.DocumentCI(methodName="test_prose_selects_zero_checks_and_dependencies")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.root = self.f.root
        with (self.root / "eng/ci/registry.py").open("a") as out:
            out.write("\nREQUIRED_DOCUMENTS += ('" + LINKS + "',)\n")
        row = dict(id="Fixture", owner="Fixture", kind="type", signature="public record Fixture(int value)",
                   semantic_policy="value", javadoc="A complete design fixture.",
                   specification="docs/mxc/api/declarations.md", behavior="Immutable value.", defaults="None.",
                   nullability="No null.", ownership="Detached.", thread_safety="Immutable.", compatibility="Fixed.",
                   parameters=[], returns=None, throws=[], static=False, compiler_generated=False,
                   implementation_tasks=["MXC-API"], test_families=["mxc-api"], origin="upstream_mapped",
                   source_ids=[{"manifest": path, "id": "fixture"} for path in SOURCES],
                   origin_rationale="Maps all three fixture source rows.")
        self.f.write_json(API, dict(schema_version=1, implementation_authorized=False, upstream_commit="1" * 40,
                                   semantic_policies={"value": "Immutable value"}, counts={"types": 1, "symbols": 1},
                                   symbols=[row]))
        self.f.write_json(LINKS, dict(schema_version=1, implementation_authorized=False, upstream_commit="1" * 40,
                                    public_api=API, scope="Design fixture, not product behavior.",
                                    sources=[{"manifest": p, "count": 1} for p in SOURCES], counts={"public_api": 3},
                                    entries=[dict(source_manifest=p, source_id="fixture", disposition="public_api",
                                                  java_symbols=["Fixture"], implementation_tasks=["MXC-API"],
                                                  test_families=["mxc-api"], rationale="Explicit fixture mapping.")
                                             for p in SOURCES]))
        self.base = self.f.commit("coverage fixture")

    def check(self, expected=0):
        return self.f.execute(expected=expected, base=self.base)

    def change(self, path, action):
        self.f.mutate(path, action)
        self.f.commit("changed formal input")

    def test_exact_coverage_runs_once_for_multiple_source_changes(self):
        for path in SOURCES:
            self.f.mutate(path, lambda d: d.update(note="revised"))
        self.f.commit("three source changes")
        self.assertEqual(self.f.selected(base=self.base)["checks"],
                         ["api-coverage", "manifest-links", "manifest-schema"])
        self.assertEqual(self.check().stdout.count("PASS api-coverage"), 1)

    def test_removed_source_row_is_not_hidden_by_counts(self):
        self.change(LINKS, lambda d: d["entries"].pop())
        self.assertIn("Incomplete source coverage", self.check(expected=1).stderr)

    def test_unknown_java_symbol_fails(self):
        self.change(LINKS, lambda d: d["entries"][0].update(java_symbols=["Missing"]))
        self.assertIn("Unknown Java coverage target", self.check(expected=1).stderr)

    def test_reverse_reference_drift_fails(self):
        self.change(API, lambda d: d["symbols"][0]["source_ids"].pop())
        self.assertIn("reverse references disagree", self.check(expected=1).stderr)

    def test_empty_javadoc_fails_schema(self):
        self.change(API, lambda d: d["symbols"][0].update(javadoc=""))
        self.check(expected=1)

    def test_coverage_baseline_mismatch_fails(self):
        self.change(LINKS, lambda d: d.update(upstream_commit="2" * 40))
        self.assertIn("upstream mismatch", self.check(expected=1).stderr)

    def test_declaring_type_and_origin_are_checked(self):
        self.change(API, lambda d: d["symbols"][0].update(owner="Missing"))
        self.assertIn("Missing declaring public type", self.check(expected=1).stderr)

    def test_deleting_catalog_cannot_return_to_bootstrap(self):
        (self.root / LINKS).unlink()
        self.f.commit("delete whole coverage catalog")
        self.check(expected=1)

    def test_coverage_schema_change_selects_coverage(self):
        p = self.root / "schemas/api-coverage-links-v1.schema.json"
        p.write_text(p.read_text() + "\n")
        self.f.commit("schema input changed")
        self.assertEqual(self.f.selected(base=self.base)["checks"], ["api-coverage"])
        self.check()

    def test_source_rename_selects_and_rejects_old_reference(self):
        self.f.git("mv", SOURCES[0], "docs/mxc/manifests/renamed.json")
        self.f.commit("renamed referenced source")
        self.assertIn("api-coverage", self.f.selected(base=self.base)["checks"])
        self.check(expected=1)

    def test_schema_rejects_unauthorized_implementation(self):
        self.change(LINKS, lambda d: d.update(implementation_authorized=True))
        self.check(expected=1)

    def test_ordinary_unreferenced_prose_has_zero_checks(self):
        self.f.write("docs/mxc/plain.md", "# Plain prose\n")
        self.f.commit("plain prose")
        self.assertEqual(self.f.selected(base=self.base)["checks"], [])


if __name__ == "__main__":
    unittest.main()
