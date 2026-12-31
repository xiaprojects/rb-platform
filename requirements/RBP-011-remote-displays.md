# RBP-011: Control another RB-01 display from a browser

State: ready · Repository: `roastbeef` · Issues: roastbeef#440, roastbeef#441 · Owner: xiaprojects

## Problem
With `roastbeef` #311 a tablet on `#/addons/displays` sees every connected display, turns its knob, changes its page and opens one of 18 pages. It cannot open or
close the panels and bars of that display, and nine pages have no word, so nobody can ask for them, by voice either. The display behind
the panel, without touch, still needs a hand on it.

The tablet needs no remote control for the radio, the timers or the route: its own RB-01 pages do that, for all displays at once.

## Requirements
The words and numbers used here are defined in [interfaces.md](../docs/cockpit-controls/interfaces.md).

- RBP-011-10: `roastbeef` shall open or close, on the one display selected on `#/addons/displays`, the left panel, the right panel, the top bar or the bottom bar.
- RBP-011-12: `roastbeef` shall send the state wanted, open or closed, and a display already in that state shall not change.
- RBP-011-14: A display shall ignore a panel message with an unknown panel, without a state, or while its keypad is off, and a request for a bar where bars are not allowed.
- RBP-011-16: The page shall show a panel as open or closed only from the heartbeat of that display, and shall offer no panel control for a display that is silent for 25 s.
- RBP-011-20: `roastbeef` shall have a word for the pages home, sixpack, hsi, emsegt, charts, camera, alerts, switchboard and addons, beside the 18 of today, with the page each word opens today unchanged.
- RBP-011-22: `roastbeef` shall use a `keypad.json` without the new words as before, and offer only the words it has.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes, small. A pilot can lose sight of a page or panel because somebody else changed it from a tablet. This exists since #311, with pages. The primary flight data on the display does not change. A display on Settings obeys nothing |
| Pilot | Two more rows of buttons on the Displays page. A panel can open or close by itself on the display that is controlled |
| Shared data | `KeyEvent` on the `/keypad` socket gets `panel` and `open`. Readers: the RB-01 display, the old web page (`web/js/keypad.js`), `rbvoice` as a writer of `PUT /remote/voice`. An old display ignores the message |
| Privacy and security | Nothing leaves the aircraft. Any client on the aircraft Wi-Fi can already send keys and pages with no password; now panels too |
| Manuals | RB-01: the Displays page |
| Certification records | `roastbeef`: new `RB-HLR-DSP` requirements; the row FHA-SYS-3 (distraction) names remote control |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-011-10 | test | display test: each panel on the selected display, and not on a second one |
| RBP-011-12 | test | display test: the same message twice |
| RBP-011-14 | test | display test: each bad message, Settings page, a 480 px display |
| RBP-011-16 | test | display test: the page before and after the heartbeat, and at 26 s |
| RBP-011-20 | test | display test: each word opens its page; the old words unchanged |
| RBP-011-22 | test | display test: with the file of today |

## Already there
- `main/displays.go`, `web/RB-01/addons/js/displays.js`, `services/servicedisplay.js`: list, heartbeat with the open panels, `targetId` (#311, built, not on the bench).
- `togglePanel()` and `toggleBar()` in `web/RB-01/js/main.js`.
- `directKey` in `web/settings/keypad.json`. An update replaces this file.

## Accepted when
**Built:** the tests pass. **Bench:** a kiosk and a tablet; each panel and each page, both ways, also with two displays of one name.

## Not included
- Typing on another display, or seeing its picture on the tablet.
- A password for the Wi-Fi clients.
- A switch "this display takes no remote control": [idea for later](../docs/cockpit-controls/README.md#later).

## Decided by the owner, 2026-12-31
1. "Switchboard" stays a page by remote control: it only shows the page, it switches nothing.
2. Both packages, CC1 and CC2, may start.
