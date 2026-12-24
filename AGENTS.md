# Rules for agents working on RB-Avionics

These rules hold in every RB-Avionics repository. The repository you are changing has its own
`AGENTS.md` or `CLAUDE.md`: read it too. For anything about that repository, its guide wins.
The safety and publishing rules below always hold.

## Before writing code

1. Find the requirement (`requirements/RBP-nnn`) or the GitHub issue. If there is none, write one
   first with [requirements/TEMPLATE.md](requirements/TEMPLATE.md).
2. Find the repository that owns the function in [docs/projects.md](docs/projects.md). Extend
   what exists. Do not start a second implementation, a fork or a new repository without the
   function owner's agreement.
3. If other repositories read or write the data you change, open
   [docs/contracts.md](docs/contracts.md) and check every consumer.
4. Look at open issues and pull requests, so that two people are not doing the same work.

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
- Keep line endings as they are. Several files are CRLF: the RB-01 JavaScript under
  `roastbeef/web/RB-01/`, and everything under `rb-esp/main/`.
- Copy the licence header of the neighbouring files into new source files.
- Wire formats and file formats only grow. Aircraft in the field run old versions.
- Add or update the test that would have caught the problem, and run the repository's own checks.
- Offline first: a function used in flight works without internet.
- New RB-01 functions that can live outside the daemon start from `rb-addons-template`.

## Publishing

All of this is public. Follow [docs/public-content.md](docs/public-content.md): no keys, no
personal data, no registrations or flight logs, no copyrighted standards, nothing commercial.

## Git

- Work on a branch and open a pull request. Stage files by path, never `git add -A`: maintainers
  often have work in progress in the same tree.
- An agent never merges. The function owner approves ([docs/owners.md](docs/owners.md)).
- One requirement or issue per pull request, with its number in the title.
