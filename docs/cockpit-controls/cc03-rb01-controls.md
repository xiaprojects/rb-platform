# CC3: RB-01 obeys knobs and keys

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): [step 1b](../display-control/step1b-rb01-default-display.md) replaces this. Kept for its facts, until the values (altitude bug, radio) are planned again.

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-012-20, -22, -24, -26, -28 · Tags RB-HLR-CMD-200 to -240 · Priority P1 · Size L · Safety impact: yes · Needs: Nothing. [CC1](cc01-panels.md) for the panel functions

## Goal
RB-01 reads `$RBCMD,KEY` from a device that the pilot has allowed, and does what the settings say for that control. This package makes the gate that
[CC8](cc08-rb01-value-commands.md) uses too.

## Where
| File | Change |
|---|---|
| `main/controls.go`, `controls_test.go` | new: parser, gate, table of functions, the work |
| `main/rbdsp.go` | field 19; `controls` and `allowed` in `GET /devices` |
| `main/remotesensor.go` `handleSerialLine()` | one `else if` for `RBCMD` |
| `main/gen_gdl90.go`, `managementinterface.go` | the setting `ControlDevices`, read and written by the settings requests |
| `requirements/RB-HLR-CMD.md`, `docs/certification/fha.md` | requirements; one row for an unwanted control action |

## Facts
- `handleSerialLine(dev, line, now)` has the checked fields, the port and the time. Use its `now`, not `time.Now()`.
- **Write the parser as a pure function** and test it with a table. The gate is a second one: hello, setting and time go in, yes or a reason comes out.
- To the displays: `keypadUpdate.SendJSON()` with `source: "device"`. The Displays page ignores knob keys with `source: "remote"`; a real knob must work there.
- `prev`, `push` and `next` send the first key of `KEYPAD_MAPPING_PREV`, `_TAP`, `_NEXT` of `keypad.json`, as the Displays page does.
- A panel function is "change it" for the hand, but the message needs the state wanted: take the open panels from `displaysSeen`, one message for each display, by id.
- Altitude bug: `addonsBridge.setFloats()` with `selected_altitude_ft`. From off, the first step takes the present altitude, on the hundreds, as `selAltStep()` in
  `SixPackInstruments.js`. No altitude known: do nothing.
- `com-swap` needs the function that CC8 takes out of `handleRadioPost()`. Whoever comes second connects it.
- The radio code sleeps up to 500 ms: never call it from the goroutine that reads the port.
- Log a refusal once for each reason and port, not for each line. No serial number in the flight log.

## Tests that must exist
- [ ] every line of [interfaces, G](interfaces.md#g-lines-to-test-with); each value one step outside its limits
- [ ] each check of the gate failing alone: no hello, hello 31 s old, hello on another port, bit missing, not allowed, no serial number, 41st line in a second
- [ ] a new device is not allowed; allowed, after a restart; a settings file without `ControlDevices`
- [ ] each function; a control with none; two displays, one named, one with no name
- [ ] every command name of `remote-commands.md` on an input: nothing, and no name in both tables
- [ ] the same line by UDP, TCP and Bluetooth: nothing
- [ ] with `-race`

## Documents
`docs/http-api.md`, `docs/settings-reference.md`, `docs/integration/slave-nmea-display-format.md` §5.

## Not included
The settings page: [CC4](cc04-controls-page.md). Autopilot and electrical switches: never without the owner.
