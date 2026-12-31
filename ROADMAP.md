# Roadmap

Updated 2026-12-31. The order is a proposal until the maintainer confirms it. States are defined in
[AGENTS.md](AGENTS.md). "Ready" means an agent or a builder can pick it now.

**You want to help? [Open work for builders](docs/open-for-builders.md)** sorts it by what you need to start.

## Pick one

| ID | What | Repository | State | Pick it? |
|---|---|---|---|---|
| [RBP-001](requirements/RBP-001-modular-voice.md) | Voice: spoken alerts, voice recognition and audio recording, each on its own switch | rbvoice, roastbeef | in progress: code built in both, manual open | needs a `Covers:` tag in roastbeef, the manual and a bench test |
| [RBP-002](requirements/RBP-002-cockpit-audio-privacy.md) | Cockpit audio follows the upload switch of its flight | rb-cloud-upload | ready | **yes**: [#6](https://github.com/xiaprojects/rb-platform/issues/6). No hardware needed |
| [RBP-003](requirements/RBP-003-vor-ident-audio.md) | Listen to the VOR's Morse identifier | rb-vor, roastbeef | in progress: code built in both | needs a bench test with a real receiver |
| [RBP-004](requirements/RBP-004-emc-scan.md) | Find the interference your own avionics make, with an RTL-SDR | rb-emc-scanner | built | needs a bench test with a real receiver |
| [RBP-005](requirements/RBP-005-night-dimming.md) | Dim the RB-01 display at night with one key, alerts at full brightness | roastbeef | planned | parked, not now |
| [RBP-006](requirements/RBP-006-emc-live.md) | See interference live in a browser, over the local network | rb-emc-scanner | built | needs a bench test with a real receiver |
| [RBP-007](requirements/RBP-007-emc-listen.md) | Listen to AM and FM with the EMC scanner | rb-emc-scanner | planned | after RBP-006 has run on the bench |
| [RBP-008](requirements/RBP-008-remote-commands.md) | Set up RB-02, RB-04 and RB-11 from RB-01, and see their software version | rb-esp, rb-remote-sensor, roastbeef, rb-manuals | in progress: code built in all three, manual and bench test open | **yes**: [the bench test, WP12](docs/rbp-008/wp12-bench.md), with an RB-01, RB-02, RB-04 and RB-11, and [the manual, WP11](docs/rbp-008/wp11-manuals.md). Safety impact |
| [RBP-021](requirements/RBP-021-remote-commands-p2.md) | More remote commands for the RB-02 family: compass swing and corrections, air data, timers, GPS port | rb-esp, roastbeef, rb-manuals | planned | not now: a draft with questions for the owner. After the bench test of RBP-008. Safety impact |
| [RBP-009](requirements/RBP-009-remote-command-speed-check.md) | Speed check: no risky remote command while the aircraft moves | roastbeef | in progress: code built | needs the bench test, with RBP-008. Safety impact |
| [RBP-010](requirements/RBP-010-usb-firmware-update.md) | Update the firmware of the RB-02 family and RB-11 from RB-01, over USB: RB-01 finds the package that fits, the user installs it | roastbeef, rb-esp, rb-remote-sensor | in progress: code built in RB-01, seen with an RB-11 on a PC | **yes**: step 5, [the bench test](requirements/RBP-010-usb-firmware-update.md#plan) on a Raspberry Pi. Safety impact |
| [RBP-015](requirements/RBP-015-display-navigation.md) | A knob with buttons, then an RB-12, move the pages of a display | rb-remote-sensor, roastbeef, rb-esp | in progress: step 1 built in all three | **yes**: the bench test of [step 1](docs/display-control/README.md) with a real knob. Steps 2 and 3 after it. Safety impact |
| [RBP-016](requirements/RBP-016-rb12-autopilot-radio.md) | RB-12 stops the autopilot guidance, goes home, swaps the radio channels, and shows both | roastbeef, rb-esp | planned | [steps 4 and 5](docs/display-control/README.md), after RBP-015. Needs the owner's agreement before the code. Safety impact |
| [RBP-017](requirements/RBP-017-projected-paths.md) | 2D map and radar: projected paths of the own aircraft, curved in a turn, and of the traffic | roastbeef, rb-esp | in progress: steps 1 and 3 built | **yes**: step 2 ([roastbeef #391](https://github.com/xiaprojects/roastbeef/issues/391)), steps 4 and 5 ([rb-esp #182](https://github.com/xiaprojects/rb-esp/issues/182), [#183](https://github.com/xiaprojects/rb-esp/issues/183)). Safety impact |
| [RBP-018](requirements/RBP-018-signed-software.md) | Signed software and firmware: RB-01 checks its own packages and those of the RB-02 family and RB-11 before it installs them | rb-platform, roastbeef, rb-esp, rb-remote-sensor | planned | not now: a plan. The owner says when it starts. Safety impact |
| [RBP-019](requirements/RBP-019-traffic-collision-colours.md) | Radar and map: the traffic is checked for a collision, amber and red, with FLARM or TCAS times; the own symbol along the GPS track | roastbeef, rb-esp | planned | step 1 ([roastbeef #410](https://github.com/xiaprojects/roastbeef/issues/410)) and step 5 ([rb-esp #193](https://github.com/xiaprojects/rb-esp/issues/193)) **may start**, and step 2, a tool ([roastbeef #411](https://github.com/xiaprojects/roastbeef/issues/411)): say so on the issue. Safety impact |
| [RBP-020](requirements/RBP-020-packages-on-every-push.md) | Update packages made on every push: for RB-01 one `.sh` beside the DEB, which keeps the settings of the pilot | roastbeef, the addons | planned | steps 1 to 3 **may start** ([roastbeef #423](https://github.com/xiaprojects/roastbeef/issues/423) to #425): say so on the issue. Step 6 too, five small ones: [open work](docs/open-for-builders.md). Safety impact |
| [RBP-011](requirements/RBP-011-remote-displays.md) | Open pages and panels of another display from a tablet | roastbeef | ready | **yes**: two small packages, [roastbeef #440](https://github.com/xiaprojects/roastbeef/issues/440) and [#441](https://github.com/xiaprojects/roastbeef/issues/441). Safety impact |
| [RBP-012](requirements/RBP-012-control-node.md) | Real knobs and keys for RB-01, over USB | rb-remote-sensor, roastbeef | planned | when confirmed: [packages](docs/cockpit-controls/README.md). Safety impact |
| [RBP-013](requirements/RBP-013-rb12.md) | RB-12: a small display that controls RB-01 and shows its state | rb-esp, roastbeef | planned | when confirmed: [packages](docs/cockpit-controls/README.md). Safety impact |
| [RBP-014](requirements/RBP-014-phone-remote-rb02.md) | Control an RB-02 without touch from an Android or iOS phone, over Bluetooth | rb-esp, rb-avionics-remote-android, rb-avionics-remote-ios | ready | **yes**: first the measurement, [rb-esp #200](https://github.com/xiaprojects/rb-esp/issues/200). The apps with a pretend link: [Android #5](https://github.com/xiaprojects/rb-avionics-remote-android/issues/5), [iOS #1](https://github.com/xiaprojects/rb-avionics-remote-ios/issues/1). Safety impact |

## Safety points, built

From an outside review of the public code, December 2026. The code of all six is merged since
29 December. **They need a bench test**, so the issues stay open.

| Issue | What | Product | State |
|---|---|---|---|
| [roastbeef #312](https://github.com/xiaprojects/roastbeef/issues/312) | An ICM-20948 or MPU-9250 that stops answering is reported, and the backup source takes over | RB-01 | built |
| [rb-esp #158](https://github.com/xiaprojects/rb-esp/issues/158) | An IMU that stops answering in flight is shown as INOP | RB-02 | built |
| [rb-esp #159](https://github.com/xiaprojects/rb-esp/issues/159) | Attitude filter: no gyro sample lost when the correction is exactly zero | RB-02 | built |
| [rb-remote-sensor #2](https://github.com/xiaprojects/rb-remote-sensor/issues/2) | The same correction in the same filter | RB-11 | built |
| [roastbeef #313](https://github.com/xiaprojects/roastbeef/issues/313) | The displays get flight data that belongs together | RB-01 | built |
| [rb-esp #160](https://github.com/xiaprojects/rb-esp/issues/160) | One consistent snapshot of attitude and received data between tasks | RB-02 | built |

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
