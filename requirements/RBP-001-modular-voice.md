# RBP-001: Voice functions on separate switches

State: in progress · Repositories: `rbvoice`, `roastbeef` · Owner: xiaprojects

## Problem
Many builders want RB-01 to speak its alerts but do not want voice commands. Today `rbvoice` needs
a microphone and a speech-recognition model of up to a few GB of RAM before it says anything.

## Requirements
- RBP-001-10: Spoken alerts, voice recognition and audio recording shall each be switched on or
  off independently.
- RBP-001-20: With only spoken alerts on, it shall need no microphone, not load the recognition
  engine, and work without it being installed.
- RBP-001-30: With voice recognition off, RB-01 shall not offer push-to-talk as if it worked.
- RBP-001-35: The voice software shall publish whether recognition and speech work, when that changes and
  each time it connects to RB-01, and with recognition off shall release a push-to-talk press.
- RBP-001-40: Recording shall be off unless the pilot turned it on, on a new installation.
- RBP-001-50: An existing installation shall behave as before after an update.
- RBP-001-60: A fault in one function shall not stop the others.
- RBP-001-70: Without a microphone, an alert shall be spoken at once, red before yellow, even if it
  talks over a radio call.
- RBP-001-80: The manual shall warn about this before it explains how to choose the functions.

## Impact
| Impact | Answer |
|---|---|
| Safety | Without a microphone an alert can cover a radio call: accepted by the owner, with a warning in the manual. With spoken alerts off, or if speech fails, the display plays its own alert sounds; if `rbvoice` crashes, the pilot has only the display. To check against the RB-01 hazard assessment: the alert rows |
| Pilot | Chooses three functions; push-to-talk is not offered when recognition is off |
| Shared data | Two new bridge keys, `voice_recognition` and `voice_tts` ([contracts](../docs/contracts.md)). Reads `/alerts` as today |
| Privacy and security | Recording off on a new installation. Nothing new leaves the aircraft |
| Manuals | RB-08 A, B and C: choosing the functions, the warning, the recorder chapter |
| Certification records | `roastbeef`: alert requirements that assume a spoken alert, if any. None in `rbvoice` |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-001-10 | test | every combination of the three switches |
| RBP-001-20 | test | start with `vosk` absent and no microphone |
| RBP-001-30 | test | display test in `roastbeef`: push-to-talk is red and does nothing |
| RBP-001-35 | test | `rbvoice`, against a fake bridge |
| RBP-001-40 | test | new configuration, no file written |
| RBP-001-50 | test | old start script without the new switches |
| RBP-001-60 | test | fail each function in turn |
| RBP-001-70 | test | order and delay with a fake speaker |
| RBP-001-80 | review | the text of the manual |

## Already there
`alerts.py` (`AlertSpeaker`), `startPiper()` and `speak()` in `rbvoice.py`, `recording.py`. Details
in `rbvoice/docs/modular-voice.md`; draft text for the manual in
`rbvoice/docs/choose-voice-functions.md`.

## Accepted when
The test suite runs every combination of the three switches, one of them without `vosk`
installed. On a Pi without a microphone, a test alert is spoken.

## Open questions
For the function owner:

1. **Safety.** Shall RB-01 play its own alert sound when `voice_tts` is not 1? Today, with spoken
   alerts off in `rbvoice` and `Alerts_Tts` on in RB-01, which is its default, an alert makes no sound at all
   unless "Alert Sounds with Voice" is on. Proposed: yes, as a new requirement for `roastbeef` that
   changes RB-HLR-ALR-350. Until then only a warning in the manual covers it.
2. A first installation by OTA package cannot be told from an update, so it records from the start.
   Is RBP-001-40 meant for it too?

## State on 2026-12-24
`rbvoice`: -10, -20, -35, -40, -50, -60, -70 built, on a branch. `roastbeef`: -30 not started.
`rb-manuals`: -80 has a draft in `rbvoice/docs/choose-voice-functions.md`. Nothing on the bench.
