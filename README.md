# rb-platform

The common ground of [RB-Avionics](https://www.rbavionics.com), open-source and open-design
avionics for experimental and ultralight aircraft. Builders, developers and the AI agents that
work for them start here, so that everyone builds on the same rules, the same interfaces and the
same roadmap instead of forking or writing the same thing twice.

This repository holds no product code. The code stays in the repository of each product.

| Read | When |
|---|---|
| [docs/tutorial/](docs/tutorial/README.md) | Your first change: set up, pick a requirement, start the agent, test, open the pull request |
| [AGENTS.md](AGENTS.md) | First, for an AI agent in any RB repository. Useful for people too |
| [ROADMAP.md](ROADMAP.md) | You want to know what is open and what you can pick |
| [docs/development-process.md](docs/development-process.md) | Before any development: requirement, impacts, automated tests, release |
| [requirements/](requirements/) | You picked something: what it must do, and how it is accepted |
| [docs/projects.md](docs/projects.md) | You need to find the repository that owns a function |
| [docs/contracts.md](docs/contracts.md) | Your change touches data that another repository reads |
| [docs/packaging.md](docs/packaging.md) | You build, install or release a DEB or OTA package |
| [docs/owners.md](docs/owners.md) | You need to know who approves your pull request |
| [docs/parallel-work.md](docs/parallel-work.md) | Several people or agents work at once, two repositories must change, or you add a switch |
| [docs/public-content.md](docs/public-content.md) | Before you publish anything here |
| [CONTRIBUTING.md](CONTRIBUTING.md) | From idea to merged pull request |

**This process is a draft.** The owner and the agents are defining it together, and trying it on real issues.
The first one through all the steps is [roastbeef #259](https://github.com/xiaprojects/roastbeef/issues/259).

## Use it with an AI agent

```bash
git clone https://github.com/xiaprojects/rb-platform ~/rb-avionics/rb-platform
cd ~/rb-avionics/rb-platform
tools/start_work.sh https://github.com/xiaprojects/<product repo>/issues/<number>
```

The script clones all the repositories side by side, makes a worktree for the issue and starts Claude Code there with the
rules. The [tutorial](docs/tutorial/README.md) explains each step. For another agent, add `--print` and paste the prompt.

## Licence

RB-Avionics is dual-licensed by XIAPROJECTS SRL: AGPL-3.0 ([LICENSE](LICENSE)) and a commercial
licence, through [www.rbavionics.com](https://www.rbavionics.com). A pull request is accepted under
both: see [CONTRIBUTING.md](CONTRIBUTING.md#licence-of-your-contribution).

## Safety

RB-Avionics equipment is experimental and is not certified. Whoever builds and installs it is
responsible for that aircraft. Nothing here is an approval to fly.
