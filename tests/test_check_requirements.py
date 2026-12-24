# Copyright (C) 2026 XIAPROJECTS SRL
# SPDX-License-Identifier: AGPL-3.0-only
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "check_requirements.py"
# Split, so that a scan of this file finds no tag
TAG = "# Cov" + "ers: "
GOOD = """# RBP-900: Example

State: built
Repository: `prod` · Owner: someone

## Requirements
- RBP-900-10: It shall work
  on two lines.
- RBP-900-20: It shall look right.

## Impact
| Impact | Answer |
|---|---|
| Safety | none |
| Pilot | none |
| Shared data | none |
| Privacy and security | none |
| Manuals | none |
| Certification records | none |

## Verification
| Requirement | Method | How |
|---|---|---|
| RBP-900-10 | test | |
| RBP-900-20 | review | a matter of taste |
"""


class CheckRequirements(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.reqs = Path(tmp.name) / "reqs"
        self.repo = Path(tmp.name) / "prod"
        self.reqs.mkdir()
        (self.repo / "tests").mkdir(parents=True)

    def run_tool(self, text, test=None, repo=True):
        (self.reqs / "RBP-900-example.md").write_text(text, encoding="utf-8")
        if test:
            (self.repo / "tests" / "test_a.py").write_text(test, encoding="utf-8")
        cmd = [sys.executable, str(TOOL), "--requirements", str(self.reqs)]
        r = subprocess.run(cmd + (["--repo", str(self.repo)] if repo else []),
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def fails(self, text, message, **kw):
        code, out = self.run_tool(text, **kw)
        self.assertEqual(code, 1, out)
        self.assertIn(message, out)

    def test_covered(self):
        code, out = self.run_tool(GOOD, TAG + "RBP-900-10\ndef test_a(): pass\n")
        self.assertEqual(code, 0, out)
        self.assertIn("1 covered", out)

    def test_worktree_with_another_folder_name(self):
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        subprocess.run(["git", "-C", str(self.repo), "remote", "add", "origin",
                        "https://example.org/someone/prod.git"], check=True)
        self.repo = self.repo.rename(self.repo.with_name("prod-rbp900"))
        self.fails(GOOD, "RBP-900-10 is 'built' but no test covers it")

    def test_unknown_repository_is_said(self):
        code, out = self.run_tool(GOOD.replace("`prod`", "`other`"))
        self.assertIn("no requirement names the repository 'prod'", out)

    def test_built_without_test(self):
        self.fails(GOOD, "RBP-900-10 is 'built' but no test covers it")

    def test_draft_without_test_is_allowed(self):
        code, out = self.run_tool(GOOD.replace("State: built", "State: draft"))
        self.assertEqual(code, 0, out)
        self.assertIn("no test yet", out)

    def test_built_without_repository_is_not_called_checked(self):
        code, out = self.run_tool(GOOD, repo=False)
        self.assertEqual(code, 0, out)
        self.assertIn("trace not checked", out)

    def test_unknown_tag(self):
        self.fails(GOOD, "RBP-900-99, which does not exist", test=TAG + "RBP-900-10, RBP-900-99\n")

    def test_no_shall(self):
        self.fails(GOOD.replace("It shall work", "It works"), "has no 'shall'", repo=False)

    def test_impact_missing_or_empty(self):
        self.fails(GOOD.replace("| Safety | none |\n", ""), "impact 'Safety'", repo=False)
        self.fails(GOOD.replace("| Pilot | none |", "| Pilot | |"), "impact 'Pilot'", repo=False)

    def test_no_method(self):
        self.fails(GOOD.replace("| RBP-900-10 | test | |\n", ""),
                   "RBP-900-10 has no verification method", repo=False)

    def test_other_method_needs_a_reason(self):
        self.fails(GOOD.replace("a matter of taste", ""), "say why 'review'", repo=False)

    def test_product_requirement_passes_its_test_on(self):
        (self.repo / "requirements").mkdir()
        (self.repo / "requirements" / "RB-HLR-ALR.md").write_text(
            "### RB-HLR-ALR-010 — X\n\n- **Parent:** none\n- **Source:** RBP-900-10\n",
            encoding="utf-8")
        code, out = self.run_tool(GOOD, TAG + "RB-HLR-ALR-010\ndef test_a(): pass\n")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
