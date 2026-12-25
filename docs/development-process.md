# Development process

Every change in every RB-Avionics repository goes through the same steps, in order:

**Requirement and impacts → Architecture → Implementation → Automated test → Hardware check → Release**

GitHub records each step, so that anyone can follow a line of code back to its test, its
requirement and the reason it exists.

This process is written to match what DO-178C (ED-12C) asks of configuration management,
traceability and verification. **Following it does not make a product certified**, and no
RB-Avionics product is. It produces the evidence that a certification project would need.

`roastbeef` had this process first, and has the detailed version:
`docs/certification/development-process.md`. Where a repository has its own, that one wins on the
details (branch names, commands, gates). The three rules below hold everywhere.

## The three rules

1. **No development without a requirement.** It is numbered, testable and written before the code.
2. **No requirement without its impacts.** "None" is an answer. An empty line is not.
3. **No requirement is done without a test that runs by itself.** If only a person, a bench or a
   flight can verify it, the requirement says so and says why.

## Who approves what

The work stops at three points. Silence, a green check or an older approval is not a yes.

| Point | The owner looks at | No safety impact | Safety impact |
|---|---|---|---|
| 1. Before the code | requirement, impacts, plan | the owner says yes, in the issue or to the agent, which notes it in the issue | the same, and the yes is in the issue |
| 2. The pull request | requirement, impacts, trace, tests, code | the owner reviews | **the owner approves it by hand**, in a comment that names the commit |
| 3. The merge | point 2 is done, checks are green | the owner merges | the owner merges |

- **A change has a safety impact** when the Safety line of its impacts is not "none". That includes a
  change that makes something safer. If in doubt, it has one.
- **An approval by hand** is written by the function owner, on the pull request, after reading it:
  `Approved for safety: <commit>`. An agent never writes it, and no tool creates it.
- **It counts for that commit.** A later commit that changes more than text needs a new one.
- The comment is needed because GitHub does not let an account approve its own pull request, and agents
  still use the owner's login ([owners.md](owners.md#what-makes-it-enforced)). Once they have their own
  account, the GitHub approval replaces it.

## 1. Requirement and impacts

