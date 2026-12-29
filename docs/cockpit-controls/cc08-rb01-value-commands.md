# CC8: RB-01 obeys RB-12

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): `NAV` and `SHOW` replace `DSPKEY` and `DSPPAGE`. Autopilot and radio swap are steps 4 and 5; the other values come later.

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-013-34, -36 · Tags RB-HLR-CMD-280, -290 · Priority P1 · Size M · Safety impact: yes · Needs: CC3 (the gate). CC1 for the panels

## Goal
RB-01 obeys the display, altitude and radio commands of [interfaces, C](interfaces.md#c-commands-with-a-value-rb-12).

## Where
| File | Change |
|---|---|
| `main/controls.go`, `controls_test.go` | the commands |
| `main/radio.go`, `managementinterface.go` | set standby and swap become functions; `handleRadioPost()` calls them |

## Facts
- `handleRadioPost()` does the whole work inside the HTTP request, with the mutex held and pauses of 250 ms. First move it, with no change in what it does, in a commit of its own; then use it.
- `COMSWAP`: compare with the standby channel **while you hold the mutex**. Different: refuse. This is what makes a late or doubled line harmless.
- After the swap the old active channel is the standby one, with its label.
- A channel must be on the 8.33 kHz or 25 kHz grid: 118.020 is not one, though the radio page steps through it.
- A radio that refuses raises an alert today. Keep it.
- `DSPPAGE`: only words of `directKey`. `DSPKEY` and `DSPPNL`: only an id that is in `connectedDisplays()`.
- `ALTSEL`: whole feet as they come, no rounding.

## Tests that must exist
- [ ] each command, and each value one step outside its limits
- [ ] the browser radio page works as before: `test_radio.py` unchanged
- [ ] swap with a channel that is not the standby one now; swap sent twice: one swap
- [ ] radio 2 of 1; no radio; a driver that says no
- [ ] a display that left: nothing
- [ ] every command through the gate of CC3, not allowed: nothing

## Documents
`docs/integration/slave-nmea-display-format.md` §5.

## Not included
Volume and squelch: their numbers mean different things in each radio driver. QNH: CC15.
