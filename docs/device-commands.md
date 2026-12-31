# Commands between devices

Who can tell whom what to do. For each line the page in the last column is the source of truth; this is only the map. State, 2026-12-29: see the
[words](../AGENTS.md#state-what-is-true) "planned", "built", "bench", "flown".

## Controls: change what a display shows

| From | To | Way | Command | Does | State | Details |
|---|---|---|---|---|---|---|
| RB-11 knob | RB-01 | USB | `$RBCMD,NAV,,<key>` | knob and buttons on the default display | planned, step 1 | [display control](display-control/interfaces.md#a-nav-a-key-was-pressed-step-1) |
| RB-11 knob | RB-02 | USB, RB-02 as host (OTG) | `$RBCMD,NAV,,<key>` | the same as a tap on that RB-02 | planned, step 1 | the same |
| RB-12 | RB-01, RB-02 | USB; the RB-02 as host (OTG) | `$RBCMD,NAV,,<key>` | the same | planned, step 2 | the same |
| RB-12 | RB-01, RB-02 | the same | `$RBCMD,SHOW,,<screen>` | opens a screen on the default display, or on that RB-02 | planned, step 2 | [`SHOW`](display-control/interfaces.md#c-show-open-this-screen-step-2) |
| RB-12 | RB-01 | USB | `NAV`, `SHOW` with a display name | the same, on the display with that name | planned, step 3 | [the name](display-control/interfaces.md#b-the-display-name) |
| RB-01 | RB-12 | USB | `$RBSTA,DSP,…` | the displays, and what each one shows | planned, step 3 | [`$RBSTA`](display-control/interfaces.md#d-rbstadsp-the-displays-step-3) |
| RB-12 | RB-01 | USB | `$RBCMD,AP,STOP`, `AP,HOME` | stops the autopilot guidance, or sends it home | planned, step 4 | [part G](display-control/interfaces.md#g-commands-to-the-autopilot-and-the-radio-step-4) |
| RB-12 | RB-01 | USB | `$RBCMD,COMSWAP`, `COMDUAL` | swaps active and standby channel; dual watch | planned, step 4 | the same |
| RB-01 | RB-12 | USB | `$RBDIA,1,AP,…`, `$RBDIA,1,COM,…` | the reason of a refusal | planned, step 4 | the same |
| RB-01 | RB-12 | USB | `$RBSTA,AP`, `HOME`, `COM` | autopilot state, home, active and standby channel | planned, step 5 | [part H](display-control/interfaces.md#h-status-of-the-autopilot-and-the-radio-step-5) |
| RB-01 display, Displays page | RB-01 | HTTP | `PUT /remote/voice` with `targetId` | a key or a page on one display | built | `roastbeef/docs/http-api.md` |
| RB-08 voice | RB-01 | HTTP | `PUT /remote/voice` with `target` | a page, by voice | built | `rbvoice/docs/voice-control.md` |
| RB-01 | its displays | WebSocket `/keypad` | `KeyEvent` | carries the key to the displays | built | `roastbeef/docs/http-api.md` |
| Displays | RB-01 | WebSocket `/keypad` | `heartbeat` | name, size, page, panels; planned: `default` | built | `roastbeef/docs/http-api.md` |

`<key>`: `UP` `DOWN` `PUSH` `A` `B` `C` `D`, and from an RB-12 `PGPREV` `PGNEXT`. `<screen>`: `HOM` `ATT` `SPD` `ALT` `TRN` `TRK` `VAR` `GMT` `MAP` `RDR` `CLK` `CHK` `EMS` `SYN` `AFD` `COM`.

| Key | On RB-01, default display | On RB-02 |
|---|---|---|
| `UP`, `DOWN`, `PUSH` | the knob of the page | a tap on the upper part, the lower part, the middle |
| `A`, `B`, `C`, `D` | the same key of the keypad mapping; delivered: home, radar, airfields, nothing | screen before, screen after, first instrument, map |
| `PGPREV`, `PGNEXT`, only from an RB-12 | page before, after | screen before, after |

## Set-up and answers

| From | To | Way | Command | Does | State | Details |
|---|---|---|---|---|---|---|
| RB-01, or a PC | RB-02, -04, -05, -07, -09, -11 | USB | `$RBCMD` of RBP-008 | light, units, QNH, calibration, engine limits, … | built, bench test open. P2 and P3 of the RB-02 family: planned | [remote commands](remote-commands.md#commands) |
| every device | RB-01 | USB | `$RBDSP` | the hello: who I am, what I obey | built, bench test open | [the hello](remote-commands.md#handshake) |
| every device | RB-01 | USB | `$RBDIA` | confirmation, or the reason of a refusal | built, bench test open | [remote commands](remote-commands.md) |
| phone, Android or iOS | RB-02 without touch | Bluetooth LE | `$RBCMD` of RBP-008 | the same set-up, from a phone | planned | [part H](cockpit-controls/interfaces.md#h-phone-to-rb-02-over-bluetooth-le) |
| RB-12, knobs | RB-01 | USB | `ALTSEL`, `COMSBY`, `DSPPNL`, … | altitude bug, a new channel, panels | planned, after the five steps | [part C](cockpit-controls/interfaces.md#c-commands-with-a-value-rb-12) |

## Rules for all
- No name is used in two directions: `NAV` and `SHOW` go **to** RB-01 or RB-02, never from RB-01.
- RB-01 never passes a command on to a device.
- An old, late or repeated control line does nothing. A receiver drops what it does not know.
