# CC9: RB-12: the link to RB-01

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): [step 2](../display-control/step2-rb12-default.md) and [step 3](../display-control/step3-rb12-display-list.md) make the RB-12.

[All packages](README.md) · Repository `rb-esp` · Requirements RBP-013-12, -14, -18, -20, -22, -24 · Tags `Covers: RBP-013-nn` · Priority P1 · Size M · Safety impact: yes · Needs: Nothing

## Goal
The part of the RB-12 without a screen: it reads `$RBSTA`, knows what is old, builds the command lines and knows whether one was accepted.

## Where
| File | Change |
|---|---|
| `main/RB/RB12_Link.c`, `RB12_Link.h` | new, plain C: no LVGL, no ESP-IDF |
| `test/host/test_rb12_link.c`, `test/host/CMakeLists.txt`, `.github/workflows/host-tests.yml` | the tests |

## Facts
- Time comes in as a value, as in `RB02_RBDia.c`. So the 2 s and 3 s can be tested.
- For each value three things: what RB-01 says, since when, and what waits. The screen asks this package for "text and state", and never remembers a value itself.
- Channel steps: 25 kHz, and 8.33 with the names 00, 05, 10, 15, 25, 30, 35, 40, 50, 55, 60, 65, 75, 80, 85, 90 in each 100 kHz. Stop at both ends.
- `COMSWAP` takes the standby channel that RB-01 reported, not the one that waits.
- The selection is the display **id**, not its place in the list.
- New files: LF or CRLF like the neighbours. Check with `git ls-files --eol`.

## Tests that must exist
- [ ] each line of [interfaces, G](interfaces.md#g-lines-to-test-with), cut at every byte, and with a wrong checksum
- [ ] 2.9 s and 3.1 s without a line; an empty field; a later field added at the end
- [ ] a command confirmed, late, never; a second command while one waits
- [ ] every channel up and down again, both spacings, and both ends
- [ ] the selected display leaves; another gets its number
- [ ] link 0, link old, link never: no command is built

## Documents
A comment at the top of `RB12_Link.h`, pointing to the interfaces page.

## Not included
Screens: [CC10](cc10-esp-screens.md).
