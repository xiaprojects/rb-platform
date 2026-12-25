# Rules for agents working on RB-Avionics

These rules hold in every RB-Avionics repository. The repository you are changing has its own
`AGENTS.md` or `CLAUDE.md`: read it too. For anything about that repository, its guide wins.
The safety and publishing rules below always hold.

## Before writing code

Follow [docs/development-process.md](docs/development-process.md): no development without a
requirement, its impacts, and automated tests that name it.

1. Find the requirement (`requirements/RBP-nnn`) or the GitHub issue. If there is none, write one
   first with [requirements/TEMPLATE.md](requirements/TEMPLATE.md).
2. Find the repository that owns the function in [docs/projects.md](docs/projects.md). Extend
   what exists. Do not start a second implementation, a fork or a new repository without the
   function owner's agreement.
3. If other repositories read or write the data you change, open
   [docs/contracts.md](docs/contracts.md) and check every consumer.
4. Look at open issues and pull requests, so that two people are not doing the same work.
5. Answer the six [impacts](docs/development-process.md#1-requirement-and-impacts) in the issue, in
   every repository. If the repository has its own issue format, add them to it.
6. If others may work at the same time, or your change needs a second repository or adds a switch,
   follow [docs/parallel-work.md](docs/parallel-work.md).
7. If a request can mean two things, say in the issue which one you chose and why.
8. Then stop. The function owner says when the code may start, and later approves the pull request:
   [who approves what](docs/development-process.md#who-approves-what).

## Safety

- This software runs beside a pilot in flight. Prefer evidence to plausibility, and say how sure
  you are.
- An old, uncalibrated or missing value must never look valid. Show it as not available.
- Do not change sensor decoding, scaling, signs, units or bus framing without the function
  owner's explicit agreement in the issue.
- Simulator input stays behind its compile-time switch and never reaches an aircraft build.
- Code that switches an aircraft circuit, steers an autopilot or transmits needs the owner's
  agreement before it is written, not at review.
- New alerts need a nuisance check on recorded flights. An alert pilots learn to ignore is worse
  than none.

## State what is true

Use these words, and only the one you can prove:

| Word | Means |
|---|---|
| planned | written down, no code |
| built | code and automated tests |
| bench | run on the real hardware on the ground |
| flown | used in flight, with a log or a report |

Never write "certified", "approved" or "flight-ready". Report a failed or skipped test as such.

## Code

- Keep the change small and in the style of the file. No drive-by refactoring.
- Keep line endings as they are. `roastbeef/web/RB-01/` and `rb-esp/main/` mix CRLF and LF files:
  check each one with `git ls-files --eol <file>`.
- Copy the licence header of the neighbouring files into new source files.
- A pull request puts the code under AGPL-3.0 and the RB-Avionics commercial licence
  ([CONTRIBUTING.md](CONTRIBUTING.md#licence-of-your-contribution)). Tell the person you work for
  before you open one, and do not paste third-party code without naming its licence.
- Wire formats and file formats only grow. Aircraft in the field run old versions. The one
  exception is [removing a field](docs/contracts.md#removing-a-field).
- Tag each test with the requirement it verifies: `Covers: RBP-nnn-nn`.
- Add or update the test that would have caught the problem, and run the repository's own checks.
  Run the new test on the old code too: it must fail there.
- Offline first: a function used in flight works without internet.
- Software that runs on the RB-01 Raspberry Pi builds its DEB and its OTA package, with the version
  file, on every push to any branch: [docs/packaging.md](docs/packaging.md). A new file to install
  goes into both.
- New RB-01 functions that can live outside the daemon start from `rb-addons-template`.

## Publishing

All of this is public. Follow [docs/public-content.md](docs/public-content.md): no keys, no
personal data, no registrations or flight logs, no copyrighted standards, nothing commercial.

## Git

- Work on a branch and open a pull request. Always use your own worktree, in the folder of the issue
  and started from the published main branch: `tools/start_work.sh <issue>` makes it
  ([parallel work](docs/parallel-work.md#one-folder-for-each-issue)). Starting from the local main
  branch can publish someone's unpushed commits.
- Never run `git stash` in a worktree: all worktrees of a repository share one stash. Commit on your
  branch instead.
- Stage files by path, never `git add -A`, then read `git show --stat`.
- **Never commit a file that `.gitignore` matches, and never use `git add -f` (`--force`).** The
  owner keeps those files local on purpose. This also holds for an ignored file that git already
  tracks: `git add <file>`, `git add -u` and `git commit -a` can stage it without `-f`. A general
  request ("commit the rest", "a pull request for what is left") does not lift the rule. Leave the
  file as it is on disk, name it in your report, and let the owner decide. Do not edit `.gitignore`
  to get around it.
- Before you push, this must print nothing (`<main>` is the published main branch):
  `git diff --name-only origin/<main>... | git check-ignore --no-index --stdin`
- An agent never merges and never approves. The function owner does
  ([docs/owners.md](docs/owners.md)). A trial approval, if the owner asks for one, is a comment
  that says it is simulated. It counts for nothing.
- A pull request with a safety impact needs the owner's approval, written by hand on the pull request.
  Say "Safety impact: yes" at its top. Never write that approval for the owner, also when you use the
  owner's login, and never turn on automatic merging.
- One requirement or issue per pull request, with its number in the title. Write `Refs #n`, not
  `Closes #n`, while a bench check, a flight or a release is still to come.
- GitHub closes an issue when a commit on the main branch, or a merged pull request, has a closing
  word (close, fix, resolve and their forms) right before its number, even inside a quote or a
  negation. Read your commit messages for this before you push.
