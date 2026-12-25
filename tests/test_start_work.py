# Copyright (C) 2026 XIAPROJECTS SRL
# SPDX-License-Identifier: AGPL-3.0-only
"""tools/start_work.sh against local repositories, with a fake gh and a fake claude."""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "start_work.sh"
TUTORIAL = ROOT / "docs" / "tutorial"
ISSUES = "https://github.com/xiaprojects/"


def listed():
    """The repositories in the first column of docs/projects.md."""
    text = (ROOT / "docs" / "projects.md").read_text(encoding="utf-8")
    return [name for line in text.splitlines() if line.startswith("| `")
            for name in re.findall(r"`([^`]+)`", line.split("|")[1])]


class StartWork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.base = Path(tmp.name)
        fake = cls.base / "bin"
        fake.mkdir()
        (fake / "gh").write_text(
            '#!/bin/bash\n[ "$1" != issue ] || echo "${FAKE_STATE:-OPEN}"\n')
        (fake / "claude").write_text('#!/bin/bash\npwd\nprintf "ARG<%s>\\n" "$@"\n')
        for f in fake.iterdir():
            f.chmod(0o755)
        # One small repository stands for all of them on "GitHub"
        cls.git("init", "-q", "-b", "trunk", str(cls.base / "seed"))
        cls.git("-C", str(cls.base / "seed"), "commit", "-q", "--allow-empty", "-m", "first")
        (cls.base / "hub").mkdir()
        for name in ["rb-platform", *listed()]:
            cls.git("clone", "-q", "--bare", str(cls.base / "seed"),
                    str(cls.base / "hub" / f"{name}.git"))

    @classmethod
    def env(cls, **more):
        return {**os.environ, "PATH": f"{cls.base / 'bin'}:{os.environ['PATH']}",
                "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "3",
                "GIT_CONFIG_KEY_0": f"url.file://{cls.base}/hub/.insteadOf",
                "GIT_CONFIG_VALUE_0": ISSUES,
                "GIT_CONFIG_KEY_1": "user.name", "GIT_CONFIG_VALUE_1": "t",
                "GIT_CONFIG_KEY_2": "user.email", "GIT_CONFIG_VALUE_2": "t", **more}

    @classmethod
    def git(cls, *args):
        return subprocess.run(["git", *args], env=cls.env(), check=True,
                              capture_output=True, text=True).stdout.strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name).resolve() / "my work"

    def run_tool(self, *args, **env):
        return subprocess.run([str(TOOL), "--dir", str(self.ws), *args], env=self.env(**env),
                              capture_output=True, text=True)

    def test_clones_every_repository_of_the_project_list(self):
        r = self.run_tool("--clone-only")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual({p.name for p in self.ws.iterdir()}, {"rb-platform", *listed()})
        self.assertIn("goflying", listed())

    def test_starts_claude_in_plan_mode_in_a_new_worktree(self):
        r = self.run_tool(ISSUES + "rb-vor/issues/7#issuecomment-1")
        self.assertEqual(r.returncode, 0, r.stderr)
        tree = self.ws / "rb-work" / "rb-vor-7" / "rb-vor"
        self.assertIn(f"\n{tree}\nARG<Work on this issue: {ISSUES}rb-vor/issues/7\n", r.stdout)
        self.assertIn("ARG<--permission-mode>\nARG<plan>", r.stdout)
        self.assertNotRegex(r.stdout, r"\{[A-Z]+\}")
        self.assertEqual(self.git("-C", str(tree), "branch", "--show-current"), "feature/rb-vor-7")
        self.assertEqual(self.git("-C", str(self.ws / "rb-vor"), "branch", "--show-current"), "trunk")

    def test_a_second_run_keeps_the_work(self):
        url = ISSUES + "rb-vor/issues/7"
        self.run_tool("--print", url)
        note = self.ws / "rb-work" / "rb-vor-7" / "rb-vor" / "note.txt"
        note.write_text("mine")
        r = self.run_tool("--print", url)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(note.read_text(), "mine")

    def test_an_issue_here_needs_the_repository_to_change(self):
        url = ISSUES + "rb-platform/issues/3"
        r = self.run_tool("--print", url)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--repo", r.stderr)
        self.assertFalse(self.ws.exists(), "nothing is downloaded before the check")
        r = self.run_tool("--print", "--repo", "rbvoice", url)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.ws / "rb-work" / "rb-platform-3" / "rbvoice").is_dir())

    def test_two_repositories_of_one_issue_lie_side_by_side(self):
        url = ISSUES + "rb-platform/issues/3"
        for name in ("rbvoice", "roastbeef"):
            r = self.run_tool("--print", "--repo", name, url)
            self.assertEqual(r.returncode, 0, r.stderr)
        work = self.ws / "rb-work" / "rb-platform-3"
        self.assertEqual({p.name for p in work.iterdir()}, {"rbvoice", "roastbeef"})
        for tree in work.iterdir():
            self.assertEqual(self.git("-C", str(tree), "branch", "--show-current"), "feature/rb-platform-3")

    def test_a_neighbour_to_read_is_the_published_version(self):
        url = ISSUES + "rb-vor/issues/7"
        self.run_tool("--clone-only")
        (self.ws / "roastbeef" / "unfinished.txt").write_text("not published")
        r = self.run_tool("--print", "--with", "roastbeef", url)
        self.assertEqual(r.returncode, 0, r.stderr)
        tree = self.ws / "rb-work" / "rb-vor-7" / "roastbeef"
        self.assertTrue(tree.is_dir())
        self.assertFalse((tree / "unfinished.txt").exists())
        self.assertEqual(self.git("-C", str(tree), "branch", "--show-current"), "")
        # It has no branch: it does not become the place to work by accident
        r = self.run_tool("--print", "--repo", "roastbeef", url)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("switch -c feature/rb-vor-7", r.stderr)

    def test_a_neighbour_that_is_being_changed_stays_as_it_is(self):
        url = ISSUES + "rb-platform/issues/3"
        self.run_tool("--print", "--repo", "roastbeef", url)
        r = self.run_tool("--print", "--repo", "rbvoice", "--with", "roastbeef", url)
        self.assertEqual(r.returncode, 0, r.stderr)
        tree = self.ws / "rb-work" / "rb-platform-3" / "roastbeef"
        self.assertEqual(self.git("-C", str(tree), "branch", "--show-current"), "feature/rb-platform-3")

    def test_refuses_an_unknown_neighbour(self):
        r = self.run_tool("--print", "--with", "unknown", ISSUES + "rb-vor/issues/7")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.ws.exists())

    def test_refuses_what_is_not_an_open_issue_of_the_project(self):
        for url in ("", "https://github.com/other/rb-vor/issues/7", ISSUES + "rb-vor/pull/7",
                    ISSUES + "unknown/issues/7", ISSUES + "rb-vor/issues/7;id"):
            with self.subTest(url):
                self.assertNotEqual(self.run_tool("--print", *([url] if url else [])).returncode, 0)
        r = self.run_tool("--print", ISSUES + "rb-vor/issues/7", FAKE_STATE="CLOSED")
        self.assertIn("CLOSED", r.stderr)
        self.assertFalse(self.ws.exists())


