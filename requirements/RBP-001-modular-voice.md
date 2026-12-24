# RBP-001: Voice functions on separate switches

State: draft · Repository: `rbvoice` · Owner: xiaprojects

## Problem
Many builders want RB-01 to speak its alerts but do not want voice commands. Today `rbvoice` needs
a microphone and a speech-recognition model of up to a few GB of RAM before it says anything.

## Requirements
- RBP-001-10: Spoken alerts, voice recognition and audio recording shall each be switched on or
  off independently.
- RBP-001-20: With only spoken alerts on, it shall need no microphone, not load the recognition
  engine, and work without it being installed.
- RBP-001-30: With voice recognition off, RB-01 shall not offer push-to-talk as if it worked.
- RBP-001-40: Recording shall be off unless the pilot turned it on, on a new installation.
- RBP-001-50: An existing installation shall behave as before after an update.
- RBP-001-60: A fault in one function shall not stop the others.
- RBP-001-70: Without a microphone, an alert shall be spoken at once, red before yellow, even if it
  talks over a radio call.
- RBP-001-80: The manual shall warn about this before it explains how to choose the functions.

## Already there
`alerts.py` (`AlertSpeaker`), `startPiper()` and `speak()` in `rbvoice.py`, `recording.py`. Details
in `rbvoice/docs/modular-voice.md`; draft text for the manual in
`rbvoice/docs/choose-voice-functions.md`.

## Accepted when
The test suite runs every combination of the three switches, one of them without `vosk`
installed. On a Pi without a microphone, a test alert is spoken.
