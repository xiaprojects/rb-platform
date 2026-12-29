# RBP-015: Knob, buttons and RB-12 move the pages of a display

State: draft · Repositories: `rb-remote-sensor`, `roastbeef`, `rb-esp` · Issue: #10 (step 1) · Owner: xiaprojects

## Problem
To change the page of a display the pilot must touch that display. It can be out of reach, or have no touch: an RB-02 without touch has no input at all. A cheap knob with
four buttons, or a small touch display near the hand, solves both.

## Requirements
The lines are in [interfaces.md](../docs/display-control/interfaces.md), the order of work in [the five steps](../docs/display-control/README.md): the first three are here, steps 4 and 5 in [RBP-016](RBP-016-rb12-autopilot-radio.md).

**Step 1, knob and buttons**

- RBP-015-10: `rb-remote-sensor` shall have a node with one rotary knob and four buttons that sends one `$RBCMD,NAV` with an empty display name for each step, push and button press, within 50 ms.
- RBP-015-12: `rb-remote-sensor` shall send no line for a contact that bounces for up to 5 ms, nor for one closed at power-on until it has been open.
- RBP-015-14: `rb-remote-sensor` shall throw away a press that the receiver has not read within 250 ms.
- RBP-015-20: `roastbeef` shall do a `NAV` with an empty name on each display that is set as the default, within 200 ms, and on no other.
- RBP-015-22: `roastbeef` shall let the pilot set in the settings of each display whether it is the default, off until then, and keep it after a restart.
- RBP-015-24: `roastbeef` shall drop every line of part E of the interfaces.
- RBP-015-26: `roastbeef` shall read a knob that is in its settings as long as it is plugged in, also when it is silent, and shall never take it as a GPS or a sensor, nor raise a sensor alert for it.
- RBP-015-30: `rb-esp` shall do a `NAV` with an empty name, on USB and on the GPS port, as the same tap would, also in an image without touch.
- RBP-015-32: `rb-esp` shall let the knob answer a question on the screen: `UP` and `DOWN` choose, starting at CANCEL, `PUSH` answers, any other key cancels.
- RBP-015-34: `rb-esp` shall lose no GPS sentence because of `NAV` lines on the same port.
- RBP-015-36: `rb-esp` shall, in an image for it, be the USB host of an RB-11 or RB-12 on its OTG port, and take up its lines within 3 s of plugging it in, at any time.

**Step 2, RB-12 to the default display**

- RBP-015-40: `rb-esp` shall have a product RB-12 whose touch screen sends `NAV` and `SHOW` with an empty display name, one line for each tap.
- RBP-015-42: The RB-12 shall say that a command was sent, never that it worked, as long as no `$RBSTA` tells it.
- RBP-015-44: The RB-12 shall never send a command again by itself, nor one that waited.
- RBP-015-50: `roastbeef` shall open the page of a `SHOW` with an empty name on each default display.
- RBP-015-52: `rb-esp` shall open the screen of a `SHOW` with an empty name, and change nothing and say so when the image does not have it.

**Step 3, RB-12 knows the displays**

