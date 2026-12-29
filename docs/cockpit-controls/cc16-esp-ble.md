# CC16: RB-02 without touch: the Bluetooth link

[All packages](README.md) · Repository `rb-esp` · Requirements RBP-014-10, -12, -14, -16, -24 · Tags `Covers: RBP-014-nn` · Priority P1 · Size L · Safety impact: yes · Needs: Part 1: nothing. Part 2: RBP-008 [WP3](../rbp-008/wp03-esp-parser.md) and [WP4](../rbp-008/wp04-esp-commands.md)

## Goal
A phone can pair with an RB-02 without touch, and its lines reach the parser of RBP-008.

**Part 1 is a measurement, and it can stop the plan.** Before any function: does the radio fit, and does the instrument stay as fast?

## Where
| File | Change |
|---|---|
| `main/RB/RB02_BleRemote.c`, `.h` | new, open source: the service, pairing, the byte stream |
| `main/RB/RB02_BlePairing.c`, `.h` | new, plain C: when pairing is allowed, tries, how long the digits are shown |
| `main/RB/BuildMachine-Template-RB-02-NONTOUCH-30hz-GPS-BLE-2.8.h` | new: today's image without touch, and `RB_ENABLE_BLE_REMOTE` |
| `BuildMachine-2.0.sh` | the Bluetooth options of ESP-IDF, for this image only |
| `test/host/test_ble_pairing.c` | the tests |

## Facts
- **Part 1, report in the issue:** size of the image (1.9 MB without Bluetooth; the partition has 3 MB), free internal memory, loop time of the attitude and frame rate, each without radio, visible, and connected. Take the
  smallest stack, NimBLE. If the attitude gets slower, stop and ask the owner.
- `RB_ENABLE_BLE_REMOTE` is a switch of its own. Do not use `RB02_ESP_BLUETOOTH`: it brings the traffic receiver, in closed sources and in the other role.
- The Bluetooth task only puts complete lines in the queue of WP4. It never touches LVGL, a global or the flash of the settings.
- The passkey comes from the hardware random generator, new for each pairing. Never a fixed one.
- Paired phones are kept in the `nvs` partition. It has 24 KB, shared with the settings: test that a full one loses no calibration.
- Lowest radio power that works in a cockpit: 0 dBm or less to start with. The compass and the VHF radio are near.
- The other images must stay the same byte for byte in what they do: `sdkconfig` options may not leak into them.

## Tests that must exist
- [ ] 119 s and 121 s; the third and the fourth wrong try; the digits after 30 s
- [ ] a line cut at every byte, two lines in one write, 161 bytes without an end, a disconnection in the middle
- [ ] simulator: the band on each screen of the image covers no number and not the horizon
- [ ] the other templates build, and `simulator/screenshots.py check` shows no change
- [ ] on a board: not paired, nothing can be read or written; 100 connections and disconnections; 30 minutes connected, with the same loop time

## Documents
`README.md`, `DEVELOPMENT.md`, and a note with the numbers of part 1.

## Not included
The other `NONTOUCH` images (one instrument each) and the 1.7 and 1.8 inch: one line each when this one has flown.
