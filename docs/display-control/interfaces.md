# Remote control of the displays: the lines

Proposed 2026-12-29 for [RBP-015](../../requirements/RBP-015-display-navigation.md) and [RBP-016](../../requirements/RBP-016-rb12-autopilot-radio.md). It uses the line rules of [remote-commands.md](../remote-commands.md): checksum
mandatory, capitals, exact number of fields, a line is obeyed whole or not at all.

## A. `NAV`: a key was pressed (step 1)

`$RBCMD,NAV,<display name>,<key>*hh`

One line for each step of the knob and each press. Sent once and never confirmed: the pilot sees the result on the display.

| Key | From | On an RB-01 display | On an RB-02 |
|---|---|---|---|
| `UP` | knob, one step left | knob left on the page shown | tap on the upper part of the screen |
| `DOWN` | knob, one step right | knob right | tap on the lower part |
| `PUSH` | knob pushed | knob pushed | tap in the middle |
| `A` | button A | keypad key `A`: home | screen before |
| `B` | button B | keypad key `B`: radar | screen after |
| `C` | button C | keypad key `C`: airfields | first instrument screen |
| `D` | button D | keypad key `D`: nothing, until the pilot gives it a page | map, if the image has it |
| `PGPREV` | RB-12, large left (step 2) | key `a`: page before | screen before |
| `PGNEXT` | RB-12, large right (step 2) | key `b`: page after | screen after |

**On RB-01 the meaning is the keypad mapping that the pages already use** (`web/settings/keypad.json`, Settings > Keypad; decided by the owner, 2026-12-29). The table shows what is delivered; a pilot who has changed it gets the changed one. An RB-02 has no such mapping: its meaning is one table in its firmware.

## B. The display name

| Name in the line | RB-01 | RB-02 |
|---|---|---|
| empty | every display with "This display is the default" switched on. None is on: nothing happens | itself |
| a name (step 3) | every display with that name | not for it: nothing happens |

A name goes on the wire **with only letters, digits, space, `.`, `-` and `_`**; any other character becomes one `_`. Up to 32 characters. RB-01 makes the same change to the
name of each display before it compares, and ignores capitals.

## C. `SHOW`: open this screen (step 2)

`$RBCMD,SHOW,<display name>,<screen>*hh`

| Screen | On RB-01, word in `keypad.json` | On RB-02, code of the tab |
|---|---|---|
| `HOM` | `A` (home) | the first instrument screen |
| `ATT` | `attitude` | `ATT`, else `AAT` |
| `SPD` | `speed` | `SPD` |
| `ALT` | `altimeter` | `ALT`, else `ALD` |
| `TRN` | `turnslip` | `TRN` |
| `TRK` | `heading` | `TRK` |
| `VAR` | `variometer` | `VAR` |
| `GMT` | `gmeter` | `GMT` |
| `MAP` | `map` | `MAP` |
| `RDR` | `radar` | `RDR` |
| `CLK` | `timers` | `CLK` |
| `CHK` | `checklist` | `CHK` |
| `EMS` | `ems` | `EMS` |
| `SYN` | `synthview` | – |
| `AFD` | `airfields` | – |
| `COM` | `radio` | – |

A screen the receiver does not have: nothing changes. An RB-02 says it: `$RBDIA,1,SYS,no screen SYN*51`.

## D. `$RBSTA,DSP`: the displays (step 3)

RB-01 to an RB-12 (product line 12 in its hello), on that port only. One line for each display, at most 8, every 2 s and within 500 ms of a change.

`$RBSTA,DSP,<number>,<how many>,<name>,<screen>,<default>*hh`

| Field | Is |
|---|---|
| number, how many | from 1. No display: `0,0` and three empty fields |
| name | as in part B. Empty: this display has no name and can be reached only as the default |
| screen | a code of part C; for any other page its own name, at most 16 characters, cleaned like the name |
| default | 1 or 0 |

- A display that RB-01 has not heard for 25 s is not in the list.
- Two displays with the same name are two lines. A command to that name works both, and RB-12 says so.
- No line for 5 s: the list is not known. RB-12 shows that, never the old list.

## E. What a receiver drops, with no effect

1. A wrong checksum, an unknown key or screen, a missing or extra field.
2. On RB-01: a line from UDP, TCP, Bluetooth or HTTP. Only a serial input.
3. On RB-01: a line in the first second after the port was opened. A sender can have old presses in its buffer.
4. More than 40 lines a second from one port.
5. On RB-02: a line before the instruments are shown.

An RB-01 never sends `NAV` or `SHOW`, and never passes one on.

## F. Lines to test with

The checksums are correct.