- RBP-015-60: `roastbeef` shall send `$RBSTA,DSP` every 2 s, and within 500 ms of a change, only to the port of an RB-12.
- RBP-015-62: `roastbeef` shall not list a display that has been silent for 25 s.
- RBP-015-64: `roastbeef` shall do a `NAV` or `SHOW` with a name on every display with that name, and on no other.
- RBP-015-70: The RB-12 shall let the pilot choose the target from the list, or the default, and send its name with every command.
- RBP-015-72: The RB-12 shall send nothing to a chosen display that left the list or while the list is not known, shall say so, and shall not choose another by itself.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes. The page of a flight display can change when nobody wants it, and on an RB-02 the knob does what a tap does: **on the altimeter and attitude screens `UP` and `DOWN` change the QNH**. Controls: nothing works until the pilot sets a default display on RB-01 (-20, -22), old presses are thrown away (-14, -24), questions start at CANCEL (-32), nothing is repeated (-44). If the knob fails, the display stays as it is |
| Pilot | A new optional knob and a new optional display. In the RB-01 settings one new switch, and a list where the knob is added once |
| Shared data | Two new names of `$RBCMD`, towards RB-01 and RB-02, and a new sentence `$RBSTA`. A receiver of today drops all of them. The display heartbeat gets one field |
| Privacy and security | A device on a serial port can change a page. Nothing from the network is obeyed. The names of the displays go to the RB-12 on its cable only |
| Manuals | RB-11: a knob node. RB-01: the setting. RB-02: what each key does. A new RB-12 manual |
| Certification records | `roastbeef`: `RB-HLR-DSP`. `rb-remote-sensor`: `RB11-HLR-CTL`, new. `rb-esp`: none kept today |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-015-10 | test | host test: each contact, compared with the lines of the interfaces |
| RBP-015-12 | test | host test: recorded bounce; closed at the start |
| RBP-015-14 | test | host test with a pretend port that stops for 1 s. The USB driver itself: bench |
| RBP-015-20 | test | Go: none, one, two defaults; one silent for 25 s |
| RBP-015-22 | test | display test: the setting, a reload, two displays |
| RBP-015-24 | test | Go: each reason alone; UDP, TCP, Bluetooth |
| RBP-015-26 | test | Go: a pretend port silent for 60 s; the GPS search with only a knob; the alerts |
| RBP-015-30 | test | host test: each key and image kind; simulator: the screens |
| RBP-015-32 | test | simulator: each of the four questions |
| RBP-015-34 | test | host test: both mixed, cut at every byte |
| RBP-015-36 | bench | USB host needs two real boards; its lines go through the parser tested in -30 |
| RBP-015-40 | test | host test: the line of each button; simulator: each screen |
| RBP-015-42 | test | simulator: after each button |
| RBP-015-44 | test | host test: port not read for 1 s |
| RBP-015-50 | test | Go: each screen; display test: each page, three shapes |
| RBP-015-52 | test | host test: each code on a full and on a one-instrument image |
| RBP-015-60 | test | Go: period, change, no other port, no network client |
| RBP-015-62 | test | Go: 24.9 s and 25.1 s |
| RBP-015-64 | test | Go: one, two with the same name, none, a name with an accent and a comma |
| RBP-015-70 | test | host test: the lines; simulator: 0, 1, 8 displays |
| RBP-015-72 | test | host test: it leaves; 4.9 s and 5.1 s without a line |

## Already there
| Where | What | State |
|---|---|---|
| `roastbeef/main/displays.go`, `keypad.go`, `services/servicekeypad.js` | the list of displays, and the way from a key to one display | built |
| `roastbeef/main/remotesensor.go` `handleSerialLine()` | every checked line of every serial input | built |
| `rb-esp/main/RB/RB02_Knob.c` | a tap without a finger | built, in no released image |
| [Wiring diagram](https://github.com/xiaprojects/rb-esp/wiki/Wiring-Diagram) of the RB-02, 2.8 inch | a USB socket on a 5 V and GND rail, for an RB-11 or RB-12 | published |
| `rb-remote-sensor/main/app_ems.c` | how a second model is made in the same firmware | bench |

## Accepted when
**Built:** the tests of the step pass. **Bench:** the bench table of the step. **Flown:** a flight with the knob, with no page change that the pilot did not make.

## Not included
- Autopilot and radio: [RBP-016](RBP-016-rb12-autopilot-radio.md). Altitude bug, tuning and QNH on RB-01: [RBP-012](RBP-012-control-node.md) and [RBP-013](RBP-013-rb12.md), later.
- Panels and bars. Long press. Bluetooth.
- Electrical switches, push to talk.

## Decisions
By the owner, 2026-12-29:

1. **The keys on RB-01** are those of the USB knob of today, with the meaning of the JavaScript mapping (`keypad.json`). An RB-02 has its own table.
2. **`UP` and `DOWN` on the altimeter of an RB-02 change the QNH**, as the tap does.
3. **Two default displays at the same time** are allowed, and both move. The owner has another way in mind to choose the default later.
