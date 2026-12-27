# WP4: RB-02 family obeys the P1 commands

[All packages](README.md) · Repository `rb-esp` · Requirements RBP-008-30, -34, -36, -38 · Size L · Needs WP1, WP3 and WP13

**Before you start, ask the owner** in the issue whether the open work on `RB_Usb.c`, `RB02.c` and `RB02_RBDia.*` is published: this package
changes the same lines.

## Goal
A P1 command that arrives on USB does what the button for the same function does, with the same checks, on every variant, also without
touch. The hello announces the groups.

## Shape
```text
 USB task                                     LVGL task
 line ─► RB_Cmd_Parse ─► confirm ─► queue ─► RB_Cmd_Apply ─► the same function as the button
                                               └─► refused: $RBDIA,1,<component>,<reason>
```

- **Nothing is applied in the USB task.** LVGL is not safe from two tasks, and neither are the globals. The queue (8 entries) is emptied in
  `rb_increase_lvgl_tick()` in `RB02.c`.
- Order: look whether the queue has room, print the confirmation, then put the command in the queue. The other way round, a refusal can come
  before its confirmation. No room: no confirmation, and `$RBDIA,1,SYS,busy`.
- A confirmation is one `printf` of the whole line, so that nothing lands inside it.
- **One function for the button and the command.** Where the button callback holds the logic, move it to a function that both call. Do not
  copy it: two copies differ after a year.

## Which variants
- Today the USB reader is compiled only for wired traffic, USB GPS, engine and slave variants. The GPS and MAG variants have none, and
  those are the ones that need commands most.
- Add **one** switch, `RB_ENABLE_CMD`, on by default in `RB02_Defines.h`, and add it to the conditions in `RB_Usb.c` and at **both** places in
  `main.c` (the include and the start of the task). The include lacks `RB_ENABLE_EMS` today: say so in the pull request.
- **Do not switch on `RB_ENABLE_USB_NMEA`** to get the reader: it changes the source of the GPS.
- An RB-09 prints back each line (`Slave Data: …`). That stays. The confirmation is another line.
- A command on the GPS input (UART) is P2 work.

## Each command
"Stored" means: with the function that stores today, and only when the value changed, to save the flash.

| Command | Do it with | Stored | Take care |
|---|---|---|---|
| `SCR` | code to tab through the table of `RB02_ScreenCodeRegister()`, then `lv_tabview_set_act()` | no | a reverse lookup is new. A code this variant lacks: refuse with `no screen` |
| `LIGHT` | `Set_Backlight()`, and move the slider if there is one | no | as today |
| `UNITSPD` | `isKmh`, `nvsStoreSpeedArc()` | yes | the same function stores `ARC`: see below |
| `UNITQNH` | `singletonConfig()->qnhIsInInches`, `nvsStoreQNHInches()` | yes | draw the QNH again |
| `QNH` | `QNH`, `settingsAutoQNH = 0`, `RB02_AltimeterQNHUpdated()` | no | as the button: after a restart the stored automatic setting is back |
| `QNHAUTO` | `settingsAutoQNH`, `nvsStorePCal()` | yes | |
| `ARC` | store only, in effect from the next power-on | yes | see below |
| `HDG` | a new absolute setter in `RB02_HeadingSource`, then `RB02_CompassStore_SaveHeadingSource()` | yes | today there is only "next". Entering `GYR` must continue from the value shown, as the tap does. A source this variant lacks: refuse |
| `CAGE` | `QMI8658_GyroCalibrationStart(QMI8658_GYROCAL_MANUAL_WINDOWS)` | no | see below |
| `PANEL` | `PanelAlignment`: `.x` roll, `.y` pitch, `.z` yaw; `nvsStoreGyroCalibration()` | yes | the sliders show the value × 500: move them, or the next touch writes the old one |
| `MAGCAL` | `RB02_CompassService_Command()` with `_CAL_START`, `_CAL_START_GROUND`, `_CAL_START_LEVEL`, `_CAL_ACCEPT`, `_CAL_CANCEL` | by the service | no chip (`chipPresent` in the snapshot): refuse with `no compass chip`. `ACCEPT` without a finished fit: refuse |
| `MAGMOUNT` | a new absolute setter, made as `RB02_CompassService_SetFilter()` | by the service | clear the skew, as `MOUNT_NEXT` does |
| `NMEAOUT` | `settingsEnableNMEAOutput`, `nvsStoreSettingsEnableNMEAOutputChanged()` | yes | |
| `EMSBAR` | `RB04_EMS_SetScale()` of [WP13](wp13-rb04-colours.md) | yes, by that function | only with `RB_ENABLE_EMS`; group ENGINE. Not stored: `$RBDIA,1,CHT,not stored` (or `EGT`) |
| `EMSNUM` | nothing yet: [WP14](wp14-rb04-numbers.md) | | **do not confirm it, do not announce GAUGES.** The parser knows it already; the firmware must be silent, as for an unknown command |

