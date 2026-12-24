# RBP-005: Dim the RB-01 display at night

State: draft, parked · Repository: `roastbeef` · Issue: [roastbeef #249](https://github.com/xiaprojects/roastbeef/issues/249) · Owner: xiaprojects

**Parked on 2026-12-24 by the function owner. Do not start.** No code exists. The full technical
record, and how to take it up again, is in the design document below.

## Problem
RB-01 cannot be dimmed from its own pages. The instrument pages are dark, but the map and the
synthetic view are bright: about 65 % and 53 % of a white screen, against about 10 % for the
six-pack (rendered pixels, not measured on a panel). In a dark cockpit that is glare.

## Requirements
- RBP-005-10: The pilot shall turn Night on and off with one Switchboard key, by touch and with the
  knob. The key shall show the state.
- RBP-005-20: Night shall dim the whole page. At the default strength, 70 %, the map shall give at most
  10 % of the light of a white screen.
- RBP-005-30: Every control shall work the same while dimmed.
- RBP-005-40: The alert balloon and the alert sounds shall not be reduced.
- RBP-005-50: Night shall not change a colour into another one: red, amber and green keep their
  meaning.
- RBP-005-60: Night shall belong to one display and shall not dim any other.
- RBP-005-70: The display shall start in Day, and shall be in Day if the state cannot be read.
- RBP-005-80: The strength shall be set per display and shall be at most 80 %. A missing or invalid
  value shall give the default or the limit, never a black screen.

## Impact
| Impact | Answer |
|---|---|
| Safety | Night left on in daylight can make the display unreadable: assess it in the hazard assessment before the code is written. Alerts keep full brightness; a fault gives Day |
| Pilot | One Switchboard key, and a strength setting for each display |
| Shared data | No contract changes, see Interfaces |
| Privacy and security | None: the state stays in the browser |
| Manuals | RB-01 A: the Switchboard and the display settings |
| Certification records | `roastbeef`: the hazard assessment, and new display requirements |

## Verification
Automated at 480x480 and 1024x600. The bench and flight checks under "Accepted when" come on top.

| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-005-10 | test | touch and knob, state on the key |
| RBP-005-20 | test | rendered light of the map; the panel itself on the bench |
| RBP-005-30 | test | controls used while dimmed |
| RBP-005-40 | test | balloon pixels and alert sound, Day against Night |
| RBP-005-50 | test | rendered colours, Day against Night; readability on the bench |
| RBP-005-60 | test | two displays |
| RBP-005-70 | test | start, and unreadable state |
| RBP-005-80 | test | missing, invalid and too high values |

## Already there
The measurements, the design and the rejected options, in
[`roastbeef/docs/tech-debt/day-night-mode.md`](https://github.com/xiaprojects/roastbeef/blob/master/docs/tech-debt/day-night-mode.md).
The Switchboard display toggles in `web/RB-01/plates/js/switchboard.js`, and the per-display
settings in `web/RB-01/addons/js/settings.js`.

## Interfaces
None of the [contracts](../docs/contracts.md) changes. The state stays in the browser. The
Switchboard list accepts one more display toggle name, `DISPLAY_NIGHT`: an older display shows a key
that does nothing.

## Accepted when
- The hazard assessment (FHA) covers Night left on in daylight, before the code is written.
- Automated tests cover each requirement at 480x480 and 1024x600.
- Bench: the load on the map and the synthetic view is acceptable, the display is in Day after a
  power cycle, every limit colour is readable in a dark room, and the strongest dimming is still
  readable in daylight.
- Flight: one night flight, with a report.

## Not included
A light day theme, a red-only mode, the panel backlight, a darker map or synthetic view, automatic
switching at sunset, the round instruments.

## Decided
By the function owner, 2026-12-24:

1. Strength 70 % by default (about 7 % of the light left), 80 % at most (about 3 %). Both are to be
   confirmed on a real panel at the bench check.
2. The alert balloon stays at full brightness.
3. The key is on the Switchboard only, for the first version.
