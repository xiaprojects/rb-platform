# RBP-021: Remote commands, second part (P2) of the RB-02 family

State: draft
Repository: `rb-esp`, `roastbeef`, `rb-manuals` · Issue: none yet · Owner: xiaprojects

## Problem
With [RBP-008](RBP-008-remote-commands.md) an RB-02 obeys the P1 commands. An RB-02 without touch still cannot swing its compass, correct its heading, zero its
airspeed or set a timer from RB-01. The P2 rows of the [command table](../docs/remote-commands.md#commands) close most of that gap. RB-11 obeys its own already.

RB-01 needs little: its catalogue has the P2 rows, and offers them to a device that says version 2. Only the warning of `RESET,ALL` changes.

## The rule that decides the order
A device with version N obeys **every** command of its groups marked N or lower. Version and groups are one per device, so:

- An image may say version 2 only when all P2 commands of all the groups it announces work. One that is missing would be offered, and dropped in silence.
- **The order is by product, not by command.** RB-04, RB-05 and RB-09 need little and can say version 2 first. RB-02 comes last, all groups together.
- A new group (BARO, PITOT, GPSPORT, BLUETOOTH, SYSTEM) is not announced until its P1 and P2 commands work.
- A command that is not worth it moves to P3 **before** the first release of `roastbeef` with the catalogue. After it, a released priority stays.

## Which are worth it
Size of the `rb-esp` work with tests: S, M, L as in [the packages](../docs/rbp-008/README.md#the-packages). An estimate from reading the code of 2026-12-31. "Owner" = changes a sensor correction or
deletes something: needs the owner's agreement in the issue before any code ([AGENTS.md](../AGENTS.md#safety)).

| Order | Commands | For | Worth it because | Size | Owner |
|---|---|---|---|---|---|
| 1 | `SCRDEF` | all | a display without touch starts on the right screen. The setting exists | S | no |
| 1 | `UNITTEMP` | RB-04 | the setting exists | S | no |
| 1 | `RESET,ALL` | all | needed for version 2 with the group SYSTEM. Can wait: SYSTEM is then not announced | M | **yes**, question 1 |
| 2 | `GRESET`, `TIMER` | RB-02, 07 | used in each flight; the knob of [cockpit controls](../docs/cockpit-controls/README.md) waits for them | S | no |
| 3 | `MAGCAL,RESET`, `MAGSWING` | RB-02 with compass | without touch there is no other way to swing the compass | M | **yes** |
| 3 | `MAGOFS`, `MAGVAR`, `MAGDIP`, `MAGFILT` | RB-02 with compass | the same; today only steps of ±1 or ±0.5 on the screen | M | **yes** |
| 4 | `IASZERO`, `IASFILT` | RB-02 with a pitot sensor | the zero with its check at 150 Pa exists | S | **yes** |
| 5 | `BAROADJ` | RB-02, 07 | corrects the altitude. Its unit is to be confirmed | S | **yes**, question 3 |
| 5 | `FILT` | RB-02, 07 | three sliders exist. Little used | S | **yes** |
| 5 | `GYROADJ` | RB-02, 07 | sets the heading in `GYR` only; today steps by touch | S | **yes** |
| 6 | `GPSBAUD` | images with a GPS port | a wrong speed loses the GPS until it is set again | S | **yes** |
| 6 | `BT`, `BTGPS` | RB-05, 07 with Bluetooth | to be decided with [RBP-014](RBP-014-phone-remote-rb02.md): a phone that switches Bluetooth off cuts itself off | M | **yes** |
| – | `PANELSET` | RB-02 | **proposal: move to P3.** Its button is switched off in the firmware, and `PANEL` does the same with numbers | – | **yes**, question 2 |

`FILT` and `GYROADJ` are in the groups ATTITUDE and HEADING, that every RB-02 with sensors announces: an RB-02 cannot say version 2 without them, or they move to P3 too.

## Requirements

- RBP-021-10: `rb-esp` shall announce version 2 only in an image where every P1 and P2 command that the table lists for the product, in each group it announces, works.
- RBP-021-12: `rb-esp` shall announce BARO, PITOT, GPSPORT, BLUETOOTH and SYSTEM only in an image where the commands of that group work, PITOT only with the airspeed code in the image.
- RBP-021-14: `rb-esp` shall do, for each P2 command, what the control on its own screen does, with the same limits and checks, and store the same setting.
- RBP-021-16: `rb-esp` shall drop a P2 command with a value missing, malformed or outside the table, with no change and no confirmation.
- RBP-021-18: `rb-esp` shall send the reason in `$RBDIA`, level 1, when it understood a P2 command and cannot do it: no compass chip, no calibration before a swing, no pitot sensor, pressure above 150 Pa, heading source not `GYR`.
- RBP-021-20: `rb-esp` shall say in `$RBDIA`, component `MAG`, how each swing and each calibration ended: ready to accept, or failed and why.
- RBP-021-22: `rb-esp` shall keep the calibration in use until `MAGCAL,ACCEPT`, also when a swing fails, is cancelled or loses power.
- RBP-021-24: `rb-esp` shall show no heading from the compass after `MAGCAL,RESET`, never the last one.
- RBP-021-26: `rb-esp` shall obey `RESET,ALL` only with its own serial number, and delete what the owner decides in question 1.
- RBP-021-30: `roastbeef` shall offer each P2 command to a device of version 2 with its product and group, and not to one of version 1.
- RBP-021-32: `roastbeef` shall say, before it sends `RESET,ALL`, what the device of that product deletes and what it keeps.

## Impact

| Impact | Answer |
|---|---|
| Safety | **Yes.** `MAGOFS`, `MAGVAR`, `MAGDIP`, `MAGSWING`, `GYROADJ`, `BAROADJ`, `IASZERO` and `FILT` change heading, altitude, airspeed or attitude shown to the pilot: a wrong one gives a plausible wrong value. Mitigation as in RBP-008: limits in the device, a question on RB-01, the flight log. No check of the speed before [RBP-009](RBP-009-remote-command-speed-check.md) |
| Pilot | More commands on a page that exists. No new screen on the display. After a reset the device must be set up and calibrated again |
| Shared data | `$RBCMD` and `$RBDSP`: no new field, protocol version 2, groups that exist in the table. RB-01 with the catalogue reads both; an older RB-01 sends no command. RB-11 is not changed |
| Privacy and security | Nothing new leaves the aircraft. USB only, as P1. `RESET` never from the network |
| Manuals | `rb-manuals`: the chapter of RBP-008, with swing and corrections; the calibration chapter of RB-02 |
| Certification records | `roastbeef`: check that the hazard rows for RBP-008 cover a wrong correction sent from RB-01. `rb-esp`: none in this repository |

## Verification

| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-021-10 | test | host test: groups and version of each set of switches against the table |
| RBP-021-12 | test | the same |
| RBP-021-14 | test | host test with fakes, as `test_cmd_apply.c`: each command, its limits, one write to the flash |
| RBP-021-16 | test | host test of the parser: one bad line for each command |
| RBP-021-18 | test | host test: each reason, after the confirmation |
| RBP-021-20 | test | host test with recorded and invented samples: a good and a bad swing and calibration |
| RBP-021-22 | test | host test: swing failed, cancelled, restarted |
| RBP-021-24 | test | host test of the heading source |
| RBP-021-26 | test | host test: wrong and right serial number, and the list of what is left |
| RBP-021-30 | test | `TestRbcmdOffer` with versions 1 and 2 |
| RBP-021-32 | test | display test: the text for each product |

A bench test as [WP12](../docs/rbp-008/wp12-bench.md), one line for each new command, comes before `bench`.

## Already there

| Where | What |
|---|---|
| `rb-esp` `RB_Cmd.c`, `RB_CmdApply.c`, `RB_CmdGroups.c` | parser, queue, groups and version of P1: extend these |
| `rb-esp` `RB02_CompassService.c` | `_CAL_RESET`, `_SWING_START`, `_SWING_MARK`, `SetFilter()`. Offset, variation and dip have steps only: they need a setter as `SetMounting()` |
| `rb-esp` `RB02_HeadingSource.c` | `Nudge()` for the gyro heading, in steps |
| `rb-esp` `MS4525DO` | `ZeroRequest()`, `ZeroRefused()`, `SetFilter()` |
| `rb-esp` settings | filters, pressure correction, GPS speed, temperature unit, first screen: each has its store function |
| `roastbeef` `main/rbcmd_catalogue.json` | all P2 rows, with warnings and hints |
| `rb-remote-sensor` | the same commands on RB-11: take the words of its answers |

## Accepted when
Built: RBP-021-10 to -32 tested. Bench: each new command once on a real display of each product, a swing on an RB-02 without touch. Flown: the owner decides.

## Not included
P3. Commands over Wi-Fi or Bluetooth ([RBP-014](RBP-014-phone-remote-rb02.md)). The speed check ([RBP-009](RBP-009-remote-command-speed-check.md)). Any change of a formula, sign or scale.
The code starts after the bench test of RBP-008.

## Open questions
All for the owner.

1. **What does `RESET,ALL` delete on an RB-02?** The reset on its Setup screen keeps the compass calibration, heading source, engine limits, QNH unit, GPS speed and first screen. RB-01 warns that
   *all* settings and calibrations are deleted. Proposal: delete all of them, as RB-11 does, because "ALL" must mean all.
2. **`PANELSET`:** move it to P3? The button is off in the firmware ("temporary"), and its formula was never confirmed.
3. **`BAROADJ`:** the table says "the number of its Settings screen". The code adds it to the pressure in Pa, so 100 is about 8 m. Is it Pa, as on RB-11? Read in the code, not measured.
4. **The corrections** (`MAGOFS`, `MAGVAR`, `MAGDIP`, `MAGSWING`, `FILT`, `GYROADJ`, `BAROADJ`, `IASZERO`, `IASFILT`): do you agree that RB-01 may set them, with the limits of the table?
5. **Version by product:** may an RB-04 say version 2 while an RB-02 of the same release says 1? Proposal: yes.
6. **RBP-021-20 before the rest?** The end of a P1 calibration is missing today ([RBP-008, question 6](RBP-008-remote-commands.md#open-questions)). It is small and could go first, alone.
