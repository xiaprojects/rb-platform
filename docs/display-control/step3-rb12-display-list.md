# Step 3: RB-12 knows the displays

[The five steps](README.md) · Repository `roastbeef`, then `rb-esp` · Requirements RBP-015-60, -62, -64, -70, -72 · Tags RB-HLR-DSP-160 to -180; `Covers: RBP-015-nn` · Size M and M · Safety impact: yes · Needs: step 2

## Goal
RB-01 tells the RB-12 which displays are connected and what each one shows. The pilot chooses one on the RB-12, and its name goes into every command.

## The screens, a proposal
| Keys, with a target | Choose the display |
|---|---|
| ![keys](ui/rb12-step3-keys.png) | ![displays](ui/rb12-step3-displays.png) |

- The upper area is now a button: it opens the list. The middle shows what the display **reports**, white; after a command the new screen is grey until the display reports it, at most 5 s.
- The first line of the list is always DEFAULT DISPLAY. It is chosen at power-on.
- A display without a name is shown grey: "no name: set it in Settings".
- Two with one name: "2 displays, both move".

## Two parts, two pull requests
**3a. RB-01, `roastbeef`, size M**

| File | Change |
|---|---|
| `main/displaystatus.go`, `displaystatus_test.go` | new: the `$RBSTA,DSP` lines, and when they go |
| `main/displaycmd.go` | a name in `NAV` and `SHOW` |
| `docs/integration/slave-nmea-display-format.md` | the sentence |

- To whom: the port with a hello of product line 12 in the last 30 s, and no other. `sendNetFLARM()` reaches network clients too: do not use it. RBP-008
  [WP8](../rbp-008/wp08-rb01-sending.md) needs the same "one line to one port": make it once.
- The port must be open for writing. An input port of RB-01 is only read today: this is the main work here.
- From where: `connectedDisplays()`. The heartbeat comes within 1 s of a change: look at the list every 250 ms.
- From page to code: the table of [part C](interfaces.md#c-show-open-this-screen-step-2) the other way round, through `keypad.json`. Several words can open one page: take the first in the table.

**3b. RB-12, `rb-esp`, size M:** the list and the selection in `RB12_Remote.c`, the two screens in `RB12_Screens.c`.

- The selection is a **name**, not a place in the list. The list can change its order.
- The chosen display leaves the list: say "tablet is not connected", keep it chosen, send nothing. Never go to another one, also not to the default.
- An RB-02 or an old RB-01 sends no list. Never heard one: the RB-12 works as in step 2, with only the default.

## Accepted when
- [ ] 3a: 0, 1, 8 and 9 displays; no name, the same name twice, a comma and an accent in a name; 24.9 s and 25.1 s old
- [ ] 3a: every 2 s, a change within 500 ms; only on the port of the RB-12; nothing after 31 s without a hello; tests with `-race`
- [ ] 3a: a name works only the displays with that name, never the default one instead
- [ ] 3b: list complete, cut, 4.9 s and 5.1 s old; the chosen one leaves and comes back
- [ ] 3b: simulator: every state, with the longest name
- [ ] bench: RB-01 screen and two tablets, each worked from the RB-12; Wi-Fi of one switched off: it leaves the list, and nothing else moves

## Not included
More than 8 displays. Panels. Values.
