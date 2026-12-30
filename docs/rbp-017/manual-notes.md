# RBP-017: text for the pilot manuals

**State: planned.** Nothing described here is in the software yet. Do not copy a part into a manual before its step is built: then check the
text against the software, take the screenshot, and put it in the place named. Requirements: [RBP-017](../../requirements/RBP-017-projected-paths.md).

| Part | Manual and place | After step |
|---|---|---|
| 1 | RB-01 A, 7.1 *Map page* | 1 |
| 2 | RB-01 A, 8.2 *Radar page* | 2 |
| 3 | RB-01 A, 8.2 and the map symbols of chapter 8 | 3 |
| 4 | RB-01 A, Appendix A | 1, last row 3 |
| 5 | RB-02 A and RB-07 A, 6.1 *Map display*, and Appendix A | 4 |
| 6 | RB-07 A, 6.1 and 7.2 *Radar page* | 5, 6 |

RB-05 A also describes a radar page: check it at step 6.

## Part 1: projected path on the map (RB-01)

New row in the table of 7.1:

| Element | Meaning |
|---|---|
| Cyan line | Your projected path: where the aircraft will be in the next minute if speed and turn stay as they are |

New section after the table:

### Projected path

The cyan line starts at your position and follows your GPS track. Its end is where you will be after the projection time, 1 minute
unless it was changed. At 120 kt the line is 2 NM long. If the time is longer than 1 minute, a mark crosses the line at each minute.

**In a turn** the line bends to the side of the turn. Use it to see where the turn takes you, for example when you roll out on a track or
stay clear of an airspace.

| The line | When |
|---|---|
| Curved | The GPS track turns at 1 degree per second or more. It becomes straight again below 0.5 degrees per second |
| Half a circle | A standard rate turn, 3 degrees per second, with 1 minute |
| A full circle | The turn passes 360 degrees within the projection time. The line ends there |
| Not shown | No GPS fix, no new position for 3 seconds, or ground speed below 30 kt. It comes back at 35 kt |

The turn comes from the last 5 seconds of GPS positions. When you start or stop a turn, the line follows a few seconds later.

To hide the line, switch off its layer in the layer switch.

> [!WARNING]
> The line is a projection, not guidance and not a clearance. It assumes that speed and turn do not change. In wind the real path of a
> turn is different. It does not know terrain, obstacles, airspace or other aircraft, and it says nothing about altitude.

## Part 2: projected path on the radar (RB-01)

New row in the table of 8.2:

| Element | Meaning |
|---|---|
| Cyan line | Your projected path, as on the map (7.1). It points up in straight flight and bends in a turn. It is cut at the outer ring |

## Part 3: projected paths of the traffic (RB-01)

New text in 8.2, valid for the map too:

A thin line in front of a target shows where it will be after the projection time, at the speed and track it reports. It is always
straight, also when the target turns. On the map you can switch these lines off alone, in the layer switch.

A target has **no line** when it does not report its position, speed or track, when its last report is 6 seconds old or older, when it is on
the ground, and when it is a ship. No line does not mean that the target stands still.

> [!WARNING]
> The lines show no conflict and raise no alert. Two lines that cross can belong to aircraft at different altitudes. Aircraft
> whose lines do not cross can still come close. Traffic that sends no signal is not shown. Look outside.

## Part 4: settings (RB-01)

New rows in Appendix A:

| Setting | Default | Values | Where |
|---|---|---|---|
| Projection time (`Projection_Minutes`) | 1 minute | 0 to 20 whole minutes; 0 = no projected path | The file `stratux.conf`, by the builder |
| Own projected path on the map | On | On / off | Map layer switch (7.1) |
| Projected paths of the traffic on the map | On | On / off | Map layer switch (7.1) |

Note below the table: the setting is for the map and the radar, own path and traffic. The synthetic view has its own time. After the update that
brings this function the line is on, also on a unit that is already installed.

## Part 5: projected path on the GPS map (RB-02, RB-07)

The text of part 1, with these differences:

- the line starts at the blue marker;
- there is no layer switch: to hide the line, set the projection time to 0;
- the time is set on the device, 1 minute by default. It is not taken from RB-01.

The sentence "there is no ownship symbol that shows the direction" of 6.1 stays true: the direction is that of the line, and there is none
below 30 kt.

New row in Appendix A: projection time, 1 minute, 0 to 20 minutes, 0 = no projected path. Name of the page: when it is built.

## Part 6: traffic on the GPS map, paths on the radar page (RB-07)

- 6.1: the map also shows the targets of the Radar page, each with its relative altitude. A target disappears from both at the same time.
- 7.2: the Radar page is north-up, so your line points along your track, not up.
- The text and the warning of part 3, without the layer switch. If the software cannot tell that a target is on the ground, say so.

## Pictures needed

Map with the line in straight flight; map in a standard turn; radar in a turn; map and radar with traffic paths; the RB-02 GPS map in a turn.
Simulated flights only, no registrations.
