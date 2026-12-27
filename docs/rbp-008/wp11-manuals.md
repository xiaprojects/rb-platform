# WP11: text for pilots and installers

[All packages](README.md) · Repository `rb-manuals` · Safety impact: no · Size M · Draft now, final after WP9

## Goal
A pilot can see which software a device has and calibrate a compass from RB-01, without knowing what a sentence or a checksum is.

## Where
Read `rb-manuals/DEVELOPMENT.md` and `CONTRIBUTING.md` first. While the texts of the manuals are not on its main branch, put the draft in the pull request
of the product repository, as `docs/<topic>.md`, with the product and the kind of manual on its first line.

| Text | Product, manual | Content |
|---|---|---|
| Connected devices | RB-01, B maintenance | where the versions are; what "not available" means; which input setting for which device |
| Device commands | RB-01, B maintenance | choose, confirm, read the answer; what each answer means |
| Setup without a touch screen | RB-02, C installation | compass, panel correction, speed dial |
| Calibration from RB-01 | RB-11: no manual exists yet, ask the owner where | compass, level, probes |
| Engine colours | RB-04, A pilot 5.4 and Appendix A; C installation 11 | the two `EMSBAR` lines, the examples, how to check them |
| What can go wrong | all | a wrong correction stays after power-off and changes every display that uses it |

## What the text must say
- **Do it on the ground.** RB-01 does not stop you in flight: that check is planned and not there.
- "The device understood it" is not "it worked". Look at the device.
- "No answer" is not "nothing happened". Look before you send it again.
- RB-02: a new compass calibration is lost without **Accept**. RB-11 keeps a good one by itself.
- After a change to compass, level or panel: compare with a known heading and a level before the next flight.
- `ARC`: in effect from the next power-on. The colours are angles on the dial.
- Write the old values down first. An RB-02 cannot send them.
- RB-04: the limits come from the manual of the engine, by type and serial number. A second person compares them. Write them in Appendix A.
  Without them the colours belong to no engine. The colours are no alert and not the required engine instrument.
- RB-04, when the pilot can choose the gauges: one that is not selected gives no sign when it is red.
- Brightness 0 looks like a broken display.

## Checks
- [ ] a person who did not build this follows the text on the bench, in [WP12](wp12-bench.md), and gets through without help
- [ ] every button name is exactly the one on the screen
- [ ] screenshots with invented serial numbers
- [ ] never "certified", "approved" or "flight-ready"

## Not included
The table of all commands: link to [remote-commands.md](../remote-commands.md).
