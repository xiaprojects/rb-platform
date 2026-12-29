# Remote control of the displays, in five steps

[RBP-015](../../requirements/RBP-015-display-navigation.md), steps 1 to 3 · [RBP-016](../../requirements/RBP-016-rb12-autopilot-radio.md), steps 4 and 5 · [the lines](interfaces.md) · [all commands between devices](../device-commands.md)

**State, 2026-12-29: planned.** No code. Step 1 is issue [#10](https://github.com/xiaprojects/rb-platform/issues/10), with one sub-issue in each repository. Steps 2 to 5 have no issue yet.

A knob, four buttons or a small touch display change what another display shows. Each step is useful alone, and the next one changes nothing in it.

```text
 step 1   RB-11 knob ──  $RBCMD,NAV,,UP ───────────►  RB-01 ─► the default display
                                          or ──────►  RB-02 itself

 step 2   RB-12 touch ─  $RBCMD,NAV,,PGNEXT ───────►  RB-01 ─► the default display
                         $RBCMD,SHOW,,MAP ─ or ────►  RB-02 itself

 step 3   RB-12 touch ─  $RBCMD,SHOW,tablet,MAP ───►  RB-01 ─► the display "tablet"
                      ◄─  $RBSTA,DSP,1,2,tablet,… ──  RB-01

 step 4   RB-12 touch ─  $RBCMD,AP,HOME  COMSWAP ──►  RB-01 ─► autopilot guidance, radio

 step 5   RB-12       ◄─  $RBSTA,AP  HOME  COM ─────  RB-01
```

| Step | What the pilot gets | Work | Cost |
|---|---|---|---|
| **1** | a knob and buttons A B C D that work one display | [1a RB-11 sends](step1a-rb11-knob.md), [1b RB-01 obeys](step1b-rb01-default-display.md), [1c RB-02 obeys](step1c-rb02-navigation.md) | S, L, M + M |
| **2** | RB-12: the same keys, and any screen with two taps | [RB-12, RB-01 and RB-02](step2-rb12-default.md) | L, S, S |
| **3** | RB-12: choose which display, and see what it shows | [RB-01 list, RB-12 selection](step3-rb12-display-list.md) | M, M |
| **4** | RB-12: stop the autopilot guidance, go home, swap the channels, dual watch | [RB-01 obeys, RB-12 screens](step4-rb12-commands.md) | L, M |
| **5** | RB-12: autopilot state, active and standby channel | [RB-01 sends, RB-12 shows](step5-rb12-status.md) | M, S |

1a, 1b and 1c can start on the same day: each is tested with the [lines](interfaces.md#f-lines-to-test-with), without the others. Step 2 needs 1b and 1c. Step 3 needs step 2. After step 3 the order is 5a, 4a, then 5b and 4b together: the buttons need the status.

## How it is decided which display moves

RB-11 does not know the displays, so it sends an **empty name**. The receiver decides:

- an **RB-02** has one screen: empty means itself;
- an **RB-01** has several: empty means the display where the pilot switched on **"This display is the default"**. It is off everywhere at first, so a new knob does nothing
  until the pilot wants it. That switch is also the permission.

## The wire to an RB-02

RB-01 is a USB host: an RB-11 or RB-12 is plugged in, and added once in its settings. An RB-02 has an **OTG port**: it can be the host too. Its firmware of
today uses that port only as a device, like the RB-11 and the RB-12, and two devices cannot talk. So the RB-02 needs an image where it is the host.

| Choice | Good | Bad |
|---|---|---|
| **1. The OTG port, RB-02 as USB host. Chosen (owner, 2026-12-29)** | one cable, the GPS input stays free, nothing special in the RB-11 or RB-12 | new code; that image has no console and no data on USB, and cannot be plugged into an RB-01. It builds; not tried on a board |
| 2. Reserve: a serial wire from the RB-11 to the GPS input of the RB-02 (GPIO 44), 3.3 V, 9600 baud. | nearly no new code; the lines are the same | the GPS uses that input: only for an RB-02 without a GPS on it |
| 3. The GPS into the RB-11, which sends both on one wire | GPS and knob together | RB-11 needs one more pin and a mixed output; if the RB-11 fails, the GPS is lost |

Step 1c has two parts. Part 1 obeys the lines, from a PC on USB or from the GPS input. Part 2 makes the RB-02 the host.

**Power:** the [wiring diagram](https://github.com/xiaprojects/rb-esp/wiki/Wiring-Diagram) of the 2.8 inch RB-02 has a 5 V and GND rail from the DC-DC converter, and a USB female socket on it with D+ and D-. The knob or the RB-12 is
plugged in there and takes its power from the rail. The diagram is for the 2.8 inch board: check the others before their image is made.

## Can a builder do it? Checked on 2026-12-29
Each page was compared with the published code of the three repositories, and the doubtful parts were tried on a PC. Nothing was tried on a board.

| Part | Can be built from these pages | Found, and now in the page |
|---|---|---|
| 1a | yes | – |
| 1b | yes, larger than first written: M became L | a knob was never opened, or could be taken as the GPS; as a sensor it was closed after 2.5 s of silence |
| 1c part 1 | yes | a switch is needed in the simulator too |
| 1c part 2 | yes; the first try on a board decides | the USB host builds, 44 KB; one line of the example must not be copied |
| 2, 3 | yes, after step 1 | `A` and `B` do not turn pages on RB-01: two new keys |
| 4 | yes, after the owner's agreement in the issue | home is an example airfield until it is set; the radio code must leave the web request first; an NMEA radio with its own port is written to the wrong port |
| 5 | yes | the autopilot keeps old numbers when the GPS is lost |

**What the owner publishes first:**

- [ ] these pages and the requirements: every issue points to them
- [ ] `rb-esp`: the commits that are still local, before 1c and step 2 start. They change the same files
- [ ] `roastbeef`: the changes to the Displays page before 1b, and to the autopilot before 4a and 5a
- [ ] the sources of the manuals: an outside builder cannot change them today, and writes the text in the pull request instead

A builder needs: for 1a an ESP32-C3, a knob and four buttons; for 1b a Linux PC, and an RB-01 for the bench; for 1c the simulator, and a 2.8 inch RB-02 for part 2; for steps 2 to 5 a 2.8 inch round touch board, and a radio for the bench of step 4.

## Open decisions
Decided on 2026-12-29: the keys on RB-01 follow the JavaScript mapping, the QNH stays on `UP` and `DOWN`, two defaults are allowed ([RBP-015](../../requirements/RBP-015-display-navigation.md#decisions)).
STOP needs the same permission as HOME, and "primary and secondary" are the active and the standby channel ([RBP-016](../../requirements/RBP-016-rb12-autopilot-radio.md#decisions)).
Open: only the questions of RBP-011 to RBP-014, which are later.

## Before this and after this
This replaces, for **navigation**, what [cockpit controls](../cockpit-controls/README.md) planned: `KEY`, `DSPKEY` and `DSPPAGE` become `NAV` and `SHOW`, and the list of allowed devices becomes the default switch.
Steps 4 and 5 replace its `COMSWAP` and `$RBSTA,COM`. Still planned there, for later: the altitude bug, choosing a channel, the QNH.
