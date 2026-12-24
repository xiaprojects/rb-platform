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
| RB-01 → round instruments, tablets | NMEA/FLARM and GDL90 | `roastbeef/docs/integration/`, `rb-esp/main/RB/` | field order is shared by a Go writer and a C reader |
| RB-02, RB-11 → RB-01 | `$RBATT`, `$RBAIR` over USB | `roastbeef/docs/integration/slave-nmea-display-format.md` | silence means invalid. Fields are only added at the end |
| Engine rules | `rbvoice-aircraft-rules.json` | `rbvoice`, `roastbeef/main/ems.go` | a colour band changes both the voice and the alerts |
| Flight log → cloud | `flightlog-*.sqlite` | `roastbeef/main/datalog.go` | only add tables and columns |
| Flight privacy | empty file `<log>.sqlite.noupload` | `roastbeef/main/cloudflights.go` | covers the flight log only, not audio: see RBP-002 |
| Recordings | `vrin_`, `vrout_`, `radio_` WAV files, UTC in the name | `rb-cloud-upload/docs/audio-upload.md` | the server accepts these names only |
