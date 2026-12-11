"""Target and trust catalog schemas for the supported qualification profiles."""
import json
from itertools import combinations
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

SCHEMAS = Path(__file__).resolve().parents[3] / "schemas"
IDENTITY = {"schemaVersion": 1, "sdkVersion": "0-SNAPSHOT", "nativeVersion": "1.1.0",
            "upstreamCommit": "a" * 40, "abiManifestSha256": "b" * 64}
TARGETS = (
    ("linux-x86_64", "x86_64-unknown-linux-gnu", "glibc"),
    ("macos-aarch64", "aarch64-apple-darwin", "libSystem"),
    ("windows-x86_64", "x86_64-pc-windows-msvc", "win32"),
)


class RuntimeProfiles(unittest.TestCase):
    def test_trust_catalog_only_accepts_nonempty_subsets_of_active_targets(self):
        validator = Draft202012Validator(json.loads((SCHEMAS / "expected-runtimes-v1.schema.json").read_text()))
        active = tuple(target for target, _, _ in TARGETS)
        valid_sets = (ids for count in range(1, len(active) + 1) for ids in combinations(active, count))
        for ids in valid_sets:
            with self.subTest(runtimes=ids):
                runtimes = {key: {"manifestSha256": "c" * 64} for key in ids}
                self.assertTrue(validator.is_valid(dict(IDENTITY, runtimes=runtimes)))
        for ids in ((), ("other",), ("linux-aarch64",), (active[0], "linux-aarch64")):
            with self.subTest(runtimes=ids):
                runtimes = {key: {"manifestSha256": "c" * 64} for key in ids}
                self.assertFalse(validator.is_valid(dict(IDENTITY, runtimes=runtimes)))

    def test_manifest_target_and_library_family_must_match(self):
        validator = Draft202012Validator(json.loads((SCHEMAS / "runtime-manifest-v1.schema.json").read_text()))
        runtime = dict(IDENTITY, nativeFeatures=[], systemDependencies=[],
                       files=[{"path": "licenses/test", "role": "notice", "executable": False,
                               "sha256": "c" * 64}],
                       licenses=[{"component": "test", "version": "1", "licenseExpression": "MIT",
                                  "noticePath": "licenses/test", "sourceUrl": "https://example.org/test"}])
        for target, expected_triple, expected_family in TARGETS:
            for _, triple, family in TARGETS:
                with self.subTest(runtime=target, triple=triple, family=expected_family):
                    candidate = dict(runtime, runtimeId=target, targetTriple=triple,
                                     libc={"family": expected_family, "minimumVersion": "10.0"})
                    self.assertEqual(validator.is_valid(candidate), triple == expected_triple)
                with self.subTest(runtime=target, triple=expected_triple, family=family):
                    candidate = dict(runtime, runtimeId=target, targetTriple=expected_triple,
                                     libc={"family": family, "minimumVersion": "10.0"})
                    self.assertEqual(validator.is_valid(candidate), family == expected_family)
        retired = dict(runtime, runtimeId="linux-aarch64", targetTriple="aarch64-unknown-linux-gnu",
                       libc={"family": "glibc", "minimumVersion": "2.39"})
        self.assertFalse(validator.is_valid(retired))
