# RBP-019: Collision check of the traffic, amber and red, on the radar and the map

State: draft
Repository: `roastbeef`, `rb-esp` (the RB-02 radar page is in the closed traffic module) · Issue: #23 · Owner: xiaprojects

## Problem
The radar and the map show where the traffic is, but not which target matters. The pilot has to compare every track and altitude in the head.

What a builder asked for, and what the code does today (read on 2026-12-30, not measured in flight):

| | Asked | RB-01 radar | RB-01 map | RB-02 radar | RB-02 map |
|---|---|---|---|---|---|
| 1 | Own symbol: an aircraft along the GPS track | yes, but also shown without a track (-10) | **done**, a ring without a track | aircraft, turned by the gyro and not by the GPS, or always north (-62) | a blue dot (-60) |
| 2 | Targets point along their track | **done**, a diamond without a track | **done**, the same | yes, but a missing track points north (-64) | no traffic yet: RBP-017-54 |
| 3 | Collision check for a time ahead that can be set | missing | missing | missing | missing |
| 4 | Risk: red | missing: all white | missing: colour of the receiver | missing: all black | missing |
| 5 | Larger cone: amber | missing | missing | missing | missing |

RB-01 already has two rough rules by distance alone, for other apps: the alarm level of `$PFLAA` and the alert bit of GDL90. They do not look at
the direction. They stay as they are (-34).

## The idea
**The cone.** Seen from the own aircraft, a target moves along its **relative** track: its movement minus ours. If that line passes through a circle
of radius `R` around us, the target will come closer than `R`. All directions that do so make a cone, half as wide as `asin(R / distance)`:

| Distance now | Red cone, `R` = 0.5 NM | Amber cone, `R` = 1.0 NM |
|---|---|---|
| 1 NM | ±30° | ±90° |
| 2 NM | ±14° | ±30° |
| 5 NM | ±6° | ±12° |

So "angle of collision" and "passes closer than `R`" are the same question. The plan asks the second one, because a cone of fixed degrees would be
miles wide far away and would miss a target close by.

**The altitude.** The same with the height: the target must also be within `H` feet of us **at the same moment**. A target that crosses our path
1000 ft above is no risk, unless it is coming down.

| Level | Colour | Will come closer than | and at the same moment within | in the next, with FLARM times |
|---|---|---|---|---|
| 3 | **red** | 0.5 NM | 400 ft | 15 s |
| 2 | **amber** | 1.0 NM | 850 ft | 20 s |
| 1 | as today | none of the two | | |
| 0 | as today | not checked: data is missing | | |

**The time is a setting:**

| Setting | Amber | Red |
|---|---|---|
| `off` | no check | |
| `flarm` | 20 s | 15 s |
| `tcas`, own altitude below 1000 ft | 20 s | 15 s |
| 1000 to 2350 ft | 25 s | 15 s |
| 2350 to 5000 ft | 30 s | 20 s |
| 5000 to 10 000 ft | 40 s | 25 s |
| 10 000 to 20 000 ft | 45 s | 30 s |
| 20 000 ft and above | 48 s | 35 s |
| `own` | 5 to 300 s, 60 if not set | the same, 30 if not set |

