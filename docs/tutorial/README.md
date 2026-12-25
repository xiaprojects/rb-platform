# Tutorial: your first change to RB-Avionics

From an empty folder to a pull request, with an AI agent doing the typing. You need no aircraft. You are responsible for
what the agent writes: read all of it.

| Step | You do | You have at the end |
|---|---|---|
| [1](#1-read) | read the rules | what you may do, and what needs the owner first |
| [2](#2-prepare-the-development-box-bench-and-flight) | prepare your computer, and a bench unit if you have one | all repositories, side by side |
| [3](#3-pick-or-write-a-requirement) | pick or write a requirement | the address of an issue |
| [4](#4-start-the-development) | start the agent with that address | a plan you approved, then code and tests |
| [5](#5-add-the-test-results) | run and record the tests | results with numbers, and what was not tested |
| [6](#6-make-the-pull-request) | open the pull request | a review by the function owner |

## 1. Read

This page, then two more, about 20 minutes in all:

- [AGENTS.md](../../AGENTS.md): the rules, for people too. Safety, publishing and Git always hold.
- [development-process.md](../development-process.md): requirement, impacts, test.

Three things surprise people:

- **No requirement, no code.** Also when the code already works on your computer.
- **Some changes need the function owner's agreement before they are written:** sensor decoding, scaling, signs and units;
  anything that switches a circuit, steers an autopilot or transmits; everything with a safety impact.
- **Everything is public, for ever.** No registrations, names, positions, flight logs, cockpit audio or tokens
  ([public-content.md](../public-content.md)).

A pull request puts your code under AGPL-3.0 and the RB-Avionics commercial licence. Read
[the terms](../../CONTRIBUTING.md#licence-of-your-contribution) now, not at the end.

## 2. Prepare: the development box, bench and flight

### The development box

Every change needs one. Linux is the simplest; on Windows use WSL 2, and on a Mac most projects work. The iOS app needs a Mac.

1. Install Git, Python 3.11 or later, the [GitHub CLI](https://cli.github.com) and
   [Claude Code](https://code.claude.com/docs/en/setup). Then log in:

   ```bash
   gh auth login
   claude          # once, to log in; then /exit
   ```

2. Clone everything into one folder. About 1 GB:

   ```bash
   git clone https://github.com/xiaprojects/rb-platform ~/rb-avionics/rb-platform
   cd ~/rb-avionics/rb-platform
   tools/start_work.sh --clone-only
   ```

   The repositories lie side by side because tests and guides look for `../roastbeef`. Another folder: add
   `--dir <folder>`, or set `RB_WORKSPACE`.

3. Install what your project needs: "Development box" in its `DEVELOPMENT.md`, linked below. Run its checks once **before** you change anything,
   so you know what a good result looks like on your computer.

### Bench and flight testing, if the change needs them

Most changes need a bench test, few need a flight. You can contribute without either: write "bench: not done" and somebody with the
unit does it. The rules, the preparation and the report format are in **[bench-and-flight.md](bench-and-flight.md)**. Read it before you
connect anything.

### The projects

Each repository has a `DEVELOPMENT.md` in its root: how to set up the development box, how to test on the bench and how to test in
flight. The repository owns that page and keeps it true: correct it there, in the same pull request as the change. Which repository
owns what is in [projects.md](../projects.md).

| Project | Box | Bench | Flight |
|---|---|---|---|
| [roastbeef](https://github.com/xiaprojects/roastbeef/blob/HEAD/DEVELOPMENT.md) RB-01, RB-03 | Linux, Go, Docker, Chrome | Raspberry Pi, display, GPS | attitude, alerts, traffic |
| [rb-esp](https://github.com/xiaprojects/rb-esp/blob/HEAD/DEVELOPMENT.md) RB-02, 04, 05, 07, 09 | C, CMake, ESP-IDF | ESP32-S3 display | attitude, compass, traffic |
| [rb-ems-go](https://github.com/xiaprojects/rb-ems-go/blob/HEAD/DEVELOPMENT.md) RB-04 | Go | Pi 5 and sensors | engine values |
| [rb-ems-esp32](https://github.com/xiaprojects/rb-ems-esp32/blob/HEAD/DEVELOPMENT.md) RB-04 | C, CMake, ESP-IDF | ESP32-S3 and sensors | engine values |
| [rbvoice](https://github.com/xiaprojects/rbvoice/blob/HEAD/DEVELOPMENT.md) RB-08 | Python | Pi, microphone, headset | recognition in noise |
| [rb-llm](https://github.com/xiaprojects/rb-llm/blob/HEAD/DEVELOPMENT.md) RB-08 | Python | Pi 5, 8 GB | with rbvoice |
| [rb-remote-sensor](https://github.com/xiaprojects/rb-remote-sensor/blob/HEAD/DEVELOPMENT.md) RB-11 | C, CMake, ESP-IDF | ESP32-C3 and GY-91 | attitude, compass |
| [rb-vor](https://github.com/xiaprojects/rb-vor/blob/HEAD/DEVELOPMENT.md) | Python | Pi 5, RTL-SDR, antenna | radials against GPS |
| [rb-sdr-radio](https://github.com/xiaprojects/rb-sdr-radio/blob/HEAD/DEVELOPMENT.md) | Python | Pi, RTL-SDR, headset | reception, squelch |
| [rb-emc-scanner](https://github.com/xiaprojects/rb-emc-scanner/blob/HEAD/DEVELOPMENT.md) | Python | RTL-SDR, a noisy supply | none |
| [rb-radar-altimeter](https://github.com/xiaprojects/rb-radar-altimeter/blob/HEAD/DEVELOPMENT.md) | Python, Node | Pi with RB-01 | callouts on approach |
| [rb-addons-template](https://github.com/xiaprojects/rb-addons-template/blob/HEAD/DEVELOPMENT.md) | Go, Python | Pi with RB-01 | none |
| [rb-taskmanager](https://github.com/xiaprojects/rb-taskmanager/blob/HEAD/DEVELOPMENT.md) RB-06 | C++, GTK | RB-06 | layout changes |
| [rb-avionics-remote-android](https://github.com/xiaprojects/rb-avionics-remote-android/blob/HEAD/DEVELOPMENT.md) | JDK 17, Android SDK | tablet and RB-01 | readability, connection |
| [rb-avionics-remote-ios](https://github.com/xiaprojects/rb-avionics-remote-ios/blob/HEAD/DEVELOPMENT.md) | Mac, Xcode | iPad and RB-01 | readability, connection |
| [rb-cloud](https://github.com/xiaprojects/rb-cloud/blob/HEAD/DEVELOPMENT.md) | Node, Chrome | browsers | none |
| [rb-cloud-upload](https://github.com/xiaprojects/rb-cloud-upload/blob/HEAD/DEVELOPMENT.md) | Python | Pi with RB-01 | rarely |
| [rbsimulator](https://github.com/xiaprojects/rbsimulator/blob/HEAD/DEVELOPMENT.md) | .NET 10 | Windows, MSFS, instruments | never |
| [goflying](https://github.com/xiaprojects/goflying/blob/HEAD/DEVELOPMENT.md) | Go | Pi and sensor chips | with roastbeef |
| [rb-pcb](https://github.com/xiaprojects/rb-pcb/blob/HEAD/DEVELOPMENT.md) | KiCad, Python | supply, Pi 5, the board | after an engine run |
| [rb-cases](https://github.com/xiaprojects/rb-cases/blob/HEAD/DEVELOPMENT.md) | FreeCAD, KiCad | printer, oven | fit and heat |
| [rb-manuals](https://github.com/xiaprojects/rb-manuals/blob/HEAD/DEVELOPMENT.md) | Python | a reader with the unit | none |

## 3. Pick or write a requirement

You need the address of an open issue at the end of this step. The script does not start without one.

**Pick one that exists.**

- [ROADMAP.md](../../ROADMAP.md), "Pick one". Take only what its last column lets you take: some items wait for the owner.
- [requirements/](../../requirements/) says what each of them must do.
- Open issues in all repositories: `gh search issues --owner xiaprojects --state open`

Read the issue, its comments and the open pull requests. Then comment that you are taking it, and with which agent. If a requirement
has no issue yet, open one that names it.

**Or write one.** Use the [requirement form](https://github.com/xiaprojects/rb-platform/issues/new/choose), or an issue in the product
repository if only that one changes. Start with what happens in the cockpit or on the bench, not with your solution.

| Too vague | Can be tested |
|---|---|
| The radio alert shall be fast | When the dongle is unplugged, RB-01 shall show the alert within 5 seconds |
| Handle missing GPS | With no GPS fix for 3 seconds, the speed shall show dashes, not the last value |
| Improve the upload | A file sent while the recorder writes shall hold every row committed before the upload began |

Give each one a number, answer the six [impacts](../development-process.md#1-requirement-and-impacts) ("none" is an answer), and say how each is
tested. If you are not sure about the wording, let the agent interview you: [the prompt](prompt.md#prompts-for-the-next-sessions).
The function owner says when it is clear enough to build.

## 4. Start the development

```bash
cd ~/rb-avionics/rb-platform && git pull
tools/start_work.sh https://github.com/xiaprojects/<repository>/issues/<number>
```

For example, [rb-cloud-upload #5](https://github.com/xiaprojects/rb-cloud-upload/issues/5), a fault in the upload of a flight log
that is still being written, needs only Python (open on 2026-12-25: look first whether somebody has it). The script:

1. checks that the issue is open;
2. clones the repositories you miss, and fetches the others without touching your files;
3. makes a worktree in a folder for this issue, `rb-work/rb-cloud-upload-5/rb-cloud-upload`, on a new branch
   `feature/rb-cloud-upload-5` from the published main branch ([why](../parallel-work.md#one-folder-for-each-issue));
4. starts Claude Code there with [this prompt](prompt.md), in plan mode.

An issue in `rb-platform` is usually about another repository. Say which: `--repo rb-vor`. If it changes two, run the script once for
each: they come into the same folder, with one pull request each. If the tests need another repository only to run against, add
`--with roastbeef`. For another agent, `--print` does all but the last step and prints the prompt.

**Your part of the session:**

1. The agent reads the rules, the guide of the repository and the issue, then shows a plan. It changes nothing before you approve.
2. Read the plan as a reviewer. Is every requirement there with its limits? What does the pilot see when the input is missing?
   Did it search all the readers of the data, or guess?
3. If it needs the function owner's agreement, put the question in the issue and wait for the answer. A safety impact always does.
4. Approve. It runs the checks first, then writes a test that fails, then the code.
5. Read the whole difference: `git diff origin/HEAD...`. Ask about every line you cannot explain. Reject changes that the issue
   did not ask for.

To continue another day, run the same command again.

## 5. Add the test results

**Development box.** Run the checks in the project's page, on the last commit, and the new test on the old code too: it must fail
there. From your worktree:

```bash
../../../rb-platform/tools/check_requirements.py --repo .     # if the requirement is an RBP one
```

Write the numbers down in this form:

```markdown
**State:** built

| Check | Before | After |
|---|---|---|
| e2e_test.py | 17/17 passed | 19/19 passed |
| the new test on the old code | | fails: 0 rows, expected 1 |

| Requirement | Test | Result |
|---|---|---|
| #5-1: every committed row is sent | e2e_test.py, cycle 7 | pass |

**Not tested:** bench, flight; a log larger than 100 MB
**Failed or skipped:** none
```

The numbers above are an example. Copy yours from the output. A skipped test is not a passed one, and "not tested" is never empty
without a bench test.

**Bench and flight**, if you did them: the [report](bench-and-flight.md#the-report) goes on the issue, for the same commit. If the code
changed after it, say so: the test counts for the commit it ran on.

The word for the state is the one you can prove: [built, bench or flown](../../AGENTS.md#state-what-is-true).

## 6. Make the pull request

1. Look at what would be published. The second command must print nothing:

   ```bash
   git log --oneline origin/HEAD.. && git diff --stat origin/HEAD...
   git diff --name-only origin/HEAD... | git check-ignore --no-index --stdin
   ```

   Look for names, registrations, addresses and tokens. Look in the commit messages for "fixes #5" and similar: those words close the
   issue before the bench test.

2. Push the branch. Without write access, push to your own fork:

   ```bash
   gh repo fork --remote --remote-name fork      # once for each repository
   git push -u fork HEAD
   ```

   With write access: `git push -u origin HEAD`. Keep the name `origin` for the RB-Avionics repository, because the tools use it.

3. Write the text from the [template](../../.github/PULL_REQUEST_TEMPLATE.md): first what the owner has to decide, then the results of
   step 5. Tick only what is true. Then:

   ```bash
   cp ../../../rb-platform/.github/PULL_REQUEST_TEMPLATE.md /tmp/pr.md      # fill it in
   gh pr create -R xiaprojects/<repository> --head <your login>:feature/rb-cloud-upload-5 \
     --title "Send every committed row of the flight log #5" --body-file /tmp/pr.md
   ```

   With write access, `--head` is only the branch name.

4. Watch the checks: `gh pr checks --watch`. Some repositories have none yet: your numbers are then the only ones. A red check is
   yours to explain, also when you think it was red before.

5. Answer the review with new commits. Neither you nor the agent merges: the [function owner](../owners.md) does. With a safety impact
   the owner also approves by hand, for the commit that was read: a new commit needs a new approval
   ([who approves what](../development-process.md#who-approves-what)).

6. The issue stays open until the bench test, the flight if one is needed, and the release. If a manual changes, that is a second
   pull request, in [rb-manuals](https://github.com/xiaprojects/rb-manuals/blob/HEAD/DEVELOPMENT.md).

If you stop before the end, write on the issue [what the next person needs](../parallel-work.md#when-you-stop). Then somebody else can go on.

## If something goes wrong

| You see | Do |
|---|---|
| `run 'gh auth login' first` | log in to GitHub on this computer |
| `the issue is in rb-platform` | add `--repo <repository>` |
| `could not clone or fetch` | network, or a folder of that name that is not the repository. The script goes on if your repository is not the one |
| the agent starts to code without a plan | press Esc, and ask for the plan |
| the checks fail before you changed anything | compare with the last run on GitHub (`gh run list`). If that is green, it is your setup |
| you want to throw the work away | from the main checkout, `git worktree remove ../rb-work/<key>/<repository>`, then `git branch -D feature/<key>`. This deletes your commits |
| `is not on feature/…` | the repository was put there with `--with`, only to read. The message has the command that gives it a branch |
