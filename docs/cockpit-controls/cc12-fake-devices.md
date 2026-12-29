# CC12: a pretend control node and RB-12, for tests

> **Do not start this package.** The navigation of the displays is now done in [five steps](../display-control/README.md): the [lines to test with](../display-control/interfaces.md#f-lines-to-test-with) are enough for them.

[All packages](README.md) · Repository `roastbeef` · Requirements none: a tool · Tags none · Priority P1 · Size S · Safety impact: no · Needs: RBP-008 [WP10](../rbp-008/wp10-fake-device.md), or make its first part here

## Goal
A program that behaves on USB like an RB-11 control node or an RB-12, so that CC3, CC4, CC7 and CC8 need no hardware.

## Where
`test/integration/rbdevice.py`: the models `rb11-ctrl` and `rb12`. Tests in `test/integration/test_rbdevice.py`.

## Facts
- For people: arrow keys turn the knob, space pushes, letters are the keys `B1` to `B16`.
- `--burst 200` turns fast, `--stale` sends old lines when the port opens, `--serial` sets the serial number.
- `rb12` prints the state it gets, with `---` for what is old.
- Write its own list of commands. Do not import one from RB-01: two sides with the same mistake agree.

## Tests that must exist
- [ ] the hello of each model is the one of [interfaces, G](interfaces.md#g-lines-to-test-with)
- [ ] each option
- [ ] nobody reads the port: it does not block

## Documents
`test/integration/README.md`.

## Not included
A picture of the RB-12: the simulator of `rb-esp` has it.
