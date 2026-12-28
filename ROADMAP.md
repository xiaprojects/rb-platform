# Roadmap

Updated 2026-12-28. The order is a proposal until the maintainer confirms it. States are defined in
[AGENTS.md](AGENTS.md). "Ready" means an agent or a builder can pick it now.

## Pick one

| ID | What | Repository | State | Pick it? |
|---|---|---|---|---|
| [RBP-001](requirements/RBP-001-modular-voice.md) | Voice: spoken alerts, voice recognition and audio recording, each on its own switch | rbvoice, roastbeef | in progress: code built in both, manual open | needs a `Covers:` tag in roastbeef, the manual and a bench test |
| [RBP-002](requirements/RBP-002-cockpit-audio-privacy.md) | Cockpit audio stays on the aircraft until the pilot selects the flight | rb-cloud-upload, roastbeef | planned | when confirmed |
| [RBP-003](requirements/RBP-003-vor-ident-audio.md) | Listen to the VOR's Morse identifier | rb-vor, roastbeef | planned | when confirmed |
| [RBP-004](requirements/RBP-004-emc-scan.md) | Find the interference your own avionics make, with an RTL-SDR | rb-emc-scanner | built | needs a bench test with a real receiver |
| [RBP-005](requirements/RBP-005-night-dimming.md) | Dim the RB-01 display at night with one key, alerts at full brightness | roastbeef | planned | parked, not now |
| [RBP-006](requirements/RBP-006-emc-live.md) | See interference live in a browser, over the local network | rb-emc-scanner | built | needs a bench test with a real receiver |
| [RBP-007](requirements/RBP-007-emc-listen.md) | Listen to AM and FM with the EMC scanner | rb-emc-scanner | planned | after RBP-006 has run on the bench |
| [RBP-008](requirements/RBP-008-remote-commands.md) | Set up RB-02, RB-04 and RB-11 from RB-01, and see their software version | rb-esp, rb-remote-sensor, roastbeef, rb-manuals | planned | **yes**: [fourteen packages](docs/rbp-008/README.md), most of them in parallel. Safety impact |
| [RBP-009](requirements/RBP-009-remote-command-speed-check.md) | Speed check: no risky remote command while the aircraft moves | roastbeef | planned | after RBP-008; the owner decides when |

## Safety points, ready to pick

From an outside review of the public code, December 2026. Each issue has its requirements, impacts, tests and a prompt for your
agent. All have a safety impact: start with a plan, and the owner approves the pull request by hand. The first is the most urgent.

| Issue | What | Product | State | Pick it? |
|---|---|---|---|---|
| [roastbeef #312](https://github.com/xiaprojects/roastbeef/issues/312) | An ICM-20948 or MPU-9250 that stops answering is reported, and the backup source takes over | RB-01 | drivers corrected in goflying, not yet used by RB-01 | **yes**. The owner tags goflying first |
| [rb-esp #158](https://github.com/xiaprojects/rb-esp/issues/158) | An IMU that stops answering in flight is shown as INOP | RB-02 | planned | **yes** |
| [rb-esp #159](https://github.com/xiaprojects/rb-esp/issues/159) | Attitude filter: no gyro sample lost when the correction is exactly zero | RB-02 | planned | **yes** |
| [rb-remote-sensor #2](https://github.com/xiaprojects/rb-remote-sensor/issues/2) | The same correction in the same filter | RB-11 | planned | **yes** |
| [roastbeef #313](https://github.com/xiaprojects/roastbeef/issues/313) | The displays get flight data that belongs together | RB-01 | planned | **yes** |
| [rb-esp #160](https://github.com/xiaprojects/rb-esp/issues/160) | One consistent snapshot of attitude and received data between tasks | RB-02 | planned | **yes**, best after rb-esp #158 |

The sensor quorum below does not replace these. RB-02 and RB-11 use the same attitude filter, so one fault can be in two of
three sources: each source has to be sound by itself first.

## Under way

| What | Repository | State |
|---|---|---|
| Sensor quorum: compare sources, isolate the wrong one | roastbeef (#246) | voter built, being connected |
| RB-11 remote sensor node | rb-remote-sensor | bench |
| Engine sensor node on ESP32-S3 | rb-ems-esp32 (#1 to #10) | built in part |
| Radar altimeter addon | rb-radar-altimeter | experimental |

## Needs flights more than code

Bank, overspeed, low-speed and selected-altitude callouts, glide help with the best field, flight
path marker, speed and altitude trends, terrain flight phases, attitude and barometer fail-over.
All are built and need flight reports. If you fly with RB-01, this is the most useful help you
can give.

## Next, not specified yet

- Fuel computer: fuel flow, endurance, range ring. Needs a flow sensor.
- Engine-out detection that opens the glide list by itself.
- Terrain alerts: status and manual inhibit on the screen.
- RB-02 safety assessment: for each page, what a wrong value and a lost value do. RB-01 has a
  [preliminary one](https://github.com/xiaprojects/roastbeef/blob/master/docs/certification/fha.md) to start from.
- Static analysis in GitHub Actions for the C firmware, and more of it for RB-01.
- Independent review: a second person who approves changes to attitude, air data, alerts and sensor decoding
  ([owners](docs/owners.md)). If you have that experience, say so in an issue.
- Releases that anybody can build again with the same result.
