# CC17: RB-02 tells the phone its state

[All packages](README.md) · Repository `rb-esp` · Requirements RBP-014-18, -20, -22 · Tags `Covers: RBP-014-nn` · Priority P1 · Size M · Safety impact: yes · Needs: RBP-008 [WP4](../rbp-008/wp04-esp-commands.md)

## Goal
Each command knows where it came from, the answer goes back there, and the phone gets `$RBSTA` lines with what is set now.

## Where
| File | Change |
|---|---|
| the queue and `RB_Cmd_Apply` of WP4 | an origin, USB or phone, in each entry |
| `main/RB/RB02_State.c`, `.h` | new, plain C: values in, lines out, when to send |
| `test/host/test_state.c` | the tests |

## Facts
- **Tell the builder of WP4 now**, in its issue, that an entry of the queue will have an origin. It is cheap then and a change later.
- The excluded commands are refused before the queue, for the phone only: `$RBDIA,1,SYS,not over Bluetooth`.
- The state is read in the LVGL task, once every 200 ms, and compared. Do not add a call at each place that changes a value.
- A change made from USB must reach the phone too.
- The screens come from the table of `RB02_ScreenCodeRegister()`: only what this image has.
- The state of the calibration comes from the snapshot of `RB02_CompassService`. `MAGCAL,START` below 55 km/h stays at `RUN` with the same percentage: this is right, not a fault.

## Tests that must exist
- [ ] every P1 command from USB and from the phone: the same effect, the answer only to the origin
- [ ] each excluded command: refused from the phone, as before from USB
- [ ] each state line of [interfaces, H](interfaces.md#h-phone-to-rb-02-over-bluetooth-le); no compass chip; a group that is not announced
- [ ] nothing changed: every 2 s; ten changes in 200 ms: one line

## Documents
The comment at the top of `RB02_State.h`.

## Not included
`$RBSTA` on USB.
