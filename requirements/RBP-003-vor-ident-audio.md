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

## Already there
The AM envelope in `rbvor/dsp.py`, the audio output in `rb-sdr-radio`, the test generator's
`--ident`. Details in `rb-vor/docs/ident-audio-plan.md`.

## Not included
Automatic Morse decoding: a later step.
