# CC1: open and close the panels of another display

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-011-10, -12, -14, -16 · Tags RB-HLR-DSP-090, -100 · Priority P1 · Size S · Safety impact: yes · Needs: Nothing

## Goal
On `#/addons/displays` the pilot opens or closes the left panel, the right panel, the top bar and the bottom bar of the selected display.

## Where
| File | Change |
|---|---|
| `main/keypad.go` `KeyEvent` | `panel`, `open`: [interfaces, F](interfaces.md#f-inside-rb-01). `open` is a pointer: missing is not false |
| `web/RB-01/services/servicekeypad.js` | reads the message, before the switch on `status` |
| `web/RB-01/js/main.js` | one function that sets a panel to a state, used by `togglePanel()` and `toggleBar()` too |
| `web/RB-01/addons/displays.html`, `js/displays.js`, `displays.css` | four buttons, with a lamp from the heartbeat |

## Facts
- `handleRemotePut()` decodes into `KeyEvent` and sends it on: a field that is not in the struct never reaches the display. That is why Go changes.
- An old display returns at `k.key == ""`: the message is harmless there.
- `togglePanel()` changes, it does not set. Read `Ui.isActive()` first, and do nothing if it is right already.
- Bars exist only if `barsAllowed` (height over 480). The heartbeat of a smaller display never lists them, so offer no bar button there: it has the height.
- The message works outside an AngularJS digest: use `$scope.$evalAsync()`.
- The buttons are stops of the knob (`data-keypad`), like the others.
- **The owner has uncommitted work in `addons/displays.*`.** It must be published first.

## Tests that must exist
- [ ] each panel opens and closes on the selected display, and not on a second one of the same name
- [ ] the same message twice: one change
- [ ] unknown panel, no `open`, no `targetId`, display on Settings: nothing
- [ ] the lamp changes with the heartbeat, not with the button; at 26 s the buttons are off
- [ ] 480x480: no bar buttons; nothing outside the circle
- [ ] the old web page ignores the message

## Documents
`docs/http-api.md` (`PUT /remote/voice`), `docs/tech-debt/connected-displays.md` §6.

## Not included
More pages: [CC2](cc02-pages.md).
