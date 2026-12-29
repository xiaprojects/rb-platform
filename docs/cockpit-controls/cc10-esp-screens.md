# CC10: RB-12: the product and its screens

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): [step 2](../display-control/step2-rb12-default.md) has the screens of the RB-12. ALTITUDE and RADIO come later.

[All packages](README.md) · Repository `rb-esp` · Requirements RBP-013-10, -16 · Tags `Covers: RBP-013-nn` · Priority P1 · Size L · Safety impact: yes · Needs: CC9

## Goal
A firmware for the 2.8 inch touch display with three screens: DISPLAYS, ALTITUDE, RADIO.

## Where
| File | Change |
|---|---|
| `main/RB/BuildMachine-Template-RB-12-TOUCH-30hz-USB-2.8.h` | new: product line 12, `RB_ENABLE_CONTROLLER` |
| `main/RB/RB02_Defines.h` | the title, and what a controller leaves out |
| `main/RB/RB12_Screens.c`, `.h` | new |
| `main/RB/RB_Usb.c` | gives each line to `RB12_Link` |
| `main/RB/RB02_GUIHelpers.c` | field 19 of the hello, only for this product |
| `simulator/` | a tour of the three screens |

## Facts
- Take RB-09 as the model of a product that shows only what USB brings, **but do not switch on `RB_ENABLE_SLAVE_DEVICE`**: it prints back each line.
- DISPLAYS: choose the display; page before, page after; knob left, push, right; four panel buttons; the pages by name. ALTITUDE: the value, 100 ft each way, off. RADIO: active, standby, tune, swap.
- Three looks, the same everywhere: set (from RB-01), waiting, and `---`. Not by colour alone.
- Always visible: "no link", or "not allowed: see RB-01 settings".
- Buttons at least 12 mm wide, and not at the edge of the round glass. The swap button is apart from the tuning.
- Announce screen codes in the hello, field 11: `DSP`, `ALT`, `COM`.
- Show a mock-up from the simulator to the owner **before** you write the last screen.
- `RB_ENABLE_SETUP` stays for the light and the version. No sensor is started.

## Tests that must exist
- [ ] host test: the hello has 19 fields for this product and 18 for the others
- [ ] simulator: every screen with a link, not allowed, no link, no radio, eight displays, the longest names
- [ ] the other templates build, and `simulator/screenshots.py check` shows no change in them
- [ ] no code that shows attitude, altitude, speed or engine is in the image

## Documents
`README.md` product list, `DEVELOPMENT.md`.

## Not included
Other sizes of display. The knob: [CC11](cc11-esp-knob.md).
