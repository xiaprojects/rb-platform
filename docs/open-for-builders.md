# Open work for builders

State of 31 December 2026. **Yes: there is open work that a builder can do, with an own Claude session or without code.** This page sorts it by what
you need to start. The [roadmap](../ROADMAP.md) has all requirements; the issue has the details and wins over this page.

Size: S = an evening, M = some evenings, L = more. **Safety** = can change what the pilot sees, so the function owner approves it by hand.

## Before you start

1. Read the [tutorial](tutorial/README.md) and [CONTRIBUTING](../CONTRIBUTING.md).
2. **Write on the issue that you take it, and wait for the answer.** Somebody may have it already. After 30 days without news it is free again.
3. Many issues are open **although the code is merged**: they wait for a test on a real unit. See [already built](#already-built-do-not-build-it-again).
4. Give your agent the address of the issue: *"Read this issue and the AGENTS.md of the repository, then show me a plan. No code yet."*

## 1. No code needed, start today

The most useful help. The code exists, and nobody outside the project has tried it.

| What | You need | Where to report | Size |
|---|---|---|---|
| **Find the interference of your own avionics** with the EMC scanner. It has never run with a real receiver | an RTL-SDR stick, a PC or a Raspberry Pi | [rb-emc-scanner](https://github.com/xiaprojects/rb-emc-scanner/issues/1), RBP-004 and RBP-006 | S |
| **Remote commands from RB-01**, on the ground, step by step | RB-01, an RB-02 with compass, RB-04 or RB-11: also a part of them helps | [WP12](rbp-008/wp12-bench.md), [#7](https://github.com/xiaprojects/rb-platform/issues/7) | M |
| **Update of an RB-02 or RB-11 over USB** from the page of RB-01, on a Raspberry Pi. Seen until now with an RB-11 on a PC only | RB-01, RB-02 or RB-11, not in an aircraft that flies that day | [roastbeef #309](https://github.com/xiaprojects/roastbeef/issues/309), RBP-010 step 5 | S |
| **A knob that moves the pages** of a display | RB-11 with a knob, RB-01 or RB-02 | [#10](https://github.com/xiaprojects/rb-platform/issues/10), RBP-015 step 1 | M |
| **Listen to the Morse identifier of a VOR** | RB-01, an RTL-SDR stick, a VOR in range | an issue in [rb-vor](https://github.com/xiaprojects/rb-vor/issues), RBP-003 | S |
| **Flight reports**: callouts, glide help, trend vectors, paths of the traffic, backup of attitude and barometer | an aircraft with RB-01. A second person looks at the display | [how to report](tutorial/bench-and-flight.md) | – |
| **An installation video in English** for the RB-02 | an RB-02, a camera | [rb-esp #105](https://github.com/xiaprojects/rb-esp/issues/105) | S |

These functions are in the main branches, **not in a release**. Do not install them in an aircraft that you need tomorrow.
Never publish a registration, a name or a flight log with your report.

## 2. Code that may start now

The owner has said yes to the start. The pull request is still reviewed and approved by hand.

| What | Repository | Size | Safety | Issue |
|---|---|---|---|---|
| RBP-019 step 1: check each target for a collision, in the daemon. Off until it has been measured | roastbeef | M | yes | [#410](https://github.com/xiaprojects/roastbeef/issues/410) |
| RBP-019 step 5: the own aircraft on the GPS map points along the GPS track | rb-esp | S | yes | [#193](https://github.com/xiaprojects/rb-esp/issues/193) |
| RBP-020 step 1: an update script beside the DEB on every push, which keeps the settings of the pilot | roastbeef | M | yes | [#423](https://github.com/xiaprojects/roastbeef/issues/423) |
| RBP-020 step 2: an uploaded update is installed when the disk is protected. Needs a unit for the test | roastbeef | M | yes | [#424](https://github.com/xiaprojects/roastbeef/issues/424) |
| RBP-020 step 3: the OTA package on every push, from the DEB. After step 1 | roastbeef | S | yes | [#425](https://github.com/xiaprojects/roastbeef/issues/425) |

Look at the last comment of the issue: it can have a date.

## 3. Small and well described, approved to start

The owner agreed to all of these on 31 December 2026. Each issue says what you need, what you can do alone, what stays with the maintainer, and when it
is done. **Write on the issue that you take it. If nobody else has, start**: you need no other answer.

"Alone" means: from the first line to a pull request that can be reviewed, without waiting for the maintainer.

**Good for a first pull request:**

| What | Repository | Size | Safety | Alone? | Issue |
|---|---|---|---|---|---|
| A word for nine more pages (RBP-011, CC2) | roastbeef | S | yes, small | yes | [#441](https://github.com/xiaprojects/roastbeef/issues/441) |
| RBP-020 step 6: the OTA package on every push. **The template first** | rb-addons-template | S | low | yes | [#1](https://github.com/xiaprojects/rb-addons-template/issues/1) |
| The same, copied from the template | rb-radar-altimeter | S | low | yes | [#3](https://github.com/xiaprojects/rb-radar-altimeter/issues/3) |
| The same, three more, all alike | rb-vor, rb-sdr-radio, rb-ems-go | S each | low | yes | [#15](https://github.com/xiaprojects/rb-vor/issues/15), [#5](https://github.com/xiaprojects/rb-sdr-radio/issues/5), [#28](https://github.com/xiaprojects/rb-ems-go/issues/28) |
| A Heltec Wireless Tracker with SoftRF is recognised on USB | roastbeef | S | low | yes, with the tracker and a spare RB-01 or RB-03 | [#420](https://github.com/xiaprojects/roastbeef/issues/420) |
| Compass calibration: the text asks for a level circle first. **Text only** | rb-esp, rb-remote-sensor | S + S | yes, small | yes | [#5](https://github.com/xiaprojects/rb-platform/issues/5) |

**For somebody with some experience:**

| What | Repository | Size | Safety | Alone? | Issue |
|---|---|---|---|---|---|
| **RBP-002: cockpit audio follows the upload switch of its flight.** Today it is sent also for a flight that is switched off | rb-cloud-upload | M | none | yes | [#6](https://github.com/xiaprojects/rb-platform/issues/6) |
| RBP-014: does Bluetooth fit in an RB-02 without touch? A measurement, which decides if the function is built | rb-esp | M | yes | yes, with a 2.8 inch RB-02 board | [#200](https://github.com/xiaprojects/rb-esp/issues/200) |
| RBP-014: the Android and the iOS app control an RB-02, with `$RBCMD` over Bluetooth. Lines, state and screen first, with a pretend link | rb-avionics-remote-android, rb-avionics-remote-ios | L + L | yes | yes, no RB-02 needed. iOS needs a Mac | [Android #5](https://github.com/xiaprojects/rb-avionics-remote-android/issues/5), [iOS #1](https://github.com/xiaprojects/rb-avionics-remote-ios/issues/1) |
| Open and close the panels of another display (RBP-011, CC1) | roastbeef | S | yes, small | yes | [#440](https://github.com/xiaprojects/roastbeef/issues/440) |
| RBP-017 step 2: the own projected path on the 2D radar. The calculation exists | roastbeef | S | yes | yes | [#391](https://github.com/xiaprojects/roastbeef/issues/391) |
| RBP-019 step 2: a tool that measures false alarms of the collision check | roastbeef | M | none, a tool | yes. The maintainer runs it on real flights | [#411](https://github.com/xiaprojects/roastbeef/issues/411) |
| RBP-017 step 4: the own path on the GPS map of the RB-02. Best after [#193](https://github.com/xiaprojects/rb-esp/issues/193), same file | rb-esp | M | yes | yes, with the simulator | [#182](https://github.com/xiaprojects/rb-esp/issues/182) |
| RBP-017 step 5: the traffic on the GPS map | rb-esp | M | yes | **part A only**, after #182. The maintainer does part B in the closed module | [#183](https://github.com/xiaprojects/rb-esp/issues/183) |
| Correct a test of the Kalman filter. The cause is found: the test is wrong, the filter does not change | goflying | S | none, a test | yes | [#7](https://github.com/xiaprojects/goflying/issues/7) |
| 10 GPS positions per second for RB-02: the switch, `$RBCMD,GPSRATE` and the commands to the receiver. Measuring the real rate is built | rb-esp | M | yes | yes. The code needs no hardware; its bench test a u-blox, an RB-02 board and one more wire | [#176](https://github.com/xiaprojects/rb-esp/issues/176) |
| The same for RB-11. **Its first part is a test** of the gyro calibration at that rate | rb-remote-sensor | M | yes | yes, to a pull request, no hardware. It does not fly before the owner has seen the test | [#8](https://github.com/xiaprojects/rb-remote-sensor/issues/8) |

## 4. Bigger, waits for a decision of the owner

Do not build these yet. If you want one, say so on the issue or open one: interest helps to set the order.

| What | Waits for |
|---|---|
| RBP-012, RBP-013, RBP-016: real knobs and keys, and RB-12, a small control display | the test of the first knob (RBP-015) and the owner's yes. [Packages](cockpit-controls/README.md) |
| Apple Watch and Android watch, bundled with the phone apps of RBP-014. The plan is approved | the first version of the phone app. [Plan](cockpit-controls/watches.md) |
| The firmware refuses a compass calibration that the readings do not support | a comparison on the bench: [#5](https://github.com/xiaprojects/rb-platform/issues/5). The text is in section 3 |
| RBP-018 signed software, RBP-021 more remote commands | the bench tests of what is built |
| Fuel computer, engine-out detection | a requirement. Nobody has written one: a good way to start without code is to write it |

## 5. People we look for

- **A second reviewer** for attitude, air data, alerts and sensor decoding. Today one person approves everything ([owners](owners.md)).
- **Somebody with experience in safety assessment**, to read the hazard tables of RB-01 and RB-02.
- **Pilots who write down what went wrong.** A clear problem report is worth as much as code.

## Already built: do not build it again

These requirements and issues are still open, or were shown as planned, but the code is merged. They wait for the bench or a flight.

| What | Where |
|---|---|
| Six safety points of the outside review | roastbeef #312, #313; rb-esp #158, #159, #160; rb-remote-sensor #2 |
| The bug hunt of December | roastbeef #266 to #295 |
| Speed check before a remote command, RBP-009 | roastbeef #433 |
| Own path on the map, and paths of the traffic, RBP-017 steps 1 and 3 | roastbeef #390, #392 |
| V-speeds on the speed displays | roastbeef #324 |
| EFIS heading only while it agrees with the GPS; traffic without a direction | roastbeef #407, #404 |
| RB-02: altitude and gyro heading show INOP when the sensor stops | rb-esp #187, #185 |
| RB-02 tells RB-01 how a compass calibration ended | rb-esp #198 |
| Packages and tutorial of the EMC scanner | rb-emc-scanner #3, #4 |

Taken: the terrain grid that is read differently in two places, [roastbeef #239](https://github.com/xiaprojects/roastbeef/issues/239), by the builder who found it.
