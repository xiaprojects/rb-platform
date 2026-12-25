# From idea to merged pull request

New here? The [tutorial](docs/tutorial/README.md) goes through these steps with commands to copy.

The full process, with the rules on requirements, impacts and automated tests, is in
[docs/development-process.md](docs/development-process.md). In short:

1. **Say what is needed.** Open an issue here if it spans several repositories, or in the product
   repository if it does not. Describe the problem in the cockpit, not the solution.
2. **It becomes a requirement, with its impacts.** Every development has one. For a new function, or
   work in several repositories, add `requirements/RBP-nnn-….md`
   from the [template](requirements/TEMPLATE.md) and a row in the [roadmap](ROADMAP.md); for the
   rest, see [where it is written](docs/development-process.md#1-requirement-and-impacts). The
   function owner sets it to `ready` once it is clear enough to build.
3. **Pick it.** Comment on the issue that you are taking it, with your agent if you use one.
   If you stop, say so. An item without news for 30 days is free again.
4. **Build it** in the product repository, following [AGENTS.md](AGENTS.md), with an automated test
   for each requirement.
5. **Update the manuals** in `rb-manuals` if a pilot, a builder or a maintainer would notice the
   change. Name the pull request in the revision note. The manual is published after the merge,
   not before.
6. **Open the pull request** in the product repository, linked to the requirement. State what you
   tested and what you did not. Put first what the owner has to decide. It holds no file that
   `.gitignore` matches: never use `git add -f` ([AGENTS.md](AGENTS.md#git)).
7. **The function owner reviews and merges.** A change to a shared interface also needs the
   owner of the other side ([docs/owners.md](docs/owners.md)). With a safety impact the owner approves
   by hand: [who approves what](docs/development-process.md#who-approves-what).
8. **Update the state** in the requirement and the roadmap: built, bench or flown.

## Licence of your contribution

RB-Avionics is dual-licensed by XIAPROJECTS SRL: AGPL-3.0, and a commercial licence. **By opening a
pull request you agree that your contribution is licensed under both**: AGPL-3.0-only, and the
RB-Avionics commercial licence that XIAPROJECTS SRL grants to its customers. You keep your
copyright. Where a repository states another open licence, as `rb-manuals` does, that one replaces
AGPL-3.0.

Submit only what you wrote or have the right to license this way. Name any third-party code and
its licence in the pull request. If you do not agree with these terms, do not open a pull request:
you can still use and change the code under the open licence.

## Responsibility

You are responsible for what your agent writes. Read it before you open the pull request.

Bench and flight reports are as valuable as code. If you tried something on your aircraft, say
so in the issue, without the registration or the raw log.
