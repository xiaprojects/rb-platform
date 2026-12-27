# WP13: RB-04 engine bars with limits that can be set

[All packages](README.md) · Repository `rb-esp` · Requirement RBP-008-39 · Size M · Needs nothing

**Before you start, ask the owner** in the issue whether the open work on `RB04_EMS.c` and `RB02_Config.h` (a lost probe shows "---") is published: this
package changes the same function.

## Goal
Today the limits of the CHT and EGT bars are `#define`s in Fahrenheit that belong to no engine. After this package they are data: checked, stored, and
used at once. Nothing can set them yet from outside: [WP4](wp04-esp-commands.md) connects the command. An RB-04 where nothing was set looks
as before: the same colours, and heights within one pixel.

## Where
| File | Change |
|---|---|
| `main/RB/RB04_EmsBand.h`, `.c` | new, pure: the check, the band, the default. Frozen in [interfaces.md](interfaces.md#the-engine-colours-wp13-makes-the-first-part-wp14-the-numbers-wp4-uses-them) |
| `main/RB/RB04_EMS.c` | the bars use it; `RB04_EMS_SetScale()` |
| `main/RB/RB04_EMS_Setup.c` | store and read, beside `nvsStoreEMS()` |
| `main/CMakeLists.txt`, `test/host/CMakeLists.txt`, `test/host/test_ems_band.c`, `.github/workflows/host-tests.yml` | the new source and its suite |

`RB04_EmsScale_Valid()` is shared with [WP3](wp03-esp-parser.md): who is first adds it.

## Facts
- The meaning of the values, the limits, the defaults and the examples: [EMSBAR](../remote-commands.md#the-engine-colour-bars-emsbar).
- **Compare in Celsius.** The data comes in whole Celsius and is turned into Fahrenheit before it is compared. The defaults in the reference are chosen so that
  every whole Celsius value gets the colour it has today. Prove it with a test, before you remove the old code.
- **The colour can be late today.** `RB04_EMS_Tick()` does not draw again for a change under 4 °F. A bar drawn just below red stays yellow just above it.
  With real engine limits that is wrong: draw again when the **band** changes, whatever the size of the change.
- `thresholdGreen` does nothing today: its black is overwritten by green in the next `if`. White takes its place, but only when `green` is above the
  bottom of the scale. The default has it at the bottom, so nothing is white.
- `minF`, `maxF`, the fill, the white line of the maximum and the scale numbers must all use the same scale. The numbers are drawn once, in
  `RB04_EMS_CreateScreen()`: keep pointers to them and write them again, in the same tick. **Old numbers beside new bars are a wrong reading.**
- Make the four numbers from the scale in the unit shown. The Celsius ones are rounded down to tens today: with the default scale they may stay so,
  with a set one they must be right.
- The maximum line keeps its temperature and moves to its place on the new scale.
- Store both kinds separately, in the namespace `storage`, only when changed. Read at the start through `RB04_EmsScale_Valid()`: missing or not valid, the default.
- The code of the 1.7 and 2.1 inch round displays uses the same function.

## Tests that must exist
- [ ] **never set:** for each whole temperature from -50 to 1100, both kinds, the same colour as the old code
- [ ] each limit of each example: one below, at, one above
- [ ] valid: each rule on both sides; green at the bottom; yellow and red at the top; -1; 32767
- [ ] from 1 degree under red to 1 over it: the colour changes at once
- [ ] a new scale: numbers, height, colour and maximum line change in the same tick
- [ ] Fahrenheit shown: same colours, right numbers
- [ ] a lost probe still shows "---", before and after a new scale
- [ ] stored and read back; a stored value that is not valid gives the default; the store fails: the old scale stays, and false comes back
- [ ] CHT set, EGT not touched

Compile one RB-04 of each display size.

## Documents
`test/host/README.md`. The manual is [WP11](wp11-manuals.md).

## Not included
- Colours for oil, RPM, manifold pressure or voltage: [WP14](wp14-rb04-numbers.md). Make the drawing easy to reuse, nothing more. An alert. A page on the display to change the limits.
- A command that reads the limits back: an RB-04 confirms the line it got, and that is all.
- A list of engines inside the firmware: a limit belongs to an engine and its serial number, and manuals change.
