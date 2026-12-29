# Step 1c: RB-02 obeys the knob

[The five steps](README.md) · Issue [#161](https://github.com/xiaprojects/rb-esp/issues/161) · Repository `rb-esp` · Requirements RBP-015-30, -32, -34, -36 · Tags `Covers: RBP-015-nn` · Size M and M · Safety impact: yes · Needs: nothing

## Goal
A `$RBCMD,NAV` with an empty name works an RB-02 as a finger would, also in an image without touch. With any name it does nothing.

## Where
| File | Change |
|---|---|
| `main/RB/RB_Nav.c`, `RB_Nav.h` | new, plain C: one line in, a key or nothing out. The table of keys |
| `main/RB/RB_Usb.c`, `main/main.c`, `main/RB/RB02_Defines.h` | the USB reader in the images that lack it: switch `RB_ENABLE_CMD` |
| `main/RB/RB02.c` `NMEA_ParseSentences()` | the same line from the GPS input |
| `main/RB/RB02.c` | a queue of 8 keys, emptied in the LVGL task |
| `main/RB/RB02_Knob.c` and its header | its one function, "a tap without a finger" (`…InjectTouch()`), compiled also without `RB02_BUTTON_KNOB` |
| `test/host/test_nav.c`, `test/host/CMakeLists.txt` | the tests |

## Keys
| Key | Call | Example |
|---|---|---|
| `UP`, `DOWN` | the function of `RB02_Knob.c` with `N`, `S` | altimeter and attitude: QNH up, down. Clock: next timer. Map: zoom |
| `PUSH` | with `CENTER` | track: heading source. Altimeter: the question QNH, CAGE, CANCEL |
| `A`, `B` | with `W`, `E` | screen before, after |
| `C` | `actionInTab(RB02_TOUCH_NW)` | the attitude screen, or the first one |
| `D` | the tab with the code `MAP` | no map in this image: nothing |

## Facts
- **Nothing is done in the USB task.** LVGL is not safe from two tasks. Both inputs only put a key in the queue. Full: the key is dropped.
- **A question on the screen would block a unit without touch for ever**: the function of `RB02_Knob.c` returns while `mbox1` is open. So, while it is open: `UP` and `DOWN` choose a button, **CANCEL is
  chosen first**, `PUSH` answers with the chosen one, any other key cancels. The chosen button must be easy to see.
- `speedBgClicked()` does nothing while `workflow <= 30`, because the screens are not made yet: a tap then crashed. The function of `RB02_Knob.c` lacks this check. Add it.
- `B` after the last instrument reaches Setup, as the touch does. `A` must lead out of it.
- `RB02_RBDia_Parse()` shows how a line is read from both inputs. With `RB_ENABLE_USB_NMEA` the USB line comes through `NMEA_ParseBuffer()` too: read it only once.
- **Do not switch on `RB_ENABLE_USB_NMEA`** to get the reader: it changes the GPS source.
- RBP-008 plans the same switch and a queue for its commands: whoever comes second extends them. Say in the issue what you made.
- With `RB_ENABLE_SLAVE_DEVICE` (RB-09) this stays off: that unit prints back each line.
- Each change of screen is stored in flash as the start screen, as with a tap. Store it 5 s after the last change, not at each of 20 steps.
- The simulator has its own list of switches: add `RB_ENABLE_CMD` there too. Then `usb <line>` and `uart <line>` in it test both inputs without a board. It needs LVGL in `managed_components/`: run one `idf.py build` first.
- LF or CRLF: check each file with `git ls-files --eol`.

## Part 2: the OTG port, a pull request of its own
In today's firmware the USB port is a device: it is the console. For a knob the RB-02 must be the **USB host** on the same port.

- New `main/RB/RB_UsbHost.c`, `.h` and the switch `RB_ENABLE_USB_HOST`, in an image of its own: a unit without touch has no setting to choose with. First the 2.8 inch without touch.
- Use Espressif's `usb_host_cdc_acm`; ESP-IDF 5.5 has the example `peripherals/usb/host/cdc/cdc_acm_host`. Only in this image: the others must not grow. Tried on 2026-12-29: that example builds for the ESP32-S3 with ESP-IDF 5.5.5, and the USB part is about 44 KB of flash; about 1 MB is free. Not run on a board. An RB-11 and an RB-12 show up as Espressif's
  USB Serial/JTAG, `303A:1001`.
- **Leave DTR and RTS alone**: on that USB they can reset the RB-11 or start its boot loader. The example calls `cdc_acm_host_set_control_line_state(…, true, false)`: do not copy that line.
- The console and the host share one connection inside the chip. In this image there is **no** console, hello, `$RBATT` or NMEA on USB, and the unit cannot be plugged into an RB-01. To flash it again: BOOT button.
- **The 5 V is there already.** The [wiring diagram](https://github.com/xiaprojects/rb-esp/wiki/Wiring-Diagram) of the 2.8 inch has a USB female socket on the pads 5V, GND, D+ and D-, and the DC-DC converter feeds the same 5V and GND. The knob goes into that socket with a normal cable and takes its power from the rail, not from the display. The USB-C port of the board has the same data lines: never use both at once.
- Every line goes to the parser of part 1. Unplugged, plugged again, a hub, or another kind of device: no crash, and the instruments go on.

## Accepted when
- [ ] every line of [part F](interfaces.md#f-lines-to-test-with), good and bad, cut at every byte
- [ ] GPS sentences and `NAV` mixed on the GPS input: all GPS sentences arrive
- [ ] simulator: each key on each screen gives the same picture as the tap, with and without touch
- [ ] simulator: each of the four questions, answered and cancelled with the knob
- [ ] keys during the start: no effect, no crash; 100 lines in one second: no crash
- [ ] a line with a name: nothing
- [ ] images build: one without touch, one with a single instrument, touch, traffic, RB-04, RB-09
- [ ] `simulator/screenshots.py check` shows no change; the free memory in the hello before and after an hour
- [ ] part 2: knob on the OTG port, all seven keys; pulled and plugged 20 times while turning; plugged in before and after power-on
- [ ] part 2: powered from the 9-24 V input: the 5 V at the socket with the knob plugged in, measured and written here; no restart of the display when plugging
- [ ] part 2: attitude and frame rate as without the knob; free memory; the other images do not grow

## On the bench
An RB-02 without touch on a PC: send each line with a serial terminal. Part 2: an RB-11 knob on the OTG port. Reserve: the knob on the GPS input (GPIO 44 and ground, 3.3 V, 9600 baud), with no GPS connected.

## Not included
`SHOW` (step 2). The commands of RBP-008.
