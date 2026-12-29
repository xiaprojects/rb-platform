# CC4: the settings page for knobs and keys

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): the switch "This display is the default" replaces this page.

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-012-30 · Tags RB-HLR-CMD-250 · Priority P1 · Size M · Safety impact: yes · Needs: Nothing, with made-up data. CC3 for the end

## Goal
The pilot sees each control device, allows it, tries each knob and key, and chooses what it does.

## Where
| File | Change |
|---|---|
| `web/RB-01/addons/settings.html`, `js/settings.js` | a section "Knobs and keys" |
| `test/display/test_settings.py` | the tests |

## Facts
- `readDevices()` reads `GET /devices` every 5 s: extend it. A control device is one whose `controls` is not `0`.
- **Teach by touch:** turn the knob, and its row lights up. The last event of each device comes with `GET /devices` (`lastControl`, `lastControlAgeMs`): agree the names with CC3.
- One row for each control and event that was seen or has a function. The functions come from one list, with plain names: "Next page", not `page-next`.
- Allowing asks once, and says what the device can do: pages, panels, altitude bug, radio.
- The keypad is off on the Settings page: turning the knob here changes nothing else.
- A device that is not connected keeps its settings and is shown as not available.

## Tests that must exist
- [ ] a new device: shown, not allowed, asks before it is
- [ ] each function can be chosen, saved and read back
- [ ] the last event lights its row and goes dark
- [ ] silent device: not available, no old version shown
- [ ] another control device: its settings do not mix

## Documents
`docs/settings-reference.md`.

## Not included
Lamps, several layers of functions, import and export.
