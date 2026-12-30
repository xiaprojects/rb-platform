# RBP-010: Update the firmware of the RB-02 family and RB-11 from RB-01, over USB

State: draft · Repositories: `roastbeef`, `rb-esp`, `rb-remote-sensor` · Issue: to be opened · Owner: xiaprojects

## Problem
To update an RB-02 or an RB-11, the builder takes the USB cable off RB-01, connects a laptop, installs a flashing tool and
types a command. Behind a panel this is often not possible. RB-01 already has the cable and the tool (`esptool`).

## Requirements
"The device" is an RB-02, RB-04, RB-05, RB-07, RB-09 or RB-11 on a USB port of RB-01. "The port" is the serial port of the device.
"The hello" is its [`$RBDSP`](../docs/remote-commands.md#the-hello). "A package" is a firmware package of RB-Cloud, see [Contract](#contract).

There are two modes. In **MANUAL** the user chooses the file and is responsible for it. In **AUTO** RB-01 chooses, and installs only a match (-60).
A requirement that names no mode holds for both.

**Choose the device and the file**

- RBP-010-10: `roastbeef` shall list, on the OTA page, each serial port named in the settings as a serial output, an attitude input or a
  remote sensor, with its USB identity and USB serial number, once for each physical port, also when the device sends no data.
- RBP-010-12: `roastbeef` shall show a port that is not connected, or has no USB device behind it, as not updatable, with the reason.
- RBP-010-14: `roastbeef` shall accept one uploaded file, refuse an empty one, stop receiving above 16 MB, and show the name, the size
  and the SHA-256.
- RBP-010-16: `roastbeef` shall, in MANUAL, not refuse a file or a package because of its content, name or version, and shall say before the
  start that it does not check that it is right for the device, or that it is not a match (-60).
- RBP-010-18: `roastbeef` shall, in MANUAL, start an update only after a confirmation that names the port, the USB serial number and the file, and says
  if the device is the source of attitude, air data or heading in use.

**Hold the port**

- RBP-010-22: `roastbeef` shall not open, read or write the port from the start of the update to its end, under any of the port's names.
- RBP-010-24: `roastbeef` shall write nothing to the device if any other program still has the port open after 5 s, and shall name it.
- RBP-010-26: `roastbeef` shall keep every other serial port and function working during an update.

**Write**

- RBP-010-28: `roastbeef` shall write the file from address `0x0`, without changing a byte that it writes, and shall say in the confirmation
  of MANUAL that the update is to be done on the ground.
- RBP-010-30: `roastbeef` shall leave the settings and the compass calibration of the device as they were, and shall, when it cannot tell
  where they are in the file, say in the confirmation of MANUAL that they can be erased, and install nothing in AUTO.
- RBP-010-32: `roastbeef` shall, in MANUAL, report success only when the update program ends without error and a device with the same USB serial
  number is back within 15 s.
- RBP-010-34: `roastbeef` shall stop the update program and report a failure when it prints nothing for 60 s.
- RBP-010-36: `roastbeef` shall offer, after a failure in either mode, to run the update program again on the device with the same USB serial number, also
  when its port number has changed, with the same file and no new upload, and shall
  not do it by itself.
- RBP-010-38: `roastbeef` shall release the port at the end of every update, whatever its result, and use it again within 15 s if the
  device is there.

**Show and record**

- RBP-010-40: `roastbeef` shall run one update at a time, and refuse its own update, restart, reboot and shutdown from its pages while a
  device is being written.
- RBP-010-42: `roastbeef` shall show the state, the percentage when it is known, and the result with the reason of a failure, also on a page
  opened during or after the update.
- RBP-010-44: `roastbeef` shall write the start, port, USB serial number, file name, SHA-256 and result of each update to its log.
- RBP-010-46: `roastbeef` shall say that the update program is missing, and accept no update, when `esptool` is not installed.
- RBP-010-48: `roastbeef` shall say so when, after an update, the name in the settings no longer leads to the same device.
- RBP-010-50: `roastbeef` shall show the data of a held port as not available, never the last value, and raise no alert for its silence.

**Version and match**

- RBP-010-52: `rb-esp` shall refuse to build a release whose version is not `N.N.N` with each part from 0 to 9.
- RBP-010-54: `rb-remote-sensor` shall refuse to build a release whose version is not `N.N.N` with each part from 0 to 9.
- RBP-010-56: `roastbeef` shall read a version of exactly `N.N.N`, each part from 0 to 9, as the number major × 100 + minor × 10 + build
  (`1.7.4` = 174), and any other version as one without a number.
- RBP-010-58: `roastbeef` shall take the image name, the number and the date from the name of a package, and shall take an RB-11 package named
  without `RB-11-` as if it had it.
- RBP-010-60: `roastbeef` shall call a package a match only when its image name is the whole of field 18 of the hello of that device, neither
  is empty, and its number is higher than the number of the version in field 3.

**AUTO**

- RBP-010-62: `roastbeef` shall have the modes MANUAL and AUTO, start in MANUAL until the user chooses AUTO, and keep the choice after a restart.
- RBP-010-64: `roastbeef` shall, in AUTO, look for matches and install them without a confirmation, and install nothing else.
- RBP-010-66: `roastbeef` shall start an update in AUTO only with a valid GPS fix, after 2 minutes without movement, and with no flight since
  RB-01 was switched on.
- RBP-010-68: `roastbeef` shall, in AUTO, try a package once on a device, and after a failure show an error and not try it again by itself.
- RBP-010-70: `roastbeef` shall, in AUTO, report success only when the update program ends without error and, within 30 s, the device with the
  same USB serial number sends a hello with the image name and the version of the package.

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes. The device is off during the update, and a wrong or incomplete firmware leaves it off or wrong afterwards. **MANUAL:** RB-01 does not check the file (-16) and **does not prevent an update in flight** (owner's decisions). What remains: the confirmation and its warnings (-16, -18, -28), and success only after the device is back (-32). **AUTO:** a device goes off with nobody asking for it. Controls: off until chosen (-62), only a match (-60), only on the ground and before the first flight (-66), one attempt (-68), success only when the device says what it now is (-70). Not covered: an aircraft that waits 2 minutes before take-off meets -66, see [Open questions](#open-questions). Both: the comparison with another source before flight, in the manuals. The hold must never stay on: the port would be dead in flight (-38). A new hazard row is needed |
| Pilot | A new panel on the OTA page, with the choice of the mode. The settings and the compass calibration stay (-30) |
| Shared data | No sentence and no field changes. The version in the hello, until now only text to show, is compared. RB-01 depends on the names of the packages and on the form of the firmware files: see [Contract](#contract) |
| Privacy and security | Anybody on the RB-01 network can replace the firmware of a device (owner's decision), as they can update RB-01 today. No password, no signature: in AUTO, what RB-Cloud offers is installed without a question. Nothing leaves the aircraft. The USB serial number appears on the page and in the log |
| Manuals | RB-01 (maintenance: software update), RB-02 family and RB-11 (update, the two modes, the check before flight). Drafts in `roastbeef/docs/update-remote-devices.md` |
| Certification records | `roastbeef`: new `RB-HLR-FWU` requirements and one FHA row |

## Contract
For [contracts.md](../docs/contracts.md):

| From → to | How | Source of truth | Watch out |
|---|---|---|---|
| Firmware image → RB-01 | One merged file, written from address `0x0` | the build scripts and `partitions.csv` of `rb-esp` and `rb-remote-sensor` | The layout decides where the settings are: inside the RB-02 file (`nvs`, `0x9000` to `0xF000`), so that part must not be written; behind the end of the RB-11 file |
| Firmware package → RB-01 | `<image name>-<number>-<YYYYMMDD>.tgz` with one `.bin`, on RB-Cloud | the image name of the [hello](../docs/remote-commands.md#the-image-name), the number of -56 | The image name has `-` in it: take the number and the date from the end. Compared whole. RB-11 packages without `RB-11-` stay valid. A version with a part above 9 cannot exist: after `1.9.9` comes `2.0.0` |

Example: `RB-02-TOUCH-30hz-GPS-2.8-20MHz-175-20270115.tgz` is a match for a device with that image name and version `1.7.4`, not for one with
`1.7.5`, `1.7.4-3-gabc1234` or an empty image name.

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-010-10 | test | Go, with a `/sys` folder made by the test: two names for one port, a silent device |
| RBP-010-12 | test | Go: name missing, a port that is not USB |
| RBP-010-14 | test | Go: empty, 16 MB, one byte more, a file name with `../` |
| RBP-010-16 | test | Go: in MANUAL a ZIP, another image and an older version are accepted. Display test: the warnings are there |
| RBP-010-18 | test | Go: refused without the confirmation, and when another device is on the port. Display test of the dialog |
| RBP-010-22 | test | Go: each opener, by each name of the port, at the moment of the check |
| RBP-010-24 | test | Go: a second process keeps the port; the update program is never started |
| RBP-010-26 | test | Go: another port goes on receiving during an update |
| RBP-010-28 | test | Go: the program receives the same bytes and the right addresses. Display test: the warning |
| RBP-010-30 | test | Go: settings inside the file, behind its end, and a file without a partition table, in both modes. Then on the bench: settings read before and after, RB-02 and RB-11 |
| RBP-010-32 | test | Go: error code; device back, not back, another serial number |
| RBP-010-34 | test | Go: a silent program, with a shorter limit |
| RBP-010-36 | test | Go: failure, then success with the same file, on the same and on another port number. Then on the bench: cable pulled while writing |
| RBP-010-38 | test | Go: after success, failure, silence and panic |
| RBP-010-40 | test | Go: second update, restart, reboot, shutdown, RB-01 update |
| RBP-010-42 | test | Go: unreadable percentage. Display test: page opened during and after |
| RBP-010-44 | test | Go: the log lines |
| RBP-010-46 | test | Go: program missing; versions 4 and 5 |
| RBP-010-48 | test | Go: the name leads to another port |
| RBP-010-50 | test | Go: attitude, air and engine data of a held port; no alert |
| RBP-010-52 | test | build script: `1.7.4`, `1.9.9` pass; `1.10.0`, `1.7`, `v1.7.4`, `1.7.4-3-gabc1234` are refused |
| RBP-010-54 | test | build script: the same versions |
| RBP-010-56 | test | Go: the same versions; `0.0.1` = 1, `9.9.9` = 999 |
| RBP-010-58 | test | Go: names with `-` and `.` in the image name; RB-11 with and without `RB-11-`; a name without number or date |
| RBP-010-60 | test | Go: same, lower and higher number; one letter different; another pixel clock; `-public`; empty field 18; no hello |
| RBP-010-62 | test | Go: a new installation, a restart. Display test: the choice |
| RBP-010-64 | test | Go: a match, then each reason of -60 for no match |
| RBP-010-66 | test | Go: each condition alone; 119 s and 121 s; a movement in between; a flight, then 2 minutes still |
| RBP-010-68 | test | Go: failure, then the same package offered again |
| RBP-010-70 | test | Go: right hello at 29 s and 31 s; wrong image; old version; another serial number |

## Already there

| Where | What | State |
|---|---|---|
| `roastbeef/docs/tech-debt/usb-firmware-update.md` | the design, the facts it is based on, the steps, how to test without hardware, and the roadmap | planned |
| `roastbeef/web/RB-01/plates/ota.html`, `js/ota.js` | the OTA page, with a confirmation and a speed limit for the update of RB-01 | built |
| `roastbeef/main/network.go`, `remotesensor.go`, `gps.go`, `radio.go` | the five places that open serial ports | built |
| `roastbeef/image_build*` | `esptool` in the RB-01 images | built |
| `roastbeef/main/firmware.go` | an RB-11 package of RB-Cloud installed by hand: MD5, hold on the port, `esptool`. No match, no guard, no check that the device is back | built |

## Plan
Steps 2, 3, 4, 7 and 8: one issue and one pull request each, in `roastbeef`, in this order. Steps 1 and 5: a report on the issue of this page. Details:
[section 11 of the design](https://github.com/xiaprojects/roastbeef/blob/master/docs/tech-debt/usb-firmware-update.md#11-for-builders).

| Step | Content | Requirements |
|---|---|---|
| 0 | this page, its row in the roadmap and the contract; the design published in `roastbeef` | none |
| 1 | bench measurements by hand, no code | none |
| 2 | the hold on the port | -22, -24, -26, -50 |
| 3 | devices, upload, update program, states, REST | -10 to -18, -28 to -48 |
| 4 | the panel on the OTA page, and the text for the manuals | the screen side of -10 to -18, -28, -36, -42, -46, -48 |
| 5 | bench test with the package built by GitHub | all |
| 6 | the version check in the two build scripts, one pull request in each repository | -52, -54 |
| 7 | version, package name and match, shown in MANUAL | -56 to -60 |
| 8 | AUTO, after step 5 has passed for MANUAL and the open questions are answered | -62 to -70 |

## Accepted when
- **built:** every test above passes.
- **bench:** from a phone, an RB-02 and an RB-11 are updated and their data comes back. Their settings and
  compass calibration are as before. AUTO updates one of each, and does nothing while a condition of -66 is missing. A cable pulled while
  writing is repaired by running the update again, without the button of the device. The other instruments work all the time.
- **flown:** a normal flight after an update, with no change in the behaviour of the serial ports.

## Not included
Each needs its own requirement. The ideas are in section 10 of the design.
- In MANUAL: a check of the file, or a refusal while the aircraft is moving.
- Two partitions with rollback, signed images, updates over Wi-Fi.
- Devices that are connected but not named in the settings.
- Fixed names for the USB ports.

## Decided by the owner, 2026-12-25 and 26
1. The device is chosen from those in the settings, and the user uploads the file.
2. The file and its compatibility are not checked in this version. *Since 2026-12-30 in MANUAL only.*
3. Anybody on the RB-01 network may start an update.
4. `esptool` comes with the RB-01 images and is updated at every release.
5. A device with a broken firmware is updated again without its button, by starting `esptool` again.
6. No refusal while the aircraft is moving, in this version: roadmap. *Since 2026-12-30 in MANUAL only.*
7. ~~The settings of the device are not kept: the file is written whole.~~ *Replaced on 2026-12-30 by 12.*

## Decided by the owner, 2026-12-30
8. Version number and package name as in -56 and -58. A release with a part above 9 is not built. A version without a number is never
   installed automatically.
9. A match is the same image name, compared whole, and a higher number.
10. MANUAL is the default, and there the user can install any package after a warning. AUTO installs matches only.
11. AUTO works only with a GPS fix, 2 minutes without movement and no flight since power-on. One attempt, no automatic retry.
12. An update keeps the settings and the compass calibration of the device.

## Open questions
Before State becomes `ready`:

1. **Waiting before take-off.** An aircraft that stands still for 2 minutes with the engine running, before the first flight, meets -66, and an
   instrument goes off. Proposal: only in the first minutes after power-on, or also with the engine stopped when RB-01 knows it.
2. **What is "movement", and what is "a flight"?** Proposal: ground speed above 5 kt, the limit RB-01 uses today for other functions. "A flight" has no proposal yet.
3. **An RB-01 that restarts in flight** has seen no flight. The 2 minutes without movement protect an aeroplane, but not a helicopter in hover.
4. **"One attempt" after a restart of RB-01:** proposal: the failed package stays blocked for that device until the user installs it or a
   newer one is offered.
5. **A new firmware that moves the settings to another place** (another `partitions.csv`): proposal: never in AUTO.
