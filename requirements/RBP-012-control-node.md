# RBP-012: Knobs and keys that control RB-01 over USB

> **After [RBP-015](RBP-015-display-navigation.md).** Navigation of the displays is now there. What stays here: control of values with knobs, and the permission for each device.

State: draft · Repositories: `rb-remote-sensor`, `roastbeef` · Issue: to be opened · Owner: xiaprojects

## Problem
A knob for RB-01 today is a USB keyboard device on the computer of one display. It works that display only, its keys have fixed meanings, and
RB-01 does not know that it is there. A builder who wants a knob by the throttle and three keys on the panel has no way to say what each does.

## Requirements
The words and numbers used here are defined in [interfaces.md](../docs/cockpit-controls/interfaces.md).

- RBP-012-10: `rb-remote-sensor` shall have a control node that sends each step, push and hold of its knobs and keys as `$RBCMD,KEY`.
- RBP-012-12: `rb-remote-sensor` shall add up the steps of a fast turn, up to 20 in one line and 20 lines a second for each knob, and lose none while the host reads.
- RBP-012-14: `rb-remote-sensor` shall throw away a control line that it cannot send within 250 ms, and never send it later.
- RBP-012-16: `rb-remote-sensor` shall send no event for a contact that bounces for up to 5 ms, and none for a key or knob contact that is closed at power-on until it has been open.
- RBP-012-18: The control node shall send the hello every 10 s with field 19 set to `1`, and no attitude, air or engine data.
- RBP-012-20: `roastbeef` shall obey a `$RBCMD` from a device only after every check of the gate, and drop any other with no effect.
- RBP-012-22: `roastbeef` shall obey no device that the pilot has not allowed on RB-01, by its serial number, and shall keep the permission after a restart and an update.
- RBP-012-24: `roastbeef` shall do the function set for the control and event, on the display or displays set for the device, and nothing for one that is not set.
- RBP-012-26: `roastbeef` shall do a line with a count of n as n steps, within 200 ms.
- RBP-012-28: `roastbeef` shall never obey, from any input, a command name that it sends to devices, nor any `$RBCMD` from the network or Bluetooth.
- RBP-012-30: `roastbeef` shall show each control device in the settings, with its permission, its last event and the function of each control, and let the pilot change them.
- RBP-012-32: `rb-remote-sensor` shall read a keypad matrix of up to 4 by 4 keys, and send nothing when three or more keys are down at once.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes. A wrong or repeated step moves the altitude bug or swaps the radio while the pilot looks outside. Controls: not allowed until the pilot says so (-22), late lines thrown away (-14), nothing for unknown lines (-20). It cannot reach the autopilot, the electrical switches or the transmitter. If it fails the pilot uses the screen as before |
| Pilot | Real knobs and keys. A new section in the settings. No new alert |
| Shared data | `$RBDSP` field 19; `$RBCMD` in the other direction, with its own names; `KeyEvent` source `device`. An RB-01 of today drops the sentences. An RB-02 is never sent one |
| Privacy and security | Something new can command RB-01: a device on a USB port, once allowed. Serial numbers stay out of the flight log. Never from the network |
| Manuals | RB-11: wiring and installation. RB-01: settings |
| Certification records | `roastbeef`: `RB-HLR-CMD` requirements and one FHA row. `rb-remote-sensor`: requirements for the control node |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-012-10 | test | host test: each event of each control |
| RBP-012-12 | test | host test: 200 steps in one second, sum equal |
| RBP-012-14 | test | host test: host stopped for 1 s, then reading: nothing old arrives |
| RBP-012-16 | test | host test: recorded bounce; a contact closed at the start |
| RBP-012-18 | test | host test: a minute of output has only the two sentences and `$RBDIA` |
| RBP-012-20 | test | Go: each check failing alone |
| RBP-012-22 | test | Go: a new device, a permission after a restart, a settings file without the field |
| RBP-012-24 | test | Go: each function, one and two displays, a control without function |
| RBP-012-26 | test | Go: count 1, 20; time on a fake clock |
| RBP-012-28 | test | Go: each outbound name on each input; UDP, TCP, Bluetooth |
| RBP-012-30 | test | display test: list, permission, each function, last event |
| RBP-012-32 | test | host test: each key; two keys; three keys |

## Already there
| Where | What | State |
|---|---|---|
| `roastbeef/main/rbdsp.go`, `remotesensor.go` | reads the hello, and every line of each port | built |
| `roastbeef/main/keypad.go`, `services/servicekeypad.js` | the way from a key to a display | built |
| `rb-esp/main/RB/RB02_Knob.c` and the EC11 decoder it uses | decoding of a rotary encoder, with fast turns | built, in no released image |
| `rb-remote-sensor/main/app_ems.c` | how a second model is made in the same firmware | bench |

## Accepted when
**Built:** the tests pass in both repositories. **Bench:** a node with two knobs and three keys works two displays; cable pulled and back. **Flown:** a flight with it,
with no step that the pilot did not make.

## Not included
- Bluetooth or Wi-Fi knobs. A joystick on the control column, and push to talk.
- Autopilot and electrical switches: the owner decides first.
- Lamps on the keys.

## Open questions
1. **The permission is asked "on RB-01":** on its own screen only, or from a tablet too? Proposed: its own screen only, with the check of RBP-008-48.
   Until that check exists, `/setSettings` lets any Wi-Fi client change it.
2. **Function of the hold on `K1`:** next page is a proposal.