class Pages(unittest.TestCase):
    def test_every_project_is_in_the_index(self):
        index = (TUTORIAL / "README.md").read_text(encoding="utf-8")
        linked = re.findall(rf"\({ISSUES}([\w-]+)/blob/HEAD/DEVELOPMENT\.md\)", index)
        self.assertEqual(set(linked), set(listed()))

    def test_headings_that_the_repositories_link_to(self):
        """Each DEVELOPMENT.md links to these: renaming one breaks links in other repositories."""
        docs = TUTORIAL.parent
        for name, heading in (("tutorial/bench-and-flight.md", "Bench: before you start"),
                              ("tutorial/bench-and-flight.md", "Flight: before you go"),
                              ("development-process.md", "1. Requirement and impacts"),
                              ("packaging.md", "Build the DEB"),
                              ("projects.md", "Where a new function goes")):
            with self.subTest(heading):
                self.assertRegex((docs / name).read_text(encoding="utf-8"), rf"(?m)^#+ {re.escape(heading)}$")

    def test_links_lead_somewhere(self):
        def anchors(path):
            heads = re.findall(r"^#+ (.+)$", path.read_text(encoding="utf-8"), re.M)
            return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}

        for page in TUTORIAL.rglob("*.md"):
            text = re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.S)
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                if "://" in target:
                    continue
                with self.subTest(f"{page.name}: {target}"):
                    name, _, anchor = target.partition("#")
                    path = (page.parent / name).resolve() if name else page
                    self.assertTrue(path.exists())
                    if anchor:
                        self.assertIn(anchor, anchors(path))


if __name__ == "__main__":
    unittest.main()
