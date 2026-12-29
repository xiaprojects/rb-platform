# RBP-016: RB-12 works the autopilot and the radio, and shows them

State: draft · Repositories: `roastbeef`, `rb-esp` · Issue: none yet · Owner: xiaprojects

## Problem
To stop the guidance, go home or swap the channels, the pilot must find the right page on a display that shows something else. These are the things needed quickly. An RB-12 near the hand can have them always ready.

## Requirements
The lines are in [interfaces.md](../docs/display-control/interfaces.md), parts G and H. These are steps 4 and 5 of [the five steps](../docs/display-control/README.md); [RBP-015](RBP-015-display-navigation.md) has the first three.

**Step 4, commands**

- RBP-016-10: `roastbeef` shall stop its autopilot guidance on `AP,STOP`, as its own stop button does.
- RBP-016-12: `roastbeef` shall on `AP,HOME` replace the route with one from the present position to the home waypoint and start the guidance.
- RBP-016-14: `roastbeef` shall refuse an autopilot command in each case of part G, change nothing and send the reason.
- RBP-016-20: `roastbeef` shall swap the active and standby channel of a radio only if the channel in the command is its standby channel at that moment.
- RBP-016-22: `roastbeef` shall switch the dual watch of a radio as `COMDUAL` says.
- RBP-016-24: `roastbeef` shall obey these commands only from the port of an RB-12, and only after the pilot has allowed it, with one switch for the autopilot and one for the radio, both off until then.
- RBP-016-26: `roastbeef` shall lose no sentence of a serial input because of a radio command.
- RBP-016-30: The RB-12 shall send `AP,HOME` only after the pilot has confirmed it with the name and distance of home on the screen.
- RBP-016-32: The RB-12 shall send a command of this requirement only while its status is not older than 3 s and says that it is allowed.
- RBP-016-34: The RB-12 shall show a new state only when the status reports it, else the reason of the refusal, or that there was no answer within 2 s.

**Step 5, status**

- RBP-016-40: `roastbeef` shall send the state of the autopilot and of the home waypoint every second, and within 500 ms of a change, only to the port of an RB-12.
- RBP-016-42: `roastbeef` shall send in the same way the active and standby channel, labels and dual watch of each radio.
- RBP-016-44: `roastbeef` shall leave a value empty when it is not valid at that moment.
- RBP-016-50: The RB-12 shall show the state of the autopilot, the waypoint, distance, true bearing and distance from the track.
- RBP-016-52: The RB-12 shall show the active and the standby channel of each radio.
- RBP-016-54: The RB-12 shall show a value as not available when it is empty or older than 3 s.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes, more than RBP-015. A wrong or unwanted command changes the guidance of a coupled autopilot, or the channel in use. Worst cases: HOME to the example airfield of a new installation, HOME that replaces the route by mistake, STOP that seems to work while an external navigator steers, an old value that looks valid. Controls: off until allowed (-24), refused in those cases (-14), HOME is confirmed (-30), SWAP names the channel (-20), only reported states are shown (-34, -54). If the RB-12 fails, everything stays as it is and the RB-01 pages work as before |
| Pilot | Two new screens on the RB-12, two new switches in the RB-01 settings |
| Shared data | New names of `$RBCMD` (`AP`, `COMSWAP`, `COMDUAL`) and `$RBSTA` (`AP`, `HOME`, `COM`), only between RB-01 and RB-12. They replace the radio lines planned in RBP-013 |
| Privacy and security | Nothing from the network is obeyed. The name of home and the channels go to the RB-12 on its cable only |
| Manuals | RB-12: both screens, and what STOP does not do. RB-01: the two switches, and setting the home waypoint |
| Certification records | `roastbeef`: `RB-HLR-CMD`, and the FHA: autopilot guidance is outside the first baseline (FHA-AP-1); a new way to start it must be written there |

The rules ask the owner's agreement before code that steers an autopilot is written. The owner asked for stop and go home on 2026-12-29. The code starts when this requirement is "ready".

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-016-10 | test | Go: the state and the outputs, compared with the REST stop |
| RBP-016-12 | test | Go: the route, compared with that of the browser |
| RBP-016-14 | test | Go: each reason alone, with a route loaded before |
| RBP-016-20 | test | Go: each driver; right, wrong and doubled channel |
| RBP-016-22 | test | Go: each driver, on and off |
| RBP-016-24 | test | Go: new settings; RB-11, no hello, UDP, TCP, HTTP |
| RBP-016-26 | test | Go: a slow pretend radio while another port sends 20 lines a second |
| RBP-016-30 | test | host test: no line without GO; simulator: the question |
| RBP-016-32 | test | host test: 2.9 s and 3.1 s; not allowed |
| RBP-016-34 | test | host test: reported, refused, silent |
| RBP-016-40 | test | Go: each state, period, change, no other port |
| RBP-016-42 | test | Go: 0, 1, 2 radios |
| RBP-016-44 | test | Go: GPS lost while guiding |
| RBP-016-50 | test | simulator: each state |
| RBP-016-52 | test | simulator: 0, 1, 2 radios |
| RBP-016-54 | test | host test and simulator: empty, 2.9 s and 3.1 s |

## Already there
| Where | What | State |
|---|---|---|
| `roastbeef/main/autopilot.go`, `autopilotudp.go` | the guidance, its stop, the external navigator | built |
| `roastbeef/web/RB-01/plates/js/autopilot.js` | HOME, in the browser only | built |
| `roastbeef/main/radio.go`, `radio_krt2.go` | channels and dual watch of three kinds of radio | built |

## Accepted when
**Built:** the tests of the step pass. **Bench:** a real radio, and the guidance read on a PC. **Flown:** a flight with the RB-12 and no command that the pilot did not give. HOME and STOP with a coupled autopilot: only after the owner has agreed to that flight.

## Not included
- Starting or continuing a route; heading, altitude or speed for the autopilot.
- Choosing a channel, volume, squelch; the altitude bug; the QNH: [RBP-013](RBP-013-rb12.md).
- The same commands from an RB-11 or for an RB-02.

## Open questions
1. **STOP without the switch?** Proposed: STOP needs the same permission as HOME.
2. **"Primary and secondary"** is read as the active and the standby channel of one radio. A second radio is shown too.
