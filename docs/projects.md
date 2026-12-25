# Which repository owns what

Public repositories under `github.com/xiaprojects`. How to build and test each one is in the
[tutorial](tutorial/README.md#the-projects). `tools/start_work.sh` clones what the first column names: a new row also
needs a `DEVELOPMENT.md` in that repository and a line in the tutorial.

| Repository | Owns | Language |
|---|---|---|
| `roastbeef` | **RB-01 / RB-03**: the daemon, the cockpit display, traffic, terrain, alerts, autopilot guidance, flight log | Go, AngularJS |
| `rb-esp` | **RB-02 / RB-04 / RB-05 / RB-07 / RB-09**: round instruments on ESP32-S3 | C, ESP-IDF, LVGL |
| `rb-ems-go` | Engine sensors on a Raspberry Pi | Go |
| `rb-ems-esp32` | Engine sensors on one ESP32-S3 board | C, ESP-IDF |
| `rbvoice` | **RB-08**: spoken alerts and offline voice commands | Python |
| `rb-llm` | RB-08 option: offline language model | Python |
| `rb-remote-sensor` | **RB-11**: remote attitude, magnetometer and air-data node | C, ESP-IDF |
| `rb-vor` | VOR, localizer and glide slope receiver on RTL-SDR | Python |
| `rb-sdr-radio` | Airband receiver on RTL-SDR, receive only | Python |
| `rb-emc-scanner` | Finds the interference the avionics make, with an RTL-SDR. Built, not yet run with a real receiver | Python |
| `rb-radar-altimeter` | Radar altimeter addon, height callouts | Python |
| `rb-addons-template` | Starting point for a new RB-01 addon | Go, Python |
| `rb-taskmanager` | **RB-06**: switches between Android and the RB-01 screens | C++ |
| `rb-avionics-remote-android`, `rb-avionics-remote-ios` | Tablet and phone apps for the RB-01 screen | |
| `rb-cloud`, `rb-cloud-upload` | Flight log website, and the uploader on the aircraft | JavaScript, Python |
| `rbsimulator` | Drives the instruments from a flight simulator or a recorded flight. Bench only | C# |
| `goflying` | Attitude and sensor driver library used by RB-01 | Go |
| `rb-pcb`, `rb-cases` | Board reference designs, printable cases and panels | KiCad, CAD |
| `rb-manuals` | Pilot, maintenance and installation manuals | Markdown |

"RB-10" (electronic circuit breakers) is announced and has no design yet.

## Where a new function goes

1. It reads a new sensor or radio, or adds a page to RB-01: an addon, from `rb-addons-template`.
2. It must work with every addon stopped, or it feeds the primary instruments: `roastbeef`.
3. It runs on a round instrument: `rb-esp`.
4. None of these: ask in an issue here before you create a repository.
