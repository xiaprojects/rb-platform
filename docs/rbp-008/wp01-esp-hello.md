# WP1: RB-02 family says what it is

[All packages](README.md) · Repository `rb-esp` · Requirements RBP-008-10, -24 · Size S · Needs nothing

**State, 2026-12-29:** built in `rb-esp` (host tests, and images for the ESP32-S3 and the ESP32-P4), committed on a branch that is
not published yet, not on the bench.
`BuildMachine-2.0.bat` is changed but was not run.

## Goal
The hello `$RBDSP` gets four fields at its end: protocol version, command groups, chip, image name. Fields 1 to 14 do not change by one
character. Until [WP4](wp04-esp-commands.md) the groups are `0`: "I obey nothing".

## Where
| File | Change |
|---|---|
| `main/RB/RB02_GUIHelpers.h`, `.c` | `RB02_DeviceStatus` gets `protocolVersion`, `commandGroups`, `chip`, `image`; `RB02_FormatDeviceStatus()` writes them |
| `main/RB/RB02.c` `RB02_PrintDeviceStatusIfDue()` | fills them. **Its buffer of 160 bytes is too small now** |
| `BuildMachine-2.0.sh`, `BuildMachine-2.0.bat` | write one more line: `#define RB_IMAGE_NAME "<released name>[-<n>MHz]"`, see [the image name](../remote-commands.md#the-image-name) |
| `main/RB/RB02_Defines.h` | `RB_IMAGE_ID`: that name, with `-public` when the closed sources are not there, or empty |
| `test/host/test_guihelpers.c` | the tests |

## Facts
- `BuildMachine-2.0.sh` copies the template to `main/RB/BuildMachine.h` and adds `RB_VERSION` after it. The image name is added at the
  same place. A build without the script has no `RB_IMAGE_NAME`: send an empty field, do not fail to compile.
  The older `.bat` scripts stay as they are, so their images say "unknown".
- The released name is `$OUT_PREFIX$TEMPLATE`, not the name of the template file: they differ for the traffic builds.
- A sentence that does not fit the buffer is not sent: a shortened image name with a good checksum would name the wrong file.
- The chip: `CONFIG_IDF_TARGET` is the text wanted, `esp32s3` or `esp32p4`.
- `RB_CMD_PROTOCOL_VERSION` and the group bits are defined in `RB_Cmd.h` of [WP3](wp03-esp-parser.md). If WP3 is not merged, write the `1`
  as a named constant beside the struct; WP4 joins them.
- Field 3, the version, can hold a space in a build made without the script (`CUSTOM BUILD`). It is only text: leave it.
- A `RB_Usb.c` reader exists in some variants. The parsers of traffic, engine and slave data must go on ignoring `$RBDSP`.
- Do not commit a changed `main/RB/BuildMachine.h`.

## Tests that must exist
- [ ] the whole sentence, equal to the second and third example of [interfaces.md](interfaces.md#a-on-the-wire), checksum included
- [ ] the first 14 fields equal to the 1.7.4 sentence
- [ ] the longest value in every field fits the buffer that `RB02.c` uses (one constant for both), and a buffer too small is never overrun
- [ ] no chip and no image name: empty fields, still 18 of them
- [ ] every variant that the script builds has its own image name
- [ ] a received `$RBDSP`, of product 1 and of product 2, leaves the slave data, engine data and traffic unchanged (RBP-008-24)

## Documents
The comment above `RB02_DeviceStatus` that lists the fields. `DEVELOPMENT.md` if you change how a build is made.

## Check on a display, if you have one
Read USB for 30 seconds: three hellos with 18 fields, the image name is the file you flashed, without the version.

## Not included
Obeying commands. Reading the hello of RB-01.
