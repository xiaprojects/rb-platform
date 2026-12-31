# RBP-008: Remote commands to RB devices, and a versioned hello

State: in progress · Repositories: `rb-esp`, `rb-remote-sensor`, `roastbeef` · Issue: #7 · Owner: xiaprojects

2026-12-31: the code of all packages is built. The manual (WP11) and the bench test (WP12) are open.

## Problem
An RB-02 without touch cannot reach its settings, so its compass cannot be calibrated. RB-11 already obeys
`$RBCMD`, but only a PC can send it. RB-01 sends no command, and does not know which device, with which
software, is on a port: it skips the hello `$RBDSP` that RB-02 sends. (Written before the work; the state today is in the
[table of the packages](../docs/rbp-008/README.md#the-packages).)

The commands, the devices, the handshake and the priorities are in
[docs/remote-commands.md](../docs/remote-commands.md).

**Builders start here:** [docs/rbp-008/](../docs/rbp-008/README.md), fifteen work packages and the state of each.

## Requirements

**Hello, `$RBDSP`**

- RBP-008-10: `rb-esp` shall add to `$RBDSP` the protocol version as field 15, a whole number from 1, the
  command groups it obeys as field 16, the chip as field 17 and the image name as field 18, and leave fields 1 to 14
  as they are.
- RBP-008-12: `rb-remote-sensor` shall send `$RBDSP` at the start and every 10 s, with product line 11, its
  software version, its serial number, the protocol version, its command groups, the chip and the image name. A field it has no value for shall be empty.
- RBP-008-14: `roastbeef` shall send its own `$RBDSP`, with product line 1 and its software version, every 10 s
  on the serial outputs that carry NMEA, and never to a network or Bluetooth client.
- RBP-008-16: `roastbeef` shall read `$RBDSP` on every serial input and show, for each port, the product, the
  software version, the serial number, the protocol version and the command groups.
- RBP-008-18: `roastbeef` shall show the identity of a port as not available when no valid `$RBDSP` has
  arrived for 30 s.
- RBP-008-19: `roastbeef` shall offer, for a serial output, an input setting that reads only `$RBDSP` and
  `$RBDIA`, so that data an RB-09 prints back never comes in as attitude, air or engine data.
- RBP-008-20: `roastbeef` shall take a missing, empty or unreadable field 15 or 16 as "obeys no command",
  and still show the other fields.
- RBP-008-22: `roastbeef` shall ignore a received `$RBDSP` of product line 1, and shall not use any `$RBDSP`
  to decide whether attitude, air or engine data is valid.
- RBP-008-24: `rb-esp` shall ignore a received `$RBDSP`, with no change to what it shows.
- RBP-008-26: `rb-remote-sensor` shall ignore a received `$RBDSP`, and a hello that cannot be sent shall not
  throw away attitude data that waits to be sent.

**Commands, `$RBCMD`**

- RBP-008-28: `rb-remote-sensor` shall confirm, as `$RBDIA,0,SYS,<line>`, every command that its model carries
  out, in the sensor node and in the engine node, and no other.
- RBP-008-30: `rb-esp` shall obey the commands of priority P1 of its groups, also on a unit without touch.
- RBP-008-32: `rb-esp` shall drop, whole and with no effect, a command with a wrong or missing checksum, an
  unknown name, a wrong number of values, or a value out of range.
- RBP-008-34: `rb-esp` shall keep, for a command, every check that the button for the same function has.
- RBP-008-36: `rb-esp` shall confirm each command it understands, on USB, as `$RBDIA,0,SYS,<line>`.
- RBP-008-38: `rb-esp` shall say why, as `$RBDIA,1,<component>,<reason>`, when a check refuses a command.
- RBP-008-35: The RB-04 of `rb-esp`, once it announces the group GAUGES, shall colour each engine number it shows with the limits set by `EMSNUM`, and
  shall give no colour to a number that has no limits, no reading, or a source that stopped.
- RBP-008-37: `roastbeef` shall send an empty field in `$RBEMS` and `$RBCYL` for an engine value it has never received, or not for 5 s.
- RBP-008-39: The RB-04 of `rb-esp` shall colour each CHT and EGT bar with the scale and the limits set by `EMSBAR`, the same after a power cycle, and
  shall show the colour of a new band at the first value inside it.
- RBP-008-40: `roastbeef` shall write a command to exactly one configured serial port, and never to a network
  or Bluetooth client.
- RBP-008-42: `roastbeef` shall not relay an `$RBCMD` that it receives on any input.
- RBP-008-44: `roastbeef` shall ask the pilot to confirm, with the port, the exact line and what can go wrong,
  every command marked "Confirm" in the command table and every free text line.
- RBP-008-46: `roastbeef` shall not refuse a command because of speed, flight state or a missing GPS fix, until
  [RBP-009](RBP-009-remote-command-speed-check.md) replaces this requirement.
- RBP-008-48: `roastbeef` shall refuse commands from network clients unless this is allowed on the RB-01 screen.
- RBP-008-50: `roastbeef` shall offer a listed command only if the product, the command groups and the protocol
  version of the device include it. Without a hello, it shall offer the commands of the model set by the user.
- RBP-008-52: `roastbeef` shall write every command sent to the flight log, with its origin, port and line,
  and with any serial number in it cut to its last 4 characters.
- RBP-008-54: `roastbeef` shall report a command as confirmed only if the device confirms it on the same port
  within 2 s, and otherwise as "no answer", and shall not repeat it by itself.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes. A command can change a stored correction, so that attitude, heading or altitude is wrong on every display that uses it, also after a power cycle. **RB-01 does not prevent this in flight** (-46, owner's decision for the hangar phase; the speed check is RBP-009). What remains: the confirmation (-44), the device's own checks (-32, -34), the screen as the only origin (-48) and the flight log (-52). A new hazard row is needed in `roastbeef`. The hello alone changes no flight data (-22). **Wrong engine limits show green on an engine that is too hot** (-39): the order of the limits is checked, the numbers cannot be; the example lines name their source, and the manual asks for a second look |
| Pilot | A new "Device commands" section in the RB-01 settings, and the software version of each device. No new alert |
| Shared data | `$RBDSP` gets fields 15 to 18 and two more writers; `$RBCMD` gets a writer (RB-01) and a reader (RB-02). `$RBEMS` and `$RBCYL` from RB-01 get empty fields, as RB-11 already sends (-37); released RB-04 software shows 0 for them, as today. See [Contract](#contract) |
| Privacy and security | Something new can command the devices. The wire has no authentication, so RB-01 is the gate (-40, -42, -48). `/setSettings` has no origin check today: the gate prevents accidents, not an attack from the aircraft Wi-Fi. The hello carries a serial number, so it stays off the network (-14) and out of the flight log, which can go to the cloud (-52) |
| Manuals | RB-01 (settings), RB-02 (setup without touch), RB-04 (engine colours), RB-11 (calibration) |
| Certification records | `roastbeef`: new `RB-HLR-CMD` requirements and one FHA row. `rb-remote-sensor`: requirements for the hello |

## Contract
The fields, the groups and the handshake: [docs/remote-commands.md](../docs/remote-commands.md). For the readers:

- **Who writes it:** each device its own, on its own port. Nobody forwards one.
- **Missing fields 15 to 18:** rb-esp 1.7.4. It obeys no command.
- **No hello:** an older device, or RB-11 as it is today, which does obey: the user sets its model.
- **The writer stops:** after 30 s the identity is not available.
- **After a restart of RB-01:** the next hello, within 10 s, fills the identity again.
- **An old RB-01** skips the sentence, whatever its length.

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-008-10 | test | host test: the whole sentence; the longest values fit the buffer |
| RBP-008-12 | test | host test: the sentence and its period |
| RBP-008-14 | test | Go: on a serial output's queue, on no UDP, TCP or Bluetooth client |
| RBP-008-16 | test | Go: hello of 1.7.4, of version 1, of RB-11; log text in front of it; two ports |
| RBP-008-18 | test | Go: 29 s and 31 s of silence |
| RBP-008-19 | test | Go: `$RBATT`, `$RBAIR`, `$RBEMS` and `$RBCMD` printed back by an RB-09 change nothing |
| RBP-008-20 | test | Go: field 15 or 16 missing, empty, `x`, negative |
| RBP-008-22 | test | Go: RB-01's own hello back on an input; a hello alone makes no source healthy |
| RBP-008-24 | test | host test of the slave and engine data parsers |
| RBP-008-26 | test | host test: received hello; send refused while attitude waits |
| RBP-008-28 | test | host test: `TCCAL` confirmed by the engine node and not by the sensor node; every sensor command the other way |
| RBP-008-30 | test | host test of the parser and of each setter; then a compass calibrated on the bench |
| RBP-008-32 | test | host test: each fault, and a line cut at every byte |
| RBP-008-34 | test | host test: refused while rotating, as the button |
| RBP-008-36 | test | host test: understood gives the line, dropped gives none |
| RBP-008-38 | test | host test: `CAGE` while rotating gives the confirmation and then the reason |
| RBP-008-35 | test | host test: each limit of each gauge on both sides; no limits, empty field, stopped source: white |
| RBP-008-37 | test | Go: never received, 4 s and 6 s old, a true 0; read back by the RB-04 parser |
| RBP-008-39 | test | host test: each limit, one degree below, at and above it; stored and read back; never set, the colours of today |
| RBP-008-40 | test | Go: one queue only |
| RBP-008-42 | test | Go: UDP, Bluetooth, FLARM and serial inputs |
| RBP-008-44 | test | Go: refused without the confirmation; display test of the dialog |
| RBP-008-46 | test | Go: the same result on the ground, at 100 kt and without a fix |
| RBP-008-48 | test | Go: request from the screen and from the network |
| RBP-008-50 | test | Go: product, group and version each missing in turn; no hello, with and without a model set |
| RBP-008-52 | test | Go: the row in the flight log; `RESET,ALL,<serial>` shows 4 characters of it |
| RBP-008-54 | test | Go: right port, wrong port, 2 s passed |

## Already there

| Where | What | State |
|---|---|---|
| `rb-esp/main/RB/RB02_GUIHelpers.h`, `.c` | `$RBDSP`, 14 fields, at boot and every 10 s | built, in release 1.7.4 |
| `rb-remote-sensor/components/rs_core/src/rs_cmd.c`, `docs/protocol.md` | `$RBCMD` parser. The sensor node confirms in `$RBDIA`, also `TCCAL`, which it does not carry out; the engine node confirms nothing | built |
| `rb-remote-sensor/components/rs_platform/src/rs_usb.c` | image, version and serial as two `$RBDIA` texts at the start only | built |
| `roastbeef/docs/tech-debt/rbcmd-commands.md` | what each class of command can do wrong, and the decisions taken | planned |
| `roastbeef/docs/tech-debt/rbcmd-plan.md` | design of the sender in RB-01: files, catalogue, gate, REST, screen, tests | planned |
| `roastbeef/docs/tech-debt/usb-firmware-update.md` | uses the same table of devices, and holds a port during an update | planned |
| `roastbeef/main/remotesensor.go` | reads each port and knows which port a line came from | built |

`rbcmd-plan.md` stays the detailed design for RB-01, corrected on 2026-12-25 to agree with this page.

## Plan
Fifteen work packages, with their order, the frozen interfaces and the prompt for the agent:
[docs/rbp-008/](../docs/rbp-008/README.md). Each is safe to merge alone, because a missing field or hello has a meaning.

## Accepted when
- **built:** every test above passes in its repository.
- **bench:** RB-01 shows the versions of a real RB-02 and RB-11. From RB-01, the compass of an RB-02 without touch
  is calibrated, and an RB-11 calibration is read and written back. With rb-esp 1.7.4, RB-01 offers no command.
- **flown:** a flight with both devices connected, with no change in the attitude source or its alerts.

## Not included
- Priorities P2 and P3 of the RB-02 family: P2 is [RBP-021](RBP-021-remote-commands-p2.md), a draft.
- A check of speed or flight state: [RBP-009](RBP-009-remote-command-speed-check.md).
- Commands that RB-01 sends by itself, such as the QNH.
- Commands over Wi-Fi or Bluetooth to a device. A phone to an RB-02 without touch: [RBP-014](RBP-014-phone-remote-rb02.md).
- An address in the command (`@serial`) for several devices on one wire.
- A copy of each device's calibration kept in RB-01.
- Showing RB-01's version on an RB-02.
- A sign on RB-04 for a red gauge that is not selected (technical debt).

## Decided by the owner, 2026-12-25
1. "Version of the product" is the software version: field 3, which exists.
2. RB-02 confirms commands, as RB-11 does.
3. No limits by speed or flight state **for now**: the work is in the hangar and must be easy to test. The speed check is on the
   roadmap as RBP-009. The checks inside the devices stay, because a command must not do what the button refuses.
4. Field 16, the command groups, is agreed, and other fields where they are needed: 17, the chip, and 18, the image name.
5. The code may start.
6. RB-04 gets a command for the colours of its engine bars, with examples for the Rotax 912 and the Lycoming O-360 (2026-12-26).
7. Oil, RPM, manifold pressure and voltage of RB-04 will get colours too; the command is prepared now (2026-12-26). Oil means temperature **and**
   pressure, so RB-04 will show the oil pressure too.
8. On RB-04 the pilot will choose what is displayed with the N and S zones of the screen. This, and the colours of the numbers, are made directly in
   `rb-esp`, not by a builder of this plan (2026-12-26).
9. An RB-04 without touch chooses with the knob, when the knob is integrated. No command for it (2026-12-26).
10. A red gauge that is not selected gives no sign on RB-04: accepted for now as technical debt (2026-12-26), see
   [WP14](../docs/rbp-008/wp14-rb04-numbers.md).
11. The image name (field 18) is one text made by the build, and it alone says which firmware file fits: with the pixel clock where a display has
   several, and `-public` for a build without the closed sources (2026-12-27).

## Open questions
1. **`MAGCAL,ACCEPT`:** RB-02 waits for it, RB-11 stores a good result at once. Kept as it is, unless the owner wants one way.
2. **`EMSBAR`, white below `green`:** today a cold engine shows green. White is what RB-01 shows. It appears only after `EMSBAR` sets it.
3. **`$RBEMS`, 5 s** without a new value before the field is empty (-37): a proposal.
4. **Closed, 2026-12-31. A group says more than an RB-11 obeys** (found while building WP2). RB-11 announces LINK but does not know `NMEAOUT`, and its
   engine node announces ENGINE but does not know `EMSBAR`. RB-01 now checks the product too, as proposed: each command of `main/rbcmd_catalogue.json`
   lists its products, and `offeredTo()` in `main/rbcmd_catalogue.go` wants product, group and version (roastbeef #357). `NMEAOUT` is listed for 2, 7 and 9,
   `EMSBAR` for 4: an RB-11 gets neither. `TestRbcmdOffer` checks that the engine node is offered `RESET,ALL` and `TCCAL` only. Typed as a free line they can
   still be sent, after a question that says that the device did not announce them.
5. **`LIGHT,0`** makes the screen dark, which looks like a failure. Allowed here.
6. **An RB-02 does not tell RB-01 how a compass calibration ends** (found while writing WP12, 2026-12-31, read in the code). The result is on its Setup screen
   and, as `MAGCAL,…` text for support, on USB; no `$RBDIA` says "ready" or "failed", so RB-01 shows nothing. The page of RB-01 says "watch the messages,
   then ACCEPT": there are none. Without touch the pilot can only send `ACCEPT` until it is no longer refused with `no calibration to accept`, and cannot tell a
   failed calibration from one that is not finished. Proposal: `rb-esp` sends one `$RBDIA`, component `MAG`, when the fit is ready or rejected. Before the bench test,
   or after it?
