# WP9: the page where the pilot sends commands

[All packages](README.md) · Repository `roastbeef` · Requirements: the screen part of RBP-008-44, -50, -54 · Tags RB-HLR-CMD-140, -150 · Size L · Starts now, with made-up data. **Merge after WP8**

## Goal
On the RB-01 screen the pilot chooses a device, sees only what that device obeys, fills in the values, confirms, and sees what the device answered.

## Where
| File | Content |
|---|---|
| `web/RB-01/addons/devicecommands.html`, `devicecommands.css`, `js/devicecommands.js` | the page |
| `web/RB-01/addons/settings.html` | one link to `#/addons/devicecommands` |
| `test/display/test_devicecommands.py` | the tests |

## Facts
- **An addon needs no registration.** The daemon lists each `addons/<name>.html`; the page gets the address `#/addons/<name>` and the controller
  `DevicecommandsCtrl` (first letter capital, then `Ctrl`). Start from `addons/example.*`. All three files must exist.
- The answers are frozen in [interfaces.md, C and E](interfaces.md#e-the-commands-over-http-wp8-makes-them-wp9-uses-them). In the tests, `rbserver.py` gives them. It does
  not list new addons: add yours as `test_sensors_addon.py` does.
- No build step, no new library, nothing from the internet.
- **The form is made from the catalogue.** No command name in the JavaScript: a new command must need no change here.

## The page
1. **Device:** each target, with product and version from `/devices`, or "not available". Closed, held by an update, or not readable: say so. No
   hello: a choice of model.
2. **Commands** of that device, by group. One it lacks is not shown.
3. **Values:** a number with its limits, a list, or the serial number to be typed.
4. **Free line**, with the same way through.
5. **The question:** on 409, a dialog with the port, the exact line and the text from the server. "Cancel" is the default. Only then send with
   `"confirmed": true`.
6. **History**, asked once a second while the page is open: time, device, line, result, answers.

**Words matter.** `confirmed` is shown as "The device understood it", not "Done". `no answer` as "No answer: it may or may not have acted. Look at the
device." `not readable` as "Sent. This port cannot answer."

If the device changes or goes while a dialog is open, close the dialog and send nothing.

The compass, for the reason this work exists: start, watch the messages, then **Accept** or **Cancel**. On an RB-02 the new calibration is lost without
Accept. An RB-11 keeps a good one by itself. Show the difference as a hint.

## Tests that must exist
- [ ] an RB-02, an RB-11 sensor, an RB-11 engine: each shows only its commands; one with groups `0` shows none, only the free line
- [ ] a value outside its limits cannot be sent
- [ ] 409: the dialog shows port, line and text; Cancel sends nothing; one confirmation sends once, also on a double tap
- [ ] each result with its words; each of 403, 404, 422, 429, 503 shows its reason
- [ ] the device goes while the dialog is open
- [ ] text of a device with HTML in it is shown as text
- [ ] leaving the page stops the questions to the server
- [ ] the whole way with the knob only, dialog included
- [ ] the smallest and the round panel
- [ ] `RBCMD_Enabled` off, and an older daemon with no `/rbcmd`: the page says so

## Documents
`docs/tech-debt/keypad-page-navigation.md`: the row of the new page. Screenshots in the pull request.

## Not included
The old interface `web/plates/`. A guided calibration with graphics. Saved lines ("presets") and Restore of a calibration: the plan §5.3 and §7.2, later.
