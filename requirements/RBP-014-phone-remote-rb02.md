# RBP-014: Control an RB-02 without touch from a phone, over Bluetooth

State: ready · Repositories: `rb-esp`, `rb-avionics-remote-android`, `rb-avionics-remote-ios` · Issues: rb-esp#200, rb-avionics-remote-android#5, rb-avionics-remote-ios#1 · Owner: xiaprojects

## Problem
An RB-02 without touch has no input at all: no page change, no QNH, no settings, no compass calibration. RBP-008 helps where an RB-01 is on the
USB cable. Many of these units fly alone, and their pilot has a phone or a tablet in the cockpit. Our Android and iOS apps only show the web page of an RB-01 today, and
need its Wi-Fi.

## Requirements
The service, the pairing and the lines are in [interfaces.md, H](../docs/cockpit-controls/interfaces.md#h-phone-to-rb-02-over-bluetooth-le).

- RBP-014-10: `rb-esp` shall offer, in the Bluetooth images of the RB-02 without touch, the service of the interfaces to one phone at a time.
- RBP-014-12: `rb-esp` shall accept a command and send a state only over a link with an authenticated pairing.
- RBP-014-14: `rb-esp` shall let a new phone pair only in the first 120 s after power-on, and stop after three wrong tries until the next power-on.
- RBP-014-16: `rb-esp` shall show the pairing digits for at most 30 s and never over the horizon or a number of the instrument.
- RBP-014-18: `rb-esp` shall obey a command from the phone with the same parser, checks and functions as one from USB, and refuse the five that the interfaces exclude.
- RBP-014-20: `rb-esp` shall send the answer to a command only to the origin of that command.
- RBP-014-22: `rb-esp` shall send its state on connection, within 200 ms of a change and every 2 s.
- RBP-014-24: `rb-esp` shall keep attitude, altitude and speed working at the same rate with a phone connected, disconnecting or sending rubbish.
- RBP-014-30: `rb-avionics-remote-android` shall find, pair with and control an RB-02 without any RB-01.
- RBP-014-32: `rb-avionics-remote-android` shall offer only the commands of the groups and protocol version in the hello.
- RBP-014-34: `rb-avionics-remote-android` shall show a value as set only when the RB-02 reports it, and as not available 5 s after the last state or at a disconnection.
- RBP-014-36: `rb-avionics-remote-android` shall ask before every command marked "Confirm" in the command table.
- RBP-014-38: `rb-avionics-remote-android` shall never send a command again by itself, nor one that waited for a connection.
- RBP-014-50: `rb-avionics-remote-ios` shall find, pair with and control an RB-02 without any RB-01.
- RBP-014-52: `rb-avionics-remote-ios` shall offer only the commands of the groups and protocol version in the hello.
- RBP-014-54: `rb-avionics-remote-ios` shall show a value as set only when the RB-02 reports it, and as not available 5 s after the last state or at a disconnection.
- RBP-014-56: `rb-avionics-remote-ios` shall ask before every command marked "Confirm" in the command table.
- RBP-014-58: `rb-avionics-remote-ios` shall never send a command again by itself, nor one that waited for a connection.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes. A phone can change the QNH, the page, the mounting correction or the compass calibration of a flight instrument, by mistake or by somebody else's hand. Controls: pairing with digits that only somebody in front of the instrument can read (-12, -14), the checks inside the device (-18), a question before each correction (-36, -56), nothing sent again (-38, -58). The radio must not slow the attitude (-24). If the phone fails, the RB-02 goes on as it is; after a power cycle the light is full again |
| Pilot | An RB-02 without touch can be set up and used. For the first 120 s a band with digits can appear at the lower edge, only when a phone asks |
| Shared data | The `$RBCMD` of RBP-008 gets a second way in, and `$RBSTA` a second writer. **It changes a published rule**: until now Bluetooth never carried a command to a device. USB and RB-01 are unchanged |
| Privacy and security | Something new can command the instrument by radio. The unit can be seen by any phone near it, with 4 characters of its serial number. No position and no flight data is sent. The apps send nothing to the internet for this |
| Manuals | RB-02: pairing and use. Both apps: store text, and why they ask for Bluetooth |
| Certification records | None in these repositories. The hazard assessment of the RB-02 on the roadmap must include it |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-014-10 | bench | the radio needs a board and two phones; the state logic behind it is host tested in -14 and -16 |
| RBP-014-12 | bench | the check is in the Bluetooth stack: tried with a phone that is not paired and one that skips the digits |
| RBP-014-14 | test | host test of the rule, with time as a value: 119 s, 121 s, third and fourth try |
| RBP-014-16 | test | simulator: each image with the band; host test of the time |
| RBP-014-18 | test | host test: each P1 command from both origins, and each excluded one |
| RBP-014-20 | test | host test: commands from both origins, mixed |
| RBP-014-22 | test | host test: each line, a change from USB, a value not known |
| RBP-014-24 | bench | needs the real processor and radio: loop time and frame rate, before and after |
| RBP-014-30 | test | unit test of the states with a pretend link; the radio itself on the bench |
| RBP-014-32 | test | unit test: hello with each group missing, older, unreadable |
| RBP-014-34 | test | unit test: confirmed, late, never, 4.9 s and 5.1 s |
| RBP-014-36 | test | unit test: each row of the table |
| RBP-014-38 | test | unit test: link lost between the push and the write |
| RBP-014-50 | test | as -30 |
| RBP-014-52 | test | as -32 |
| RBP-014-54 | test | as -34 |
| RBP-014-56 | test | as -36 |
| RBP-014-58 | test | as -38 |

## Already there
| Where | What | State |
|---|---|---|
| RBP-008 [WP3](../docs/rbp-008/wp03-esp-parser.md), [WP4](../docs/rbp-008/wp04-esp-commands.md) | the parser, the queue and every P1 command in the RB-02 | planned. **This requirement needs them first** |
| `rb-esp` Bluetooth of RB-05 and RB-07 | receives traffic, in the other role, from closed sources | released. Not used here, not changed |
| `rb-avionics-remote-android`, `-ios` | splash, settings, full screen page of an RB-01. No Bluetooth | released |
| `rb-esp` #26 | a wish for a Bluetooth data bus between sensors | open. Not this; do not mix them |

## Accepted when
**Built:** the tests pass in the three repositories. **Bench:** an Android phone and an iPhone each pair, change every page and value, and calibrate a compass; a phone that is not paired gets nothing;
rate of the instrument unchanged. **Flown:** a flight with a phone connected, with no loss of attitude, compass or radio reception.

## Not included
- RB-02 with touch, RB-04, RB-05, RB-07, RB-09: later, one image at a time. RB-05 and RB-07 already use the radio in the other role.
- Flight data on the phone, and firmware update over Bluetooth.
- RB-01 over Bluetooth: the apps control its displays over Wi-Fi, [way A](../docs/cockpit-controls/README.md).
- A watch: [plan of its own](../docs/cockpit-controls/watches.md), bundled with the two apps, after them.
- A web page instead of an app: the browser of the iPhone has no Bluetooth for web pages.

## Decided by the owner, 2026-12-31
1. After a restart in flight the 120 s of pairing begin again: accepted, because of the digits.
2. Bluetooth comes in a separate image.
3. The app can always operate, also in flight. A limit by speed is technical debt, for later: [#31](https://github.com/xiaprojects/rb-platform/issues/31).
4. The protocol over Bluetooth is `$RBCMD`, the same lines as over USB, read by the same parser (-18). Nothing is invented for the phone.
5. May start: the measurement ([rb-esp #200](https://github.com/xiaprojects/rb-esp/issues/200)), which can stop the plan, and the two apps with a pretend link ([Android #5](https://github.com/xiaprojects/rb-avionics-remote-android/issues/5), [iOS #1](https://github.com/xiaprojects/rb-avionics-remote-ios/issues/1)).
