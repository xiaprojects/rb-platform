# RBP-010: Update the firmware of RB-02 and RB-11 from RB-01, over USB

State: draft · Repository: `roastbeef` · Issue: to be opened · Owner: xiaprojects

## Problem
To update an RB-02 or an RB-11, the builder takes the USB cable off RB-01, connects a laptop, installs a flashing tool and
types a command. Behind a panel this is often not possible. RB-01 already has the cable and the tool (`esptool`).

## Requirements
"The device" is an ESP32 instrument or sensor on a USB port of RB-01. "The port" is the serial port of the device.

**Choose the device and the file**

- RBP-010-10: `roastbeef` shall list, on the OTA page, each serial port named in the settings as a serial output, an attitude input or a
  remote sensor, with its USB identity and USB serial number, once for each physical port, also when the device sends no data.
- RBP-010-12: `roastbeef` shall show a port that is not connected, or has no USB device behind it, as not updatable, with the reason.
- RBP-010-14: `roastbeef` shall accept one uploaded file, refuse an empty one, stop receiving above 16 MB, and show the name, the size
  and the SHA-256.
- RBP-010-16: `roastbeef` shall not refuse a file because of its content, and shall say before the start that it does not check that
  the file is right for the device.
- RBP-010-18: `roastbeef` shall start an update only after a confirmation that names the port, the USB serial number and the file, and says
  if the device is the source of attitude, air data or heading in use.

**Hold the port**

- RBP-010-22: `roastbeef` shall not open, read or write the port from the start of the update to its end, under any of the port's names.
- RBP-010-24: `roastbeef` shall write nothing to the device if any other program still has the port open after 5 s, and shall name it.
- RBP-010-26: `roastbeef` shall keep every other serial port and function working during an update.

**Write**

- RBP-010-28: `roastbeef` shall write the whole file from address `0x0` without changing it, and shall say in the confirmation that the
  settings and calibrations of the device can be erased, and that the update is to be done on the ground.
- RBP-010-32: `roastbeef` shall report success only when the update program ends without error and a device with the same USB serial
  number is back within 15 s.
- RBP-010-34: `roastbeef` shall stop the update program and report a failure when it prints nothing for 60 s.
- RBP-010-36: `roastbeef` shall offer, after a failure, to run the update program again on the device with the same USB serial number, also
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

## Impact
| Impact | Answer |
|---|---|
| Safety | Yes. The device is off during the update, and a wrong or incomplete firmware leaves it off or wrong afterwards. RB-01 does not check the file (-16, owner's decision). **RB-01 does not prevent an update in flight** (owner's decision). An RB-02 loses its settings and compass calibration. What remains: the confirmation and its warnings (-16, -18, -28), success only after the device is back (-32), and the comparison with another source before flight, in the manuals. The hold must never stay on: the port would be dead in flight (-38). A new hazard row is needed |
| Pilot | A new panel on the OTA page. An RB-02 must be set up and calibrated again after each update |
| Shared data | No sentence and no field changes. RB-01 depends on the form of the firmware files: see [Contract](#contract) |
| Privacy and security | Anybody on the RB-01 network can replace the firmware of a device (owner's decision), as they can update RB-01 today. No password, no signature. Nothing leaves the aircraft. The USB serial number appears on the page and in the log |
| Manuals | RB-01 (maintenance: software update), RB-02 and RB-11 (update, setup and calibration after it, the check before flight). Drafts in `roastbeef/docs/update-remote-devices.md` |
| Certification records | `roastbeef`: new `RB-HLR-FWU` requirements and one FHA row |

## Contract
For [contracts.md](../docs/contracts.md):

| From → to | How | Source of truth | Watch out |
|---|---|---|---|
| Firmware image → RB-01 | One merged file, written whole from address `0x0` | the build scripts and `partitions.csv` of `rb-esp` and `rb-remote-sensor` | The layout decides what is erased: the settings are inside the RB-02 file, and behind the end of the RB-11 file |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-010-10 | test | Go, with a `/sys` folder made by the test: two names for one port, a silent device |
| RBP-010-12 | test | Go: name missing, a port that is not USB |
| RBP-010-14 | test | Go: empty, 16 MB, one byte more, a file name with `../` |
| RBP-010-16 | test | Go: a ZIP is accepted. Display test: the warning is there |
| RBP-010-18 | test | Go: refused without the confirmation, and when another device is on the port. Display test of the dialog |
| RBP-010-22 | test | Go: each opener, by each name of the port, at the moment of the check |
| RBP-010-24 | test | Go: a second process keeps the port; the update program is never started |
| RBP-010-26 | test | Go: another port goes on receiving during an update |
| RBP-010-28 | test | Go: the program receives the same bytes and address `0x0`. Display test: the two warnings |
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

## Already there

| Where | What | State |
|---|---|---|
| `roastbeef/docs/tech-debt/usb-firmware-update.md` | the design, the facts it is based on, the steps, how to test without hardware, and the roadmap | planned |
| `roastbeef/web/RB-01/plates/ota.html`, `js/ota.js` | the OTA page, with a confirmation and a speed limit for the update of RB-01 | built |
| `roastbeef/main/network.go`, `remotesensor.go`, `gps.go`, `radio.go` | the five places that open serial ports | built |
| `roastbeef/image_build*` | `esptool` in the RB-01 images | built |

## Plan
Steps 2, 3 and 4: one issue and one pull request each, in `roastbeef`, in this order. Steps 1 and 5: a report on the issue of this page. Details:
[section 11 of the design](https://github.com/xiaprojects/roastbeef/blob/master/docs/tech-debt/usb-firmware-update.md#11-for-builders).

| Step | Content | Requirements |
|---|---|---|
| 0 | this page, its row in the roadmap and the contract; the design published in `roastbeef` | none |
| 1 | bench measurements by hand, no code | none |
| 2 | the hold on the port | -22, -24, -26, -50 |
| 3 | devices, upload, update program, states, REST | -10 to -18, -28 to -48 |
| 4 | the panel on the OTA page, and the text for the manuals | the screen side of -10 to -18, -28, -36, -42, -46, -48 |
| 5 | bench test with the package built by GitHub | all |

## Accepted when
- **built:** every test above passes.
- **bench:** from a phone, an RB-02 and an RB-11 are updated and their data comes back. The RB-02 is set up and calibrated again. A cable pulled while
  writing is repaired by running the update again, without the button of the device. The other instruments work all the time.
- **flown:** a normal flight after an update, with no change in the behaviour of the serial ports.

## Not included
Each needs its own requirement. The ideas are in section 10 of the design.
- A check of the file, or of its compatibility with the device.
- A refusal while the aircraft is moving.
- Keeping the settings of an RB-02.
- Images from RB-Cloud, two partitions with rollback, signed images, updates over Wi-Fi.
- Devices that are connected but not named in the settings.
- Fixed names for the USB ports.

## Decided by the owner, 2026-12-25 and 26
1. The device is chosen from those in the settings, and the user uploads the file.
2. The file and its compatibility are not checked in this version.
3. Anybody on the RB-01 network may start an update.
4. `esptool` comes with the RB-01 images and is updated at every release.
5. A device with a broken firmware is updated again without its button, by starting `esptool` again.
6. No refusal while the aircraft is moving, in this version: roadmap.
7. The settings of the device are not kept: the file is written whole.
