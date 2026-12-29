# CC7: RB-01 sends its state to RB-12

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): [step 3](../display-control/step3-rb12-display-list.md) makes the list of displays. [Step 5](../display-control/step5-rb12-status.md) sends the radio and the autopilot. The altitude bug comes later.

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-013-30, -32 · Tags RB-HLR-CMD-260, -270 · Priority P1 · Size M · Safety impact: yes · Needs: Nothing

## Goal
RB-01 sends `$RBSTA` to each RB-12: may it command, which displays are there, the altitude bug, the radio.

## Where
| File | Change |
|---|---|
| `main/controlstatus.go`, `controlstatus_test.go` | new: the lines, and when they go |
| `main/network.go` or where the serial outputs are written | one line to one port |
| `docs/integration/slave-nmea-display-format.md` | the sentence |

## Facts
- **The port:** the one that said hello with bit `2` in field 19. RB-12 needs both directions, so it is a serial output with an input protocol.
- `sendNetFLARM()` reaches UDP, TCP and Bluetooth clients too: do not use it. RBP-008 [WP8](../rbp-008/wp08-rb01-sending.md) needs the same "one line to one port": make it once, and say it in both issues.
- Displays: `connectedDisplays()`. Altitude bug: `selected_altitude_ft` on the bridge. **Missing there means nobody set it since the start**: send it empty, not 0.
- Radio: `radio.radioData` under its mutex. The label can have any text: clean it. `FrequencyActive` is text such as `118.105`: a value that is not a channel is sent empty.
- Watch for a change every 100 ms; no hook in each writer.
- Do not hold two of the mutexes at the same time.

## Tests that must exist
- [ ] each line of [interfaces, D](interfaces.md#d-the-status-rbsta), compared as text
- [ ] every second; a change within 200 ms; ten changes in a second do not flood
- [ ] two ports: only the RB-12 gets it; no UDP, TCP or Bluetooth client
- [ ] no radio, no display, altitude never set, a comma and an accent in a label
- [ ] the hello is 31 s old: nothing more is sent
- [ ] with `-race`

## Documents
`docs/http-api.md` is not touched: nothing on the network changes.

## Not included
QNH (`$RBSTA,BARO`): [CC15](cc15-shared-qnh.md).
