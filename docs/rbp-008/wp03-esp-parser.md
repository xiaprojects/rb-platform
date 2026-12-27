# WP3: reads a command line safely

[All packages](README.md) · Repository `rb-esp` · Requirement RBP-008-32 · Size M · Needs nothing

## Goal
A pure C module that takes one line and says which command it is, with its values, or says no. **It has no effect on anything.** After this
package the firmware does exactly what it did before: [WP4](wp04-esp-commands.md) connects it.

## Where
| File | Change |
|---|---|
| `main/RB/RB_Cmd.h`, `RB_Cmd.c` | new. The header is frozen in [interfaces.md](interfaces.md#b-the-parser-of-rb-esp-wp3-makes-it-wp4-uses-it) |
| `main/CMakeLists.txt` | the new source |
| `test/host/test_cmd.c`, `test/host/CMakeLists.txt` | the new suite: `rb_add_test(test_cmd "${RB_MAIN}/RB/RB_Cmd.c" …)` |
| `.github/workflows/host-tests.yml` | `test_cmd` in the list of suites that must exist |

## Facts
- The commands: every row marked **P1** in the [table](../remote-commands.md#commands), and only those. A P2 or P3 name is unknown.
- `RB_CmdId` must keep the order of the frozen header. `HDG` uses the numbers of `RB02_HeadingSourceMode`, in `RB02_HeadingSource.h`.
- `rb-remote-sensor/components/rs_core/src/rs_cmd.c` is the same thing for RB-11, tested. Take its structure and its way of reading
  numbers. Same owner, same licence: keep the header, and say in the file where it comes from.
- The line comes from the USB reader without its line ending. Text can be in front of the `$`, because a log line can run into it: start at
  the last `$`. The checksum covers what is between `$` and `*`.
- Two hexadecimal digits after `*`, then the end. Capitals or small letters in the checksum are both good.
- Do not use `sscanf` or `strtol`: they accept blanks, signs and rubbish at the end. The rest of the firmware avoids them too.
- `nmeaChecksum()` in `RB02_GUIHelpers.c` exists: use it for what you write.

**The limits of `ARC`** protect the instrument from failing at each start. Read
[the speed dial](../remote-commands.md#the-speed-dial-arc), and test each limit on both sides.

**`EMSBAR`** has [limits between its values](../remote-commands.md#the-engine-colour-bars-emsbar) too. They live in one function, `RB04_EmsScale_Valid()` in
`RB04_EmsBand.c`, which WP13 also needs. Whoever is first of WP3 and WP13 adds that file with this function and its test; the other one uses it. It
must build in every variant, like `RB04_EmsLimits_Valid()` and `RB04_EmsLimits_Band()` for `EMSNUM`, which come with it: no `#ifdef RB_ENABLE_EMS` around it.

## Tests that must exist
- [ ] `EMSNUM`: each gauge, both ends of its range, each order rule, the clearing line, every example line; `VOLT` with `12`, `12.`, `12.05`, `.5`: refused
- [ ] `EMSBAR`: `CHT`, `EGT`, another word; every example line of remote-commands.md is accepted; the one with yellow above red is not
- [ ] every P1 command: lowest value, highest value, one below, one above
- [ ] the examples of interfaces.md: accepted, out of range, confirmation, refusal
- [ ] no checksum, wrong checksum, one digit, something after it
- [ ] one value too few, one too many, an empty value, a blank, `+5`, `5x`, `1e3`, `nan`, `0x10`, a number of 30 digits
- [ ] small letters in the name; a P2 name; an unknown name
- [ ] a line of 80 characters is read, one of 81 is not
- [ ] **a good line cut at every byte** is refused each time
- [ ] every byte value from 0 to 255 at every place of a good line: no crash, and no command unless the line is still good
- [ ] each limit of `ARC`, and the default dial `ARC,0,320,0,200,60,105,225,315` accepted
- [ ] confirmation: the cleaning, the cut at 62, a buffer too small gives 0
- [ ] all of it with `-DRB_SANITIZE=ON`

## Documents
`test/host/README.md`: the new suite.

## Not included
Queue, screen, settings, USB. Priorities P2 and P3.
