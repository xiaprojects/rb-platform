# WP2: RB-11 says what it is, and confirms rightly

[All packages](README.md) · Repository `rb-remote-sensor` · Requirements RBP-008-12, -26, -28 · Tags RB11-HLR-SYS-120, -130 · Size S · Needs nothing

**State, 2026-12-29:** built and merged in `rb-remote-sensor`, not on the bench. Part 1, the hello:
[c0b4df6](https://github.com/xiaprojects/rb-remote-sensor/commit/c0b4df6). Part 2, the confirmations:
[#6](https://github.com/xiaprojects/rb-remote-sensor/pull/6), commit 7685443.

## Goal
1. A hello `$RBDSP` at the start and every 10 s, from the sensor node and the engine node.
2. Each node confirms exactly the commands that it carries out. Today the sensor node also confirms `TCCAL`, which it ignores, and the
   engine node confirms nothing.

## Where
| File | Change |
|---|---|
| `components/rs_core/include/rs_sentence.h`, `src/rs_sentence.c` | a new `rs_sentence_hello()` |
| `components/rs_core/src/rs_node.c`, `rs_ems.c` | send it when due; correct the confirmations |
| `main/app_main.c`, `main/app_ems.c` | give version, image name, chip and reset reason to the core |
| `components/rs_platform/src/rs_usb.c` `rs_usb_send()` | treat `$RBDSP` like `$RBDIA` |
| `test/host/test_protocol.c`, `test_node.c`, `test_ems.c` | the tests |

## Facts
- **`rs_usb_send()` is the trap of this package.** A `$RB…` line that does not fit throws away everything that waits and restarts the USB
  driver, because old attitude is worse than none. Only `$RBDIA` is excepted. A hello must be excepted too, or an identity throws away
  attitude data. Put the decision in a small pure function in `rs_core`, so that a host test can reach it.
- Groups: sensor node `2BF0`; without a GPS port of its own `2AF0` (`has_gps_port()` in `rs_node.c` knows); engine node `3000`.
- `RS_TEMPLATE_NAME` is the [image name](../remote-commands.md#the-image-name), sent as it is as field 18, the last one; `RS_VERSION` is the version.
  The name must be the one of the released file, without the version. The serial number is made in `app_main.c` and `app_ems.c`.
- The core has no clock: the time comes in as `now_us`. Send the first hello at the first step, then every 10 s.
- **Keep the two start texts** of `rs_usb_log_start()`: an RB-01 without WP5 has only them.
- `rs_node_receive()` calls `say(…, "SYS", line)` for every command it can read, before `execute()`. In the node only `TCCAL` is wrong. In
  `rs_ems_receive()` confirm `TCCAL` and `RESET,ALL`, nothing else.
- Confirmed means understood: a `MAGCAL,START` that is refused for lack of a fix is confirmed, and then the reason follows, as today.
- `RB11-HLR-SYS-080` says "nothing received is sent back" and means GNSS sentences from the receiver. The confirmation exists already.
  Make the text say so, in the same pull request.

## Tests that must exist
- [ ] the two RB-11 examples of [interfaces.md](interfaces.md#a-on-the-wire), letter by letter
- [ ] sent at the first step, not at 9.9 s, again at 10 s; also with no sensor connected
- [ ] a node with its own GPS port sends `2BF0`, one without `2AF0`
- [ ] a hello that does not fit is dropped, and the driver is not restarted; an `$RBATT` that does not fit restarts it, as before
- [ ] the engine node confirms `TCCAL` and `RESET,ALL`, and says nothing for `CAGE`
- [ ] the sensor node does not confirm `TCCAL`, and confirms each of its other commands
- [ ] a received `$RBDSP` changes nothing and is not confirmed

## Documents
`docs/protocol.md` (the hello, from planned to built), `docs/PLAN.md` tasks 4.8 and 4.9, `docs/certification/requirements.md`;
`python3 tools/trace.py` must pass.

## Not included
New commands. Any change to `$RBATT`, `$RBAIR`, `$RBEMS` or `$RBCYL`.
