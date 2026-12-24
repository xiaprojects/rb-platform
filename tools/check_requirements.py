#!/usr/bin/env python3
# Copyright (C) 2026 XIAPROJECTS SRL
# SPDX-License-Identifier: AGPL-3.0-only
"""Check the RBP requirement files and their trace to automated tests.

    tools/check_requirements.py                     the files in requirements/
    tools/check_requirements.py --repo ../rbvoice   and the "Covers:" tags there (repeatable)

Exit 1 on an error: a requirement without a "shall", an unanswered impact, no verification
method, a tag naming a requirement that does not exist, or a requirement called built, bench or
flown that has no automated test. The last one needs every repository of that requirement.

In a repository with its own requirements/ tree, an RB-HLR requirement that names an RBP one in
its **Source:** field passes its tests on to it.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATES = ("draft", "ready", "in progress", "built", "bench", "flown")
DONE = ("built", "bench", "flown")
METHODS = ("test", "bench", "flight", "analysis", "review")
IMPACTS = ("Safety", "Pilot", "Shared data", "Privacy and security", "Manuals",
           "Certification records")
RID = r"RBP-\d{3}-\d{2,3}"
HLR = r"RB-(?:HLR|ICD)-[A-Z]{3}-\d{3}"
COVERS = re.compile(r"(?://|#|\*)\s*Covers:\s*(.+)")
SUFFIXES = {".py", ".go", ".c", ".cpp", ".cs", ".js", ".sh", ".java", ".kt", ".swift"}
SKIP = {".git", "node_modules", "build", "vendor", "venv", ".venv", "managed_components",
        "__pycache__", "bin", "obj"}


def section(text, title):
    m = re.search(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def rows(text):
    out = []
    for line in (text or "").splitlines():
        if line.startswith("|") and not re.fullmatch(r"[|\s:-]+", line):
            out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out[1:]


def parse(path, errors):
    """One requirement file: {id, state, repos, reqs: {id: method}}."""
    text = path.read_text(encoding="utf-8")
    name = path.name[:7]

    def err(message):
        errors.append(f"{path.name}: {message}")

    if not re.match(rf"# {name}: \S", text):
        err(f"the title must start with '# {name}: '")
    m = re.search(r"^State: ([a-z ]+?)\s*(?:·|$)", text, re.M)
    state = m.group(1) if m else ""
    if state not in STATES:
        err(f"State must be one of: {', '.join(STATES)}")
    m = re.search(r"Repositor(?:y|ies): ([^·\n]+)", text)
    repos = re.findall(r"`([^`]+)`", m.group(1)) if m else []
    if not repos:
        err("no repository named, like: Repository: `name`")

    reqs = {}
    body = section(text, "Requirements") or ""
    for rid, words in re.findall(rf"^- ({RID}): (.*?)(?=^- |^\s*$|\Z)", body, re.M | re.S):
        if rid in reqs:
            err(f"{rid} is defined twice")
        if not rid.startswith(name + "-"):
            err(f"{rid} does not belong to {name}")
        if not re.search(r"\bshall\b", words):
            err(f"{rid} has no 'shall'")
        reqs[rid] = None
    if not reqs:
        err("no requirements")

    impact = {r[0]: r[1] if len(r) > 1 else "" for r in rows(section(text, "Impact"))}
    for line in IMPACTS:
        if not impact.get(line, "").strip(" .…-"):
            err(f"impact '{line}' is not answered")

    for row in rows(section(text, "Verification")):
        row += [""] * (3 - len(row))
        ids = re.findall(RID, row[0])
        if not ids:
            err(f"verification row without a requirement: {row[0]}")
        for rid in ids:
            if rid not in reqs:
                err(f"verification names {rid}, which is not defined")
                continue
            if reqs[rid]:
                err(f"{rid} has two verification rows")
            if row[1] not in METHODS:
                err(f"{rid}: method '{row[1]}' is not one of: {', '.join(METHODS)}")
            elif row[1] != "test" and not row[2]:
                err(f"{rid}: say why '{row[1]}' and not an automated test")
            reqs[rid] = row[1]
    for rid, method in reqs.items():
        if method is None:
            err(f"{rid} has no verification method")
    return {"id": name, "state": state, "repos": repos, "reqs": reqs}


def repo_name(repo):
    """The repository's name: a worktree or a clone may have any folder name."""
    if (repo / ".git").exists():
        r = subprocess.run(["git", "-C", str(repo), "remote", "get-url", "origin"],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return re.sub(r"\.git$", "", re.split(r"[/:]", r.stdout.strip().rstrip("/"))[-1])
    return repo.name


def test_files(repo):
    for p in repo.rglob("*"):
        parts = p.relative_to(repo).parts
        if p.suffix in SUFFIXES and not SKIP.intersection(parts) and p.is_file() \
                and any("test" in part.lower() for part in parts):
            yield p


def tags(repo, known, errors):
    """{RBP id: [test file:line]} found in one product repository."""
    parents = {}
    for p in sorted(repo.glob("requirements/*.md")):
        for block in re.split(r"^(?=### )", p.read_text(encoding="utf-8"), flags=re.M):
            head = re.match(rf"### ({HLR})\b", block)
            source = re.search(r"^- \*\*Source:\*\*(.*?)(?=^- \*\*|^\s*$|\Z)", block, re.M | re.S)
            if head and source:
                parents[head.group(1)] = re.findall(RID, source.group(1))
                for rid in parents[head.group(1)]:
                    if rid not in known:
                        errors.append(f"{repo.name}/requirements/{p.name}: {head.group(1)} names "
                                      f"{rid}, which does not exist")
    found = {}
    for p in test_files(repo):
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            m = COVERS.search(line)
            if not m:
                continue
            where = f"{repo.name}/{p.relative_to(repo)}:{n}"
            for rid in re.findall(RID, m.group(1)):
                if rid not in known:
                    errors.append(f"{where}: covers {rid}, which does not exist")
                found.setdefault(rid, []).append(where)
            for hlr in re.findall(HLR, m.group(1)):
                for rid in parents.get(hlr, []):
                    found.setdefault(rid, []).append(f"{where} ({hlr})")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", action="append", default=[], type=Path)
    ap.add_argument("--requirements", type=Path, default=ROOT / "requirements")
    args = ap.parse_args()

    errors = []
    files = [parse(p, errors) for p in sorted(args.requirements.glob("RBP-*.md"))]
    if not files:
        errors.append(f"no RBP-*.md in {args.requirements}")
    for name in {f["id"] for f in files if sum(g["id"] == f["id"] for g in files) > 1}:
        errors.append(f"{name} is used by two files")
    known = {rid for f in files for rid in f["reqs"]}

    covered, given = {}, set()
    for repo in args.repo:
        repo = repo.resolve()
        if not repo.is_dir():
            errors.append(f"no such folder: {repo}")
            continue
        name = repo_name(repo)
        given.add(name)
        if not any(name in f["repos"] for f in files):
            print(f"note: no requirement names the repository '{name}'")
        for rid, where in tags(repo, known, errors).items():
            covered.setdefault(rid, []).extend(where)

    for f in files:
        todo = [r for r, method in f["reqs"].items() if method == "test"]
        have = [r for r in todo if r in covered]
        line = f"{f['id']}  {f['state']:<12} {len(f['reqs'])} requirements, {len(todo)} by test"
        if given.intersection(f["repos"]):
            line += f", {len(have)} covered"
        print(line)
        if given.issuperset(f["repos"]):
            for rid in todo:
                if rid in covered:
                    print(f"  {rid}  " + ", ".join(covered[rid]))
                elif f["state"] in DONE:
                    errors.append(f"{rid} is '{f['state']}' but no test covers it")
                else:
                    print(f"  {rid}  no test yet")
        elif f["state"] in DONE:
            print(f"  trace not checked: give --repo for {', '.join(f['repos'])}")

    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
