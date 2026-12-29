# CC14: the bench test

[All packages](README.md) · Repository none · Requirements RBP-011 to RBP-014 · Tags none · Priority P1 · Size M · Safety impact: no · Needs: CC1 to CC10 for A to C, CC16 to CC19 for D. Each way can be tested alone

## Goal
To show on real hardware, on the ground, that the parts work together. After it the requirement of that way is `bench`.

## Where
A report in the issue of each requirement. You need an RB-01 with its display, a tablet, a control node, an RB-12, and a radio that RB-01 can tune. For D: an RB-02 without touch, with a compass chip, an
Android phone and an iPhone or iPad.
**Do not transmit.** Not in an aircraft that flies the same day.

## Steps
| # | Do | Expect |
|---|---|---|
| 1 | From the tablet: each panel and each page of the RB-01 display | only that display changes |
| 2 | Connect a new knob and turn it | nothing happens; the settings show it as not allowed |
| 3 | Allow it, set each function | each does what it says |
| 4 | Turn fast, 50 steps each way | back at the start |
| 5 | Pull the cable, turn, connect again | nothing moves by itself |
| 6 | Restart RB-01 | the knob works again, with no question |
| 7 | RB-12: page and panels of two displays | only the selected one |
| 8 | RB-12: altitude bug | the RB-01 display and the RB-12 show the same |
| 9 | RB-12: tune and swap | the radio itself shows the channel |
| 10 | Change the radio on the tablet between tuning and swapping on the RB-12 | the swap is refused, the RB-12 shows the new state |
| 11 | Pull the RB-12 cable at RB-01, with the RB-12 powered | within 3 s `---` and "no link" |
| 12 | Radio off | "not set", no wrong channel shown as set |
| 13 | An RB-09 on another port, commands sent | RB-01 obeys nothing of what it prints back |
| 14 | An RB-11 as attitude source, and a knob turned for 10 minutes | no gap and no change of source |
| 15 | Phone: pair with the digits, on Android and on iOS | the band covers no number; it goes away |
| 16 | A phone that is not paired, after 120 s | finds the unit, gets nothing, no digits appear |
| 17 | Every page and value, with each phone | the RB-02 changes, then the app shows it |
| 18 | Compass calibration from the phone, unit turned by hand | right in four directions, also after power-off |
| 19 | Walk away with the phone, come back | "not available" within 5 s; nothing is sent by itself |
| 20 | RB-01 on USB and a phone, both sending | each gets only its own answers |
| 21 | Attitude and compass for 30 minutes, phone connected, unit turned | same rate, no jump; heading as with the radio off |
| 22 | Aircraft radio on receive, phone connected | no noise that goes away with the phone |

## Must pass
- [ ] of the ways you test, steps 2, 5, 8 to 11, 13, 14, 16 and 18 to 21 pass. One that fails goes into the issue of its package

## Documents
Before you publish: no serial number, no registration, no place, no flight log. See [public content](../public-content.md).

## Not included
A flight: the owner decides when.
