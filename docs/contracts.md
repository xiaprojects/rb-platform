# Interfaces shared between repositories

Change one side and you must check the other. The source of truth is the named file, not this
page.

| From → to | How | Source of truth | Watch out |
|---|---|---|---|
| Engine sensors → RB-01 | `POST /setEMS`, flat JSON of name → number | `roastbeef/main/ems.go`, `rb-ems-go/AGENTS.md` | the names (`cht1`, `egt1`, `enginerpm`, …) are used by the display, the voice rules and the cloud |
| Addons ↔ RB-01 | `POST /bridge/float`, WebSocket `/bridge/float/ws`, name → number | `roastbeef/main/bridge.go`, `rb-addons-template/docs/` | one value that is not a number drops the whole message |
| Any service → alerts | `POST /alert` with type, title, optional `Tts` | `roastbeef/docs/http-api.md`, `rbvoice/docs/tts-integration.md` | event type numbers are never reused or renumbered |
| RB-01 → voice | WebSocket `/alerts`; `Tts` empty means silent | `rbvoice/docs/tts-integration.md` | |
| RB-01 ↔ voice page | bridge keys `voice_trigger`, `voice_wakeword` | `rbvoice/docs/voice-control.md` | only a change from 0 to 1 is a press |
| Voice → RB-01 | bridge keys `voice_recognition`, `voice_tts`: 1 = works, 0 = off or failed; `voice_tts` is 0 also when alerts are not spoken. Written by `rbvoice` only, and again after RB-01 restarts | `rbvoice/docs/voice-control.md` | the display plays its own alert sound unless `voice_tts` is 1. A key missing with `voice_wakeword` present is an old rbvoice, which recognises and speaks; both missing is no rbvoice. The last value stays when rbvoice stops or crashes |
| RB-01 → round instruments, tablets | NMEA/FLARM and GDL90 | `roastbeef/docs/integration/`, `rb-esp/main/RB/` | field order is shared by a Go writer and a C reader |
| RB-02, RB-11 → RB-01 | `$RBATT`, `$RBAIR` over USB | `roastbeef/docs/integration/slave-nmea-display-format.md` | silence means invalid. Fields are only added at the end |
| Devices ↔ RB-01, who is there | `$RBDSP` on the serial port, every 10 s | [remote-commands.md](remote-commands.md#the-hello) | fields 1 to 14 are released in rb-esp 1.7.4; 15 to 18 are built and not released. Each side sends its own, nobody forwards one. Silent for 30 s = not available. Never decides whether flight data is valid |
| RB-01 → devices, commands | `$RBCMD` to one serial port, confirmed by `$RBDIA,0,SYS,<line>` | [remote-commands.md](remote-commands.md#commands) | built in RB-01, the RB-02 family (P1) and RB-11, not released. Never over the network, never forwarded. Confirmed means understood, not succeeded |
| RB-11 knob, RB-12 → RB-01, RB-02 | `$RBCMD,NAV` and `SHOW`, with a display name that can be empty; back to an RB-12 `$RBSTA,DSP`. RB-12 → RB-01 also `AP`, `COMSWAP`, `COMDUAL`; back `$RBSTA,AP`, `HOME`, `COM` | [display-control/interfaces.md](display-control/interfaces.md) | planned, RBP-015 and RBP-016. The knob does not know who listens: a new meaning of a key must be good for both receivers. All commands on one page: [device-commands.md](device-commands.md) |
| Knobs, keys, RB-12 → RB-01 | `$RBCMD` with names of its own (`KEY`, `ALTSEL`, `COMSBY`, …), hello field 19 | [cockpit-controls/interfaces.md](cockpit-controls/interfaces.md) | planned, RBP-012 and -013. Obeyed only from a device that the pilot has allowed. A name is never in both `$RBCMD` tables: an RB-09 prints back what RB-01 sends |
| RB-01 → RB-12, state | `$RBSTA`, every second, to that port only | [cockpit-controls/interfaces.md](cockpit-controls/interfaces.md#d-the-status-rbsta) | planned, RBP-013. Empty = not known; silent for 3 s = not known |
| Phone app → RB-02 without touch | `$RBCMD` of RBP-008 over Bluetooth LE; back `$RBDSP`, `$RBDIA`, `$RBSTA` | [cockpit-controls/interfaces.md](cockpit-controls/interfaces.md#h-phone-to-rb-02-over-bluetooth-le) | planned, RBP-014. The service numbers never change once released: the two apps and the devices in the field are updated at different times |
| Engine rules | `rbvoice-aircraft-rules.json` | `rbvoice`, `roastbeef/main/ems.go` | a colour band changes both the voice and the alerts |
| Settings and status → web pages, simulator | `/getSettings`, `/setSettings`, `/getStatus` | `roastbeef/main/gen_gdl90.go`, `roastbeef/docs/settings-reference.md` | `rbsimulator` carries its own copy of the old web UI and an emulated status. Every status field is also a flight log column |
| OTA package → RB-01 | `<component>-<number>-<YYYYMMDD>.tgz`, and `/opt/stratux/<component>.version` | `roastbeef/main/ota.go`, [packaging.md](packaging.md) | the version is one whole number; the component name never changes |
| Flight log → cloud | `flightlog-*.sqlite` | `roastbeef/main/datalog.go` | only add tables and columns |
| Flight privacy | empty file `<log>.sqlite.noupload` | `roastbeef/main/cloudflights.go` | covers the flight log only, not audio: see RBP-002 |
| Recordings | `vrin_`, `vrout_`, `radio_` WAV files, UTC in the name | `rb-cloud-upload/docs/audio-upload.md` | the server accepts these names only |

## Finding every reader

The table is not complete. Search the name of the field in all the repositories you have beside
this one, in every text file and not only in the languages you expect:

```bash
grep -rnIw --exclude-dir={.git,node_modules,build} '<field>' ../rb-* ../rbsimulator ../rbvoice ../roastbeef
```

List in the issue what you found and what you could not check.

## Removing a field

Only when all of these hold:

1. The field never carried information, or each of its readers has a replacement.
2. The issue lists every reader found, and what an old reader does when the field is missing.
3. New software accepts old files and old messages that still have it, and a test shows it.
4. The function owner agrees in the issue or the pull request before the merge.

Never give the old name a new meaning.
