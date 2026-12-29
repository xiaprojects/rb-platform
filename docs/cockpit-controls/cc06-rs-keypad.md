# CC6: a 4 by 4 keypad on RB-11

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): the four buttons of [step 1a](../display-control/step1a-rb11-knob.md) come first.

[All packages](README.md) · Repository `rb-remote-sensor` · Requirements RBP-012-32 · Tags RB11-HLR-CTL-060 · Priority P2 · Size S · Safety impact: yes · Needs: CC5

## Goal
The same node with a matrix keypad of 16 keys, sent as `B1` to `B16`.

## Where
| File | Change |
|---|---|
| `components/rs_core/src/rs_ctrl.c` | the matrix: rows and columns in, keys out |
| `main/BuildMachine-Template-RB-11-C3-CTRL-M44.h` | new: 8 pins, no knob |
| `test/host/test_ctrl.c` | the tests |

## Facts
- 8 pins: 0, 1, 3, 4 and 5, 6, 7, 10. One pin is left: a knob does not fit beside it on the C3.
- Without diodes, three keys together show a fourth that nobody pressed. So with three or more down, send nothing until all are up.
- Counted from top left, along the rows. RB-01 gives each key its function: digits have no meaning here.

## Tests that must exist
- [ ] each of the 16 keys
- [ ] two keys: both, in order
- [ ] three keys and the ghost: nothing, until all are up

## Documents
`docs/hardware.md`.

## Not included
Typing a frequency with digits: needs its own requirement.
