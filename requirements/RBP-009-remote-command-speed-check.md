# RBP-009: Speed check for remote commands

State: draft · Repository: `roastbeef` · Issue: none yet · Owner: xiaprojects

## Problem
With [RBP-008](RBP-008-remote-commands.md) RB-01 sends any command at any time, on purpose: the work is in the hangar and
must be easy to test. In flight, the same command can change the horizon or the heading of every display.

## Requirements
- RBP-009-10: While the aircraft moves, `roastbeef` shall refuse a command that corrects data, starts a procedure, changes a
  link or clears a device, and every free text line, and shall say why.
- RBP-009-20: While the aircraft moves, `roastbeef` shall still send the display commands, the altimeter setting, the reading
  commands, `ATTRATE`, and the compass procedures that need flight: `MAGCAL` with `START`, `ACCEPT` or `CANCEL`, and `MAGALIGN`.
- RBP-009-30: `roastbeef` shall take the aircraft as moving with the rule it already has for its own calibrations: ground speed
  over 5 kt, airspeed over 30 kt, or a GPS fix lost while moving.
- RBP-009-40: In a hangar with no GPS fix and no airspeed, `roastbeef` shall refuse nothing for this reason.
- RBP-009-50: `roastbeef` shall check again just before it writes the line, not only when the page opens.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes: it removes a hazard that RBP-008 accepts. If the rule is wrong it either blocks a command on the ground or lets one pass in flight |
| Pilot | Some buttons are grey while moving, with the reason |
| Shared data | None: `POST /rbcmd` gets one more reason for a refusal |
| Privacy and security | None |
| Manuals | RB-01 (settings) |
| Certification records | `roastbeef`: replaces the requirement made from RBP-008-46, and changes the FHA row of RBP-008 |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-009-10 | test | Go: each class, moving and not |
| RBP-009-20 | test | Go: each listed command while moving |
| RBP-009-30 | test | Go: each of the three conditions alone |
| RBP-009-40 | test | Go: no fix since start, no pitot |
| RBP-009-50 | test | Go: the aircraft starts to move between the confirmation and the write |

## Already there
`notOnGround()` in `roastbeef/main/ahrstrim.go`. `rbcmdGate()` from RBP-008 is the one place to call it.

## Accepted when
**Built:** the tests above pass. **Bench:** nothing is refused in the hangar without GPS; with a simulated speed the risky commands
are. **Flown:** one flight where a refused command is tried.

## Not included
The same check inside the devices: an RB-02 without GPS cannot know.

## Open questions
1. **When?** Proposed: before the first release with RBP-008 that is used in flight, not only on the bench.
2. A free text line in flight: refused, as written here, or allowed with a second confirmation?
