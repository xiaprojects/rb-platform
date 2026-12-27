# WP12: the bench test

[All packages](README.md) · No repository: a report in [#7](https://github.com/xiaprojects/rb-platform/issues/7) · Size M · Needs WP1 to WP9 and WP13 merged

## Goal
To show on real hardware, on the ground, that the parts work together. After it RBP-008 is `bench`.

## You need
An RB-01; an RB-02 with a compass chip, best one without touch; an RB-04; an RB-11; their USB cables; a level; a place away from iron. An RB-09 and an RB-11 engine node if you have
them. **Not in an aircraft that flies the same day.** Write down the settings of each device first.

## Steps
Write for each: passed, failed, or not done, and why.

| # | Do | Expect |
|---|---|---|
| 1 | Connect all, open the settings | within 10 s each device, with the version you installed |
| 2 | Pull one cable, wait 30 s | "not available", no old version |
| 3 | Connect it again | back within 10 s, no restart |
| 4 | An RB-02 with software 1.7.4 | its version is shown, no command is offered |
| 5 | `LIGHT` 20, then 100 | the light changes; "understood" |
| 6 | Two displays: a command to one | the other does nothing |
| 7 | Free line `FOO,1` | the question comes; then "no answer"; nothing changes |
| 8 | `CAGE` while you turn the unit | understood, then the reason; the horizon as before |
| 9 | `CAGE` held still | calibrated; the horizon is level |
| 10 | **`MAGCAL,GROUND` on the RB-02 without touch**, turn it, Accept | the heading is right in four directions, also after power-off |
| 11 | The same, with Cancel | the old calibration is still there |
| 12 | RB-11: `CALIBRATION`, note it, change it, write it back | the same two lines again |
| 13 | `ARC` with a new end speed | nothing changes; after power-off and on, numbers and needle agree |
| 14 | A telephone on the Wi-Fi: try to send | refused, with the reason |
| 15 | An RB-09 with "messages only" | version and answers seen; RB-01 does not take its own attitude back |
| 16 | Attitude from an RB-11, 30 minutes, with commands now and then | no gap and no change of source |
| 17 | The flight log | each command sent, serial numbers cut to 4 characters |
| 18 | RB-04: both lines of your engine from the [examples](../remote-commands.md#the-engine-colour-bars-emsbar), with engine data from a simulator or an RB-11 engine node | scale, height and colour change together; each colour begins one degree above its limit; the same after power-off |
| 19 | RB-04: a line with yellow above red | RB-01 refuses it; sent from a PC, the RB-04 is silent and changes nothing |
| 20 | RB-01 with old software and new devices | works as before |

Steps 1, 7, 8, 10, 13, 14, 16, 18 and 19 must pass. One that fails goes into the issue of its package.

## The report
Date, versions of all devices, the table with the results, photographs. **Before you publish:** no serial number, no registration, no place, no flight log.
See [public content](../public-content.md).

## After it
The owner sets `bench` in RBP-008 and in the roadmap. "Flown" needs a flight with both devices, with no change of the attitude source or its alerts:
the owner decides when.