Open an issue before the first commit, also when the code already exists. The
[requirement form](https://github.com/xiaprojects/rb-platform/issues/new/choose) asks for
everything below.

| The change is | The requirement is written in |
|---|---|
| in a repository that has a `requirements/` folder (`roastbeef`) | that folder, in its own format (`RB-HLR-…`). If it comes from an RBP requirement, name the `RBP-nnn-nn` in the **Source** field |
| a new function, or work in several repositories | [requirements/](../requirements/) here, from the [template](../requirements/TEMPLATE.md) |
| small, in one repository without such a folder | the issue: acceptance criteria, numbered |
| a bug fix | nowhere new: name the requirement that the software does not meet. If there is none, write it: that was half of the bug |
| text only (a typo, a comment) | the issue or pull request says "no requirement: text only" |

A requirement is never changed to match a bug.

**Impacts.** Answer each line, in every repository. An issue format of the repository, like "Certification
impact" in `roastbeef`, does not replace them: add the lines that it does not have. Search for the
answer; do not guess it.

| Impact | Question |
|---|---|
| Safety | What does the pilot see or hear if this is wrong, late, missing or switched off? Who relies on it and stays silent because of it? Does it change a hazard or a mitigation in the product's hazard assessment (FHA)? |
| Pilot | What changes in the cockpit: display, voice, controls, workload? |
| Shared data | Which [contracts](contracts.md) change, and which readers did you find? What do old versions in the field do? |
| Privacy and security | Does something new leave the aircraft, or can something new command it? |
| Manuals | Which manuals and chapters change in `rb-manuals`? |
| Certification records | Which requirements, hazard rows or plans change? "None in this repository" if it has none |

A change with a safety impact starts only after the function owner has agreed to it in the issue, and
its pull request is [approved by hand](#who-approves-what).
Development assurance levels come from the hazard assessment of the product. Do not invent one.

## 2. Architecture

Which module owns what, what stays out, and which documents change. For a small change, a few
lines in the issue. Otherwise a design note in `docs/` of the product repository.

## 3. Implementation

In a worktree of its own ([parallel work](parallel-work.md#one-folder-for-each-issue)). One commit for
each step (requirements and design, implementation, tests), each naming the issue:
`<Feature>: tests #N`. The repository's checks pass at every commit.

**One combined commit is allowed** when the steps cannot pass the checks apart. For example, the trace
check of `roastbeef` refuses a new requirement that has no test yet. Name the steps in the message,
`<Feature>: requirements, implementation and tests #N`, and give the reason in the pull request.

Files that `.gitignore` matches stay out of commits and pull requests, also when git already tracks
them, and `git add -f` is not used. The check to run before a push is in [AGENTS.md](../AGENTS.md#git).

## 4. Automated test

- Each requirement has at least one test for the normal case and one for the abnormal case:
  missing, late, out of range or disconnected input.
- The test names what it verifies, in a comment just above it:

  ```python
  # Covers: RBP-001-20
  def test_tts_only_needs_no_vosk():
  ```

  In `roastbeef` the tag names the `RB-HLR-…` requirement: its trace check refuses other names.
- A bug fix has a test that fails on the old code.
- The tests run in GitHub Actions on every pull request. Suites that cannot run there (a browser, a
  radio, a board) run locally, and the pull request gives the result, before and after.
- A test is never removed or weakened to get a green check. Say in the pull request why it changed.

Check the trace, from this repository:

```bash
tools/check_requirements.py                          # the requirement files
tools/check_requirements.py --repo ../rbvoice        # and the Covers: tags of a product repository
```

A requirement file may say `built` only when every requirement with method `test` has a test. When
you give the tool all the repositories of that requirement, it fails if one is missing. A worktree or
a clone under another folder name is recognised by its `origin`.

## 5. Review and merge

One pull request for each issue, with `Refs #N`. The function owner reviews
([owners.md](owners.md)): requirement, impacts, trace, tests, then code. With a safety impact the owner
also [approves it by hand](#who-approves-what). Merge with a merge commit
or a rebase, not a squash: a squash erases the separate steps.

Today most functions have one owner, who also writes much of the code. That review is not
independent. Do not record it as if it were.

## 6. Hardware check and release

- **Hardware check:** on the issue, write the unit, the version and build it ran, what was done and
  what was seen. Bench does not stand for flight. No registrations and no raw logs in public.
- **Packages:** the DEB and the OTA package come from GitHub Actions, which builds both on every push to
  any branch ([packaging.md](packaging.md)). Do the hardware check with those files.
- **Release:** a tag on a clean tree, release notes with the issues and the known safety-related
  problems, and the files with their SHA-256.
- **Keep the evidence:** attach the test reports and the trace output to the release. GitHub deletes
  Actions logs after a time (90 days by default), and issues can be edited later.
- Close the issue only now, and update the state in the requirement and the [roadmap](../ROADMAP.md).

## Problems found later

A fault in released software is a problem report: an issue with the version, the function, the
severity and whether it affects safety. Safety-related reports come before all other work. Report a
security problem privately ([public-content.md](public-content.md)).

## What each step leaves

DO-178C table numbers, to be confirmed with a certification specialist for each project.

| Step | GitHub record | DO-178C Annex A |
|---|---|---|
| Requirement and impacts | issue, requirement file, their history | A-2, A-3, change control in A-8 |
| Architecture | design note, commit | A-2, A-4 |
| Implementation | commits naming the issue, pull request | A-2, A-5, A-8 |
| Automated test | `Covers:` tags, trace output, Actions run | A-6, A-7 |
| Review | pull request approval by the function owner | A-3 to A-5, and A-9 only if independent |
| Hardware check | comment on the issue | A-6 |
| Release | tag, notes, files with SHA-256, evidence | A-8 |

The checks help the reviewer. They are not qualified tools, so somebody still reads the result.

## GitHub settings each repository needs

The process is a promise until these are on. On 2026-12-24 the main branch was not protected in the
six repositories checked: `roastbeef`, `rb-esp`, `rbvoice`, `rb-vor`, `rb-ems-go`, `rb-platform`.

1. A rule on the main branch: pull request, code owner approval, green checks, no direct or forced
   push ([owners.md](owners.md#what-makes-it-enforced)).
2. Squash merging off.
3. A workflow that runs the tests on every pull request, and builds the DEB and OTA packages on every
   push to any branch ([packaging.md](packaging.md)).
4. Labels: `requirement`, `problem-report`, `safety`. GitHub drops a form's label if it does not
   exist. Until a repository has them, use `enhancement` or `bug` and write the missing word in the
   first line of the issue.
