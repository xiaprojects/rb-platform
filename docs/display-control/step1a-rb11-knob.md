# Step 1a: RB-11 sends a knob and four buttons

[The five steps](README.md) · Issue [#3](https://github.com/xiaprojects/rb-remote-sensor/issues/3) · Repository `rb-remote-sensor` · Requirements RBP-015-10, -12, -14 · Tags RB11-HLR-CTL-010 to -040 · Size S · Safety impact: yes · Needs: nothing

## Goal
A new image, `RB-11-C3-KNOB`, for an ESP32-C3 with one rotary knob with push and four buttons A, B, C, D. For each step or press it sends one line `$RBCMD,NAV,,<key>`.
The display name is always empty: the node does not know the displays.

## Where
| File | Change |
|---|---|
| `components/rs_core/include/rs_knob.h`, `src/rs_knob.c` | new, no ESP-IDF header: contacts and time in, keys out |
| `components/rs_core/src/rs_sentence.c`, `rs_sentence.h` | `rs_sentence_nav()` |
| `components/rs_platform/src/rs_gpio.c`, `src/rs_uart.c`, `src/rs_usb.c`, `include/rs_platform.h` | read the pins; a serial output; "send now or throw away" |
| `main/app_knob.c`, `main/BuildMachine-Template-RB-11-C3-KNOB.h` | new, made like `app_ems.c` and its template |
| `test/host/test_knob.c`, `test/host/CMakeLists.txt` | the tests |

## Pins, a proposal
| Contact | GPIO | | Contact | GPIO |
|---|---|---|---|---|
| knob A, B | 0, 1 | | button A, B | 4, 5 |
| knob push | 3 | | button C, D | 6, 7 |
| serial output | 10 | | free | 20 |

Contacts close to ground, with the pull-ups of the chip. **Not 2, 8 and 9**: a finger on them at power-on stops the start. 18 and 19 are USB.

## Facts
- **Knob:** read both contacts and accept only legal steps. A bounce then adds one step and takes it away again. Count at the rest position. Left is `UP`, right is `DOWN`; a
  define in the template turns it round.
- **Buttons:** the line goes when the button closes, not when it opens. No repeat while held, no long press.
- Read the pins every millisecond with a timer that fills a small queue. The loop of `app_ems.c` runs every 50 ms: too slow for a knob, so use 10 ms here.
- **An old press must not arrive later.** `rs_usb_send()` leaves up to 1024 bytes in the driver when nobody reads: about 45 presses, which would all happen when the port opens. After a
  write, ask `usb_serial_jtag_wait_tx_done()`; not empty after 250 ms: install the driver again, as `rs_usb_send()` does today when it is full.
- The same line goes to USB and to the serial output, 9600 baud, 8N1, 3.3 V. An RB-02 reads the USB, as host on its OTG port; the serial output is the reserve.
- The hello `$RBDSP` as today, every 10 s, command groups `0`. No `$RBATT`, `$RBAIR` or `$RBEMS`. On the serial output only `NAV`.
- The node obeys nothing.

## Accepted when
- [ ] each of the seven keys gives exactly the line of [part F](interfaces.md#f-lines-to-test-with)
- [ ] 200 steps in 10 s, both ways: 200 lines, right order
- [ ] 5 ms of bounce on each contact: one line
- [ ] a button closed at power-on: silence until it was open
- [ ] a pretend port that is not read for 1 s: no line older than 250 ms after it
- [ ] the outputs of the other models are the same as before
- [ ] `./BuildMachine.sh` builds every template

## On the bench
Knob on a PC with a serial terminal: every key; pull and plug the cable while turning; open the terminal after 20 presses with it closed: at most the last two come.

## Documents
`docs/hardware.md` (pins, wiring), `docs/protocol.md`, `docs/installation.md`, `docs/certification/requirements.md`, `README.md`.

## Not included
A 4 by 4 keypad, a second knob, long press, a display name.
