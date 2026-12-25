# rb-platform: the rules, contracts and requirements

Markdown, two Python tools and two shell scripts. No product code. Guide: [AGENTS.md](AGENTS.md).

This page is about changing **this** repository. To change a product, start with the [tutorial](docs/tutorial/README.md).

## Development box

**Needs:** Git, Bash, Python 3.11 or later. No packages to install.

```bash
python3 tools/check_requirements.py          # requirement files, impacts, verification methods
python3 -m unittest discover -s tests        # the tools themselves
tools/check_public.sh                        # nothing private in what git would publish
```

GitHub runs the same three on every pull request. The tests of `start_work.sh` use local repositories, not GitHub.

To check the `Covers:` tags of a product repository beside this one:

```bash
python3 tools/check_requirements.py --repo ../rbvoice
```

| You change | Also |
|---|---|
| a requirement | its state in [ROADMAP.md](ROADMAP.md) |
| the list in [docs/projects.md](docs/projects.md) | `start_work.sh` reads it: a `DEVELOPMENT.md` in that repository, and a line in the tutorial |
| the text block in [docs/tutorial/prompt.md](docs/tutorial/prompt.md) | `start_work.sh` gives it to the agent: run `tools/start_work.sh --print <issue address>` and read the result |
| a row in [docs/contracts.md](docs/contracts.md) | every reader of that interface |

## Bench

There is no hardware. The bench is somebody who has not seen the page: they follow it from an empty folder, and you write down
where they stop.

## Flight

None.

## Watch out

- Everything here is public, with its history: [docs/public-content.md](docs/public-content.md). `check_public.sh` finds the usual
  mistakes, not a private idea.
- A rule counts for others only once it is on `main`.
- Requirement numbers are never reused.
