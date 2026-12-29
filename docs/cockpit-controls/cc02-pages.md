# CC2: a word for every page

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-011-20, -22 · Tags RB-HLR-DSP-110 · Priority P1 · Size S · Safety impact: yes · Needs: Nothing

## Goal
Nine more pages can be opened by name, from the Displays page, a knob, an RB-12 or by voice: home, sixpack, hsi, emsegt, charts, camera, alerts,
switchboard, addons.

## Where
| File | Change |
|---|---|
| `web/settings/keypad.json` | nine rows in `directKey` |
| `test/display/test_displays_addon.py`, `test_keypad_service.py` | the tests |

## Facts
- The Displays page finds the words by itself: `displaysScreens()` takes each key of three or more small letters.
- Do not touch the 18 words of today: `rbvoice` sends them. `speed` opens the six-pack, and stays so.
- The OTA package replaces `keypad.json`. Somebody who edited it loses the edit, as today. Say it in the pull request.
- A page with no word in an older file is simply not offered.
- Teaching the words to `rbvoice` is work for that repository: open an issue there, do not do it here.

## Tests that must exist
- [ ] each of the nine words opens its page, in the three display shapes
- [ ] the 18 words of today open the same page as before
- [ ] with the old file the list has 18 words and nothing fails

## Documents
`docs/tech-debt/connected-displays.md` §6, the list of screens.

## Not included
New pages.
