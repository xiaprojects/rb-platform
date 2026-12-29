# CC11: RB-12 with a knob

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): an RB-12 with a knob comes after them.

[All packages](README.md) · Repository `rb-esp` · Requirements RBP-013-40 · Tags `Covers: RBP-013-40` · Priority P2 · Size M · Safety impact: yes · Needs: CC10, and **the owner chooses the board**

## Goal
Everything on the RB-12 can be done with one rotary knob: turn, push, hold.

## Where
| File | Change |
|---|---|
| `main/RB/RB12_Knob.c`, `.h` | new: from knob events to what is selected and what changes |
| the driver of the board that is chosen | |

## Facts
- `RB02_Knob.c` and the EC11 decoder it uses exist, on an I2C chip whose interrupt is on GPIO 19. **On the ESP32-S3 that pin is USB**, and RB-12 needs USB. Read the chip on a timer instead, or choose another board.
- Two ways: the existing display with that I2C chip, or a board that has the knob in its frame. The second needs a new display driver and a 360 pixel layout.
- Turn: next field. Push: change it, push again: done. Hold: next screen. After 10 s without a touch: back, and nothing is changed.
- The swap needs two pushes.

## Tests that must exist
- [ ] with knob events only, every function of CC10
- [ ] 10 s without an event: the change is given up
- [ ] a fast turn over the end of the channels

## Documents
`docs/` of the chosen board.

## Not included
Two knobs on one RB-12.
