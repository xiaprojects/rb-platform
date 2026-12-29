# Step 1b: RB-01 moves the default display

[The five steps](README.md) · Issue [#319](https://github.com/xiaprojects/roastbeef/issues/319) · Repository `roastbeef` · Requirements RBP-015-20 to -26 · Tags RB-HLR-DSP-120 to -145 · Size L · Safety impact: yes · Needs: nothing

## Goal
The pilot opens Settings on one display and switches on **"This display is the default"**. From then on a `$RBCMD,NAV` with an empty name, from any serial input, works that display. The knob gets a place of its own in the settings: the serial inputs of today are for sensors and do not fit it.

## Where
| File | Change |
|---|---|
| `main/displaycmd.go`, `displaycmd_test.go` | new: the parser, the table of keys, the send |
| `main/remotesensor.go` `handleSerialLine()` | one `else if` for `RBCMD` |
| `main/controlport.go`, `controlport_test.go` | new, part 1: opens and reads the knobs |
| `main/gen_gdl90.go`, `managementinterface.go`, `docs/settings-reference.md` | the setting `ControlSerialDevices`, made like `RemoteSensorDevices` |
| `main/gps.go`, `gpsbackup.go` | a knob is never taken as the GPS |
| `main/rbdsp.go` `serialDevices()`, `main/firmware.go` | the knob is in `GET /devices`, and lets go of its port for a firmware install |
| `main/remotesensor.go` `openRemoteReader()`, `main/network.go` `serialInputReader()` | when the port was opened |
| `main/displays.go` | `default` in the heartbeat and in `GET /display` |
| `web/RB-01/services/servicedisplay.js` | `displayDefault` in this browser's localStorage, off when missing; in the heartbeat |
| `web/RB-01/addons/settings.html`, `js/settings.js` | the switch, under Display Name; the list "Knobs and RB-12", next to Remote Sensors |
| `requirements/RB-HLR-DSP.md`, `docs/http-api.md`, `docs/integration/slave-nmea-display-format.md` | the requirements and the texts |

## Part 1: the port of the knob, a pull request of its own
Checked in the code on 2026-12-29: a knob that is just plugged in would not work today, and as a Remote Sensor it would lose presses.

| Today | So |
|---|---|
| RB-01 opens only serial devices that are in its settings | the pilot adds the knob once: new list `ControlSerialDevices`, `[{Device, Baud}]`, empty when missing |
| `openRemoteReader()` ends after 2.5 s without data and the port is opened again up to 4 s later. A knob is silent most of the time | read it with `serialInputLoop()` (`main/network.go`), which goes on through silence. It ends only when the port is gone |
| Every Remote Sensor is an attitude source, with an alert when it is silent | a knob is in none of `attitudeSerialInputs()`, the source lists, `RemoteSensors` in `/status` and `attitudeSerialFeedCheck()` |
| udev names every ESP32-C3 and -S3 on USB `/dev/serialin`, and `gps.go` opens that as the GPS when it finds no better one | leave it out there too, always, not only with the GPS backup on. Compare with `realPort()` |

- Offer the paths in `/dev/serial/by-id/`: they stay the same when the knob is in another socket. An ESP32 is `usb-Espressif_USB_JTAG_serial_debug_unit_<serial>-if00`.
- The same port in two lists: the first one that has it keeps it, and the settings say so. Never two readers on one port.
- Its lines go through `handleSerialLine()`, but only `RBCMD`, `RBDSP` and `RBDIA` are used. Attitude, air, engine or GPS sentences from a knob port are dropped.
- Open it for reading **and writing**, and keep one function that writes one line to one port. Steps 3 and 5 need it.
- Which displays are the default is asked in **one function**. The owner has another way in mind for later: only that function should change.

## Facts
- **The daemon chooses, not the browser.** It takes the displays with `default` true and heard in the last 25 s, and sends each one a `KeyEvent` with its `targetId`, `source` `device`,
  `status` 0. A display with an old page never sees a key that is not for it.
- What to put in `key`; all but `D` are in the `keypad.json` that is delivered:

  | `NAV` | `UP` | `DOWN` | `PUSH` | `A` | `B` | `C` | `D` |
  |---|---|---|---|---|---|---|---|
  | `key` | `1` | `3` | `2` | `A` | `B` | `C` | `D` |

  These are the keys of the USB knob of today. The daemon gives them no meaning: the JavaScript does, through `keypad.json`. `D` is in no mapping yet, so it does nothing until the pilot adds it. Do not add it in this change: an OTA replaces the file.
- `source` must not be `remote`: the Displays page ignores knob keys with that one, and a real knob must work there.
- On the Settings page every key is off (`keypadDisable`). The knob does nothing there: say it in the hint under the switch.
- `handleSerialLine()` has the checked fields, the port and the time. Use its `now`.
- Lines in the first second after the port was opened are dropped: they can be old.
- `keypadUpdate.SendJSON()` must not hold up the goroutine that reads the port. Attitude comes through the same function.
- The hint under the switch: "A knob or an RB-12 works this display." If `GET /display` has another default display: "Also default: tablet. Both will move."
- Log the first `NAV` of a port and the first refusal of each kind, not every line.

## Accepted when
- [ ] part 1: a pretend knob silent for 60 s, then one press: it arrives, and the port was opened once
- [ ] part 1: with a knob and no GPS, with the GPS backup on and off: the GPS search never opens the knob
- [ ] part 1: a knob alone: no attitude source, no sensor alert; `GET /devices` has it; pulled and plugged: read again within 5 s
- [ ] a new installation: `NAV` does nothing on any display
- [ ] one default: each key does what [part A](interfaces.md#a-nav-a-key-was-pressed-step-1) says, only there, within 200 ms
- [ ] two defaults: both move. A default silent for 25 s: nothing is sent to it
- [ ] the switch stays after a reload and a restart; it does not change another display
- [ ] each reason of [part E](interfaces.md#e-what-a-receiver-drops-with-no-effect) alone: dropped, and the daemon goes on
- [ ] a line with a name: dropped, until step 3
- [ ] a heartbeat without `default`, from an old page: not the default
- [ ] a test that `keypad.json` still has the six keys `1` `2` `3` `A` `B` `C`; `D` without a mapping: nothing happens, no error
- [ ] USB keyboards, voice commands and the Displays page work as before; tests with `-race`

## On the bench
RB-01 with its screen and one tablet. Default on the screen: the knob moves only the screen. Change it to the tablet. Pull the cable while turning. `$RBATT` from another port has no gap.

## Not included
A name in the line (step 3), `SHOW` (step 2), finding a knob without the setting, a default kept by the daemon.
