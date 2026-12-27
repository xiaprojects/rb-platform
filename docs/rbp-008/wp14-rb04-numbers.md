# WP14: colours for oil, RPM, manifold pressure and voltage

[All packages](README.md) · Repository `rb-esp` · Requirement RBP-008-35 · Size M · Needs WP4, WP13 and WP15

**Not a package for builders.** The owner makes it directly in `rb-esp`, together with the choice of what is displayed. This page says what the rest of the plan expects
from it.

## Goal
The engine numbers of an RB-04 get the colours of [EMSNUM](../remote-commands.md#the-engine-numbers-emsnum). All the rest is prepared by the other packages: the
line, its limits, the band function, and RB-01, which offers the command as soon as the display announces the group. **This package switches it on.**

## The choice of the gauges
The pilot will choose what is displayed by pressing the N or S zone of the screen. So oil pressure and voltage, received today and not shown, need no fixed place.

- `RB04_EMS_Touch_N()` and `RB04_EMS_Touch_S()` in `RB04_EMS.c` exist, are called, and are empty: the place for it.
- Limits belong to the **gauge**, not to the place on the screen. Another gauge in the same place gets its own colour in the same tick, never one drawn with the
  limits of the gauge before.
- `EMSNUM` stores the limits of a gauge that is not selected.
- The label changes together with the number. Two gauges in °C look alike.
- A unit without touch chooses with the **knob**, once the knob is integrated (owner, 2026-12-26). Until then it shows the gauges of today. No command for it.

**Technical debt, accepted by the owner on 2026-12-26:** a gauge that is not selected can go red and the display does not say so. The pilot sees it only after
selecting it. The manual must say this. Possible later: the name of that gauge in red.

## Where
| File | Change |
|---|---|
| `main/RB/RB04_EMS.c` | the colour of each number; `RB04_EMS_SetLimits()` |
| `main/RB/RB04_EMS_Setup.c` | store and read five sets of limits |
| the function of WP4 that builds the groups | GAUGES (`4000`) for a build with `RB_ENABLE_EMS` |
| `RB_Cmd_Apply()` of WP4 | `EMSNUM`: confirm, apply, or say `not shown` or `not stored` |

## Facts
- `RB04_EmsLimits_Band()` exists. Do not write a second comparison.
- **White is the safe colour.** No limits, no reading ("---"), or no engine sentence for a while: white. The display counts that already:
  `lastEmsData.obsoleteData`, over 30 the warning appears. A green number from a source that stopped is worse than no colour.
- `RB04_EMS_SetNumber()` draws only when the value changes. The colour must also change when the limits change, when the data stops, and when it comes back.
- The oil temperature is compared in Celsius, also when Fahrenheit is shown.
- `$RBEMS` gives whole numbers, only the voltage has tenths. Oil pressure and manifold pressure are 8 bits: over 255 they do not fit.
- Yellow and red numbers must be readable on black in sunlight: same colours as the bars.

## Tests that must exist
- [ ] never set: every number white, as before
- [ ] each example line: one below, at and one above each limit
- [ ] cleared: white again
- [ ] limits changed while the value stays the same: the colour changes at once
- [ ] a lost sensor, and data that stops: white, and back
- [ ] a gauge that is not selected: stored, and coloured when it is selected
- [ ] a gauge this software cannot show: `not shown`, nothing stored
- [ ] the other gauge in the same place: label, number and colour change in the same tick
- [ ] stored and read back; a stored value that is not valid: no limits
- [ ] the hello has `5001`

## Documents
The state "prepared" in `rb-platform/docs/remote-commands.md` becomes "built", in a pull request there. RB-04 manual: 5.2, 5.6, Appendix A, and that a gauge not selected gives no sign when it is red.

## Not included
An alert or a sound. Limits that depend on RPM. The 5 minutes of take-off power. Fuel. A sign for a red gauge that is not selected (the debt above).
