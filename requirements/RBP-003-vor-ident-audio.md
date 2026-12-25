# RBP-003: Listen to the VOR identifier

State: draft · Repositories: `rb-vor`, `roastbeef` · Owner: xiaprojects

## Problem
The needle can be steady on the wrong station. Pilots confirm a VOR by listening to its Morse
identifier, and `rb-vor` gives no sound.

## Requirements
- RBP-003-10: The pilot shall be able to listen to the tuned VOR from the RB-01 page.
- RBP-003-20: Listening shall be off at start and shall not change the bearing or its timing.
- RBP-003-30: A missing or busy sound card shall not stop the bearing.
- RBP-003-40: The page shall show the published identifier of the selected station in letters and
  Morse, so the pilot can compare.
- RBP-003-50: The system shall not say the station is identified. The pilot decides.

## Impact
| Impact | Answer |
|---|---|
| Safety | A pilot who believes the wrong station follows a wrong bearing. This helps to find it, and must not claim an identification. It must not delay the bearing |
| Pilot | Can listen, and compares the sound with the letters on the page |
| Shared data | New bridge keys for the audio state and command, names to agree with `roastbeef` |
| Privacy and security | None: nothing is recorded or sent |
| Manuals | RB-01 A: the VOR page |
| Certification records | `roastbeef`: the VOR has no requirement file yet; confirm in the issue |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-003-10 | test | generated signal with an identifier; sound heard on the bench as well |
| RBP-003-20 | test | same bearing and timing with audio on and off |
| RBP-003-30 | test | fake sound card missing or busy |
| RBP-003-40 | test | display test in `roastbeef` |
| RBP-003-50 | test | no such text on the page in any state |

## Already there
The AM envelope in `rbvor/dsp.py`, the audio output in `rb-sdr-radio`, the test generator's
`--ident`. Details in `rb-vor/docs/ident-audio-plan.md`.

## Not included
Automatic Morse decoding: a later step.
