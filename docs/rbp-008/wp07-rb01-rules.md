# WP7: decides whether a command may go

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-008-44, -46, -48, -50 · Tags RB-HLR-CMD-030, -040, -050, -070, -120 · Size M · Needs nothing

## Goal
Pure functions: a request goes in, and a ready line or a refusal with its reason comes out. No port, no HTTP, no clock, no settings. It sends
nothing: [WP8](wp08-rb01-sending.md) does.

## Where
| File | Content |
|---|---|
| `main/rbcmd.go` | parse, clean, build: `rbcmdDecide()`, `rbcmdClean()` |
| `main/rbcmd_catalogue.go`, `rbcmd_catalogue.json` | the table of commands as data, with `go:embed`; the checks of values; `rbcmdOffer()` |
| `main/rbcmd_gate.go` | who may send, and what must be confirmed: `rbcmdGate()` |
| `main/rbcmd_*_test.go`, `main/testdata/remote-commands.md` | tests, and a copy of the table to compare with |

The functions are frozen in [interfaces.md, D](interfaces.md#d-the-rules-in-rb-01-wp7-makes-them-wp8-uses-them). `rbdspHello` comes from WP5: if it is not merged,
define the struct exactly as in interfaces.md, C, in `rbdsp.go`, and nothing else in that file.

## Facts
- The design, with the JSON of the catalogue: `roastbeef/docs/tech-debt/rbcmd-plan.md` §4 to §6. The classes: `rbcmd-commands.md` §2.
- **The catalogue holds every row** of the [table](../remote-commands.md#commands), P1 to P3, with the priority in `since`. RB-11 has 1 everywhere.
- Offered = product in the row, **and** group bit set, **and** protocol version high enough. No hello: the model set by the user. Neither: nothing.
- "Confirm: yes" in the table is what counts. A line that is not in the catalogue is `CUSTOM` and is always confirmed.
- Not confirmed yet: 409, with a text that names the line and what can go wrong. The page only shows it.
- Origin: from the screen all is possible. From the network nothing, unless allowed; `RESET` and `OFF` never.
- A listed command with a bad value: 422 with the limit in the reason. With `raw` it goes as `CUSTOM`. **Except `ARC`**, where `raw` is refused: a bad
  dial can stop an RB-02 at each start. Its limits are [here](../remote-commands.md#the-speed-dial-arc). A free text `ARC` is a listed command too.
- **`EMSBAR` also has limits between its values**, [here](../remote-commands.md#the-engine-colour-bars-emsbar), and `raw` is refused too: a yellow above red is
  never what the pilot wants. The text of its question: "Compare each number with the manual of your engine. A wrong limit shows green on an engine that
  is too hot."
- **`EMSNUM`** the same: [limits](../remote-commands.md#the-engine-numbers-emsnum), no `raw`, the same question. It is in the catalogue from the start, group GAUGES. No
  device announces it yet, so nobody sees it: test that.
- **No check of speed, flight or GPS** (RBP-008-46). `rbcmdGate()` is the one place where RBP-009 will add it: write that in its comment, nothing more.
- A command the device does not offer can still be typed as free text. It is confirmed, and the device drops it.

## Tests that must exist
- [ ] the catalogue loads; every rule of plan §4 "Load-time checks"
- [ ] the catalogue and the table of `remote-commands.md` agree: names, groups, ranges, devices, priority, confirm
- [ ] each parameter type: lowest, highest, one outside each, decimals, empty
- [ ] class × origin × confirmed, as one table of cases
- [ ] the offer: product, group and version each missing in turn; no hello with a model, and without
- [ ] every form of plan §5.1 gives the same line; each forbidden character; 82 characters and 83; two sentences in one; a line break inside
- [ ] an RB-04 with `1001` is not offered `EMSNUM`, one with `5001` is
- [ ] `ARC`, `EMSBAR` and `EMSNUM`: each limit on both sides, also as free text and with `raw`; every example line of remote-commands.md is accepted
- [ ] the line is equal to the example, `$RBCMD,LIGHT,60*02` with CR LF
- [ ] `rbcmdClean` with the example, and the cut at 62
- [ ] nothing here reads the situation: no use of `mySituation` in these files

## Documents
`requirements/RB-HLR-CMD.md`, and one row in `docs/certification/fha.md` (plan §11): the owner reviews its severity.

## Not included
Ports, history, HTTP, pages. FLARM commands (`$PFLAC`): plan phase 5.
