# RBP-007: Listen to AM and FM with the EMC scanner

State: draft · Repository: `rb-emc-scanner` · Owner: xiaprojects

## Problem
The live page of RBP-006 shows a line at a frequency, but not what it is. An ear tells a radio station
from the buzz of a supply in a second, and hears what the pilot hears in the headset.

## Requirements
- RBP-007-10: It shall play the sound of one selected frequency, demodulated as AM or as FM, in the
  browser that shows the live page.
- RBP-007-20: It shall offer AM for the 118 to 137 MHz radio band, and both narrow and broadcast FM.
- RBP-007-30: It shall be silent at start, and play only after the builder asks for it.
- RBP-007-40: It shall stop the sound within 2 seconds when data stops, and never repeat old sound.
- RBP-007-50: It shall not record or store sound.
- RBP-007-60: It shall show that the graph is limited or stopped while it plays.

## Impact
| Impact | Answer |
|---|---|
| Safety | For use on the ground. It is not a radio for communication |
| Pilot | None in flight |
| Shared data | None |
| Privacy and security | Sound of radio transmissions leaves the receiver over the local network, only to pages with the code. Some countries restrict listening to certain transmissions: the page says so |
| Manuals | The builder tutorial of `rb-emc-scanner` |
| Certification records | None |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-007-10 | test | a synthetic AM and FM signal gives its tone |
| RBP-007-20 | test | the modes offered for each band |
| RBP-007-30 | test | nothing is sent before a request |
| RBP-007-40 | test | the source stops |
| RBP-007-50 | test | no file is written |
| RBP-007-60 | test | state of the page |

## Already there
`AmDemod`, `FmDemod` and the filters in `rb-sdr-radio` (`rbsdrradio/dsp.py`), and its receiver code. Extend or
share them, do not write them again.

## Accepted when
Built: the tests pass. Bench: a broadcast station and an airband station are understood, and the buzz of a
known supply is heard.

## Open questions
- `rtl_power` gives levels, not samples. Sound needs our own stream of samples, about 2.4 MHz wide, so one
  receiver cannot watch a 20 MHz band and play at the same time. Narrow graph while playing, or a
  second receiver?
- Copy the demodulators from `rb-sdr-radio`, or make a shared package?
- Broadcast FM is wider than what `FmDemod` was made for: to be checked.
