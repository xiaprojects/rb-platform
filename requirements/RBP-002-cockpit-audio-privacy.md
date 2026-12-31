# RBP-002: Cockpit audio follows the upload switch of its flight

State: ready · Repository: `rb-cloud-upload` · Issue: #6 · Owner: xiaprojects

**Builder:** read this page, then give your agent [the prompt](#the-prompt). One pull request, in Python. You need no
aircraft and no RB-01.

## Problem
The pilot can keep a flight off the cloud: the switch of the flight in Settings › Cloud, or automatic upload off for all new ones. The flight log then
stays on the aircraft. **The recordings of that flight do not follow the switch**: the cockpit audio is still sent.

## Requirements
- RBP-002-10: `rb-cloud-upload` shall upload a recording only when it belongs to a flight whose flight log may be uploaded. This covers the
  microphone, the spoken replies and the radio.
- RBP-002-12: `rb-cloud-upload` shall upload the recordings of a flight at the times it uploads its flight log, also while the flight is still being recorded.
- RBP-002-20: A recording shall belong to a flight when the time of its last change is inside the time span of the flight log: from the first to
  the last GPS time stored in it, both included.
- RBP-002-30: `rb-cloud-upload` shall not upload a recording that belongs to no flight.
- RBP-002-40: `rb-cloud-upload` shall upload no audio of a flight whose switch or time span cannot be read. A span that is negative or longer than 24 hours
  counts as unreadable.

## Impact
| Impact | Answer |
|---|---|
| Safety | None: it runs beside the flight functions and only reads the flight log. A fault must not stop the daemon or the flight log |
| Pilot | One switch for each flight, for the log and its audio. With automatic upload on, audio goes up during the flight when the aircraft is online, as today. Speech before the first GPS fix is not sent any more |
| Shared data | No new file and no new field. `<log>.sqlite.noupload` now also covers the audio: the row in [contracts.md](../docs/contracts.md) changes when this is built. An aircraft with an old uploader keeps sending audio until it is updated |
| Privacy and security | This is its purpose: any doubt means no upload |
| Manuals | RB-01 A (settings), RB-08 A chapter 7.3, RB-08 D. The builder proposes the text in the pull request |
| Certification records | None: cloud settings are outside the certified core. Confirmed by the owner |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-002-10 | test | one flight on, one off, all three kinds |
| RBP-002-12 | test | a log that is still being written, with new rows between two runs |
| RBP-002-20 | test | change time at the first and last second, and one second outside; names in another time zone |
| RBP-002-30 | test | before, between and after flights |
| RBP-002-40 | test | log folder unreadable, broken log, no GPS time, bad span |

## Decided by the owner, 2026-12-31
1. The time zone in the names of the recordings does not matter. No conversion: the time of the last change is used instead (-20).
2. Speech before the first GPS fix or after the last one is ignored.
3. Audio follows the same switch as the flight log, also during the flight.
4. There is no audio switch of its own.
5. What was sent already is found as today: the newest recording on the server for each kind. No list on the aircraft.
6. Cloud settings are outside the certified core.

**A known limit, from 5:** when the pilot switches an **older** flight on, after the audio of a newer one was sent, its flight log goes up and its audio does not.

## Design

### Facts to build on
Checked in the code on 2026-12-25 and 2026-12-31, and the second and fourth also on about 100 recorded flight logs.

- **Never compare the name of a recording with the GPS time.** `vrin_` and `vrout_` have the local time of the unit, `radio_` has UTC. The
  time of the last change (`st_mtime`) is the same clock for all: about the end of the recording.
- **Take no time from the name of a log.** It can be wrong by weeks: logging can start just before GPS sets the clock.
- **The change time of a log is not its end.** The log is in WAL mode and RB-01 is normally switched off by the master, so the last rows are in
  `<log>.sqlite-wal`.
- **The GPS time is in the log**: table `timestamp`, rows with `Time_type_preference = 1`, column `GPSClock_value`, text like
  `2026-07-01 09:02:48.08 +0000 UTC`. The number of decimals varies.
- **The uploader runs as user `pi`, RB-01 as root,** and RB-01 may be writing the log at the same time.

### Work, all in `python/rb_cloud_sync.py`
1. `get_local_sqlite_files()` already gives the logs that may be uploaded. Use this list, so that log and audio can never follow two rules. If the folder
   cannot be read: no audio in this run, and no request for it.
2. For each of these logs, read the first and the last GPS row by `id`. **Open it without writing**, as `dataLogReadOnlyDSN()` in
   `roastbeef/main/lastposition.go` does: `mode=ro&readonly_shm=1` if `-wal` and `-shm` both exist, otherwise `mode=ro&immutable=1`. An ordinary open changes
   the log. Whole seconds are enough. A log that cannot be read has no span: go on with the next.
3. In `get_new_audio_files()`, after the present checks, leave out a recording whose `st_mtime` is in no span. The rest does not change: newest name on the
   server, order, ZIP files, stop at the first error.
4. No log with a span: no audio request at all.

Update the text at the top of `sync_audio()`, `CLAUDE.md` ("Sync protocol") and `docs/audio-upload.md` (it says "Filename times are UTC": wrong for two of
the three kinds). Replace `docs/audio-privacy.md`, which describes an older plan with an audio switch of its own.
Leave `cloud.version` alone: the owner raises it at the release.

### Tests that must exist
In `.claude/skills/e2e-test/e2e_test.py`, with `mock_cloud.py`. The present audio cycles have no flight log around the recordings: give them one, and say so in
the pull request. The test logs need a `timestamp` table; set the change time with `os.utime`. Run each new test on the old code too, and say which ones fail there.

| # | Case | Expected |
|---|---|---|
| 1 | two flights, the second with `.noupload`; `vrin_`, `vrout_`, `radio_` in both | only the recordings of the first, all three kinds. **Fails on the old code** |
| 2 | all flights with `.noupload` | no audio, no audio request |
| 3 | log still being written, last rows only in the `-wal`; a second run after new rows | recordings up to the last row, the later ones in the second run. `.sqlite` and `-wal` are unchanged by the uploader |
| 4 | first and last second of the span, and one second outside | sent; not sent |
| 5 | names two hours off, change time inside the span; the opposite | sent; not sent |
| 6 | before, between and after flights | not sent |
| 7 | log whose name is weeks off, with right GPS times inside | the span follows the GPS times |
| 8 | log broken; no GPS row; no table; span negative; span over 24 h | no audio of that flight, the others go on |
| 9 | log folder unreadable | no audio at all |
| 10 | second run with nothing new; server fails at the first of two ZIPs | nothing sent twice; the next run sends the rest |

An unreadable folder cannot be tested as root with `chmod`: do not run the tests as root. Tag: `# Covers: RBP-002-10`.

## The prompt
Needs Git, Python 3.11 or later with `requests`, the [GitHub CLI](https://cli.github.com) after `gh auth login`, and Claude Code. First comment on the issue that you
take it. Then make an empty folder, start `claude --permission-mode plan` in it and paste this:

```text
Develop requirement RBP-002 of RB-Avionics: cockpit audio follows the upload switch of its flight. The result is one pull request in xiaprojects/rb-cloud-upload.

First, only read:
1. Clone github.com/xiaprojects/rb-platform, rb-cloud-upload and roastbeef side by side in this folder. If plan mode stops you, ask me to allow it.
2. Read rb-platform/requirements/RBP-002-cockpit-audio-privacy.md completely. It is the requirement and the plan.
3. Read rb-platform/AGENTS.md, docs/development-process.md, docs/parallel-work.md and docs/public-content.md. These rules hold for the whole session. Then the CLAUDE.md and DEVELOPMENT.md of rb-cloud-upload.
4. Read the issue https://github.com/xiaprojects/rb-platform/issues/6 with its comments, and the open pull requests of rb-cloud-upload, so that nobody does the same work twice.

Stop and tell me if the State in the RBP-002 file is not "ready", if the issue is closed, or if somebody else is working on it.

Compare the plan with the code of today. Show me each requirement with the change and the numbers of its tests, every point where plan and code disagree, and what you leave out. Change nothing until I approve.

After I approve:
- Work in a worktree in rb-work/rb-platform-6/rb-cloud-upload, on branch feature/rb-platform-6, from the published main branch.
- Run the end-to-end test before your first change and keep the result. Write each test first and show that it fails on the old code.
- If you are in doubt whether a recording may be sent, it is not sent.
- Use only invented data: no real recordings, flight logs, registrations or tokens. Never contact the real cloud server.
- Small commits with "Refs xiaprojects/rb-platform#6". Never write "closes" or "fixes" before an issue number. Stage files by path. Do not touch cloud.version.
- Run all tests again. Give me the numbers before and after. Report failed and skipped tests as such.

Then show me the whole difference and the text of the pull request, from rb-platform/.github/PULL_REQUEST_TEMPLATE.md, with the table requirement, test, result; "bench: not done"; and proposed text for the manuals.

Ask me before you push, open a pull request or comment on GitHub. If I have no write access, use my fork. Never merge and never approve. A pull request puts my code under AGPL-3.0 and the RB-Avionics commercial licence (rb-platform/CONTRIBUTING.md): remind me of it before the first one.
```

## Bench test
Afterwards, by somebody with a unit and a cloud account used only for tests. Look at the server, not only at the output of the uploader.

1. Two short recorded sessions with GPS and speech, with a restart between them. The second is switched off before the unit goes online: only the audio of the first arrives.
2. Automatic upload on, online while recording: audio arrives during the session.
3. The same as 1 with the time zone of the unit one hour or more away from UTC.
4. Look at the change time of the recordings in the playback folder, also on a USB stick: it is the time of the recording.

## Accepted when
**Built:** every case in [Tests that must exist](#tests-that-must-exist) passes. **Bench:** the four steps above, reported on the issue.

## Not included
- A switch for audio only, or for single recordings.
- Deleting audio that is already on the server.
- The audio of an older flight that is switched on later: see the known limit.
- `roastbeef`: a sentence below the switch, "log and audio", can follow in a pull request of its own.
