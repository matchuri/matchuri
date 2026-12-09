"""Characterize the root documentation audit's current CLI verdicts."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


AUDIT_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / ".agents/skills/matchuri-doc-governance/scripts/audit_docs.py"
)


class DocsGovernanceTest(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.workspace = Path(workspace.name)
        self.root = self.workspace / "root"
        self.root.mkdir()

    def write_fixture(self, path, content):
        fixture = self.root / path
        fixture.parent.mkdir(parents=True, exist_ok=True)
        fixture.write_text(content, encoding="utf-8")

    def run_audit(self, expected_exit_code, *options):
        result = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT), "--root", ".", *options],
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, expected_exit_code, result.stderr + result.stdout)
        return result.stdout

    def test_resolves_links_within_the_root(self):
        self.write_fixture("README.md", "[Guide](docs/guide.md)\n")
        self.write_fixture("AGENTS.md", "[Guide](/docs/guide.md)\n")
        self.write_fixture("docs/guide.md", "[Readme](../README.md)\n")

        report = self.run_audit(0, "--strict")

        self.assertIn("No forbidden tracked links found.", report)
        self.assertIn("No broken local links found.", report)

    def test_reports_missing_root_link_and_fails_only_in_strict_mode(self):
        self.write_fixture("docs/guide.md", "# Guide\n[Missing](missing.md)\n")

        report = self.run_audit(1, "--strict")
        report_without_strict = self.run_audit(0)

        self.assertIn("| `docs/guide.md` | 2 | `missing.md` |", report)
        self.assertEqual(report_without_strict, report)

    def test_accepts_github_links_and_code_paths_without_app_checkouts(self):
        self.write_fixture(
            "README.md",
            "[Backend](https://github.com/matchuri/backend) (`app/backend/AGENTS.md`)\n"
            "[Frontend](https://github.com/matchuri/frontend) (`app/frontend/AGENTS.md`)\n",
        )

        report = self.run_audit(0, "--strict")

        self.assertIn("No broken local links found.", report)

    def test_local_app_links_depend_on_separate_checkouts(self):
        self.write_fixture(
            "README.md",
            "[Backend](app/backend/AGENTS.md)\n[Frontend](app/frontend/AGENTS.md)\n",
        )

        report = self.run_audit(1, "--strict")

        self.assertIn("| `README.md` | 1 | `app/backend/AGENTS.md` |", report)
        self.assertIn("| `README.md` | 2 | `app/frontend/AGENTS.md` |", report)

        self.write_fixture("app/backend/AGENTS.md", "# Backend\n")
        self.write_fixture("app/frontend/AGENTS.md", "# Frontend\n")
        self.assertIn("No broken local links found.", self.run_audit(0, "--strict"))

    def test_rejects_a_local_wiki_link_even_when_the_target_exists(self):
        self.write_fixture("README.md", "[Wiki](matchuri.wiki/Home.md)\n")
        self.write_fixture("matchuri.wiki/Home.md", "# Wiki\n")

        report = self.run_audit(1, "--strict")

        self.assertIn("| `README.md` | 1 | `[Wiki](matchuri.wiki/Home.md)` |", report)
        self.assertIn("No broken local links found.", report)

    def test_currently_accepts_an_existing_link_outside_the_root(self):
        self.write_fixture("README.md", "[Sibling](../sibling.md)\n")
        (self.workspace / "sibling.md").write_text("# Fixture sibling\n", encoding="utf-8")

        report = self.run_audit(0, "--strict")

        self.assertIn("No forbidden tracked links found.", report)
        self.assertIn("No broken local links found.", report)

    def test_reports_a_missing_link_outside_the_root_as_broken(self):
        self.write_fixture("README.md", "[Sibling](../sibling.md)\n")

        report = self.run_audit(1, "--strict")

        self.assertIn("| `README.md` | 1 | `../sibling.md` |", report)
        self.assertIn("No forbidden tracked links found.", report)
