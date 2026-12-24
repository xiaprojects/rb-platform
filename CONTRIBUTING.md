# From idea to merged pull request

1. **Say what is needed.** Open an issue here if it spans several repositories, or in the product
   repository if it does not. Describe the problem in the cockpit, not the solution.
2. **It becomes a requirement.** For anything larger than a fix, add `requirements/RBP-nnn-….md`
   from the [template](requirements/TEMPLATE.md) and a row in the [roadmap](ROADMAP.md). The
   function owner sets it to `ready` once it is clear enough to build.
3. **Pick it.** Comment on the issue that you are taking it, with your agent if you use one.
   If you stop, say so. An item without news for 30 days is free again.
4. **Build it** in the product repository, following [AGENTS.md](AGENTS.md).
5. **Open the pull request** in the product repository, linked to the requirement. State what you
   tested and what you did not.
6. **The function owner reviews and merges.** A change to a shared interface also needs the
   owner of the other side ([docs/owners.md](docs/owners.md)).
7. **Update the state** in the requirement and the roadmap: built, bench or flown.

You are responsible for what your agent writes. Read it before you open the pull request.

Bench and flight reports are as valuable as code. If you tried something on your aircraft, say
so in the issue, without the registration or the raw log.
