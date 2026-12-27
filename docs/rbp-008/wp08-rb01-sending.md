# WP8: sends one command to one port, and logs it

[All packages](README.md) · Repository `roastbeef` · Requirements RBP-008-40, -42, -52, -54 · Tags RB-HLR-CMD-010, -020, -060, -080 · Size L · Needs WP7; WP5 for the hello

## Goal
The HTTP addresses of [interfaces.md, E](interfaces.md#e-the-commands-over-http-wp8-makes-them-wp9-uses-them). A command goes to exactly one serial port; the answer
of the device is found and shown; each command sent is in the flight log.

It can be three pull requests, in this order: ports and writing; history, confirmation and log; HTTP.

## Where
| File | Content |
|---|---|
| `main/rbcmd_targets.go` | the ports that can take a command, and how to write to each |
| `main/rbcmd_journal.go` | the last 100 requests, the search for the answer, the flight log row |
| `main/rbcmd_rest.go` | `/rbcmd*`. One `HandleFunc` for each in `managementinterface.go` |
| `main/remotesensor.go` | the answers pass here; `readers` becomes reachable |
| `main/gen_gdl90.go` or where the settings are | `RBCMD_Enabled` (true), `RBCMD_NetworkAllowed` (false), `RBCMD_Devices` |

## Facts
The design: `roastbeef/docs/tech-debt/rbcmd-plan.md` §2, §7 and §8. If it differs from interfaces.md, interfaces.md wins.

**Writing**
- A serial output has a queue: `conn.MessageQueue().Put(priority, maxAge, line)`. A priority of -100 puts it first and past the sleep filter; an age of 2 s
  means that a late command is dropped and not sent late.
- The input ports (`AttitudeSerialInDevice`, `RemoteSensorDevices`) have no writer today. Their open ports are in `readers`, a variable inside
  `attitudeSerialManager()`: move it out, with a mutex, and write one whole line at a time.
- One path in both lists is one target, written through the queue.
- `netMutex` protects `clientConnections`. `globalSettings.SerialOutputs` has no lock: read plan §2.2 first.
- A closed port is refused. RB-01 opens no port for a command.
- Not a target: the GPS receiver, the radios, every network and Bluetooth client.

**The answer**
- RB-01 cleans the line it sent (`rbcmdClean`) and waits 2 s for `$RBDIA,0,SYS,<that>` **from the same port**. A `$RBCMD` that comes back is no
  answer: an RB-09 prints back all it receives.
- The confirmation is taken out: it must not reach `applyRBDIA()`, or it replaces the alert of the device. Every other `$RBDIA` goes there as today, and those
  of the next 5 s are also added to the history entry.
- No answer: say so. **Never send it again:** an action would run twice.

**The log**
- `logAlert(AlertDataLogger{Event: "rbcmd", …})` writes a row and raises no alert.
- A serial number is cut to its last 4 characters in the flight log, the daemon log **and** the history. The confirmation of `RESET` and `OFF`
  has it too.

**Who asks**
- `Local` is true only if `r.RemoteAddr` is loopback. The server sets it; a value in the request is ignored (`json:"-"`).
- A page on another site can make the pilot's browser send a request. Accept `POST` with `Content-Type: application/json` only, and refuse an `Origin` header
  that is not the host asked.
- `RBCMD_NetworkAllowed` can be changed from the screen only.

## Tests that must exist
- [ ] two serial outputs, one UDP, one TCP, one Bluetooth client: the line is in **one** queue
- [ ] a command overtakes a full queue; one that waited over 2 s is dropped
- [ ] a write to an input port; the port closes while writing; the settings change at the same time (`-race`)
- [ ] **no relay:** an `$RBCMD` that arrives on UDP, Bluetooth, FLARM and serial comes out nowhere
- [ ] confirmation: right port, wrong port, 1.9 s, 2.1 s, a returned `$RBCMD`, cut at 62; it does not reach the alerts
- [ ] a refusal by the device: result `confirmed`, with the reason in `answers`
- [ ] every status of interfaces.md, E; loopback for IPv4 and IPv6; a request that says `"local": true` from the network
- [ ] another `Origin`; a form instead of JSON; a body of 1 MB
- [ ] the flight log row; `RESET,ALL,F412FA9C1E20` leaves only `1E20` in all three places
- [ ] `test/integration/test_rbcmd.py` with the [fake device](wp10-fake-device.md): the whole way, there and back

## Documents
`docs/http-api.md`, `docs/settings-reference.md`, `requirements/RB-HLR-CMD.md`.

## Not included
The page. FLARM as a target. Commands that RB-01 sends by itself.
