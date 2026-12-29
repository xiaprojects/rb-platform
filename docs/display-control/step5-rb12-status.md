# Step 5: RB-12 shows the autopilot and the radio

[The five steps](README.md) · Repository `roastbeef`, then `rb-esp` · Requirements RBP-016-40 to -54 · Tags RB-HLR-CMD-350 to -370; `Covers: RBP-016-nn` · Size M and S · Safety impact: yes · Needs: step 3

## Goal
The RB-12 always shows what the autopilot guidance does, and the active and the standby channel of each radio.

**5a is built before 4b.** SWAP names the channel that is shown, and HOME asks with the name and distance of home: both come from this status.

## What is shown
The pictures are those of [step 4](step4-rb12-commands.md#the-screens-a-proposal).

| Autopilot | Shown |
|---|---|
| off in the settings | OFF |
| on, not guiding | STANDBY |
| guiding | ON, the name of the waypoint, distance, true bearing with a `T`, distance from the track and the side to steer |
| guided by an external navigator | EXT, and the same numbers |

| Radio | Shown |
|---|---|
| active channel, "primary" | large, with its label |
| standby channel, "secondary" | below, with its label |
| dual watch | the button DUAL is blue |
| two radios or more | arrows left and right; the one in use has a mark |

## 5a. RB-01, `roastbeef`, size M
| File | Change |
|---|---|
| `main/controlstatus.go`, `controlstatus_test.go` | new: the three lines of [part H](interfaces.md#h-status-of-the-autopilot-and-the-radio-step-5), and when they go |
| `docs/integration/slave-nmea-display-format.md` | the sentences |

- Use the "one line to one port" of step 3a, to the same port.
- Take a copy of `autopilot.status` under `waypointsDataMutex`, and of `radio.radioData` under `radioDataMutex`. Format after letting go. A radio command holds its mutex for up to 0.5 s: use `TryLock()` and send the last copy if it is taken, at most for 2 s; then nothing for the radio.
- **When the GPS is lost, `status.GPRMB` keeps its last numbers.** Look at `isGPSValid()` and leave the numbers empty. An old distance must not look valid.
- The numbers of an external navigator do not need the GPS of RB-01: send them while `status.External` is true.
- "Active" is what RB-01 has set or what the radio reports, by driver. With the driver `NMEA` the radio answers nothing: the screen shows the command, not the radio. The manual says it.
- Labels and names are cleaned as in [part B](interfaces.md#b-the-display-name), then cut.

## 5b. RB-12, `rb-esp`, size S
- Reads the lines in `RB12_Remote.c`, next to `$RBSTA,DSP`. An empty field is shown as `---`.
- A line not heard for 3 s: all its values become `---`, and its buttons grey. Never the last value.
- ON with empty numbers: "ON" and "NO GPS", amber.

## Accepted when
- [ ] 5a: each state of the autopilot; GPS lost while guiding: ON and empty numbers within 4 s
- [ ] 5a: 0, 1 and 2 radios; no label; an accent and a comma in a label; a channel that cannot be read: empty
- [ ] 5a: every second, a change within 500 ms, only to the port of the RB-12; every line at most 82 characters
- [ ] 5a: a radio that holds its mutex: attitude and the other lines go on; tests with `-race`
- [ ] 5b: host test: each line whole, cut at every byte, 2.9 s and 3.1 s old
- [ ] 5b: simulator: each state, with the longest names
- [ ] bench: RB-12 beside the RB-01 pages for autopilot and radio: the same values, for 30 minutes; the RB-01 stopped: `---` within 3 s

## Not included
Vertical guidance, the next waypoint, receive and transmit marks, volume. An RB-02 sends no status.
