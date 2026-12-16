"""Route a real Git change and exercise negative H1 cases in isolated trees."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "eng/ci"))
import libraries as lib


class Libraries(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.base = Path(area.name).resolve()
        for path in ("eng/ci", lib.AREA, "docs/api", "schemas", "ledger/libraries"):
            if (ROOT / path).is_dir():
                shutil.copytree(ROOT / path, self.base / path, ignore=shutil.ignore_patterns("__pycache__"))
        self.index = self.base / lib.AREA / (lib.KIND + ".json")
        self.data = lib.validate(self.base)
        self.rows = lib.by_id(self.data["artifacts"])

    def reject(self):
        self.index.write_text(json.dumps(self.data))
        with self.assertRaises((ValueError, ValidationError)):
            lib.validate(self.base)

    def test_unknown_and_cycle(self):
        with self.assertRaises(ValueError):
            lib.waves({"a": ["missing"]})
        self.rows["workspace"]["acceptAlso"] = ["execution-api"]
        self.reject()

    def test_no_hidden_native_exemption(self):
        self.rows["workspace"]["profile"] = "ai-jvm"
        self.reject()

    def test_authority(self):
        self.data["implementationAuthorized"] = True
        self.reject()

    def test_duplicate(self):
        self.data["artifacts"].append(self.rows["workspace"])
        self.reject()

    def test_deleted_and_changed(self):
        page = self.base / lib.AREA / "device.md"
        page.write_text(page.read_text() + "\nChanged\n")
        with self.assertRaises(ValueError):
            lib.validate(self.base)
        page.unlink()
        with self.assertRaises(ValueError):
            lib.validate(self.base)

    def test_real_git_rename(self):
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.base, text=True)

        git("init", "-q", "-b", "next")
        git("config", "user.name", "Test")
        git("config", "user.email", "ci@example.invalid")
        git("config", "commit.gpgsign", "false")
        git("add", ".")
        git("commit", "-qm", "original")
        git("mv", "docs/libraries/workspace.md", "docs/libraries/moved.md")
        git("commit", "-qm", "rename")
        command = [sys.executable, "eng/ci/run.py", "--event", "pull_request", "--base", "HEAD^"]
        plan = subprocess.check_output(command + ["--list", "--json"], cwd=self.base, text=True)
        self.assertEqual(json.loads(plan)["checks"], ["library-catalog"])
        failed = subprocess.run(command, cwd=self.base, capture_output=True, text=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("unclassified or missing", failed.stderr)

    def test_wrong_floor(self):
        self.rows["device-contracts"]["release"] = 25
        self.reject()

    def test_dangling_reference(self):
        self.rows["workspace"]["contracts"] = ["deleted"]
        self.reject()

    def test_review_cycle(self):
        lib.by_id(self.data["contracts"])["workspace"]["reviewAfter"] = ["execution"]
        self.reject()

    def test_examples(self):
        with self.assertRaises(ValueError):
            lib.strict_samples('```json\n{"x":1,"x":2}\n```', "fixture")
        with self.assertRaises(ValueError):
            lib.strict_samples("| a | b |\n| - | - |\n| one | two | three |", "fixture")

    def test_public_signature_and_manifest_must_agree(self):
        page = self.base / "docs/api/workspace.md"
        page.write_text(page.read_text().replace("TargetRef", "DifferentTarget"))
        with self.assertRaisesRegex(ValueError, "stale signature"):
            lib.validate(self.base)

    def test_complete_api_coverage(self):
        manifest = self.base / "docs/api/index.json"
        value = json.loads(manifest.read_text())
        value["artifacts"].pop()
        manifest.write_text(json.dumps(value))
        self.data["apiIndexSha256"] = lib.digest(manifest.read_bytes())
        self.reject()


class EffectGraph(unittest.TestCase):
    def setUp(self):
        self.page = (ROOT / lib.AREA / "qualification.md").read_text()

    def test_journal_integrity(self):
        self.assertEqual(lib.check_journal(self.page), 639)
        for old, new in [('"parents":["a"]', '"parents":["b"]'), ('"seq":1', '"seq":2'),
                         ('"revision":1', '"revision":2'), ("639", "640"), ('"run":', '"run": ')]:
            with self.subTest(old=old):
                with self.assertRaises(ValueError):
                    lib.check_journal(self.page.replace(old, new, 1))

    def test_full_graph(self):
        self.assertEqual((54, 93), lib.check_effects(self.page))

    def test_mutations(self):
        for token, altered in [
            ('["launched"], ["launchRight"]', '["launched"], []'),
            ('["projected","cleaned"], ["accepted"', '["projected"], ["accepted"'),
            ('["receipt","lostProof"]', '["receipt"]'),
            ('["hostLost"], ["sendRight"]', '["hostLost"], []'),
            ('["revoked"], ["launched"]', '[], ["launched"]'),
            ('["intent","revoked"]', '["revoked"]'),
            ('"targetCrash"', '"unreviewed"'),
        ]:
            with self.subTest(token=token):
                self.assertIn(token, self.page)
                with self.assertRaises(ValueError):
                    lib.check_effects(self.page.replace(token, altered))

    def test_missing_model(self):
        with self.assertRaises(ValueError):
            lib.check_effects("")


class ByteExamples(unittest.TestCase):
    def setUp(self):
        self.docs = {f.stem: f.read_text() for f in (ROOT / lib.AREA).glob("*.md")}

    def test_byte_boundaries(self):
        self.assertEqual(34, lib.check_wire_examples(self.docs))

    def test_valid_json_with_changed_wire_meaning(self):
        for name, old, changed in [
            ("device", '"kind":"Snapshot"', '"kind":"snapshot"'),
            ("mcp", '"notifications/initialized"', '"notifications/initialized "'),
            ("execution-device", '"maxBytes":3', '"maxBytes":4'),
            ("execution-device", "68b10f0954791f29", "68b10f0954791f28"),
            ("release", '"releaseId":"rel1"', '"releaseId":"rel2"'),
            ("mcp-bridges", '"local","echo","v1"', '"local","echo","v2"'),
            ("sandbox", '"containment":"bubblewrap"', '"containment":"invalid"'),
        ]:
            with self.subTest(example=name, mutation=old):
                self.assertIn(old, self.docs[name])
                corrupt = dict(self.docs)
                corrupt[name] = corrupt[name].replace(old, changed)
                lib.strict_samples(corrupt[name], name)
                with self.assertRaises(ValueError):
                    lib.check_wire_examples(corrupt)
