# Step 2: RB-12, a touch display for the default display

[The five steps](README.md) · Repository `rb-esp`, and small parts in `roastbeef` and `rb-esp` for RB-02 · Requirements RBP-015-40, -42, -44, -50, -52 · Tags `Covers: RBP-015-nn`; RB-HLR-DSP-150 · Size L · Safety impact: yes · Needs: steps 1b and 1c

## Goal
A new product on the 2.8 inch round touch display. It turns the pages, has the knob, and opens any screen with two taps. Every line has an empty display name.

## The screens, a proposal
Made like the round Displays page of RB-01 (`web/RB-01/addons/displays.*`): same places, same colours, same words.

| Keys | Screens |
|---|---|
| ![keys](ui/rb12-step2-keys.png) | ![screens](ui/rb12-step2-screens.png) |

| Element | Sends |
|---|---|
| upper area | nothing: it says who is worked, "DEFAULT DISPLAY" |
| large left and right | `NAV,,PGPREV` and `NAV,,PGNEXT`: page before, page after |
| knob left, PUSH, knob right | `NAV,,UP`, `NAV,,PUSH`, `NAV,,DOWN` |
| SCREENS, then a screen | `SHOW,,<screen>`, and back to the keys. The arrows turn the pages of the list |

Differences from RB-01, because this display is told nothing in this step: the arrows cannot name the next page, and the middle shows **what was sent, not what is shown**: "SENT", for 2 s.

## Three parts, three pull requests
**2a. RB-12, `rb-esp`, size L**

| File | Change |
|---|---|
| `main/RB/BuildMachine-Template-RB-12-TOUCH-30hz-USB-2.8.h` | new: product line 12, `RB_ENABLE_CONTROLLER` |
| `main/RB/RB12_Remote.c`, `.h` | new, plain C: a button in, a line out; the texts and their time |
| `main/RB/RB12_Screens.c`, `.h` | new: LVGL only |
| `main/RB/RB02_Defines.h`, `RB02.c`, `BuildMachine-2.0.sh` | what this product leaves out; the build |
| `test/host/test_rb12.c`, `simulator/` | the tests and a tour of the screens |

- No instrument is in the image: no attitude, altitude, speed or engine code. No sensor is started.
- RB-09 is a model for a product without sensors, **but do not switch on `RB_ENABLE_SLAVE_DEVICE`**: it prints back each line.
- The line goes to USB, which an RB-02 reads as host on its OTG port. In reserve, also to the serial output GPIO 43 at 9600 baud. The start-up text of the chip on that pin has no valid checksum and does nothing.
- Buttons at least 12 mm, 81 pixels, inside the circle. A second tap within 400 ms on the same page key or PUSH is a bounce; knob left and right may be fast.
- Setup stays for the light and the version. The hello says screen `REM`.
- Show pictures from the simulator to the owner **before** the last part of the code.

**2b. RB-01, `roastbeef`, size S:** `SHOW` in `main/displaycmd.go`. The word of [part C](interfaces.md#c-show-open-this-screen-step-2) goes into `key`, on the same way as `NAV`. Also the two keys `PGPREV` (`a`) and `PGNEXT` (`b`): they are the swipes of `keypad.json`. `A` and `B` cannot do it, because on RB-01 they open pages.

**2c. RB-02, `rb-esp`, size S:** `SHOW` in `RB_Nav.c`: from the code to the tab with the table of `RB02_ScreenCodeRegister()`; a reverse lookup is new. `PGPREV` and `PGNEXT` do the same as `A` and `B`. Missing: `$RBDIA,1,SYS,no screen <code>`.

## Accepted when
- [ ] 2a: each button gives exactly one line of [part F](interfaces.md#f-lines-to-test-with); a port that is not read for 1 s gives nothing old later
- [ ] 2a: simulator: every screen, every pressed button, the text "SENT" for 2 s
- [ ] 2a: the other templates build, and `simulator/screenshots.py check` shows no change
- [ ] 2b: each of the 16 screens on a default display, in three shapes; a wrong code changes nothing
- [ ] 2c: each code on a full image and on a one-instrument image; during a question on the screen: it is cancelled first
- [ ] bench: RB-12 on an RB-01, then on an RB-02 without touch on its OTG port: every button

## Not included
Names of displays (step 3), panels, altitude bug. Autopilot and radio: [step 4](step4-rb12-commands.md) and [step 5](step5-rb12-status.md).
