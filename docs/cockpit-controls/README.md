# Cockpit controls for builders

> **Start with [the five steps](../display-control/README.md)** (2026-12-29): a knob, then an RB-12, that move the pages of a display, then work the autopilot and the radio. They replace CC3 to CC12 here. CC1, CC2 and the phone app, CC16 to CC19, are not touched by them. The other values (altitude bug, choosing a channel, QNH) are planned again later.

Control RB-01 without touching its screen: from a tablet, from real knobs and keys, or from a small new display, RB-12. And control an RB-02 without touch
from a phone, Android or iOS. The work is split into nineteen packages. Take one; you do not need to know the others.

**State, 2026-12-29: proposed.** No code before the owner sets the requirement to "ready" and the package has its issue.

| Read | For |
|---|---|
| this page | what comes first and why, choosing a package |
| your package, `cc…md` | what to build and test |
| [interfaces.md](interfaces.md) | what the packages promise each other. Do not change it alone |
| [RBP-011](../../requirements/RBP-011-remote-displays.md), [RBP-012](../../requirements/RBP-012-control-node.md), [RBP-013](../../requirements/RBP-013-rb12.md), [RBP-014](../../requirements/RBP-014-phone-remote-rb02.md) | the requirements and the impacts |

## The four ways

| | A. Browser | B. Knobs and keys, RB-11 | C. RB-12 | D. Phone app |
|---|---|---|---|---|
| Is | any tablet on `#/addons/displays` | ESP32-C3 on USB | round display on USB | Android or iOS, over Bluetooth |
| Controls | RB-01 displays | RB-01 | RB-01 | **an RB-02 without touch, with or without an RB-01** |
| Sends | `PUT /remote/voice` | `$RBCMD,KEY`: what the hand did | `$RBCMD` with a value | the `$RBCMD` of RBP-008 |
| Shows the state | yes, from the list of displays | no | yes, from `$RBSTA` | yes, from `$RBSTA` of the RB-02 |
| Who is let in | anybody on the Wi-Fi | a device allowed on RB-01 | a device allowed on RB-01 | a phone paired with the digits on the RB-02 |
| Hardware to buy | none | one small board, knobs, keys | one display that `rb-esp` has already | none |
| Requirement | RBP-011 | RBP-012 | RBP-013 | RBP-014 |

## What we build, by priority and cost

Cost is the size of the pull requests: S small, M normal, L to discuss while it grows. "built" is `roastbeef` #311, not on the bench yet.

| Function | A | B | C | Cost | Priority | Why |
|---|---|---|---|---|---|---|
| Turn and push the knob of a display | built | yes | yes | S after the gate | **P1** | works every page that has a knob, at once |
| Page before and after; open a page | built, CC2 | yes | yes | S | **P1** | what pilots do most |
| Open and close panels and bars | CC1 | yes | yes | S | **P1** | the other half of "show me that" |
| Altitude bug | its own page | yes | yes | S | **P1** | RB-01 keeps one value for all displays already |
| Radio: standby and swap | its own page | swap | yes | M | **P1** | the most reached-for control after the page |
| Radio: tune with a knob on the panel | – | yes | – | S | P2 | after the swap is flown |
| QNH | – | yes | yes | L | P2 | [each display has its own today](cc15-shared-qnh.md) |
| Keypad, 16 keys | – | CC6 | – | S | P2 | only more keys |
| RB-12 with a knob | – | – | CC11 | M | P2 | needs a board to be chosen |

**D, on the RB-02 itself.** What can be sent is what [RBP-008](../rbp-008/README.md) builds in the RB-02; D adds the radio and the two apps.

| Function | Cost | Priority | Why |
|---|---|---|---|
| The Bluetooth link, with a measurement first | L | **P1** | without it there is nothing; the measurement can stop the plan early |
| Change the page, light | S after the link | **P1** | a unit without touch shows one page for ever |
| QNH, by hand or automatic | S after the link | **P1** | today it cannot be set at all |
| Units, heading source | S after the link | **P1** | the same |
| Compass calibration, gyro calibration, mounting | M | **P1** | today impossible without an RB-01 |
| Speed dial | S | **P1** | the same |
| The other images without touch; 1.7 and 1.8 inch | S each | P2 | after the first has flown |
| Timers, G-meter reset, compass swing | S each | P2 | when RBP-008 has its P2 commands |

