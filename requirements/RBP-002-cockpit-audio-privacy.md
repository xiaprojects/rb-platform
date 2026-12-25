# RBP-002: Cockpit audio leaves the aircraft only when the pilot selects the flight

State: draft · Repositories: `rb-cloud-upload`, `roastbeef` · Owner: xiaprojects

## Problem
Each flight log can be kept off the cloud. The recordings made during that flight are uploaded
separately and do not follow that choice.

## Requirements
- RBP-002-10: A recording shall be uploaded only if it belongs to a flight whose audio the pilot
  has selected in the settings. This covers the microphone, the spoken replies and the radio.
- RBP-002-20: A recording shall belong to a flight if its UTC time is inside the flight log's time
  span.
- RBP-002-30: A recording that belongs to no flight shall not be uploaded.
- RBP-002-40: If the selection cannot be read, nothing shall be uploaded.
- RBP-002-50: Selecting an older flight later shall upload its recordings, even if newer ones are
  already on the server.
- RBP-002-60: The settings page shall show, per flight, whether its audio is selected.

## Impact
| Impact | Answer |
|---|---|
| Safety | None expected: it runs beside the flight functions. A fault must not stop the daemon or the flight log |
| Pilot | Selects the audio of each flight in the settings, on the ground |
| Shared data | Two new files beside the flight log, a new field in `/cloud/flights`. Aircraft with an old uploader keep sending audio until they are updated |
| Privacy and security | This is its purpose: conversations leave the aircraft only when selected, and any doubt means no upload |
| Manuals | RB-01 A (settings), RB-08 A chapter 7.3, RB-08 D |
| Certification records | None expected; confirm in the issue |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-002-10 | test | nothing selected, one flight selected |
| RBP-002-20 | test | times at both ends of the log |
| RBP-002-30 | test | recordings before, between and after flights, clock not set |
| RBP-002-40 | test | unreadable log folder |
| RBP-002-50 | test | older flight selected after a newer one |
| RBP-002-60 | test | display test in `roastbeef` |

## Already there
The `.noupload` marker, `main/cloudflights.go`, `sync_audio()`. Details in
`rb-cloud-upload/docs/audio-privacy.md`.

## Accepted when
Tests cover: nothing selected, one flight selected, an older flight selected after a newer one,
recordings outside any flight, and an unreadable log folder.
