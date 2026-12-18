"""Real Git repositories and invalid design data exercise the actual CI entry."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[3]
CONTRACT = "docs/mxc/contracts/index.json"
MANIFEST = "docs/mxc/manifests/native-abi.json"
API = "docs/mxc/api/public-api.json"
SIGNALR = "docs/signalr/contracts/index.json"
ALL = ["api-coverage", "ci-self-test", "contract-links", "contract-schema", "manifest-links",
       "manifest-schema", "public-api", "runtime-schema", "signalr-contracts"]


class DocumentCI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="design-ci-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        shutil.copytree(SOURCE / "schemas", self.root / "schemas")
        for name in ("run.py", "checks.py", "registry.py", "coverage.py", "signalr.py", "requirements.txt"):
            self.write("eng/ci/" + name, (SOURCE / "eng/ci" / name).read_text())
        with (self.root / "eng/ci/registry.py").open("a") as f:
            f.write("\nREQUIRED_DOCUMENTS = " + repr((CONTRACT, API, MANIFEST, SIGNALR,
                "docs/mxc/manifests/source-inventory.json", "docs/mxc/manifests/api-coverage.json",
                "docs/mxc/manifests/schema-coverage.json")) + "\n")
        self.write("eng/ci/tests/test_fixture.py", "import unittest\nfrom pathlib import Path\nclass Test(unittest.TestCase):\n def test_entry(self): Path('.sentinel').write_text('ran')\n")
        self.write(".gitignore", "__pycache__/\n*.py[cod]\n.sentinel\n")
        signalr = json.loads((SOURCE / SIGNALR).read_text())
        self.write_json(SIGNALR, signalr)
        links = []
        for row in signalr["contracts"]:
            target = Path(row["spec_path"]).relative_to("docs/signalr")
            self.assertNotIn("..", target.parts)
            self.write(row["spec_path"], f"# {row['id']} · revision {row['revision']} · candidate\n")
            links.append(f"[{row['id']}]({target.as_posix()})")
        self.write("docs/signalr/README.md", "\n".join(links) + "\n")
        rows = []
        for n in (1, 2):
            path = f"docs/mxc/contracts/MXC-C0{n}-fixture.md"
            self.write(path, f"# MXC-C0{n}: Fixture\n")
            rows.append({"id": f"MXC-C0{n}", "version": 1, "title": "Fixture", "status": "candidate",
                         "evidence": ["source_audited"], "spec_path": path,
                         "dependencies": [] if n == 1 else [{"id": "MXC-C01", "version": 1}]})
        self.write_json(CONTRACT, {"schema_version": 1, "implementation_authorized": False, "contracts": rows})
        for filename, kind in (("native-abi", "native_abi_manifest"), ("source-inventory", "source_inventory"),
                               ("api-coverage", "api_coverage"), ("schema-coverage", "schema_coverage")):
            self.write_json(f"docs/mxc/manifests/{filename}.json", {
                "schema_version": 1, "document_type": kind, "evidence_level": "source_audit",
                "upstream": {"repository": "https://github.com/microsoft/mxc", "tag": "fixture", "commit": "1" * 40},
                "entries": [{"id": "fixture", "kind": "function", "sources": [{"path": "src/fixture.rs", "line": 1}],
                             "specification": "docs/mxc/contracts/MXC-C01-fixture.md"}]})
        self.write("docs/mxc/api/declarations.md", "# Fixture API\n")
        self.write_json(API, {"schema_version": 1, "implementation_authorized": False, "upstream_commit": "1" * 40,
                             "semantic_policies": {"value": "Immutable value"}, "symbols": [{"id": "Fixture",
                             "signature": "public record Fixture(int value)", "semantic_policy": "value",
                             "javadoc": "An immutable fixture.", "specification": "docs/mxc/api/declarations.md"}]})
        self.git("init", "-q", "-b", "mxc")
        self.git("config", "user.name", "CI Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.base = self.commit("valid fixture")

    def write(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value)

    def write_json(self, path, value):
        self.write(path, json.dumps(value, indent=2) + "\n")

    def mutate(self, path, operation):
        value = json.loads((self.root / path).read_text())
        operation(value)
        self.write_json(path, value)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True, stderr=subprocess.PIPE).strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def command(self, *args, expected=0, env=None):
        environment = os.environ.copy()
        for key in ("GITHUB_EVENT_NAME", "GITHUB_EVENT_PATH", "GITHUB_STEP_SUMMARY"):
            environment.pop(key, None)
        environment.update(env or {})
        result = subprocess.run([sys.executable, "eng/ci/run.py", *args], cwd=self.root,
                                env=environment, text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def selected(self, event="pull_request", base=None):
        return json.loads(self.command("--event", event, "--base", base or self.base,
                          "--list", "--json").stdout)

    def execute(self, expected=0, base=None):
        return self.command("--event", "pull_request", "--base", base or self.base, expected=expected)

    def event(self, kind, before, after, branch="mxc"):
        payload = {"ref": "refs/heads/" + branch, "before": before, "after": after} if kind == "push" else {
            "pull_request": {"base": {"ref": branch, "sha": before}, "head": {"sha": after}}}
        path = Path(self.temp.name) / "event.json"
        path.write_text(json.dumps(payload))
        return {"GITHUB_EVENT_NAME": kind, "GITHUB_EVENT_PATH": str(path)}

    def test_prose_selects_zero_checks_and_dependencies(self):
        self.write("docs/mxc/new.md", "# Ordinary prose\n")
        self.commit("prose")
        self.assertEqual(self.selected()["checks"], [])
        self.assertIn("Completed 0 checks", self.command("--event", "pull_request", "--base", self.base,
                      "--install-dependencies").stdout)

    def test_prose_rename_and_delete(self):
        self.write("docs/old.md", "# Prose\n")
        before = self.commit("old")
        self.git("mv", "docs/old.md", "docs/new.md")
        self.commit("rename")
        self.assertEqual(self.selected(base=before)["checks"], [])
        (self.root / "docs/new.md").unlink()
        self.commit("delete")
        self.assertEqual(self.selected(base=before)["checks"], [])

    def test_unknown_structured_destination_fails(self):
        self.write("docs/article.md", "{}\n")
        self.commit("article")
        self.git("mv", "docs/article.md", "docs/unregistered.json")
        self.commit("move")
        self.assertIn("Unregistered path", self.execute(expected=1).stderr)

    def test_unicode_tab_and_newline_paths_are_not_lost(self):
        # Build real Git entries without requiring the worktree to represent a
        # tab or newline in a filename, which Win32 does not permit.
        git = ["git", "-C", str(self.root)]
        base_entries = subprocess.check_output([*git, "ls-tree", "-z", self.base])
        blob = self.git("rev-parse", f"{self.base}:.gitignore")
        for filename in ("数据.json", "tab\tname.json", "new\nline.json"):
            with self.subTest(filename=filename):
                file_entry = f"100644 blob {blob}\t{filename}\0".encode("utf-8")
                subtree = subprocess.check_output([*git, "mktree", "-z"], input=file_entry).strip()
                directory_entry = b"040000 tree " + subtree + b"\tdata\0"
                tree = subprocess.check_output([*git, "mktree", "-z"],
                                               input=base_entries + directory_entry).decode("ascii").strip()
                head = self.git("commit-tree", tree, "-p", self.base, "-m", "unregistered")
                self.git("update-ref", "HEAD", head)
                self.assertIn(f"Unregistered path data/{filename}", self.execute(expected=1).stderr)

    def test_multitype_manifest_checks_are_deduplicated(self):
        self.mutate(MANIFEST, lambda d: d.update(note="changed"))
        self.mutate("docs/mxc/manifests/api-coverage.json", lambda d: d.update(note="changed"))
        self.commit("two structured documents")
        self.assertEqual(self.selected()["checks"], ["manifest-links", "manifest-schema"])
        result = self.execute()
        self.assertEqual(result.stdout.count("PASS manifest-links"), 1)

    def test_schema_change_revalidates_consumers(self):
        path = self.root / "schemas/source-manifest-v1.schema.json"
        path.write_text(path.read_text() + "\n")
        self.commit("schema")
        self.assertEqual(self.selected()["checks"], ["manifest-links", "manifest-schema"])
        self.execute()

    def test_runtime_format_schema_has_its_own_lightweight_check(self):
        path = self.root / "schemas/runtime-manifest-v1.schema.json"
        path.write_text(path.read_text() + "\n")
        self.commit("runtime format schema")
        self.assertEqual(self.selected()["checks"], ["runtime-schema"])
        result = self.execute()
        self.assertIn("0 current document(s)", result.stdout)
        self.assertNotIn("PASS manifest-schema", result.stdout)

    def test_invalid_runtime_schema_fails_without_generated_instance(self):
        self.mutate("schemas/runtime-manifest-v1.schema.json", lambda d: d.update(type="invalid-type"))
        self.commit("invalid runtime schema")
        self.assertEqual(self.selected()["checks"], ["runtime-schema"])
        self.assertIn("invalid-type", self.execute(expected=1).stderr)

    def test_runtime_schema_deletion_is_not_a_pass(self):
        (self.root / "schemas/runtime-manifest-v1.schema.json").unlink()
        self.commit("delete runtime schema")
        self.assertEqual(self.selected()["checks"], ["runtime-schema"])
        self.assertIn("No such file", self.execute(expected=1).stderr)

    def test_trust_catalog_schema_change_uses_same_deduplicated_check(self):
        for name in ("runtime-manifest-v1.schema.json", "expected-runtimes-v1.schema.json"):
            path = self.root / "schemas" / name
            path.write_text(path.read_text() + "\n")
        self.commit("both runtime formats")
        self.assertEqual(self.selected()["checks"], ["runtime-schema"])
        self.assertEqual(self.execute().stdout.count("PASS runtime-schema"), 1)

    def test_invalid_trust_catalog_schema_fails(self):
        self.mutate("schemas/expected-runtimes-v1.schema.json", lambda d: d.update(type="invalid-trust-type"))
        self.commit("invalid trust schema")
        self.assertEqual(self.selected()["checks"], ["runtime-schema"])
        self.assertIn("invalid-trust-type", self.execute(expected=1).stderr)

    def test_runtime_file_roles_control_executable_permission(self):
        from jsonschema import Draft202012Validator
        grammar = json.loads((self.root / "schemas/runtime-manifest-v1.schema.json").read_text())
        validator = Draft202012Validator(grammar["properties"]["files"]["items"])
        for role, executable in (("shared-library", False), ("notice", False), ("helper", True)):
            descriptor = {"path": "native/file", "role": role, "sha256": "0" * 64,
                          "executable": executable}
            self.assertTrue(validator.is_valid(descriptor))
            descriptor["executable"] = not executable
            self.assertFalse(validator.is_valid(descriptor))

    def test_contract_changes_select_schema_and_links(self):
        self.mutate(CONTRACT, lambda d: d["contracts"][0].update(title="Revised title"))
        self.commit("contract")
        self.assertEqual(self.selected()["checks"], ["contract-links", "contract-schema"])
        self.execute()

    def test_referenced_prose_changes_select_actual_consumers(self):
        self.write("docs/mxc/contracts/MXC-C01-fixture.md", "# Revised contract\n")
        self.commit("contract prose")
        self.assertEqual(self.selected()["checks"], ["contract-links", "manifest-links"])

    def test_delete_referenced_specification_fails(self):
        (self.root / "docs/mxc/contracts/MXC-C01-fixture.md").unlink()
        self.commit("delete dependency")
        self.assertIn("missing or unsafe specification", self.execute(expected=1).stderr)

    def test_rename_reference_requires_consumer_update(self):
        self.git("mv", "docs/mxc/api/declarations.md", "docs/mxc/api/renamed.md")
        self.commit("rename API specification")
        self.assertEqual(self.selected()["checks"], ["public-api"])
        self.assertIn("missing or unsafe specification", self.execute(expected=1).stderr)
        self.mutate(API, lambda d: d["symbols"][0].update(specification="docs/mxc/api/renamed.md"))
        self.commit("update consumer")
        self.execute()

    def test_missing_schema_is_not_a_pass(self):
        (self.root / "schemas/source-manifest-v1.schema.json").unlink()
        self.commit("delete schema")
        self.assertIn("No such file", self.execute(expected=1).stderr)

    def test_missing_contract_registry_is_not_a_pass(self):
        (self.root / CONTRACT).unlink()
        self.commit("delete registry")
        self.assertIn("Required document", self.execute(expected=1).stderr)

    def test_missing_manifest_family_is_not_a_pass(self):
        (self.root / MANIFEST).unlink()
        self.commit("delete manifest")
        self.assertIn("Required document", self.execute(expected=1).stderr)

    def test_deleting_all_manifests_cannot_return_to_bootstrap(self):
        for path in (self.root / "docs/mxc/manifests").glob("*.json"):
            path.unlink()
        self.commit("delete all manifests")
        self.assertIn("Required document", self.execute(expected=1).stderr)

    def test_deleting_public_api_catalog_cannot_return_to_bootstrap(self):
        (self.root / API).unlink()
        self.commit("delete public API")
        self.assertIn("Required document", self.execute(expected=1).stderr)

    def test_invalid_manifest_duplicate_id_fails(self):
        self.mutate(MANIFEST, lambda d: d["entries"].append(d["entries"][0]))
        self.commit("duplicate")
        self.assertIn("duplicate manifest ID", self.execute(expected=1).stderr)

    def test_baseline_disagreement_fails(self):
        self.mutate(MANIFEST, lambda d: d["upstream"].update(commit="2" * 40))
        self.commit("drift")
        self.assertIn("baselines disagree", self.execute(expected=1).stderr)

    def test_unsafe_source_path_fails(self):
        self.mutate(MANIFEST, lambda d: d["entries"][0]["sources"][0].update(path="../outside.rs"))
        self.commit("unsafe")
        self.assertIn("unsafe path", self.execute(expected=1).stderr)

    def test_incomplete_manifest_schema_fails(self):
        self.mutate(MANIFEST, lambda d: d.pop("evidence_level"))
        self.commit("invalid")
        self.assertIn("required property", self.execute(expected=1).stderr)

    def test_contract_cycles_and_versions_fail(self):
        self.mutate(CONTRACT, lambda d: d["contracts"][0].update(dependencies=[{"id": "MXC-C02", "version": 1}]))
        self.commit("cycle")
        self.assertIn("cycle", self.execute(expected=1).stderr)
        self.git("reset", "--hard", self.base)
        self.mutate(CONTRACT, lambda d: d["contracts"][1]["dependencies"][0].update(version=2))
        self.commit("version mismatch")
        self.assertIn("version mismatch", self.execute(expected=1).stderr)

    def test_public_api_policy_and_javadoc_are_required(self):
        for field, replacement, message in (("semantic_policy", "missing", "unknown semantic policy"),
                                             ("javadoc", "", "missing Javadoc")):
            with self.subTest(field=field):
                self.git("reset", "--hard", self.base)
                self.mutate(API, lambda d: d["symbols"][0].update({field: replacement}))
                self.commit("invalid API")
                self.assertIn(message, self.execute(expected=1).stderr)

    def test_divergent_pr_uses_merge_base(self):
        self.git("checkout", "-qb", "task")
        self.write("docs/task.md", "# Task\n")
        head = self.commit("task prose")
        self.git("checkout", "-q", "mxc")
        self.mutate(MANIFEST, lambda d: d.update(note="base only"))
        target = self.commit("base structured")
        self.git("checkout", "-q", "task")
        result = self.command("--list", "--json", env=self.event("pull_request", target, head))
        self.assertEqual(json.loads(result.stdout)["checks"], [])

    def test_multi_commit_push_uses_entire_event_range(self):
        self.mutate(MANIFEST, lambda d: d.update(note="first commit"))
        self.commit("manifest")
        self.write("docs/last.md", "# Last commit\n")
        after = self.commit("prose")
        result = self.command("--list", "--json", env=self.event("push", self.base, after))
        self.assertEqual(json.loads(result.stdout)["checks"], ["manifest-links", "manifest-schema"])

    def test_merged_push_rechecks_actual_integration(self):
        self.git("checkout", "-qb", "task")
        self.mutate(CONTRACT, lambda d: d["contracts"][0].update(title="Task change"))
        self.commit("task")
        self.git("checkout", "-q", "mxc")
        self.git("merge", "-q", "--no-ff", "task", "-m", "Integrate task")
        after = self.git("rev-parse", "HEAD")
        result = self.command(env=self.event("push", self.base, after))
        self.assertIn("PASS contract-links", result.stdout)

    def test_first_push_compares_empty_tree(self):
        result = self.command("--list", "--json", env=self.event("push", "0" * 40, self.base))
        self.assertEqual(json.loads(result.stdout)["checks"], ALL)

    def test_shallow_history_is_fetched_from_local_origin(self):
        self.git("checkout", "-qb", "task")
        self.write("docs/task.md", "# Task\n")
        head = self.commit("task")
        self.git("checkout", "-q", "mxc")
        self.write("docs/base.md", "# Base\n")
        target = self.commit("base")
        self.git("config", "uploadpack.allowFilter", "true")
        clone = Path(self.temp.name) / "clone"
        subprocess.run(["git", "clone", "-q", "--depth=1", "--filter=blob:none", "--branch", "task",
                        self.root.as_uri(), str(clone)], check=True, capture_output=True)
        self.root = clone
        result = self.command(env=self.event("pull_request", target, head))
        self.assertIn("Completed 0 checks", result.stdout)

    def test_ci_change_runs_self_test_and_all_structured_checks(self):
        path = self.root / "eng/ci/registry.py"
        path.write_text(path.read_text() + "\n# registry maintenance\n")
        self.commit("CI")
        self.assertEqual(self.selected()["checks"], ALL)
        self.execute()
        self.assertEqual((self.root / ".sentinel").read_text(), "ran")

    def test_new_type_needs_no_dispatcher_or_workflow_change(self):
        path = self.root / "eng/ci/registry.py"
        path.write_text(path.read_text() + '\nCHECKS["example"] = Check(("python3", "-c", "print(123)"))\n'
                        'TYPES["example"] = DocumentType(("example",))\n'
                        'REGISTRATIONS += (Registration(("examples/*.json",), ("example",)),)\n')
        before = self.commit("new registered type")
        self.write("examples/item.json", "{}\n")
        self.commit("instance")
        self.assertEqual(self.selected(base=before)["checks"], ["example"])
        self.assertIn("PASS example", self.execute(base=before).stdout)

    def test_branch_events_accept_any_base_or_push_branch(self):
        path = "docs/prose.md"
        self.write(path, "# Changed prose\n")
        head = self.commit("change prose")
        for branch in ("main", "feature/docs"):
            for kind in ("pull_request", "push"):
                with self.subTest(branch=branch, kind=kind):
                    env = self.event(kind, self.base, head, branch)
                    result = self.command("--list", "--json", env=env)
                    self.assertEqual(json.loads(result.stdout)["changed_paths"], [path])

    def test_tag_push_is_rejected(self):
        env = self.event("push", self.base, self.base)
        path = Path(env["GITHUB_EVENT_PATH"])
        payload = json.loads(path.read_text())
        payload["ref"] = "refs/tags/v1"
        path.write_text(json.dumps(payload))
        self.assertIn("Expected a branch push", self.command(env=env, expected=1).stderr)

    def test_branch_deletion_is_rejected(self):
        env = self.event("push", self.base, "0" * 40)
        self.assertIn("Deleting a branch", self.command(env=env, expected=1).stderr)

    def test_checkout_mismatch_fails(self):
        self.write("docs/new.md", "# New\n")
        self.commit("new")
        self.assertIn("Checkout HEAD", self.command(env=self.event("push", self.base, self.base), expected=1).stderr)


if __name__ == "__main__":
    unittest.main()