**`ARC`.** The dial is drawn once at the start, but the needle uses the globals at once. Changing the globals makes the needle point at the wrong
number: **a wrong airspeed**. So keep the eight new values beside the globals, store those, and do not touch the globals until the next
start. `nvsStoreSpeedArc()` also runs for `UNITSPD` and from the sliders: it must not write the old dial over the new one. Refuse nothing;
send `$RBDIA,0,SPD,dial changes at the next power-on`.

**`CAGE`.** It starts at once and ends within 30 s. If the aircraft rotates all that time it gives up and keeps the old correction. The outcome
is taken by `QMI8658_GyroCalibrationTakeEvent()` in `RB02.c`, which can be read only once: send the message there. Accepted: `$RBDIA,0,ATT,gyro
calibrated`. Gave up: `$RBDIA,1,ATT,<RB02_GyroCal_ReasonText()>`. "Rejected, still trying" is not a message.

## The groups in the hello
Built from the same `#ifdef` as the commands, in one function. A group is announced **only if every P1 command that the table lists for this product
in that group works** in this variant. No compass code in the build: no COMPASS. An RB-09 has no sensors: DISPLAY, INSTRUMENT, HEADING, LINK at most.
A compass build without a chip announces COMPASS and refuses with a reason: the chip can be plugged in later.

## Tests that must exist
Put `RB_Cmd_Apply()` in a file of its own that a host test can build with fakes, as `test_compass.c` does.

- [ ] each command changes its value and nothing else; the same value twice writes the flash once
- [ ] the order: confirmation first, then the reason, from one refused command
- [ ] `CAGE` while rotating: confirmed, gives up, the old correction is unchanged
- [ ] `MAGCAL` without a chip; `ACCEPT` without a fit
- [ ] `MAGMOUNT` clears the skew; 0 and 47
- [ ] `HDG`, all nine changes between three sources; into `GYR` with no jump
- [ ] `ARC`: the globals do not move; `UNITSPD` after it does not lose the new dial
- [ ] a dropped line gives no confirmation and no change
- [ ] `EMSNUM`: no confirmation, no change, GAUGES not in the hello
- [ ] a queue that is full
- [ ] the groups for five sets of switches: GPS, MAG, EMS, traffic, slave
- [ ] the button still does what it did (the tests before yours pass unchanged)

Then compile one variant of each kind: GPS, MAG, USB, TRAFFIC, EMS, RB-09, a 480 pixel one and the 3.5 inch.

## Check on a display, if you have one
Send lines with a serial terminal. Watch `min free heap` in the hello, field 13, before and after an hour. `LIGHT,0` and back.

## Documents
`docs/compass-calibration.md` (without touch), `CHANGELOG` or release notes if there are any, `test/host/README.md`.

## Not included
P2 and P3. Commands on UART, Wi-Fi or Bluetooth. A new check that the button does not have.
