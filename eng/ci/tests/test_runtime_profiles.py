"""Target and trust catalog schemas for the supported qualification profiles."""
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

SCHEMAS = Path(__file__).resolve().parents[3] / "schemas"
IDENTITY = {"schemaVersion": 1, "sdkVersion": "0-SNAPSHOT", "nativeVersion": "1.1.0",
            "upstreamCommit": "a" * 40, "abiManifestSha256": "b" * 64}


class RuntimeProfiles(unittest.TestCase):
    def test_only_complete_runtime_sets_have_trust_entries(self):
        validator = Draft202012Validator(json.loads((SCHEMAS / "expected-runtimes-v1.schema.json").read_text()))
        linux = ["linux-x86_64", "linux-aarch64"]
        mac = ["macos-aarch64"]
        for ids, valid in [(linux, True), (mac, True), (linux + mac, True), ([], False),
                           (linux[:1], False), (linux[1:] + mac, False), (["other"], False)]:
            with self.subTest(runtimes=ids):
                runtimes = {key: {"manifestSha256": "c" * 64} for key in ids}
                self.assertEqual(validator.is_valid(dict(IDENTITY, runtimes=runtimes)), valid)

    def test_manifest_target_and_library_family_must_match(self):
        validator = Draft202012Validator(json.loads((SCHEMAS / "runtime-manifest-v1.schema.json").read_text()))
        runtime = dict(IDENTITY, nativeFeatures=[], systemDependencies=[],
                       files=[{"path": "licenses/test", "role": "notice", "executable": False,
                               "sha256": "c" * 64}],
                       licenses=[{"component": "test", "version": "1", "licenseExpression": "MIT",
                                  "noticePath": "licenses/test", "sourceUrl": "https://example.org/test"}])
        for target, triple, family in [("linux-x86_64", "x86_64-unknown-linux-gnu", "glibc"),
                                       ("linux-aarch64", "aarch64-unknown-linux-gnu", "glibc"),
                                       ("macos-aarch64", "aarch64-apple-darwin", "libSystem")]:
            with self.subTest(runtime=target):
                runtime.update(runtimeId=target, targetTriple=triple, libc={"family": family, "minimumVersion": "15.0"})
                self.assertTrue(validator.is_valid(runtime))
                runtime["libc"]["family"] = "libSystem" if family == "glibc" else "glibc"
                self.assertFalse(validator.is_valid(runtime))
                runtime["libc"]["family"] = family
                runtime["targetTriple"] = "x86_64-unknown-linux-gnu" if target.startswith("macos") else "aarch64-apple-darwin"
                self.assertFalse(validator.is_valid(runtime))