## Later

Each needs its own requirement first.

| Function | Waits for |
|---|---|
| Radio volume and squelch | one meaning in all radio drivers |
| Timers: start, stop | – |
| Acknowledge an alert | RB-01 has no acknowledge yet |
| Type a frequency with digits | CC6 |
| Heading bug | RB-01 has none |
| Night light with a key | [RBP-005](../../requirements/RBP-005-night-dimming.md), parked |
| "This display takes no remote control" | – |

**Not without the owner's yes, written before the code:** autopilot, electrical switches, push to talk, shutdown.

## The packages

| Package | Priority | Repository | Result | Size | Needs |
|---|---|---|---|---|---|
| [CC1](cc01-panels.md) | P1 | `roastbeef` | open and close the panels of another display | S | Nothing |
| [CC2](cc02-pages.md) | P1 | `roastbeef` | a word for every page | S | Nothing |
| [CC3](cc03-rb01-controls.md) | P1 | `roastbeef` | RB-01 obeys knobs and keys | L | Nothing. [CC1](cc01-panels.md) for the panel functions |
| [CC4](cc04-controls-page.md) | P1 | `roastbeef` | the settings page for knobs and keys | M | Nothing, with made-up data. CC3 for the end |
| [CC5](cc05-rs-control-node.md) | P1 | `rb-remote-sensor` | RB-11 with knobs and keys | M | Nothing |
| [CC6](cc06-rs-keypad.md) | P2 | `rb-remote-sensor` | a 4 by 4 keypad on RB-11 | S | CC5 |
| [CC7](cc07-rb01-status.md) | P1 | `roastbeef` | RB-01 sends its state to RB-12 | M | Nothing |
| [CC8](cc08-rb01-value-commands.md) | P1 | `roastbeef` | RB-01 obeys RB-12 | M | CC3 (the gate). CC1 for the panels |
| [CC9](cc09-esp-link.md) | P1 | `rb-esp` | RB-12: the link to RB-01 | M | Nothing |
| [CC10](cc10-esp-screens.md) | P1 | `rb-esp` | RB-12: the product and its screens | L | CC9 |
| [CC11](cc11-esp-knob.md) | P2 | `rb-esp` | RB-12 with a knob | M | CC10, and **the owner chooses the board** |
| [CC12](cc12-fake-devices.md) | P1 | `roastbeef` | a pretend control node and RB-12, for tests | S | RBP-008 [WP10](../rbp-008/wp10-fake-device.md), or make its first part here |
| [CC13](cc13-manuals.md) | P1 | `rb-manuals` | the manuals | M | Draft now, final after CC4, CC10, CC18 and CC19 |
| [CC14](cc14-bench.md) | P1 | none | the bench test | M | CC1 to CC10 for A to C, CC16 to CC19 for D. Each way can be tested alone |
| [CC15](cc15-shared-qnh.md) | P2 | `roastbeef`, then `rb-esp` | one QNH for all displays, and a knob for it | L | CC3, CC7, CC8, and **a decision of the owner** |
| [CC16](cc16-esp-ble.md) | P1 | `rb-esp` | RB-02 without touch: the Bluetooth link | L | Part 1: nothing. Part 2: RBP-008 [WP3](../rbp-008/wp03-esp-parser.md) and [WP4](../rbp-008/wp04-esp-commands.md) |
| [CC17](cc17-esp-ble-state.md) | P1 | `rb-esp` | RB-02 tells the phone its state | M | RBP-008 [WP4](../rbp-008/wp04-esp-commands.md) |
| [CC18](cc18-android.md) | P1 | `rb-avionics-remote-android` | the Android app controls an RB-02 | L | Nothing, with a pretend link. CC16 and CC17 for the end |
| [CC19](cc19-ios.md) | P1 | `rb-avionics-remote-ios` | the iOS app controls an RB-02 | L | Nothing, with a pretend link. CC16 and CC17 for the end |

