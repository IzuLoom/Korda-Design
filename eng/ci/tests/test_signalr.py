"""Exercise SignalR selection and invalid inventories in temporary Git checkouts."""
import json
import unittest

import test_ci


INDEX = test_ci.SIGNALR
SCHEMA = "schemas/signalr-contract-index-v1.schema.json"
OVERVIEW = "docs/signalr/README.md"
ARCH = "docs/signalr/contracts/architecture.md"
API = "docs/signalr/api/java.md"


class SignalRContracts(unittest.TestCase):
    def setUp(self):
        self.f = test_ci.DocumentCI(methodName="test_prose_selects_zero_checks_and_dependencies")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        contracts = json.loads((self.f.root / INDEX).read_text())["contracts"]
        self.revisions = {row["id"]: row["revision"] for row in contracts}

    def test_signalr_types_and_schema_select_one_check(self):
        for path in (INDEX, SCHEMA, OVERVIEW, ARCH, API, "docs/signalr/research/audit.md",
                     "docs/signalr/reviews/notes.md"):
            with self.subTest(path=path):
                previous = self.f.git("rev-parse", "HEAD")
                target = self.f.root / path
                self.f.write(path, target.read_text() + "\n" if target.exists() else "[Spec](../api/java.md)\n")
                self.f.commit("change SignalR input")
                self.assertEqual(self.f.selected(base=previous)["checks"], ["signalr-contracts"])
        self.assertEqual(self.f.execute().stdout.count("PASS signalr-contracts"), 1)

    def test_table_and_paragraph_headers(self):
        self.f.write("docs/signalr/contracts/transports.md",
                     "# Transport\n\n| Field | Value |\n| --- | --- |\n"
                     f"| Contract | `SR-HTTP` |\n| Revision | {self.revisions['SR-HTTP']} |\n| Status | `candidate` |\n")
        self.f.write("docs/signalr/contracts/reconnect.md",
                     f"# Replay\n\n**SR-ACK · revision {self.revisions['SR-ACK']} · candidate.** "
                     "See [SR-HTTP](transports.md).\n")
        self.f.commit("two styles of opening metadata")
        self.f.execute()

    def test_invalid_index(self):
        for name, change in (
            ("wrong commit", lambda d: d["upstream"].update(commit="a" * 40)),
            ("short commit", lambda d: d["upstream"].update(commit="eaa350d")),
            ("missing contract", lambda d: d["contracts"].pop()),
            ("duplicate", lambda d: d["contracts"].append(d["contracts"][0])),
            ("wrong ID", lambda d: d["contracts"][0].update(id="SR-OTHER")),
            ("wrong path", lambda d: d["contracts"][0].update(spec_path=API)),
            ("path traversal", lambda d: d["contracts"][0].update(spec_path="../README.md")),
            ("stale revision", lambda d: d["contracts"][0].update(revision=d["contracts"][0]["revision"] + 1)),
            ("promotion", lambda d: d["contracts"][0].update(status="accepted")),
            ("authority", lambda d: d.update(implementation_authorized=True)),
        ):
            with self.subTest(name=name):
                self.f.git("reset", "--hard", self.f.base)
                self.f.mutate(INDEX, change)
                self.f.commit(name)
                self.assertIn("SignalR validation failed:", self.f.execute(expected=1).stderr)

    def test_invalid_markdown(self):
        for path, text, message in (
            (ARCH, f"# SR-HTTP revision {self.revisions['SR-ARCH']} · candidate\nSee SR-ARCH", "mismatched contract ID"),
            (API, f"# SR-API revision {self.revisions['SR-API'] + 1} · candidate", "revision mismatch"),
            (ARCH, f"# SR-ARCH revision {self.revisions['SR-ARCH']} · accepted", "status mismatch"),
            (OVERVIEW, "# Missing inventory", "missing links"),
            ("docs/signalr/reviews/finding.md", "[bad](../api/absent.md)", "broken link"),
            ("docs/signalr/research/source.md", "[bad](https://github.com/dotnet/aspnetcore/blob/main/a.cs)",
             "unexpected ASP.NET Core revision"),
            ("docs/signalr/contracts/extra.md", "# Extra", "differ from inventory"),
        ):
            with self.subTest(path=path, message=message):
                self.f.git("reset", "--hard", self.f.base)
                self.f.write(path, text + "\n")
                self.f.commit("invalid specification")
                self.assertIn(message, self.f.execute(expected=1).stderr)

    def test_removed_inputs_cannot_pass(self):
        for path in (SCHEMA, INDEX, OVERVIEW, API):
            with self.subTest(path=path):
                self.f.git("reset", "--hard", self.f.base)
                (self.f.root / path).unlink()
                self.f.commit("remove required SignalR input")
                self.assertIn("SignalR validation failed:", self.f.execute(expected=1).stderr)

    def test_research_rename_breaks_surviving_reference(self):
        path = "docs/signalr/research/input.md"
        self.f.write(path, "# Source\n")
        self.f.write("docs/signalr/reviews/review.md", "[source](../research/input.md)\n")
        base = self.f.commit("add related documents")
        self.f.git("mv", path, "docs/signalr/research/moved.md")
        self.f.commit("rename research")
        self.assertIn("broken link", self.f.execute(expected=1, base=base).stderr)
