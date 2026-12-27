# WP6: the settings show the devices

[All packages](README.md) · Repository `roastbeef` · Requirements: the screen part of RBP-008-16, -18, -19 · Tag RB-HLR-CMD-130 · Size S · Starts now, with made-up data

## Goal
In the RB-01 settings the pilot sees, for each serial port, the product, its software version and its serial number, or "not available". The input
setting gets its third value.

## Where
| File | Change |
|---|---|
| `web/RB-01/addons/settings.html` | a table "Connected devices" beside the remote sensors one, in the AHRS section |
| `web/RB-01/addons/js/settings.js` | asks `GET /devices`; one more entry in `$scope.serialInputProtocols` |
| `test/display/test_settings.py` | the tests |

**Not** in `web/plates/`: that is the old interface.

## Facts
- The answer of `GET /devices` is frozen in [interfaces.md, C](interfaces.md#c-the-hello-in-rb-01-wp5-makes-it-wp8-uses-it). The display tests
  have a fake backend, `test/display/rbserver.py`: give it that JSON. You do not need WP5.
- Ask every 5 s, only while the settings page is open. Stop when the pilot leaves it: look how the page stops its other timers.
- Names: 2 RB-02, 4 RB-04, 5 RB-05, 7 RB-07, 9 RB-09, 11 RB-11. Another number: "RB-<number>".
- The three input settings: "nothing", "sensor data and messages", "messages only (displays)". The value is a number.
- `rbattSerialOutputs()` lists ports with `InputProtocol` 1. A port with 2 must not appear there.
- Every page works with the knob: see `test_keypad_settings.py`. The page also opens on the small panels.
- `source` `boot`: show the version, and the hint "older software: set the model by hand".

## Tests that must exist
- [ ] an RB-02 and an RB-11, each with its version
- [ ] `available: false`: "not available", and no old version left on the screen after a change from true to false
- [ ] `/devices` answers 404 (an older daemon) or not at all: the page works, the table is not shown, no error in the console
- [ ] a version text with HTML in it is shown as text
- [ ] the setting 2 is saved as a number, and read back
- [ ] the smallest panel: nothing runs out of the glass
- [ ] `./run.py settings` and `./run.py keypad_settings`: no new failures

## Documents
A screenshot in the pull request, with invented serial numbers.

## Not included
Commands, and the link to their page ([WP9](wp09-rb01-commands-page.md)).
