# WP10: a pretend RB-02 and RB-11, for tests

[All packages](README.md) · Repository `roastbeef` · No requirement: a tool · Safety impact: no · Size S · Needs nothing

## Goal
A Python program that behaves on a pseudo-terminal like a device on USB: it says hello, confirms, refuses. With it WP5, WP8 and WP9 can be tried on any
computer, and no builder needs hardware before the bench.

## Where
`test/integration/rbdevice.py`: a class for the tests, and a program for people. Tests in `test/integration/test_rbdevice.py`.

## Facts
- `test/integration/test_quorum.py` has a class `Node` on a pseudo-terminal: start from it. Python standard library only. Linux.
- The behaviour is in [remote-commands.md](../remote-commands.md), the lines in [interfaces.md, A](interfaces.md#a-on-the-wire).
- It must not take its table of commands from the catalogue of RB-01: two sides with one mistake agree. Write a short list by hand.

```bash
python3 test/integration/rbdevice.py --model rb02      # prints /dev/pts/7: put it in the settings of RB-01
```

| Option | Does |
|---|---|
| `--model` | `rb02`, `rb02-174` (14 fields, obeys nothing), `rb04`, `rb09` (prints back each line), `rb11`, `rb11-ems` |
| `--silent` | no hello |
| `--no-confirm`, `--delay <s>` | no answer, or a late one |
| `--refuse "MAG,no compass chip"` | confirms, then says why not |
| `--noise` | log text in front of its lines, and a line with a wrong checksum now and then |

Each line received is printed on the screen, with "obeyed", "dropped" or "refused".

## Tests that must exist
- [ ] the hello of each model is the one of interfaces.md, with 10 s between two (a shorter period can be set for tests)
- [ ] a good line is confirmed; wrong checksum, unknown name, value out of range: silence
- [ ] each option
- [ ] nobody reads the port: it does not block, and it ends when told

## Documents
`test/integration/README.md`.

## Not included
Real sensor data, beyond one `$RBATT` a second for the `rb11` model. A full simulation is `rbsimulator`, or `rb11_sim` in `rb-remote-sensor`.
