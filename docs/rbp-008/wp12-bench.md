# WP12: the bench test

[All packages](README.md) · No repository: a report in [#7](https://github.com/xiaprojects/rb-platform/issues/7) · Size M · The code it needs is merged

## Goal
To show on real hardware, on the ground, that the parts work together. After it RBP-008 is `bench`.

## You need
An RB-01; an RB-02 with a compass chip, best one without touch; an RB-04; an RB-11 sensor node; their USB cables; a level; a place away from iron; a computer on
the Wi-Fi of the RB-01. An RB-09, an RB-07 and an RB-11 engine node if you have them.

- **Not in an aircraft that flies the same day.** Write down the settings of each device first: an RB-02 and an RB-04 cannot send them.
- **Software of the main branches**, not a release: no release has the commands yet. First the new `rb-ems-go` on the RB-01, then the new RB-01.
- **An RB-02 image with the compass:** `GPS-2.8`, `GPS-2.8-TRK` or `MAG-2.8`. The others do not offer `MAGCAL`.
- For step 4, a second RB-02 or RB-04 with rb-esp 1.7.4.

## The page
`http://192.168.10.1/RB-01/#/addons/devicecommands`, or on the screen: Settings > AHRS > Connected Devices > **Send a command to a device**. Use it **on the screen
of the RB-01**: from a computer or a telephone it is refused (step 14).

- **Ports.** Settings > Receiver: a display on a serial output gets the input "messages only (displays)". An RB-11 is a remote sensor, in Settings > AHRS.
- **The question.** A command with "asks: yes" below opens "Send this command?", with the port, the exact line and what can go wrong. The blue key **CANCEL** is the
  one selected. Only **SEND IT** sends.
- **The answers.** "The device understood it" is not "it worked": look at the device. The page keeps what the device says in the first 5 s; what comes later is in
  Alerts.

## Steps
Write for each: passed, failed, or not done, and why.

### The connection and the rules

| # | Do | Expect |
|---|---|---|
| 1 | Connect all, open the settings | within 10 s each device, with the version you installed |
| 2 | Pull one cable, wait 30 s | "not available", no old version |
| 3 | Connect it again | back within 10 s, no restart |
| 4 | A display with software 1.7.4 | its version is shown; "No listed command", only the free line |
| 5 | Any command with a question: do not touch anything, look, then press the knob or **CANCEL** | CANCEL was selected; "Cancelled: nothing was sent"; no new line in HISTORY |
| 6 | Two displays: a command to one | the other does nothing |
| 7 | Free line `FOO,1` | the question says that RB-01 does not know the command; after SEND IT "No answer: it may or may not have acted"; nothing changes |
| 8 | **Pull the device while its question is open**, wait up to 30 s | the question closes by itself, "The device on this port changed or is gone. Nothing was sent."; nothing in HISTORY; after connecting it again it has not acted |
| 9 | As 8, but press SEND IT at once after pulling | the command is not shown as understood, and the device has not acted after it is connected again |
| 10 | As 8, and put another device in the same socket | the question does not stay open for the other device; that one does nothing |
| 14 | A telephone on the Wi-Fi: open the page, try to send `LIGHT` | "Commands can be sent only from the screen of RB-01." |
| 15 | An RB-09 with "messages only" | version and answers seen; RB-01 does not take its own attitude back |
| 16 | Attitude from an RB-11, 30 minutes, with commands now and then | no gap and no change of source |
| 17 | The flight log. It starts only with a GPS fix | one `rbcmd` row in `alerts` for each command sent, with port and origin; the serial number of `RESET` cut to 4 characters |
| 20 | RB-01 with old software and new devices | works as before |

The numbers 11 to 13, 18 and 19 of the first version of this page are now the lines of the commands: `MAGCAL,CANCEL`, `CALIBRATION`, `ARC`, `EMSBAR`.

### Every command, RB-02
Each command that RB-01 offers has one line. A variant offers fewer: say which image you used. An RB-05 has only `SCR` and `LIGHT`; an RB-09 has `SCR`, `LIGHT`, `UNITSPD`,
`UNITQNH`, `ARC`, `HDG` and `NMEAOUT`.

| Command | Asks | Send | Expect |
|---|---|---|---|
| `SCR` | no | `ALT`, then `XXX` | the altimeter; then understood and "SYS: no screen" |
| `LIGHT` | no | 20, then 100 | the light changes. **0 is dark**: send 100 to come back |
| `UNITSPD` | no | `KMH`, `KT` | title and number of the speed change together |
| `UNITQNH` | no | `INHG`, `HPA` | the QNH in the other unit, the altitude as before |
| `QNH` | yes | 1000.5 | the altitude follows; the automatic QNH is off |
| `QNHAUTO` | yes | 1 | on in the settings; with a GPS fix the QNH follows |
| `ARC` | yes | `0,320,0,160,60,105,225,315` | "dial changes at the next power-on" and **nothing changes**; after power-off and on, numbers and needle agree |
| `HDG` | no | `GYR`, `TRK`, `MAG` | the source shown changes, into `GYR` with no jump; without a GPS or a calibrated compass see what is shown, never an old heading |
| `CAGE`, turning | yes | turn the unit for 30 s | understood; then a warning in Alerts, "ATT:" with the reason; the horizon as before |
| `CAGE`, still | yes | hold it still | "ATT: gyro calibrated", at once or in Alerts; the horizon is level |
| `PANEL` | yes | `1.5,0,0`, then the old values | the horizon moves by 1.5 degrees; the same after power-off |
| `MAGCAL,START` | yes | on the ground | understood; it takes no sample below 55 km/h. End it with `MAGCAL,CANCEL` |
| **`MAGCAL,GROUND`** | yes | on the RB-02 **without touch**, turn it by hand all ways | see the note below |
| `MAGCAL,LEVEL` | yes | one flat turn, then rock it | the same way |
| `MAGCAL,ACCEPT` | yes | after GROUND | the heading is right in four directions, also after power-off. Before the calibration is ready: "MAG: no calibration to accept" |
| `MAGCAL,CANCEL` | yes | after a second GROUND | the old calibration is still there, also after power-off |
| `MAGMOUNT` | yes | another number, then the old one | the heading changes, and is right again |
| `NMEAOUT` | yes | 0, then 1 | `$RBATT` stops and comes back; the hello stays |

**The calibration without touch.** Today the RB-02 does not tell RB-01 when a calibration is ready or has failed
([open question 6](../../requirements/RBP-008-remote-commands.md#open-questions)). Turn it, then send `MAGCAL,ACCEPT`; if it says "no calibration to accept", turn it more and
send it again. If it is never accepted, `MAGCAL,CANCEL` and start again. Write down how many attempts it took: that is what the owner needs to decide.

### Every command, RB-04
`SCR` (`EMS`) and `LIGHT` as above, and the two below. **The engine values:** from an RB-11 engine node, or invented ones, from a computer on the Wi-Fi. They go into the alerts and the
flight log of this RB-01: do not upload that log.

```bash
while sleep 1; do curl -s -d '{"cht1":135,"cht2":136,"cht3":150,"cht4":151,"egt1":850,"egt2":851,"egt3":880,"egt4":881,
  "enginerpm":5501,"manifoldpressure":25,"oiltemperature":111,"oilpressure":28,"batteryvoltage":12.9}' http://192.168.10.1/setEMS; done
```

| Command | Asks | Send | Expect |
|---|---|---|---|
| `EMSBAR`, `CHT` | yes | `CHT,40,170,40,135,150` | scale, height and colour change together. 135 green, 136 yellow, 150 yellow, 151 red |
| `EMSBAR`, `EGT` | yes | `EGT,400,950,400,850,880` | 850 green, 851 yellow, 880 yellow, 881 red |
| `EMSBAR`, white band | yes | `CHT,40,280,65,224,260`, with `cht1` 65 and `cht2` 66 | 65 white (not warm yet), 66 green |
| `EMSBAR`, no limit | yes | `EGT,400,900,400,900,900` | all four green |
| `EMSBAR`, wrong | – | `CHT,40,170,40,150,135` | RB-01 refuses it: "the values must be in this order…". Sent from a computer on the USB of the RB-04, the display is silent and changes nothing |
| `EMSNUM`, `OILT` | yes | `OILT,50,90,110,140` | 49 red, 50 and 89 yellow, 90 and 110 green, 111 and 140 yellow, 141 red |
| `EMSNUM`, `OILP` | yes | `OILP,12,29,73,102`, then press N on the display | 11 red, 28 yellow, 29 and 73 green, 74 yellow, 103 red |
| `EMSNUM`, `RPM` | yes | `RPM,0,1400,5500,5800` | 1399 yellow, 1400 and 5500 green, 5501 and 5800 yellow, 5801 red |
| `EMSNUM`, `MAP` | yes | `MAP,0,0,24,27`, invented; then `MAP,0,0,255,255` | 24 green, 25 yellow, 28 red; then white: the gauge is cleared |
| `EMSNUM`, `VOLT` | yes | `VOLT,12.0,13.0,14.8,15.5`, then press S on the display | 11.9 red, 12.9 yellow, 13.0 and 14.8 green, 14.9 yellow, 15.6 red. `VOLT` with `12` in place of `12.0` is refused by RB-01 |

Then, with all limits set:

| # | Do | Expect |
|---|---|---|
| 21 | Power the RB-04 off and on | the same limits, colours and choice of gauges |
| 22 | Take one key out of the command above | after 5 s that value is `---` and has no colour; the others stay |
| 23 | **Stop the command: the data stops** | within about 10 s INOP, **all bars and numbers white**, no green left. If the RB-04 has a power supply of its own, pull its USB cable too: the same |
| 24 | Start it again, with the same values | the colours come back |
| 25 | A red `oilpressure` while the oil temperature is selected | **no sign on the display**: known and accepted. After N it is red |

Then send the two `EMSBAR` lines and the `EMSNUM` lines of **your** engine from the [examples](../remote-commands.md#the-engine-colour-bars-emsbar), and compare them with its manual.

### Every command, RB-11 sensor node
Read the result in the sensors page of RB-01 or in Alerts. Do `CALIBRATION` first and keep both lines.

| Command | Asks | Send | Expect |
|---|---|---|---|
| `CALIBRATION` | no | none | two answers, `MAG` and `AXIS`. `MAG: CALIBRATION=` with nothing after it: not calibrated |
| `CAGE` | yes | hold it still | the attitude stops, then comes back level |
| `PANEL` | yes | `2,0,0`, then the old values | roll moves by 2 degrees. `1.5` is refused by RB-01 |
| `FILT` | yes | the present values, then others | the attitude is calmer or quicker |
| `GPSCOMP` | yes | 0, then 1 | roll and pitch go empty and RB-01 changes source; back about 10 s after 1, with a GPS fix |
| `MAGCAL,START` | yes | without a GPS fix | "in-flight calibration refused, no GPS fix". The rest needs a flight |
| `MAGCAL,GROUND` | yes | turn it banked both ways | the result in Alerts, `MAG`; a good one is kept without ACCEPT |
| `MAGCAL,LEVEL` | yes | one flat turn, then tilt it | the same |
| `MAGCAL,CANCEL` | yes | during a GROUND | "calibration cancelled"; `CALIBRATION` gives the old numbers |
| `MAGSWING,START` | yes | after a good GROUND | "swing, MARK on north, east, south, west" |
| `MAGSWING,MARK` | yes | still, on each of the four | the result after the fourth |
| `MAGCAL,ACCEPT` | yes | in a second swing, after two points | the swing ends with those two |
| `MAGMOUNT` | yes | another number, then the old one | `AXIS` in `CALIBRATION` changes, and is as before |
| `MAGOFS` | yes | 10, then the old value | the heading moves by 10 degrees |
| `MAGVAR` | yes | your variation | understood; used by `MAGALIGN` |
| `MAGDIP` | yes | your dip | understood; used by a LEVEL calibration |
| `MAGFILT` | yes | 0, then 20, then the old value | the heading is quicker, then calmer |
| `MAGALIGN` | yes | on the ground | "align refused, needs heading, level wings, GPS over 55 km/h" |
| `BAROADJ` | yes | 100, then the old value | the pressure altitude is about 8 m (27 ft) lower |
| `IASZERO` | yes | no wind on the pitot | the airspeed is 0. No pitot fitted: understood, no effect |
| `IASFILT` | yes | 0, then the old value | the airspeed is quicker |
| `GPSBAUD` | yes | only an image with a GPS port: the present speed | the GPS data comes back. 0 turns the port off |
| `ATTRATE` | yes | 20, then 7 | "rate 20 Hz"; then "rate 5 Hz, 7 is not possible". 10 Hz after power-off |
| `MAGCAL,RESET` | yes | none | "calibration deleted"; `MAG: CALIBRATION=` empty |
| `MAG` | yes | the line you kept, from `CALIBRATION=` on | the same two lines as at the start |
| `AXIS` | yes | the line you kept, from `CALIBRATION=` on | the same two lines as at the start |
| `RESET,ALL` | yes | **last**; a wrong serial number, then the right one | the wrong one is refused by RB-01; then the settings are cleared. Write the calibration back |

### Every command, RB-11 engine node

| Command | Asks | Send | Expect |
|---|---|---|---|
| `TCCAL` | yes | `CHT1,1,10`, then `CHT1,1,0` | CHT 1 is 10 °C higher, then as before |
| `RESET,ALL` | yes | the serial number | understood; every probe back to scale 1, offset 0 |

`EMSBAR` and `NMEAOUT` must **not** be offered to any RB-11.

## What must pass
Steps 1, 5, 7, 8, 9, 14, 16 and 23, and the lines `CAGE` (both), `MAGCAL,GROUND`, `MAGCAL,ACCEPT` and `ARC` of the RB-02, and all `EMSBAR` and `EMSNUM` lines. One that fails goes into the
issue. A command not tried is "not done" in the report, never "passed".

## The report
Date, versions and images of all devices, the tables with the results, photographs. **Before you publish:** no serial number, no registration, no place, no flight log.
See [public content](../public-content.md).

## After it
The owner sets `bench` in RBP-008 and in the roadmap. "Flown" needs a flight with both devices, with no change of the attitude source or its alerts:
the owner decides when.