`own` is the "N minutes" of the first request. The sources are in [Why these numbers](#why-these-numbers).

> The colours help the pilot to look in the right place. They are no instruction to manoeuvre, and a target without a colour is not proved safe: it
> may turn, or not be received at all. The pilot looks outside.

## Requirements
"Checked" means: gone through the [calculation](#calculation). "The times" are the amber and the red time of the table above.

**RB-01, own symbol**

- RBP-019-10: `roastbeef` shall draw the own aircraft on the 2D radar as a ring instead of an aircraft while there is no GPS track, by the rule the
  map uses.

**RB-01, the check, in the daemon**

- RBP-019-20: `roastbeef` shall check once a second each target that has a position, is not the own aircraft, is not on the ground, is no vessel
  and was heard less than 6 s ago, and give it the level 3, 2, 1 or 0 by the calculation.
- RBP-019-22: `roastbeef` shall give a target without a known altitude level 2 when it will come closer than 0.5 NM, and never level 3.
- RBP-019-24: `roastbeef` shall give a target without a known speed or track level 2 while it is inside the amber limits now, and level 0
  otherwise.
- RBP-019-26: `roastbeef` shall give every target level 0 without a current GPS fix, without an own altitude, or below 30 kt of own ground speed;
  after a stop for speed the check shall start again at 35 kt.
- RBP-019-28: `roastbeef` shall raise a level when two checks in a row give the higher one, and lower it when the lower one has lasted 5 s;
  a target that can no longer be checked shall get level 0 at once.
- RBP-019-30: `roastbeef` shall send the level and the seconds until the limits are reached with each target on `/traffic` and `/radar`, within 1 s of a
  change of level, and on `/situation` whether the check works, cannot work, or is switched off.
- RBP-019-32: `roastbeef` shall take the times from the setting `Traffic_Conflict_Timing`, one of `off`, `flarm`, `tcas` and `own`; missing shall mean
  `off`, and any other value shall be refused and logged.
- RBP-019-33: `roastbeef` shall take the times of `own` from `Traffic_Conflict_AmberSeconds` and `Traffic_Conflict_RedSeconds`, whole numbers from 5 to
  300, refuse and log any other value, and use the amber time for red when the red one is longer.
- RBP-019-34: `roastbeef` shall not change its GDL90, FLARM and X-Plane outputs, and shall make no sound, because of a level.
- RBP-019-36: `roastbeef` shall write level and seconds of each target to the flight log.

**RB-01, the pages**

- RBP-019-40: `roastbeef` shall draw on the radar and on the map a target of level 3 in red inside a red square, and one of level 2 in amber inside an
  amber circle, above the other targets, with its direction still visible.
- RBP-019-42: `roastbeef` shall draw the projected path of a target of level 2 or 3 in the same colour.
- RBP-019-44: `roastbeef` shall show on the radar every target of level 2 or 3, also outside the range or the altitude band; outside the range at the
  outer ring, in its direction.
- RBP-019-46: `roastbeef` shall show on the map the text "TRAFFIC", in the colour of the highest level, while a target of level 2 or 3 is outside the
  visible part.
- RBP-019-48: `roastbeef` shall take the colour from a target whose last report is 6 s old or older, also when the messages stop.
- RBP-019-50: `roastbeef` shall show "NO TFC ALERT" on both pages while the check is switched on and cannot work, or its state is 3 s old or older.

**RB-02 family**

- RBP-019-60: `rb-esp` shall draw the own aircraft on the GPS map as an aircraft turned to the GPS track, and as a ring without a current fix or at
  3 kt or less.
- RBP-019-62: `rb-esp` shall turn the own aircraft on the radar page to the GPS track, and draw it as a ring when the image has none.
- RBP-019-64: `rb-esp` shall draw a target whose track was not received as a diamond, not as an aircraft to the north.
- RBP-019-70: `rb-esp` shall check the targets by the rules of -20 to -28, in images that have both traffic and GPS.
- RBP-019-72: `rb-esp` shall keep the timing and the two times of `own` in the settings of the device, with the values of -32 and -33 and `off` on a
  device that never stored them, and let the pilot change them on the device.
- RBP-019-74: `rb-esp` shall show the levels on the GPS map as in -40, -42, -46 and -48.
- RBP-019-76: `rb-esp` shall show the levels on the radar page as in -40, -44 and -48.
- RBP-019-78: `rb-esp` shall show "NO TFC ALERT" on both pages while the timing is not `off` and the check cannot work, always in an image without GPS.

## Calculation
**[reference.py](../docs/rbp-019/reference.py) is the calculation, in four short functions, and [cases.csv](../docs/rbp-019/cases.csv) has 35 encounters with their results.**
Go and C are tested against the same file: same level, seconds within 0.2. The reference was compared with a simulation in steps of 0.02 s on 1500
random encounters: no difference.

For each target, with `T` the red or the amber time in seconds:

1. **Where it is:** `east`, `north` in NM and `dz` in feet, target minus own. On RB-01 from `common.DistRect()`; on RB-02 `$PFLAA` brings it.
2. **How it moves, seen from us**, in NM/s, from ground speed in knots and true track:
   `ve = (kt·sin(trk) − own_kt·sin(own_trk)) / 3600`, `vn` the same with `cos`. In height `w = (fpm − own_fpm) / 60` ft/s.
3. **When it is inside the circle:** solve `|(east, north) + (ve, vn)·t| = R`. With `a = ve² + vn²`, `b = east·ve + north·vn`, `c = east² + north² − R²`:
   from `(−b − √(b² − a·c)) / a` to `(−b + √(b² − a·c)) / a`. Never, if the root is of 0 or less. If `a` is below (1 kt)², the distance does not change: always if
   `c < 0`, else never.
4. **When it is within the height:** from and to of `|dz + w·t| < H`, the same way. If `w` is below 1 ft/min: always or never.
5. **Both at once, between now and `T`:** `start` = the latest of 0 and the two "from", `end` = the earliest of `T` and the two "to". `start < end` means yes,
   and `start` is the seconds of -30.
6. First with the red limits and the red time, then with the amber ones. The first yes is the level.

If the height is not known, the amber time is used with the small circle.

A climb rate that is not known counts as 0. A target at 0 kt needs no track: a balloon ahead is red.

## Fixed names
So that steps can be built at the same time. Do not change one alone: ask in #23.

**RB-01**, JSON. `/traffic` and `/radar`, in each target (`TrafficInfo`):

| Field | Type | Meaning |
|---|---|---|
| `Conflict_Level` | int | 0 not checked, 1 no risk, 2 amber, 3 red |
| `Conflict_Seconds` | float | seconds until the limits of that level are reached, 0 = inside now, −1 = none |

`/situation` (`SituationData`): `Traffic_Conflict_State`, int: 0 switched off, 1 cannot work, 2 works. Settings: `Traffic_Conflict_Timing`, text; `Traffic_Conflict_AmberSeconds` and
`Traffic_Conflict_RedSeconds`, int. A page treats a
missing field as 0.

**RB-02 family**, C, in the new files `main/RB/RB_Conflict.h` and `.c`:

```c
typedef struct { float trk_deg, kt, fpm; } RB_ConflictOwn;
typedef struct {
    float east_nm, north_nm, dz_ft, trk_deg, kt, fpm;
    bool has_dz, has_trk, has_kt, has_fpm;
} RB_ConflictTarget;
/* 0..3 as on RB-01. *enters_s: seconds, or -1 */
uint8_t RB_Conflict_Check(const RB_ConflictOwn *own, const RB_ConflictTarget *target, 
                          uint16_t amber_s, uint16_t red_s, float *enters_s);
/* The two times of a setting: 0 off, 1 flarm, 2 tcas, 3 own. false = off */
bool RB_Conflict_Timing(uint8_t timing, float altitude_ft, uint16_t own_amber_s, uint16_t own_red_s, uint16_t *amber_s, uint16_t *red_s);
```

In `FlarmObstacle` (`RB05_FlarmParser.h`), added at the end: `int16_t climb` in 0.1 m/s, `uint8_t has` with one bit each for vertical, track, speed and climb received, and
`uint8_t conflict` for the level. `speed` exists, in m/s, and is not filled today.

## Why these numbers
| Source, read for this plan | Traffic caution | Warning |
|---|---|---|
| TCAS II, below 1000 ft to 10 000 ft ([FAA booklet](https://skybrary.aero/sites/default/files/bookshelf/3340.pdf), table 2) | 20 to 40 s, 0.30 to 0.75 NM, 850 ft | 15 to 25 s, 0.20 to 0.55 NM, 600 ft; none below 1000 ft |
| FLARM ([data port document](https://www.flarm.com/wp-content/uploads/2024/04/FTD-012-Data-Port-Interface-Control-Document-ICD.pdf)) | level 1: 15 to 20 s | level 2: 10 to 15 s, level 3: under 10 s |
| NASA flight tests with a small aircraft ([DANTi](https://ntrs.nasa.gov/api/citations/20170005874/downloads/20170005874.pdf), table 1) | alert 20 or 40 s before a cylinder of 1200 to 4000 ft radius and 300 to 450 ft of height | |
| RB-01 today, for FLARM apps (`computeAlarmLevel()`) | 1.0 NM, 1000 ft, at any direction | 0.5 NM, 500 ft |

- **0.5 and 1.0 NM** are those RB-01 already uses, a little more than TCAS in this altitude: ADS-B positions reach us up to 2 s late.
- **850 ft and 400 ft, not 1000 and 500:** aircraft that keep the usual 1000 or 500 ft would otherwise be amber or red at every small error of altitude.
- **The times are those of FLARM or TCAS**, as the owner decided. FLARM: its level 1 begins at 20 s and is amber, its levels 2 and 3 begin at 15 s and are red.
  TCAS: the caution times are amber, the warning times red.
- **What is not the same.** Only the times are taken over, not the method. FLARM and TCAS count to the closest point; here the seconds end at the edge of
  the circle, so a colour comes a little **earlier**: about 8 s for two aircraft at 120 kt head-on and the red circle. The distances and heights stay
  those of the table. It must not be called a FLARM or a TCAS function on any page or in any manual.
- **TCAS below 1000 ft gives no warning,** because it could not order a descent there. Here red gives no order, and NASA counts many collisions near
  airfields at low height: red stays at 15 s.
- **Altitude instead of height.** TCAS uses the height over the ground in its first two bands. RB-02 does not know it, so both products use the own altitude. Over high ground the
  colour comes earlier than in TCAS, never later.
- **`own` can be longer** than all of the above. The price is more colours near an airfield. NASA writes that large limits "may cause excessive false alerts"
  there. So the check starts switched off (-32), and is measured first ([step 2](#plan)).
- **Red and amber**: [14 CFR 25.1322](https://www.law.cornell.edu/cfr/text/14/25.1322) keeps red for "immediate" awareness and response, and amber for awareness now and response
  after. It is written for large aircraft and used here as good practice. It also asks to "minimize the effects of false and nuisance alerts".
- **Square and circle**: the TCAS booklet uses "both color and shape": amber circle, red square, and the target at the edge when it is out of range.
  Shape also helps a pilot who does not see red well. In TCAS a red square comes with an order to climb or descend. **Here it does not**, and the manual
  must say so.
- Not found: the numbers of the FAA standard for light aircraft (ATAS, RTCA DO-317). It is sold, not public.

## Look
| | Level 3 | Level 2 | Level 1 and 0 |
|---|---|---|---|
| Symbol | the same aircraft or diamond, `#FF0000`, thin black edge | the same, `#FFBF00`, thin black edge | as today |
| Around it | a square, red line, 1.6 times the symbol, does not turn | a circle, amber line, the same size | nothing |
| Path (RBP-017) | red | amber | as today |
| Text of the target | as today | as today | as today |
| Order | on top | below red | below amber |

**The shape is needed, not decoration.** The RB-01 map already draws UAT traffic in orange and some ships in red or orange: colour alone would not
tell them apart. Nothing blinks. No sound.

## Impact
| Impact | Answer |
|---|---|
| Safety | **Yes.** A missing colour can be read as "no danger", a false one draws the eyes away or starts a needless manoeuvre. Mitigations: "NO TFC ALERT" when the check cannot work (-50, -78), missing data is never "no risk" (-22, -24), old data loses its colour (-48), shape and colour, off until the nuisance check (-32), the text in the manual. Not mitigated: a target that is not received, or that turns. Related rows of the RB-01 hazard assessment: FHA-TRF-1, -2, -3. Two new rows are needed, a missing and a false colour; the class is for the owner |
| Pilot | Two colours with a frame, two texts, one setting. Less to work out in the head; possibly too much colour in the circuit |
| Shared data | RB-01: two fields in each message of `/traffic` and `/radar`, one in `/situation`, one setting. Old displays ignore them; a new page with an old daemon shows no colour and no text. Flight log: new columns. `$PFLAA`, `$PFLAU`, GDL90: **no change**. RB-02: fields inside the firmware |
| Privacy and security | None. Nothing leaves the aircraft |
| Manuals | RB-01, RB-05 and RB-07 pilot manuals: radar, map, the setting, and the note in the frame above. RB-02: the own symbol on the map |
| Certification records | `roastbeef`: `RB-HLR-TRF-380` to `-399` reserved for this, FHA rows, `docs/settings-reference.md`. `rb-esp`: its hazard assessment |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-019-10 | test | Display test: fix lost, 2 kt, 4 kt |
| RBP-019-20 | test | Go: every line of `cases.csv`; own aircraft, on the ground, vessel, 5 s and 6 s old: each alone |
| RBP-019-22 | test | Go: the two lines "height not known" |
| RBP-019-24 | test | Go: the lines "track not known" and "speed not known" |
| RBP-019-26 | test | Go: fix lost, no altitude, 29 / 32 / 35 kt both ways |
| RBP-019-28 | test | Go: one check high among low ones changes nothing; two do; lowered after 5 s, not after 4; no longer checked: 0 at once |
| RBP-019-30 | test | Go: the JSON of the three sockets; a new level without a new report is sent |
| RBP-019-32 | test | Go: missing, each of the four, another text, a number, in the file and in `/setSettings`; the times at each limit of the altitude table, 1 ft below and at it |
| RBP-019-33 | test | Go: missing, 4, 5, 300, 301, 7.5, a text; red longer than amber |
| RBP-019-34 | test | Go: the same traffic with the check on and off gives the same bytes on every output, and no alert |
| RBP-019-36 | test | Go: the columns exist and hold the values |
| RBP-019-40 | test | Display test on both pages: colour in the pixels, shape, order, angle of the symbol |
| RBP-019-42 | test | Display test: colour of the path at each level |
| RBP-019-44 | test | Go: the daemon sends it. Display test: outside the band; at 12 NM with a range of 5, at the ring in the right direction |
| RBP-019-46 | test | Display test: target out of view, back in view, amber and red together |
| RBP-019-48 | test | Display test: 5 s and 6 s; a socket that stops |
| RBP-019-50 | test | Display test: each state, no state at all, messages that stop |
| RBP-019-60 | test | Host test of angle and ring. Screenshot of the simulator |
| RBP-019-62 | test | Host test, run where the closed module is available: GitHub does not have it |
| RBP-019-64 | test | Host test: empty track, track 0. The radar as -62 |
| RBP-019-70 | test | Host test: every line of `cases.csv`, and the cases of -20 to -28 |
| RBP-019-72 | test | Host test: as -32 and -33, kept after power-off |
| RBP-019-74 | test | Host test: colour, shape, age. Screenshot of the simulator |
| RBP-019-76 | test | As -62 |
| RBP-019-78 | test | Host test: with and without GPS. The radar as -62 |

**The nuisance check (step 2), before anybody switches it on.** Replay recorded flights of the owner, at least five with circuits among them, and report for each
flight hour: how many targets became amber and red, for how long, in the circuit and in cruise; the same with `flarm`, with `tcas`, and
with `own` at 60 and 30 s; and every pass closer than 0.5 NM and 400 ft that had **no** colour before. Only the numbers are published: no logs, no places.

## Plan
One issue and one pull request for each step. Each can be merged alone, because the setting is `off`.

| Step | Product | Content | Requirements | Size | Needs | Issue |
|---|---|---|---|---|---|---|
| 1 | **RB-01** | The check in the daemon, setting, log | -20 to -36 | L | nothing | [roastbeef #410](https://github.com/xiaprojects/roastbeef/issues/410) |
| 2 | **RB-01** | Nuisance check on recorded flights: a script and its report | none: it tests the numbers | M | 1 | [roastbeef #411](https://github.com/xiaprojects/roastbeef/issues/411) |
| 3 | **RB-01** | Radar: colours, edge, own ring, text | -10, -40 to -44, -48, -50 | M | 1 | [roastbeef #412](https://github.com/xiaprojects/roastbeef/issues/412) |
| 4 | **RB-01** | Map: colours, "TRAFFIC", text | -40, -42, -46 to -50 | M | 1 | [roastbeef #413](https://github.com/xiaprojects/roastbeef/issues/413) |
| 5 | **RB-02 family** | GPS map: own aircraft along the track | -60 | S | nothing | [rb-esp #193](https://github.com/xiaprojects/rb-esp/issues/193) |
| 6 | **RB-02 family** | The check in C, and the setting | -70, -72, fields of -64 | M | nothing; best after 2 | [rb-esp #194](https://github.com/xiaprojects/rb-esp/issues/194) |
| 7 | **RB-05, RB-07** | GPS map: colours and texts | -64, -74, -78 | M | 6 and [rb-esp #183](https://github.com/xiaprojects/rb-esp/issues/183) | [rb-esp #195](https://github.com/xiaprojects/rb-esp/issues/195) |
| 8 | **RB-05, RB-07** | Radar page: own symbol, diamond, colours, text | -62, -64, -76, -78 | M | 6 | in the closed module, **by the maintainer** |
| 9 | all | The setting becomes `flarm` or `tcas` by default | -32, -72 changed | S | 2, 3, 4, a flight, and the owner's yes | later |

Steps 1 and 5 can start on the same day. Steps 3 and 4 can be written at the same time with made-up levels: the display tests need no daemon.

**What the RB-02 family has.** Only RB-05 and RB-07 receive traffic. RB-07 has GPS and map: it gets everything. RB-05 has no GPS, so it does not know the own
track and speed: it gets the diamond, the ring and "NO TFC ALERT", no colours. An RB-02 without traffic gets step 5 only.

## Already there
| Where | What |
|---|---|
| `roastbeef/main/traffic.go` `sendTrafficUpdates()` | runs once a second over all targets, with the own aircraft found by `isOwnshipTrafficInfo()`: the check belongs there |
| `roastbeef/main/flarm-nmea.go` `computeRelativeVertical()` | which own altitude fits which target, pressure or GPS. In metres |
| `roastbeef/main/projection.go` and its test | a setting with limits, to copy |
| `roastbeef/web/RB-01/js/projection.js` | `projectionReport()` age of a report, `projectionTrack()` own track or none, `projectionCut()` the outer ring |
| `roastbeef/test/display/test_traffic_paths.py` | a target on both pages, with its age: start from it |
| `rb-esp/main/RB/RB05_FlarmParser.h` | the target of the RB-02 family, and `RB05_Traffic_Age()` |
| `rb-esp/main/RB/RB02_GPSMap.c` | `poiMy` is the blue dot |

## Accepted when
- **built:** the tests above pass, and the report of step 2 is accepted by the owner.
- **bench:** an RB-01 and an RB-07 beside it, fed with the same recorded flight, show the same colours within 2 s.
- **flown:** a flight with two aircraft that agreed on it, at least 1000 ft apart in height, with the limits of the check changed for the test; never a real collision course. The
  pilots report when each colour came and went.

## Not included
- Sound, voice or a balloon. First the colours have to be trusted.
- Advice on where to turn or climb.
- Curved paths in the check: own turn and turning traffic count as straight.
- Traffic without a position (Mode S): its ring stays as it is.
- The alarm levels sent to other apps, and the alarm of a FLARM device. RB-01 and RB-02 do not read the latter today.
- The 3D synthetic view and the traffic list.

## Decided by the owner, 2026-12-30
1. The timing can be set, with the times of FLARM or of TCAS.

## Open questions
The draft has an answer for each. Question 1 before step 1, the others after the report of step 2.

1. The distances: red 0.5 NM and 400 ft, amber 1.0 NM and 850 ft? *Draft: yes, to be corrected with the report.*
2. After the report and a flight: which timing is the default, `flarm` or `tcas`? Until then `off`. *Draft: `flarm`, the shorter one, for fewer colours
   in the circuit.*
3. The class of a missing and of a false colour in the hazard assessment. *Draft: Major, as FHA-TRF-2.*