```text
 roastbeef         CC1 panels ──┐
                   CC2 pages    ├──────────────► A is ready
                   CC3 gate, keys ─┬─► CC4 page ─┐
 rb-remote-sensor  CC5 node ───────┼─────────────┴► B is ready ─► CC6 keypad
 roastbeef         CC7 status ─────┤
                   CC8 commands ◄──┘ ────────────┐
 rb-esp            CC9 link ─► CC10 screens ─────┴► C is ready ─► CC11 knob
 roastbeef         CC12 pretend devices: helps CC3, CC4, CC7, CC8
                   CC13 manuals, CC14 bench: at the end       CC15 QNH: owner first

 rb-esp            CC16 part 1, measure ─► RBP-008 WP3, WP4 ─► CC16 part 2, CC17 ─┐
 Android, iOS      CC18, CC19 with a pretend link ───────────────────────────────┴► D is ready
```

**Ten can start on the same day:** CC1, 2, 3, 4, 5, 7, 9, 18, 19, and part 1 of CC16. CC12 too, if somebody has RBP-008 WP10 or makes its first part.
The way A gives something to pilots after two small packages, B after three more, C after four more.
D does not wait for A, B or C, but it waits for WP3 and WP4 of RBP-008. If the measurement of CC16 fails, CC18 and CC19 stop: start them after it, unless the builder accepts that.

## Who touches which file

| File | Packages | How to stay apart |
|---|---|---|
| `roastbeef/main/controls.go` | CC3, CC8 | CC3 first |
| `roastbeef/main/rbdsp.go`, `remotesensor.go` | CC3, RBP-008 WP5 and WP8 | one field, one `else if` |
| `roastbeef/web/RB-01/addons/settings.html`, `js/settings.js` | CC4, RBP-008 WP6 and WP9 | a section of its own |
| `roastbeef/web/RB-01/addons/displays.*` | CC1 | after the owner has published the open work there |
| `rb-esp/main/RB/RB_Usb.c`, `RB02_GUIHelpers.c`, `RB02_Defines.h` | CC10, RBP-008 WP1 and WP4 | behind `RB_ENABLE_CONTROLLER` |
| the command queue of `rb-esp` | CC17, RBP-008 WP4 | WP4 first; an entry gets an origin |
| `rb-remote-sensor/components/rs_core/src/rs_sentence.c` | CC5, RBP-008 WP2 | field 19 only |

The numbers under "Tags" in each package are reserved for it. In `rb-esp` and the two apps the tag is the RBP number itself.

## Start

As for [RBP-008](../rbp-008/README.md#start): do the [tutorial](../tutorial/README.md) steps 1 and 2 once, write "I take this" in the issue of the package, then

```bash
cd ~/rb-avionics/rb-platform && git pull
tools/start_work.sh --repo <repository> https://github.com/xiaprojects/rb-platform/issues/<number>
```

Give the agent [the prompt of RBP-008](../rbp-008/README.md#the-prompt), with these changes: the package is CCn; the pages of step 1 are `docs/cockpit-controls/README.md`, the
file of the package and `interfaces.md` there; the requirement is the one that the package names.

## Rules that matter most here

- **Safety impact** is written in the first line of each package. "Yes" goes at the top of the pull request, and the owner approves it by hand.
- **Not allowed is the default**, for a device and for a function.
- **What was sent is not what is set.** Show only what RB-01 reports.
- **Late is worse than lost.** Never send a control action again, never keep one for later.
- **RB-01 never passes a command on.** The only radio way to a device is D: a paired phone, directly to its RB-02.
- **Test first**, the bad input as much as the good. Invented serial numbers only.
- The plan was checked against the code on 2026-12-28. If they disagree, stop and write it in the issue.

## Done means

The same list as in [RBP-008](../rbp-008/README.md#done-means).

## For the owner

1. Say yes or no to the open questions at the end of RBP-011 to RBP-014, and set each to "ready".
2. Confirm that Bluetooth may carry commands to an RB-02: it changes a published rule ([remote-commands.md](../remote-commands.md#who-does-what)).
3. Publish these pages, then make one issue for each package. CC11 and CC15 wait for a decision.
4. Publish the open work in `roastbeef/web/RB-01/addons/displays.*` before CC1 starts.
5. For each pull request with a safety impact: your approval by hand.
