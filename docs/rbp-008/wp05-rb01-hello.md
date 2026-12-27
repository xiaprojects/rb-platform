# WP5: RB-01 reads the hello and sends its own

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-008-14, -16, -18, -19, -20, -22 · Tags RB-HLR-CMD-090, -100, -110 · Size M · Needs nothing

## Goal
RB-01 knows which device, with which software, is on each serial port, and says it at `GET /devices`. It sends its own hello. A new input setting
lets it listen to a display without taking the display's echo for sensor data.

## Where
| File | Change |
|---|---|
| `main/rbdsp.go`, `rbdsp_test.go` | new: types and functions of [interfaces.md, C](interfaces.md#c-the-hello-in-rb-01-wp5-makes-it-wp8-uses-it), the table of devices, the sender |
| `main/remotesensor.go` `handleSerialLine()` | one `else if` for `$RBDSP` |
| `main/network.go` | `SERIAL_INPUT_MESSAGES = 2`, `validSerialInputProtocol()`, `serialInputReader()` |
| `main/managementinterface.go` | `GET /devices` |
| `requirements/RB-HLR-CMD.md`, `requirements/README.md` | the requirements, in the format of `RB-HLR-QRM.md` |

## Facts
- `handleSerialLine(dev, line, now)` splits a line at each `$` and checks each checksum. That already handles log text in front of a hello.
- **Three ways lines come in:** `AttitudeSerialInDevice`, `RemoteSensorDevices`, and serial outputs with an input protocol. The first two go
  through `openRemoteReader()`, the third through `serialInputReader()`. All call `handleSerialLine()`.
- **The clock** is the `now` that is passed (`stratuxClock.Time`), not `time.Now()`: the wall clock jumps when GPS sets it.
- **The hello is not data.** Do not call `mark()` and do not move `lastLine`: a source that sends only a hello stays "not receiving".
- **Do not put the identity in `RemoteSensorStatus`.** That struct is a row of the flight log each second, a flight log can go to the cloud, and
  the hello has a serial number.
- Lock: a mutex of its own. Never hold it while you take `remoteMu` or `netMutex`.

**Input setting 2, "messages only".** An RB-09 prints back all it receives. With setting 1, RB-01 would read its own `$RBATT` as the attitude of
another device. With 2, only `$RBDSP` and `$RBDIA` pass, everything else is dropped before it is parsed. Check every place that compares
`InputProtocol` with 1 or "not 0": `serialInputNeeded()` must open the port, `attitudeSerialInputs()` and `aliasSerialDevice()` must **not** list it as an
attitude source.

**The own hello:** `$RBDSP,1,,<stratuxVersion>,,,,,<uptime s>,,,,,,,1,0,,*hh`, every 10 s, into the queue of each **serial** connection with an NMEA capability. Do
not use `sendNetFLARM()`: it also reaches UDP, TCP and Bluetooth clients.

**Older RB-11:** its start texts `$RBDIA,0,SYS,<image> <version>` and `$RBDIA,0,SYS,serial <serial>, …` fill the identity with `source: "boot"`,
only while there is no hello. They come once, so they do not get old after 30 s: they go when the port closes.

## Tests that must exist
- [ ] each hello of [interfaces.md](interfaces.md#a-on-the-wire); log text in front; a field missing, empty, `x`, negative, 300 characters
- [ ] field 15 or 16 bad: groups 0, the other fields shown
- [ ] product 1 ignored; a bad checksum ignored
- [ ] 29 s available; 31 s not, and then **every** value of `/devices` empty
- [ ] two ports, two devices; a device replaced by another on the same port
- [ ] a hello alone: no attitude source healthy, no alert, `RemoteSensorStatus` unchanged
- [ ] setting 2: `$RBATT`, `$RBAIR`, `$RBEMS`, `$RBCYL`, `$RBCMD` change nothing; the port is not in the list of attitude sources
- [ ] the own hello: once in each serial NMEA queue, in no UDP, TCP or Bluetooth one, not in a GDL90 one
- [ ] the start texts of RB-11 alone, and then a hello
- [ ] with `-race`

## Documents
`docs/http-api.md` (`/devices`, `InputProtocol` 2), `docs/settings-reference.md`, `docs/integration/slave-nmea-display-format.md` §5.

## Not included
Commands. The page: [WP6](wp06-rb01-devices-page.md). Showing anything to the pilot as an alert.
