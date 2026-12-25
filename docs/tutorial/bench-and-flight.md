# Bench and flight testing: what holds for every project

The steps of each product are in the `DEVELOPMENT.md` of its repository ([list](README.md#the-projects)). This page has the rules
and the report format they share.

**State of these procedures.** Written on 2026-12-25 from the guides in the repositories. The bench and flight
steps have not been run as written here. If a step is wrong, correct the page in a pull request.

## The three levels

| Level | Shows | Word it allows | Who |
|---|---|---|---|
| Development box | the logic, against simulated input | built | everybody |
| Bench | the real hardware on the ground: wiring, timing, load, start and restart | bench | who has the unit |
| Flight | what only movement, vibration, distance and real signals can show | flown | the pilot of an aircraft that has it |

A level never stands for the next one. Most changes need the bench. A flight is needed for attitude in turns, heading,
airspeed, radio reception, alerts in flight, and whatever the requirement gives the method `flight`.

No bench unit? Open the pull request anyway. Write "bench: not done" and what the test should be. Somebody with
the unit can do it.

## Bench: before you start

1. Use a unit that is not going to fly today. There is no automatic way back from an OTA package.
2. Save what is on it. For RB-01, the pilot's settings:

   ```bash
   ssh pi@192.168.10.1 'tar -C /boot/firmware -czf - rb' > rb-settings-backup.tgz
   ```

   The file holds private data and tokens: keep it out of git and off GitHub.
3. Write down the version now installed. On RB-01: `curl -s http://192.168.10.1/getStatus`, fields `Version` and `Build`.
4. Install the file that GitHub Actions built from your last commit, not one from your computer, when the repository
   builds one ([packaging](../packaging.md)):

   ```bash
   gh run list -R xiaprojects/<repository> --branch <branch>
   gh run download <run id> -R xiaprojects/<repository> --dir packages
   ```

5. Disconnect what the change could move or switch: autopilot servos, relays, transmitters. Work on those needs the
   function owner's agreement before it starts.

Every bench test includes these, whatever the change is:

- **Normal:** the function does what the requirement says, with the limits measured.
- **Missing input:** pull the sensor, the dongle or the cable. The value must go to "not available" in the time the
  requirement gives. It must never freeze on the last value or show zero.
- **Back again:** plug it in. It recovers without a restart, or the requirement says that it does not.
- **Power cut:** switch the unit off with the master, not with a shutdown, and on again.
- **The rest still works:** the primary instruments and the other addons, for ten minutes.

## Flight: before you go

Nothing here is an approval to fly. The pilot in command decides, under the rules for that aircraft.

- The bench test is done, with the same build, and its result is on the issue.
- The unit under test is not the only source of anything the flight needs. Day, visual conditions, certified or
  independent instruments working.
- The pilot flies. A second person operates and writes. Alone, use the flight log and look at it on the ground.
- Agree on the ground: what is tested, in which order, what ends the test, and how the function is switched off in flight.
- Start with the smallest step: on the ground with the engine running, then one circuit, then the test itself.
- End the test at the first wrong value on a primary instrument, a wrong alert that distracts, a restart, smoke or smell.
- Choose an independent truth beforehand: another instrument, a GPS track, a charted position. "It worked well" is not
  a result, a difference in degrees or feet is.
- A new alert is first run on recorded flights, to count the false ones.

## The report

A comment on the issue. A failed test is reported in the same way, and is as useful.

```markdown
**Level:** bench | flight
**Requirements checked:** RBP-nnn-10, -20
**Unit:** RB-01 on Raspberry Pi 5, <sensor or dongle>, <display>
**Build:** version and commit, package file and its SHA-256
**Conditions:** place type (hangar, workshop, circuit), power source, duration. No position, no registration

| Requirement | What I did | Expected | Seen | Result |
|---|---|---|---|---|
| RBP-nnn-10 | | | | pass / fail |

**Independent truth used:**
**Not tested:**
**Anything else noticed:**
```

Keep registrations, names, positions and raw flight logs out ([public-content.md](../public-content.md)). If a developer
needs the log, say that you have it: it travels privately.

After a pass, change the state in the requirement and the [roadmap](../../ROADMAP.md) to `bench` or `flown` in a pull
request here.
