# RBP-017: Traffic and projected paths on the 2D radar and the 2D map

State: ready
Repository: `roastbeef`, `rb-esp` (the RB-02 radar page is in the closed traffic module) · Issue: #18 · Owner: xiaprojects

## Problem
The 2D map and the 2D radar show where the aircraft and the traffic are, not where they will be. The pilot has to imagine where a
turn ends, whether the track passes clear of an airspace, and which way each target is going.

What exists today (published versions, 2026-12-30):

| | RB-01 radar | RB-01 map | RB-02 radar | RB-02 map |
|---|---|---|---|---|
| A. Traffic | **yes** | **yes** | **yes** | missing |
| B, D. Own path, curved in a turn | missing | missing | missing | missing |
| C. Traffic paths | missing | missing | missing | missing |

On RB-01, A therefore needs no new code: it is covered by `RB-HLR-TRF-150` to `-350`. RB-01 has a straight 60 s path in the 3D
synthetic view only.

## Requirements
"The path" is where an aircraft will be from now until the projection time, if it keeps its present ground speed and turn rate.
"The projection time" is the setting of -20 (RB-01) or -50 (RB-02), 1 minute by default. The numbers and formulas are in
[Calculation](#calculation), the look in [Look](#look).

**RB-01, own aircraft**

- RBP-017-10: `roastbeef` shall draw on the 2D map the path of the own aircraft, from its position, along the GPS track, as long as the
  distance flown in the projection time at the GPS ground speed.
- RBP-017-12: `roastbeef` shall draw the path curved, to the side of the turn, when the GPS track turns at 2.0°/s or more, until it turns at
  less than 1.0°/s, and straight otherwise. (Decided by the owner on 2026-12-30, after recorded flights: with 1.0 and 0.5 the line bent about
  16 times per hour of cruise without a turn.)
- RBP-017-14: `roastbeef` shall take the turn rate from the GPS track of the fixes of the last 5 s, at least 3, each fix counted once,
  also across north, and shall draw the path straight while there are fewer.
- RBP-017-16: `roastbeef` shall end a curved path where it has turned 360°, also when the projection time is longer.
- RBP-017-18: `roastbeef` shall draw no path of the own aircraft without a GPS fix, when the last fix is older than 3 s, or below 30 kt of ground
  speed; once removed for speed, it shall come back at 35 kt.
- RBP-017-20: `roastbeef` shall keep the projection time in `stratux.conf` as `Projection_Minutes`, a whole number from 0 to 20, 1 when it is
  missing, 0 for no path at all; it shall refuse another value sent to `/setSettings`, and use 1 for one found in the file and log it.
- RBP-017-22: `roastbeef` shall redraw the path within 1 s of each fix, and let the pilot switch it off on the map, with the other layers.
- RBP-017-24: `roastbeef` shall draw the same path on the 2D radar, cut at the edge of the outer ring.

**RB-01, traffic**

- RBP-017-30: `roastbeef` shall draw on the 2D map the path of each target, straight, at its reported speed and track, for the projection time.
- RBP-017-32: `roastbeef` shall draw the same on the 2D radar for each target it shows, cut at the edge of the outer ring.
- RBP-017-34: `roastbeef` shall draw no path for a target without a valid position or a valid speed and track, whose last report is 6 s old or
  older, that is on the ground, or that is a vessel.
- RBP-017-36: `roastbeef` shall let the pilot switch the paths of the traffic off on the map without switching off the targets or the own path.

**RB-02**

- RBP-017-50: `rb-esp` shall keep the projection time in the settings of the device, with the values and the default of -20, and let the pilot
  change it on the device.
- RBP-017-52: `rb-esp` shall draw on the GPS map the path of the own aircraft by the rules of -10 to -18, and redraw it within 1 s of each fix.
- RBP-017-54: `rb-esp` shall draw on the GPS map, in images that have both the map and the traffic, each target that its radar page would show,
  with its relative altitude, and remove it when the radar page would.
- RBP-017-56: `rb-esp` shall draw on the GPS map the path of these targets by the rules of -30 and -34, where a missing speed or track counts as
  not valid, not as 0.
- RBP-017-58: `rb-esp` shall draw on the radar page the path of the own aircraft and of the targets, by the same rules, and no own path in an
  image that has no GPS track and speed.

## Calculation
One rule for both products, so that two displays side by side show the same line. `V` ground speed, `χ` true track, `ω` turn rate (right
positive), `t` time; north and east from the aircraft:

- straight: `north = V·t·cos χ`, `east = V·t·sin χ`;
- curved, `R = V/ω` with `ω` in radians: `north = R·(sin(χ+ω·t) − sin χ)`, `east = R·(cos χ − cos(χ+ω·t))`.

Points at most 5° of turn apart. Both test suites use this table, with a tolerance of 0.01 NM:

| V | χ | ω | t | north, NM | east, NM |
|---|---|---|---|---|---|
| 120 kt | 000 | 0 | 10 min | 20.000 | 0.000 |
| 120 kt | 090 | 0 | 10 min | 0.000 | 20.000 |
| 120 kt | 000 | +3°/s | 30 s | 0.637 | 0.637 |
| 120 kt | 000 | +3°/s | 60 s | 0.000 | 1.273 |
| 120 kt | 000 | −3°/s | 30 s | 0.637 | −0.637 |
| 120 kt | 000 | +3°/s | 10 min | ends at 120 s, back at the aircraft | |

**Why the curve ends at 360°.** At the default of 1 minute the standard 3°/s is half a turn. With a longer time, 10 minutes for example,
it is five turns on the same circle: after the first one nothing new is drawn.

**Why not 0.** (Written for the first proposal, 1.0°/s. Recorded flights then led to 2.0 and 1.0°/s.) The terrain function of RB-01 projects a turn from 1.0°/s. A small error grows with the time: 0.3°/s of GPS noise would bend a
straight flight by 18° in 1 minute, and by 180° in 10. To be confirmed on recorded flights (see Verification).

**Why not `GPSTurnRate`.** RB-01 works it out only while no IMU is connected, and it is 0 otherwise (`main/terrain.go`, `turnRate()`).

**What the line is not.** It assumes that nothing changes. In wind a steady bank does not draw a circle over the ground. It says nothing about
altitude: two lines that cross are not a conflict, and two that do not cross are not a separation.

## Look
| | Own path | Traffic path |
|---|---|---|
| Line | solid, cyan, with a thin dark edge so that it reads on a light map | solid, thinner, in the colour of the target |
| Order | above the map, the terrain and the glide range, below the symbols and labels | below the own path |
| Marks | one across the line at each minute, left out where they would be closer than 12 px; the minutes at the end of a whole path | none |

Magenta stays for the glide range, red and yellow for warnings. No sound, no alert and no change of colour comes from these lines.

What others do:

- Garmin: a solid cyan track vector with a selectable time. It follows a turn, up to 90°, only at 30 and 60 s, and
  is [a straight line at 2 and 5 min](https://www8.garmin.com/manuals/webhelp/GUID-7317DC85-4516-4684-BBAF-FD7BE84D5E86/EN-US/GUID-AB3CBD57-E074-4A44-AEEF-2F9E1CB588C5.html).
  Older guides, seen in search results only, go up to 20 min.
- Garmin traffic: a vector with the reported track and speed over the ground, and
  [none when the data is not enough](https://www8.garmin.com/manuals/webhelp/GUID-7317DC85-4516-4684-BBAF-FD7BE84D5E86/EN-US/GUID-863825BB-97BF-40FD-A215-F5354A7511D8.html).
- Boeing 737, seen in search results only: a curved trend of 30, 60 and 90 s in segments, fewer at short range.
- FAA AC 20-172B, Appendix 2, has the symbols for traffic displays. It could not be opened: **to be read before the traffic steps**.

The default of 1 minute is therefore the same as Garmin's, and there a curve is usual. A curve over a longer time, which the pilot can set, is
**longer than what these products draw**: the 360° limit and the minute marks are there to keep it readable.

## Impact
| Impact | Answer |
|---|---|
| Safety | **Yes.** A wrong or old line can mislead about airspace, terrain or traffic. Mitigations: no line without a current fix or report (-18, -34), hysteresis against flicker (-12, -18), no alert. Nothing else uses the lines: terrain alerts, autopilot and voice do not change. Related rows of the RB-01 hazard assessment: FHA-NAV-2, FHA-TRF-2. A new row for a misleading projection is needed, its class for the owner |
| Pilot | New lines on two pages of each product. More clutter with much traffic: 1 min at 450 kt is 7.5 NM, and 75 NM if the pilot sets 10 min, so the layer can be switched off (-36). No new action in flight |
| Shared data | One new setting, `Projection_Minutes`, in `/getSettings` and `/setSettings`. An old display ignores it; a new display with an old daemon uses 1. No sentence changes. RB-02 has its own setting: it does not read `stratux.conf` |
| Privacy and security | None. Nothing leaves the aircraft |
| Manuals | RB-01, RB-02 and RB-07 pilot manuals: radar and map pages, what the line is not, the setting. The text is prepared in [manual-notes.md](../docs/rbp-017/manual-notes.md) and goes into a manual when its step is built |
| Certification records | `roastbeef`: new `RB-HLR` requirements, one FHA row, `docs/settings-reference.md`. `rb-esp`: its FHA |

`Projection_Minutes` is 1 also after an update, so the lines appear without being switched on. This is an exception to
["missing means as before"](../docs/parallel-work.md#a-switch-for-a-function), because the owner asked for 1 as the default.

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-017-10 | test | Display test: end point from the table, at 0°, 44° and −33° of latitude |
| RBP-017-12 | test | Display test: left, right, 0.9 / 1.5 / 2.0°/s rising and falling |
| RBP-017-14 | test | Display test: 359° to 001°, the same fix sent ten times, 2 fixes, an IMU connected with `GPSTurnRate` 0 |
| RBP-017-16 | test | Display test: 3°/s for 10 min ends after one turn |
| RBP-017-18 | test | Display test: fix lost, last fix 3 s old, 29 / 32 / 35 kt both ways |
| RBP-017-20 | test | Go: missing, 0, 1, 20, 21, −1, 1.5, a text. Display test: 0 draws nothing |
| RBP-017-22 | test | Display test: time to redraw; layer off, kept after a reload |
| RBP-017-24 | test | Display test: same shape as on the map, at each range, cut at the ring |
| RBP-017-30 | test | Display test: end point for three targets |
| RBP-017-32 | test | Display test: only for targets inside the range and the altitude band |
| RBP-017-34 | test | Display test: each case alone, age 5 s and 6 s, a report that stops |
| RBP-017-36 | test | Display test: layer off, targets and own path stay |
| RBP-017-50 | test | Host test: limits, default on a device that never stored it, kept after power-off |
| RBP-017-52 | test | Host test: the table and the cases of -12 to -18. Screenshot of the simulator |
| RBP-017-54 | test | Host test: position on the tile, age, altitude band. Screenshot of the simulator |
| RBP-017-56 | test | Host test: empty speed, empty track, 0 kt, age 5 s and 6 s |
| RBP-017-58 | test | Host test and screenshot, run where the closed module is available: GitHub does not have it |

**On recorded flights, before the owner approves step 1:** replay at least three flights and report how often the path changes between
straight and curved in cruise, in the circuit and in a thermal or a hold. If it flickers in cruise, change the limits here first.

## Plan
One issue and one pull request for each step. Each can be merged alone.

**RB-01** (`roastbeef`)

| Order | Step | Requirements | Size | Issue |
|---|---|---|---|---|
| **1, next in the queue** | Own curved path on the 2D map, and the setting | -10 to -22 | M | [roastbeef #390](https://github.com/xiaprojects/roastbeef/issues/390) |
| 2 | Own path on the 2D radar | -24 | S | [roastbeef #391](https://github.com/xiaprojects/roastbeef/issues/391) |
| 3 | Traffic paths on the map and the radar | -30 to -36 | M | [roastbeef #392](https://github.com/xiaprojects/roastbeef/issues/392) |

**RB-02** (`rb-esp`), after step 1 has shown that the rules are right:

| Order | Step | Requirements | Size | Issue |
|---|---|---|---|---|
| 4 | The calculation, the setting, own path on the GPS map | -50, -52 | M | [rb-esp #182](https://github.com/xiaprojects/rb-esp/issues/182) |
| 5 | Traffic and its paths on the GPS map | -54, -56 | M | [rb-esp #183](https://github.com/xiaprojects/rb-esp/issues/183) |
| 6 | Both paths on the radar page | -58 | M | in the closed module, by the maintainer |

Steps 2 and 3 need the calculation of step 1, and 5 and 6 that of step 4. Steps 1 and 4 touch no common file.

## Already there
| Where | What |
|---|---|
| `roastbeef/web/RB-01/plates/js/map.js` | layers of the map, glide range (`updateGlide`), traffic and trails, `situationUpdated` |
| `roastbeef/web/RB-01/plates/js/radar.js`, `plates/radar.html` | the turning card with an SVG for the traces: the lines belong there |
| `roastbeef/web/RB-01/js/glidereach.js` | example of a calculation in its own file, shared by several pages and tested alone |
| `roastbeef/main/terrain.go` `walk()`, `turnRate()` | a projected turn in Go. Do not change it: the terrain alerts use it |
| `roastbeef/main/gen_gdl90.go`, `managementinterface.go` | settings; `Terrain_Alerts_MinSpeedKmh` shows how a value is checked |
| `roastbeef/test/display/test_map_glide.py`, `test_radar_limits.py` | tests to start from |
| `rb-esp/main/RB/RB02_GPSMap.c` | the GPS map. Two limits below |
| `rb-esp/main/RB/RB02_SharedSettings.c` | settings changed by a button and by a command |

Limits of the RB-02 map, found by reading the code, not measured:

- The corners of a tile are kept in whole hundredths of a degree. At the largest zoom a tile is about 0.18° wide, so the own symbol can be
  several pixels wrong. A line from the symbol makes that visible: step 4 uses exact corners for symbol and line.
- The page redraws only after about 0.002° of movement (220 m), so the path needs its own refresh.

## Accepted when
- **built:** the tests above pass in each repository.
- **bench:** a recorded flight with turns, on an RB-01 and an RB-02 side by side, shows the same line on both.
- **flown:** a flight with straight legs, standard turns and a circuit; the pilot reports that the line is steady in cruise and helps in the turn.

## Not included
- Conflict detection, an alert or a colour from crossing lines.
- Curved traffic paths, or paths relative to the own aircraft.
- The 3D synthetic view: it keeps its own 60 s setting in `synthview.json`.
- Wind in the turn, and the path along an active route.
- Setting RB-02 from RB-01: later, with RBP-008.

## Decided by the owner, 2026-12-30
1. The projection time is 1 minute by default, configurable in `stratux.conf`. *(First 10 minutes, corrected the same day.)*
2. The own path is curved in a turn, from the GPS.
3. The own path on the RB-01 2D map comes first.
4. The curve goes on for up to one full turn, not 90°.
5. The limits are 2.0 and 1.0°/s of turn (changed on 2026-12-30), and 30 and 35 kt.
6. The traffic uses the same setting as the own path.

## Open questions
None. If the recorded flights of step 1 show that the limits of 5 are wrong, the owner decides again.
