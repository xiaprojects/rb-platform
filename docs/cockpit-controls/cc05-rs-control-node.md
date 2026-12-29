# CC5: RB-11 with knobs and keys

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): [step 1a](../display-control/step1a-rb11-knob.md) replaces this.

[All packages](README.md) · Repository `rb-remote-sensor` · Requirements RBP-012-10, -12, -14, -16, -18 · Tags RB11-HLR-CTL-010 to -050 · Priority P1 · Size M · Safety impact: yes · Needs: Nothing

## Goal
A small ESP32-C3 board with two rotary knobs and three keys. On USB it says hello and what the hand did.

## Where
| File | Change |
|---|---|
| `components/rs_core/include/rs_ctrl.h`, `src/rs_ctrl.c` | new, no ESP-IDF header: contacts and time in, lines out |
| `components/rs_core/src/rs_sentence.c` | field 19 of the hello, only for this model |
| `components/rs_platform/src/rs_gpio.c` | new: reads the pins |
| `main/app_ctrl.c`, `main/BuildMachine-Template-RB-11-C3-CTRL-K2B3.h` | new: the model, made like `app_ems.c` |
| `test/host/test_ctrl.c` | the tests |

## Facts
- Pins, a proposal: knob 1 A, B, push on 0, 1, 3; knob 2 on 4, 5, 6; keys on 7, 10, 20. **Not 2, 8, 9**: held low by a finger at power-on they stop the start. 18, 19 are USB, 21 carries start-up text.
- Contacts close to ground, with the pull-ups of the chip and 10 kOhm outside for a long wire.
- Read both contacts of a knob and accept only legal steps: then a bounce adds one and takes it away again. Count a step at the rest position of the knob.
- The pins must be read about every millisecond, not in the 50 ms loop: a timer or an interrupt fills a small queue, the loop decides.
- `rs_usb_send()` throws away what waits when the host does not read. Give a control line its time, and drop it after 250 ms, also when the port opens again.
- The EC11 decoder in `rb-esp` can be a model. Record the source in `docs/reuse-map.md`.
- The node has no settings: groups `0`. It drops every `$RBCMD` it receives.

## Tests that must exist
- [ ] each event of each control, compared with [interfaces, G](interfaces.md#g-lines-to-test-with)
- [ ] 200 steps in one second, both ways: the sum is right, no more than 20 lines
- [ ] 5 ms of bounce: one step, one push
- [ ] 499 ms is a push, 500 ms a hold, and no push after it
- [ ] closed at power-on: silence until open
- [ ] the host stops for 1 s: nothing older than 250 ms comes later
- [ ] the hello has field 19; the other models have 18 fields, as before

## Documents
`docs/hardware.md` (pins, wiring), `docs/protocol.md`, `docs/installation.md`, `docs/PLAN.md`.

## Not included
The keypad: [CC6](cc06-rs-keypad.md). A printed case: an issue in `rb-cases`.