```text
# step 1
$RBCMD,NAV,,UP*2A
$RBCMD,NAV,,DOWN*3D
$RBCMD,NAV,,PUSH*31
$RBCMD,NAV,,A*6E
$RBCMD,NAV,,B*6D
$RBCMD,NAV,,C*6C
$RBCMD,NAV,,D*6B
# hello of the RB-11 with a knob
$RBDSP,11,,1.2,,A1B2C3D4E5F8,,,120,1,,,,,,1,0,esp32c3,RB-11-C3-KNOB*05
# dropped: not a key, small letters, a field missing, one too many
$RBCMD,NAV,,E*6A
$RBCMD,NAV,,up*2A
$RBCMD,NAV,UP*06
$RBCMD,NAV,,UP,1*37
# step 2
$RBCMD,SHOW,,MAP*29
$RBCMD,SHOW,,ATT*34
# dropped: not a screen
$RBCMD,SHOW,,map*09
# hello of the RB-12
$RBDSP,12,28,1.8.0,TU,F412FA9C1E22,0,0,3600,1,12.31,REM,0,183420,29812,1,0,esp32s3,RB-12-TOUCH-30hz-USB-2.8-20MHz*2F
# step 3
$RBCMD,NAV,tablet,B*67
$RBCMD,SHOW,left panel,MAP*64
$RBSTA,DSP,1,2,left panel,MAP,1*32
$RBSTA,DSP,2,2,,SYN,0*65
$RBSTA,DSP,0,0,,,*11
# step 2, only from an RB-12
$RBCMD,NAV,,PGPREV*29
$RBCMD,NAV,,PGNEXT*3F
# step 4
$RBCMD,AP,STOP*53
$RBCMD,AP,HOME*44
$RBCMD,COMSWAP,1,118105*1F
$RBCMD,COMDUAL,1,1*2B
$RBDIA,1,AP,home not set*48
$RBDIA,1,COM,standby changed*35
# dropped: no such command, a channel with a point, dual without a value
$RBCMD,AP,START*0B
$RBCMD,COMSWAP,1,118.105*31
$RBCMD,COMDUAL,1*36
# step 5
$RBSTA,AP,ON,Home,12.4,245,0.31,L,1*22
$RBSTA,AP,ON,Home,,,,,1*58
$RBSTA,AP,STBY,,,,,,0*6B
$RBSTA,HOME,Home,12.4,245,1*41
$RBSTA,HOME,,,,0*45
$RBSTA,COM,1,2,122800,118105,Club,Tower,1,0,1*42
$RBSTA,COM,0,0,,,,,,,*17
```

## G. Commands to the autopilot and the radio (step 4)

RB-12 to RB-01 only. Obeyed only from a port with a hello of product line 12 in the last 30 s, and only if the pilot has allowed it.

| Line | Does |
|---|---|
| `$RBCMD,AP,STOP` | stops the guidance of RB-01 |
| `$RBCMD,AP,HOME` | a new route from here to the home waypoint, and starts |
| `$RBCMD,COMSWAP,<radio>,<standby channel>` | makes that standby channel active, and the active one standby |
| `$RBCMD,COMDUAL,<radio>,<1 or 0>` | dual watch on or off |

Radios count from 1. A channel is its six digits: `118105` is 118.105.

A command that is done is not confirmed: the status says it. One that is refused changes nothing and is answered on the same port, `$RBDIA,1,AP,<reason>` or
`$RBDIA,1,COM,<reason>`:

| Reason | For | When |
|---|---|---|
| `not allowed` | all | the switch in the RB-01 settings is off |
| `autopilot off` | AP | `Autopilot_Enabled` is off |
| `external nav` | AP | an external navigator steers |
| `no gps` | HOME | no valid position |
| `home not set` | HOME | home is still the example of a new installation, or empty |
| `no radio` | COM | no radio with that number, or the radio is switched off in the settings |
| `standby changed` | COMSWAP | the channel is not the standby one now |
| `not accepted` | COM | the radio or its driver said no |
| `busy` | COM | the command before is not finished |

If more than one fits, the first in this table is sent. Rules 1 to 4 of [part E](#e-what-a-receiver-drops-with-no-effect) hold here too, and a line from any other device is dropped with no answer.

## H. Status of the autopilot and the radio (step 5)

RB-01 to an RB-12, on that port only. Every second, and within 500 ms of a change. An empty field means **not known now**. A line not heard for 3 s: all of it is not known.

| Line | Fields |
|---|---|
| `$RBSTA,AP` | state `OFF`, `STBY`, `ON` or `EXT`; waypoint; distance, NM; true bearing, degrees; distance from the track, NM; side to steer, `L` or `R`; allowed 1 or 0 |
| `$RBSTA,HOME` | name; distance, NM; true bearing; 1 = HOME would be obeyed now, else 0 |
| `$RBSTA,COM` | radio; how many; active channel; standby channel; active label; standby label; in use 1 or 0; dual 1 or 0; allowed 1 or 0 |

- Distances with one decimal, from the track with two. Bearings are whole degrees, 0 to 359.
- Names at most 16 characters, labels 12, cleaned as in [part B](#b-the-display-name).
- One `COM` line for each radio, at most 4. No radio: `0,0` and seven empty fields.
- The numbers are empty in `OFF` and `STBY`, and in `ON` without a valid GPS position.
