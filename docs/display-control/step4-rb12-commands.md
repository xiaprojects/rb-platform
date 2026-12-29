# Step 4: RB-12 works the autopilot and the radio

[The five steps](README.md) · Repository `roastbeef`, then `rb-esp` · Requirements RBP-016-10 to -34 · Tags RB-HLR-CMD-300 to -340; `Covers: RBP-016-nn` · Size L and M · Safety impact: yes · Needs: step 3, and [step 5a](step5-rb12-status.md) before 4b

## Goal
From the RB-12 the pilot stops the autopilot guidance, sends it home, swaps the active and the standby channel, and switches dual watch. Only on an RB-01, and only after the pilot has allowed it there.

## The screens, a proposal
| Keys, with AP COM | Autopilot |
|---|---|
| ![keys](ui/rb12-step4-keys.png) | ![autopilot](ui/rb12-step4-autopilot.png) |

| Go home: asked first | Radio |
|---|---|
| ![home](ui/rb12-step4-home.png) | ![radio](ui/rb12-step4-radio.png) |

| Button | Sends | Then |
|---|---|---|
| AP COM, on the screen with the keys | nothing | opens these screens, next to SCREENS |
| STOP | `AP,STOP`, at once | grey until the status says so |
| HOME, then GO | `AP,HOME`, only after GO | the same |
| SWAP | `COMSWAP,<radio>,<the standby channel shown>` | the same |
| DUAL | `COMDUAL,<radio>,1` or `0` | the same |

The lines are in [part G](interfaces.md#g-commands-to-the-autopilot-and-the-radio-step-4), the refusals too.

## What the words mean
- **STOP** stops the guidance that RB-01 sends (`$GPRMB` and the others). A coupled autopilot is not switched off by it: what that one does without guidance is its own matter. The manual and the button must not promise more.
- **HOME** is the HOME of the RB-01 autopilot page: a new route from here to the home waypoint. **It replaces the route that is loaded**, on every display. GO says so.
- **SWAP** makes the standby channel active, and the active one standby. Choosing a new channel is not in this step.

## 4a. RB-01, `roastbeef`, size L
| File | Change |
|---|---|
| `main/controlcmd.go`, `controlcmd_test.go` | new: the four commands, the permission, the refusals |
| `main/autopilot.go`, `managementinterface.go` | `directToHome()` in the daemon; today only the browser can do it (`plates/js/autopilot.js`) |
| `main/radio.go`, `managementinterface.go` | swap and dual become functions; `handleRadioPost()` calls them |
| `main/gen_gdl90.go`, `web/RB-01/addons/settings.*` | two switches, off when missing: "RB-12 may work the autopilot", "RB-12 may work the radio" |
| `docs/integration/slave-nmea-display-format.md`, `docs/settings-reference.md` | the texts |

- **The home waypoint of a new installation is an example airfield near Rome** (`Autopilot_HomeWaypoint` in `gen_gdl90.go`). HOME is refused while place and name are still that example. This is the most important test of the step.
- HOME is refused without a valid GPS position (`isGPSValid()`), with `Autopilot_Enabled` off, and while an external navigator steers (`status.External`).
- STOP is refused too while an external navigator steers: its next sentence, a second later, would start the guidance again. The pilot must stop it there, and the RB-12 says it.
- `stop()` and `start()` take the mutex of the route themselves: do not hold it. HOME writes the route the way the POST does, with `namesFromExternal` cleared.
- `handleRadioPost()` does its work inside the HTTP request, with the mutex held and pauses of 250 ms. **First move it into functions with no change in what it does**, in a commit of its own. Then use them.
- Compare the channel of `COMSWAP` with the standby one **while you hold the mutex**. That makes a late or doubled line harmless.
- The radio takes up to 0.5 s. Never do it in the goroutine that reads the port: one worker, one command at a time, a second one meanwhile is refused with `busy`.
- **A fault to repair first:** for a radio with the driver `NMEA` and a port of its own, `radioSetFrequency()` and `radioSetDual()` in `main/radio.go` write to `serialPort`, which is the GPS port, and not to `thisRadio.serialPort`. An issue and a pull request of its own.
- A swap is two commands to the radio. If the second one fails, say `not accepted`; the status shows what RB-01 has.

## 4b. RB-12, `rb-esp`, size M
The buttons in `RB12_Remote.c`, the three screens in `RB12_Screens.c`.

- A button works only while the status is not older than 3 s and says "allowed". Otherwise it is grey, with the reason: "allow it in RB-01 Settings".
- After a tap: grey and "SENT". It shows the new state only when `$RBSTA` reports it. A refusal: its text for 5 s. Nothing after 2 s: "NO ANSWER". Never sent again by itself.
- The question of HOME shows the name and the distance of home. CANCEL is as large as GO. It closes by itself after 10 s, as CANCEL.
- STOP asks nothing.
- On an RB-02 there is no AP COM button: it never sends a `$RBSTA`.

## Accepted when
- [ ] 4a: a new installation: the four commands are refused, and nothing changes
- [ ] 4a: allowed, but home is still the example: HOME is refused
- [ ] 4a: HOME with no GPS, with the autopilot off, with an external navigator: refused, and the loaded route is still there
- [ ] 4a: HOME gives the same route as the browser button; STOP the same as its stop
- [ ] 4a: each command from an RB-11, from a port without a hello, from the network: nothing
- [ ] 4a: swap with a channel that is not the standby one; swap twice: one swap; radio 2 of 1; no radio; a driver that says no
- [ ] 4a: `$RBATT` on another port has no gap during a radio command; the tests of the radio page pass unchanged; tests with `-race`
- [ ] 4b: host test: the line of each button; none without GO; none with a status 3.1 s old
- [ ] 4b: simulator: each screen with allowed, not allowed, sent, refused, no answer
- [ ] bench: a real radio for swap and dual; the guidance read on a PC for STOP and HOME, **not** a coupled autopilot in flight

## Not included
Start, or continue a route. Heading, altitude or speed for the autopilot. A new channel, volume, squelch. The RB-11 sends none of these.
