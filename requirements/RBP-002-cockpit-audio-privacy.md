# RBP-002: Cockpit audio leaves the aircraft only when the pilot selects the flight

State: draft · Repositories: `rb-cloud-upload`, `roastbeef` · Issue: #6 · Owner: xiaprojects

**Builder:** read this page, then give your agent [the prompt](#the-prompt). It leads to two pull requests, one
for each repository. You need no aircraft and no RB-01.

## Problem
Each flight log can be kept off the cloud. The recordings made during that flight are uploaded
separately and do not follow that choice: with automatic upload off, or the flight switched off, its cockpit
audio is still sent.

## Requirements
- RBP-002-10: A recording shall be uploaded only if it belongs to a flight whose audio the pilot
  has selected in the settings. This covers the microphone, the spoken replies and the radio.
- RBP-002-20: A recording shall belong to a flight if its UTC time is inside the flight log's time
  span: from the first to the last GPS time stored in the log, both included.
- RBP-002-25: The time in a `vrin_` or `vrout_` name shall be converted from the unit's time zone to
  UTC, and the time in a `radio_` name read as UTC. A local time that the clock change makes ambiguous or
  impossible shall belong to no flight.
- RBP-002-30: A recording that belongs to no flight shall not be uploaded.
- RBP-002-40: If the selection, the time span or whether the log is still being written cannot be read, no
  audio of that flight shall be uploaded. A span that is negative or longer than 24 hours counts as unreadable.
- RBP-002-45: No audio shall be uploaded for a flight whose log is kept off the cloud, even if its audio
  is selected.
- RBP-002-50: Selecting an older flight later shall upload its recordings, even if newer ones are
  already on the server.
- RBP-002-55: A recording that the server has answered for (written, skipped or rejected) shall not be sent
  again. If that cannot be remembered, no audio shall be uploaded.
- RBP-002-60: The settings page shall show, per flight, whether its audio is selected, and let the pilot
  change it. A new flight shall start with its audio not selected, whatever the automatic upload setting.
- RBP-002-65: RB-01 shall refuse to select the audio of a flight whose log is kept off the cloud, and
  switching the log off shall also clear the audio selection.

## Impact
| Impact | Answer |
|---|---|
| Safety | None expected: it runs beside the flight functions. A fault must not stop the daemon or the flight log |
| Pilot | Selects the audio of each flight in the settings, on the ground. Audio is sent once that log is closed, normally after the next start of RB-01 |
| Shared data | One new file beside the flight log, `<log>.sqlite.audioupload`; a new field `audio` in `/cloud/flights`, which the uploader now reads too. Text in [Contract](#contract). Aircraft with an old uploader keep sending audio until they are updated |
| Privacy and security | This is its purpose: conversations leave the aircraft only when selected, and any doubt means no upload |
| Manuals | RB-01 A (settings), RB-08 A chapter 7.3, RB-08 D. The owner changes them; the builder proposes the text in the pull request |
| Certification records | None expected: no core function changes. The owner confirms it in the issue |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-002-10 | test | uploader: nothing selected, one flight selected, all three kinds |
| RBP-002-20 | test | uploader: recordings at the first and last second, and one second outside |
| RBP-002-25 | test | uploader: `TZ=Europe/London` with a summer flight, a winter flight and the hour of the clock change |
| RBP-002-30 | test | uploader: recordings before, between and after flights, clock not set |
| RBP-002-40 | test | uploader: unreadable log folder, broken log, no GPS time, RB-01 not answering, log being written |
| RBP-002-45 | test | uploader: both marker files present |
| RBP-002-50 | test | uploader: older flight selected after a newer one was sent |
| RBP-002-55 | test | uploader: second run sends nothing; upload cut half way; list not writable |
| RBP-002-60 | test | RB-01: Go test of the endpoint, display test of the switch |
| RBP-002-65 | test | RB-01: Go test of the endpoint, display test of the switch |

## Repositories

| Repository | Main branch | For this work |
|---|---|---|
| [`rb-cloud-upload`](https://github.com/xiaprojects/rb-cloud-upload) | `main` | **changes**, pull request 1: -10 to -55. Python |
| [`roastbeef`](https://github.com/xiaprojects/roastbeef) | `master` | **changes**, pull request 2: -60, -65. Go, AngularJS |
| [`rb-platform`](https://github.com/xiaprojects/rb-platform) | `main` | read: rules, this page, tools |
| [`rbvoice`](https://github.com/xiaprojects/rbvoice), [`rb-sdr-radio`](https://github.com/xiaprojects/rb-sdr-radio) | `main` | read: they write the recordings (`rbvoice.py`, `rbsdrradio/recorder.py`) |

The cloud server needs no change and the builder needs no access to it. Checked for the owner on 2026-12-25, on a
local copy: a recording older than the newest one is stored; one already there, or deleted by the user, comes back in
`skipped` and is not restored.

Each pull request is safe to merge alone. The uploader alone sends no audio. RB-01 alone writes a file that nobody
reads. **Release the uploader first or together:** with an old uploader the new switch would show "off" while audio is
still sent.

## Contract

The owner adds this to [contracts.md](../docs/contracts.md) before the code. Both sides are then built against it.

`<log>.sqlite.audioupload`, an empty file beside the flight log:

| | |
|---|---|
| Written and deleted by | `roastbeef` only |
| Read by | `rb-cloud-upload` |
| Present | the pilot selected the audio of this flight |
| Missing | not selected. This is also what an old RB-01 gives, so nothing is sent |
| With `<log>.sqlite.noupload` | that one wins: neither the log nor its audio is sent |

`GET /cloud/flights`: each flight gets `"audio": true|false`. `POST /cloud/flights` takes `name` and at least one of
`upload` and `audio`. The old body, with `upload` only, works as before. The uploader reads `name` and `inUse` from the GET.

## Design

### Facts to build on
Checked in the code, and the first two also on about 100 recorded flight logs, on 2026-12-25.

- **Names are not all in UTC.** RB-01 names the log, and `rbvoice` its files, with the local time of the unit; the
  image default is Europe/London. `rb-sdr-radio` uses UTC. In summer they differ by one hour, in winter by nothing: **a test
  with a winter date does not find the fault.** `docs/audio-upload.md` in `rb-cloud-upload` says "Filename times are UTC". Correct it.
- **The name of a log can be wrong by weeks.** Logging can start just before GPS sets the clock. So take no time from
  the log's name.
- **The change time of a log is not its end.** The log is in WAL mode and RB-01 is normally switched off by the master, so
  the last rows are in `<log>.sqlite-wal`. Copying a log changes its time too.
- **The GPS time is in the log**: table `timestamp`, rows with `Time_type_preference = 1`, column `GPSClock_value`, text
  like `2026-07-01 09:02:48.08 +0000 UTC`. The number of decimals varies.
- **The uploader runs as user `pi`, RB-01 as root.** `pi` may not be able to write beside the flight logs. It can write in
  the playback folder, because both recorders run as `pi`.
- **"Newer than the server's newest" must go.** It is today's only record of what was sent, and it can never send an
  older flight (-50).

### Pull request 1: `rb-cloud-upload`

All in `python/rb_cloud_sync.py`. `sync_audio()` becomes, on each run:

1. List the log folder once. Selected: `*.sqlite` with `.audioupload` and without `.noupload`. An error: no audio. None selected:
   stop here, no request to anybody.
2. `GET /cloud/flights` from RB-01. Go on only with a flight that is in the answer with `inUse` exactly `false`. No
   answer, or one that cannot be understood: no audio, counted as failed.
   The address is a new setting `flights_url`, default `http://localhost/cloud/flights`, with a command line option. The default is
   in the script, because settings files on aircraft are never overwritten.
3. Read the span from the log: the first and last GPS row by `id`. **Open it without writing**, as `dataLogReadOnlyDSN()` in
   `roastbeef/main/lastposition.go` does: `mode=ro&readonly_shm=1` if `-wal` and `-shm` both exist, otherwise
   `mode=ro&immutable=1`. An ordinary open changes the log. Whole seconds are enough.
4. Take the recordings inside the span. Keep the present checks: valid name, not empty, not in a subfolder.
5. Leave out those in the list of what was sent: `<playback folder>/.sent/<log>.sqlite.txt`, one name per line. Check that the list can be
   written **before** sending.
6. Send oldest first with the present ZIP code, one flight at a time. After each answer add every name in `written`, `skipped` and
   `rejected` to the list, also when the server stopped half way. `upload_audio_zip()` returns only counts today: it must return the
   names. After a failed ZIP go on with the next flight, not with the next ZIP of this one.

Then remove what nobody uses any more (`fetch_latest_audio()` and its helpers), and delete lists whose log is gone, but
only when the log folder could be read. The counts sent to `/setEMS` keep their names and meaning.

Tests: `.claude/skills/e2e-test/e2e_test.py` and `mock_cloud.py`. The present audio cycles assume that everything is sent, and cycle 3 that an older
recording is never sent: change them, and say why in the pull request. The test logs need a `timestamp` table, and the mock needs
`/cloud/flights` and deleted recordings. Set `TZ` for the script that is started, not for the computer.

Documents: `CLAUDE.md` ("Sync protocol" and the settings), `docs/audio-upload.md`. Leave `cloud.version` alone: the owner raises it at the release.

### Pull request 2: `roastbeef`

| File | Change |
|---|---|
| `main/cloudflights.go` | suffix `.audioupload`; `Audio` in `CloudFlight`, true only if the file is there and `.noupload` is not. In the POST, `upload` and `audio` both optional, 400 if both are missing. Selecting audio while the log is kept off: 409 with the reason, nothing changed. The same for `upload: false` with `audio: true`. `upload: false` writes `.noupload` first, then deletes `.audioupload`. `markNewFlightLog()` never selects audio. Update the comment at the top |
| `main/storage.go` | the new suffix in `isFlightLog()`, so that cleaning the logs deletes it. Update the comment at the top |
| `web/RB-01/addons/settings.html` | an Audio switch for each flight in Settings › Cloud, disabled while Upload is off. Say below it: audio is sent only for selected flights, after the log is closed; what was already sent stays on RB-Cloud |
| `web/RB-01/addons/js/settings.js` | post `audio` as `setCloudFlightUpload()` does for `upload`, with its `$evalAsync`. Show the answer of RB-01, also after a refusal |
| `docs/http-api.md`, `docs/tech-debt/cloud-upload-selection.md` | the endpoint, which is not described yet, and what is now built |

Tests: `main/cloudflights_test.go`, and `cloud_flights_test()` in `test/display/test_settings.py`. Its stand-in for RB-01 reads
`req["upload"]` and fails on a POST with only `audio`: extend it.

**Test tags.** `scripts/trace.py` refuses `// Covers: RBP-…`, and no `RB-HLR` function fits the cloud settings. Write the tag as a line in a
block comment, in Go, or in the docstring, in Python. `trace.py` ignores it and `check_requirements.py` finds it:

```go
/*
 * Covers: RBP-002-60
 */
```

Do not change `trace.py` and do not invent a function code. This holds for `roastbeef` only: in `rb-cloud-upload` use `# Covers: RBP-002-10`.

### Tests that must exist

Run each new test on the old code too: it must fail there, except where the old code was already right. Say which.

| # | Case | Expected |
|---|---|---|
| 1 | nothing selected, automatic upload on | logs sent, no audio, no audio request |
| 2 | one flight of two selected, with `vrin_`, `vrout_` and `radio_` | only its recordings, all three kinds |
| 3 | older flight selected after a newer one was sent | the older recordings are sent |
| 4 | `Europe/London`, flight in July; recordings of the hour before and after it | only those of the flight, `radio_` included |
| 5 | the same in January; a local time in the repeated hour of October | sent; not sent |
| 6 | first and last second of the span, and one second outside | sent; not sent |
| 7 | before, between and after flights; name from a clock not set | not sent |
| 8 | log whose name is weeks off, with right GPS times inside | the span follows the GPS times |
| 9 | `.audioupload` and `.noupload` together | neither log nor audio |
| 10 | log `inUse`; missing in the answer; RB-01 not answering; answer not JSON | no audio |
| 11 | log folder unreadable; log broken; no GPS row; span negative; span over 24 h | no audio of that flight, other flights go on. Folder unreadable: none at all |
| 12 | last rows only in the `-wal` | they count, and `.sqlite` and `-wal` are unchanged afterwards |
| 13 | server fails half way through the first of two ZIPs | the next run sends the rest and nothing twice |
| 14 | recording deleted on the server; recording rejected | sent once, not again |
| 15 | list of what was sent not writable | no audio, exit code 1 |
| 16 | RB-01: select, clear, both at once, old body, both missing, unknown log | as in the contract |
| 17 | RB-01: select audio of a private flight; make a selected flight private | 409, nothing changed; selection cleared |
| 18 | RB-01: new log with automatic upload on and off; cleaning the logs | not selected; marker deleted |
| 19 | display: the switch shows, posts, is disabled for a private flight, and goes back after a refusal | as said |

An unreadable folder cannot be tested as root with `chmod`: do not run the tests as root.

## Order of work

| Step | Who | Result |
|---|---|---|
| 1 | owner | [decisions](#open-questions) taken, contract published, State `ready` |
| 2 | builder | the prompt below; the agent shows its plan; the builder reads and approves it |
| 3 | builder | pull request 1, uploader |
| 4 | builder | pull request 2, RB-01. Can go at the same time as 3 |
| 5 | owner | review and merge; State `built` here and in the [roadmap](../ROADMAP.md) |
| 6 | who has a unit | bench test, below |
| 7 | owner | manuals, then release: uploader first or together, with the note about old uploaders |

## The prompt

Needs Git, Python 3.11 or later with `requests`, the [GitHub CLI](https://cli.github.com) after `gh auth login`, and Claude Code. For `roastbeef` also
Go or Docker, and Chrome or Chromium ([its guide](https://github.com/xiaprojects/roastbeef/blob/HEAD/DEVELOPMENT.md)).

Make an empty folder, start `claude --permission-mode plan` in it and paste this:

```text
Develop requirement RBP-002 of RB-Avionics: cockpit audio leaves the aircraft only when the pilot selects the flight. The result is two pull requests, one in xiaprojects/rb-cloud-upload and one in xiaprojects/roastbeef.

First, only read:
1. Clone github.com/xiaprojects/rb-platform, rb-cloud-upload, roastbeef, rbvoice and rb-sdr-radio side by side in this folder. If plan mode stops you, ask me to allow it.
2. Read rb-platform/requirements/RBP-002-cockpit-audio-privacy.md completely. It is the requirement and the development plan.
3. Read rb-platform/AGENTS.md, docs/development-process.md, docs/parallel-work.md and docs/public-content.md. These rules hold for the whole session. Then read the AGENTS.md or CLAUDE.md of rb-cloud-upload and roastbeef, their DEVELOPMENT.md if there is one, and roastbeef/docs/certification/development-process.md.
4. Read the issue https://github.com/xiaprojects/rb-platform/issues/6 with its comments. Look at the open pull requests of both repositories, so that nobody does the same work twice.

Stop and tell me if the State in the RBP-002 file is still "draft", if that file has no section "The prompt" (then the plan is not published yet), if the issue is closed, or if somebody is already working on it. The function owner has to act first.

Then compare the plan with the code as it is today. The code may have changed since the plan was written. Show me:
- each requirement with the files you will change and the tests that verify it, by the numbers in "Tests that must exist";
- every point where the plan and the code disagree, or where you would do it differently, and why;
- the answers to the six impacts, and what you leave out.
Change nothing until I approve.

After I approve:
- Work in a worktree for each repository, in rb-work/rb-platform-6/<repository>, on branch feature/rb-platform-6, started from the published main branch (roastbeef: master). Change nothing in the main checkouts.
- Do rb-cloud-upload first, then roastbeef. Run the checks of the repository before your first change and keep the result.
- Write each test first and show that it fails on the old code. Tag it with the requirement, in the form the plan gives for that repository.
- If you are in doubt whether a recording may be sent, it is not sent.
- Use only invented data in tests: no real recordings, flight logs, registrations or tokens. Never contact the real cloud server.
- Make small commits that name the issue as "Refs xiaprojects/rb-platform#6". Never write "closes" or "fixes" before an issue number. Stage files by path; never use git add -A or git add -f. Keep the line endings of each file.
- Do not touch cloud.version, scripts/trace.py, sensor code or anything the requirement does not ask for.
- Run all checks again: the end-to-end test in rb-cloud-upload; "GOWORK=off make check" and "cd test/display && ./run.py settings" in roastbeef; and in rb-platform "python3 tools/check_requirements.py --repo <uploader worktree> --repo <roastbeef worktree>". Give me the numbers before and after. Report failed and skipped tests as such.

Then show me the whole difference of each repository and the text of each pull request, from rb-platform/.github/PULL_REQUEST_TEMPLATE.md. At the top: what the owner has to decide, the link to the other pull request, and that the uploader is released first or together. Include the table requirement, test, result; "bench: not done"; and proposed text for the manuals.

Ask me before you push, open a pull request or comment on GitHub. If I have no write access, use my fork. Never merge and never approve. A pull request puts my code under AGPL-3.0 and the RB-Avionics commercial licence (rb-platform/CONTRIBUTING.md): remind me of it before the first one.
```

## Bench test
Afterwards, by somebody with a unit and a cloud account used only for tests. Look at the server, not only at the uploader's output.

1. Two short recorded sessions with GPS, with a restart between them. Nothing selected: no audio arrives.
2. Select the second, restart, wait two runs: only its audio arrives. Then select the first: its audio arrives too.
3. Repeat step 2 with the unit's time zone one hour or more away from UTC.
4. Switch off with the master while recording. After the next start the last recordings of a selected flight are sent.
5. Check that `pi` can write the list in the playback folder, and that it is still there after a restart.
6. Clean the logs in Settings › Storage: the markers are gone.

## Already there
The `.noupload` marker and `get_local_sqlite_files()`, `group_audio_files()` and `create_audio_zip()` in the uploader;
`main/cloudflights.go`; `dataLogReadOnlyDSN()` in `main/lastposition.go`; the end-to-end test with its mock server.

## Accepted when
**Built:** every case in [Tests that must exist](#tests-that-must-exist) passes, and `check_requirements.py` finds a test for each requirement.
**Bench:** the six steps above, reported on the issue.

## Not included
- Deleting audio that is already on the server.
- Choosing single recordings, or single legs of a log: a log is one start of RB-01, and its flights are selected together.
- Changing the names of the recordings to UTC. The website reads them as UTC, so in summer it can show `vrin_` and `vrout_` one hour
  off: a separate requirement.
- [rb-cloud-upload #5](https://github.com/xiaprojects/rb-cloud-upload/issues/5), rows missing in an uploaded log.
- GitHub Actions and the DEB package of `rb-cloud-upload`.

## Open questions
For the function owner, before State becomes `ready`. The plan is written with the proposed answers.

| # | Question | Proposed |
|---|---|---|
| 1 | Names were taken to be in UTC. They are not, for the log, `vrin_` and `vrout_` | convert when reading (-25) |
| 2 | What is the time span of a log? | its first to last GPS time. Speech before the first fix or after the last one stays on the aircraft |
| 3 | Send audio while the log is still being written? | no. The pilot decides after landing, and it goes after the next start |
| 4 | Selecting audio of a private flight | refuse and say why (-45, -65), do not switch the log on |
| 5 | Is a list of what was sent, kept with the recordings, acceptable? | yes (-55). It holds only file names |
| 6 | Cloud settings are outside the certified core, with no `RB-HLR` requirement | confirm |
