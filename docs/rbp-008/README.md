# RBP-008 for builders: remote commands

RB-01 will show which RB devices are connected, with their software version, and set them up: calibrate the compass of an RB-02
that has no touch screen, for example. It will also set the engine colours of an RB-04. The work was split into fifteen packages. The code of all of them is merged; the manual (WP11) and the bench test (WP12) are open.

| Read | For |
|---|---|
| this page | choosing a package, and starting |
| your package, `wp…md` | what to build and test |
| [interfaces.md](interfaces.md) | what the packages promise each other. **Frozen**: do not change it alone |
| [remote-commands.md](../remote-commands.md) | the hello, the handshake, the table of commands |
| [RBP-008](../../requirements/RBP-008-remote-commands.md) | the requirements and the impacts |

## The packages

| Package | Repository | Result | Size | State, 2026-12-31 |
|---|---|---|---|---|
| [WP1](wp01-esp-hello.md) | `rb-esp` | RB-02 family says what it is | S | built: [#164](https://github.com/xiaprojects/rb-esp/pull/164) |
| [WP2](wp02-rs-hello.md) | `rb-remote-sensor` | RB-11 says what it is, and confirms rightly | S | built: the hello in commit `c0b4df6`, with no pull request; the confirmation in [#6](https://github.com/xiaprojects/rb-remote-sensor/pull/6) |
| [WP3](wp03-esp-parser.md) | `rb-esp` | Reads a command line safely | M | built: [#170](https://github.com/xiaprojects/rb-esp/pull/170) |
| [WP4](wp04-esp-commands.md) | `rb-esp` | RB-02 family obeys the P1 commands | L | built: [#172](https://github.com/xiaprojects/rb-esp/pull/172) |
| [WP5](wp05-rb01-hello.md) | `roastbeef` | RB-01 reads the hello and sends its own | M | built: reading in commit `3269a7c1`, with no pull request; the rest in [#352](https://github.com/xiaprojects/roastbeef/pull/352) |
| [WP6](wp06-rb01-devices-page.md) | `roastbeef` | The settings show the devices | S | built: the table with WP5, the rest in [#369](https://github.com/xiaprojects/roastbeef/pull/369) |
| [WP7](wp07-rb01-rules.md) | `roastbeef` | Decides whether a command may go | M | built: [#357](https://github.com/xiaprojects/roastbeef/pull/357) |
| [WP8](wp08-rb01-sending.md) | `roastbeef` | Sends one command to one port, and logs it | L | built: [#370](https://github.com/xiaprojects/roastbeef/pull/370), [#371](https://github.com/xiaprojects/roastbeef/pull/371), [#396](https://github.com/xiaprojects/roastbeef/pull/396) (the content of [#372](https://github.com/xiaprojects/roastbeef/pull/372), which had gone into another branch) |
| [WP9](wp09-rb01-commands-page.md) | `roastbeef` | The page where the pilot sends commands | L | built: [#428](https://github.com/xiaprojects/roastbeef/pull/428) |
| [WP10](wp10-fake-device.md) | `roastbeef` | A pretend RB-02 and RB-11, for tests | S | built: [#351](https://github.com/xiaprojects/roastbeef/pull/351) |
| [WP11](wp11-manuals.md) | `rb-manuals` | Text for pilots and installers | M | **open:** no pull request in `rb-manuals` |
| [WP12](wp12-bench.md) | none | The bench test, with a report | M | **open:** can start. Needs an RB-01, RB-02, RB-04 and RB-11 |
| [WP13](wp13-rb04-colours.md) | `rb-esp` | RB-04 engine bars with limits that can be set | M | built: [#171](https://github.com/xiaprojects/rb-esp/pull/171) |
| [WP14](wp14-rb04-numbers.md) | `rb-esp` | Colours for oil, RPM, manifold pressure and voltage | M | built: [#196](https://github.com/xiaprojects/rb-esp/pull/196); the bars white when the data stops: [#197](https://github.com/xiaprojects/rb-esp/pull/197) |
| [WP15](wp15-rb01-empty-engine-values.md) | `roastbeef` | An engine value that is missing is sent empty, not 0 | S | built: [#368](https://github.com/xiaprojects/roastbeef/pull/368). A unit needs [rb-ems-go #27](https://github.com/xiaprojects/rb-ems-go/pull/27) installed **before** it |

**Built** means code and automated tests on the main branch of each repository, after its last release: no release has it yet. An RB-11 board with a
simulated flight was tried with the RB-01 software on a computer ([#396](https://github.com/xiaprojects/roastbeef/pull/396)). **No test with an
RB-01 unit, an RB-02 or an RB-04 is reported.** RBP-008 becomes `bench` with the report of WP12, not before.

Size: S is a small pull request, M a normal one, L one to discuss with the owner while it grows.

```text
 rb-esp            WP1 ─────────────┐
                   WP3, WP13 ───────┴─► WP4 ─────────────────┐
 rb-remote-sensor  WP2 ─────────────────────────────────────┤
 roastbeef         WP5 ───────────────┐                      ├─► WP12 bench
                   WP7 ───────────────┴─► WP8 ───────────────┤
                   WP10 fake device ─────► (tests of WP5, WP8)│
                   WP6 page, WP9 page ────────────────────────┘
                   WP15 empty engine values ─► WP14 (rb-esp, also after WP4): engine numbers, later
 rb-manuals        WP11 ───────────────────────────────────────► final text
```

**What is left:** WP12 can start now. The text of WP11 can be written now too, and is final when somebody has followed it on the bench.

## Who touches which file

Two packages of one repository meet only here. Whoever comes second merges the main branch into the branch.

| File | Packages | How to stay apart |
|---|---|---|
| `rb-esp/main/CMakeLists.txt`, `test/host/CMakeLists.txt`, `.github/workflows/host-tests.yml` | WP1, WP3, WP4, WP13, WP14 | one line each |
| `rb-esp/main/RB/RB02.c` | WP1, WP4 | WP1 only `RB02_PrintDeviceStatusIfDue()` |
| `roastbeef/main/remotesensor.go` `handleSerialLine()` | WP5, WP8 | one `else if` each |
| `roastbeef/main/managementinterface.go` | WP5, WP8 | one `HandleFunc` line for each address |
| `roastbeef/web/RB-01/addons/settings.html` | WP6, WP9 | WP9 adds one link |
| `roastbeef/requirements/RB-HLR-CMD.md` | WP5 to WP9 | the numbers are reserved [below](#requirement-numbers). Who is first makes the file |

## Requirement numbers

`roastbeef` and `rb-remote-sensor` have their own requirement files. Their tests carry the number of that file, and the requirement
names the RBP one in its **Source** field. Use only your numbers:

| Package | Numbers |
|---|---|
| WP5 | RB-HLR-CMD-090, -100, -110 |
| WP6 | RB-HLR-CMD-130 |
| WP7 | RB-HLR-CMD-030, -040, -050, -070, -120 |
| WP8 | RB-HLR-CMD-010, -020, -060, -080 |
| WP9 | RB-HLR-CMD-140, -150 |
| WP15 | RB-HLR-CMD-160 |
| WP2 | RB11-HLR-SYS-120 (hello), -130 (confirmation) |

In `rb-esp` the tag is the RBP number itself: `/* Covers: RBP-008-32 */`.

## Start

1. Do the [tutorial](../tutorial/README.md) steps 1 and 2 once: the rules, and your computer.
2. **Take the package:** write "I take this" in its issue. No issue for it yet: ask in
   [#7](https://github.com/xiaprojects/rb-platform/issues/7). One builder for each package.
3. Start, with the number of the package's issue:

   ```bash
   cd ~/rb-avionics/rb-platform && git pull
   tools/start_work.sh --repo <repository> https://github.com/xiaprojects/rb-platform/issues/<number>
   ```

4. Give the agent [the prompt](#the-prompt). It shows a plan first. Read it, and approve it only when you understand it.
5. Open the pull request. The owner reviews and merges it.

## Rules that matter most here

- **Safety impact: yes**, in every package except WP10 and WP11. Write it at the top of the pull request. The owner approves by hand; an
  agent never writes that approval.
- **Do not add a check of speed or flight state in RB-01.** The owner wants to test in the hangar. It comes with
  [RBP-009](../../requirements/RBP-009-remote-command-speed-check.md). Do not remove a check that a device has.
- **Do not touch** the decoding, signs, units or filters of a sensor.
- **A command never goes to the network**, and one that arrives is never passed on.
- **Unknown is shown as "not available"**, never as an old or invented value.
- **Test first**, and show that the test fails on the old code. Test the bad input as much as the good.
- Invented serial numbers only, such as `F412FA9C1E20`. The one of your own device is private.
- Something here disagrees with the code: stop and write it in the issue. The plan was checked on 2026-12-26, and code moves.

## Done means

- [ ] the tests of the package exist, pass, and carry their requirement number
- [ ] the checks of the repository pass, with the count before and after in the pull request
- [ ] the pull request has the table requirement, test, result, and "bench: not done" if it was not
- [ ] the documents named in the package are updated in the same pull request
- [ ] a short note in the issue says what the next package has to know

## The prompt

Replace `WPn` and the file name.

```text
Develop work package WPn of requirement RBP-008 of RB-Avionics. The result is one pull request in one repository.

First, only read:
1. ../../../rb-platform/docs/rbp-008/README.md, then the file of WPn in the same folder, then interfaces.md there. If the path is wrong, find the rb-platform clone beside the other repositories.
2. rb-platform: docs/remote-commands.md, requirements/RBP-008-remote-commands.md, AGENTS.md, docs/development-process.md, docs/parallel-work.md, docs/public-content.md. Their rules hold for the whole session.
3. In the repository to change: AGENTS.md or CLAUDE.md, and DEVELOPMENT.md.
4. The issue of the package with its comments, and the open pull requests of the repository.

Stop and tell me if RBP-008 is not in State "ready", if somebody already has the package, or if a package it needs is not merged.

Then compare the plan with the code as it is today and show me:
- each requirement of the package, with the files you will change and the tests;
- every point where plan and code disagree, or where you would do it differently, and why;
- what you leave out.
Change nothing until I approve.

After I approve:
- Work only in the worktree of this issue. Run the checks of the repository before the first change and keep the result.
- Write each test first and show that it fails on the old code. Tag it as the README says.
- Do not change interfaces.md or remote-commands.md. If they do not work, stop and explain.
- Change nothing that the package does not name. Keep the line endings of each file (git ls-files --eol).
- Use invented data only. Small commits with "Refs xiaprojects/rb-platform#<number>", never "closes" or "fixes" before a number. Stage files by path; never git add -A or git add -f.
- Run all checks again and give me the numbers before and after. Report failed and skipped tests as such.

Then show me the whole difference and the text of the pull request, with "Safety impact" at the top as the README says. Ask me before you push, open a pull request or comment. If I have no write access, use my fork. Never merge and never approve. A pull request puts my code under AGPL-3.0 and the RB-Avionics commercial licence (rb-platform/CONTRIBUTING.md): remind me before the first one.
```

## For the owner

1. Commit and push these pages, and the changed documents in `roastbeef` and `rb-remote-sensor`: builders see only what is published.
2. In `rb-esp`, publish the open work on `RB04_EMS.c` and `RB02_Config.h` before WP13 starts, and on `RB_Usb.c`, `RB02.c` and `RB02_RBDia.*` before
   WP4: they change the same lines.
3. Make one issue for each package but WP14, so that `start_work.sh` gives each its own folder and branch.
4. For each pull request with a safety impact: your approval by hand.
5. When WP11 is merged and WP12 is reported: State `bench` in RBP-008 and the roadmap. Steps 1 to 3 are done.
