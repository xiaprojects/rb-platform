# RBP-002: Cockpit audio leaves the aircraft only when the pilot selects the flight

State: draft · Repositories: `rb-cloud-upload`, `roastbeef` · Owner: xiaprojects

## Problem
Each flight log can be kept off the cloud. The recordings made during that flight are uploaded
separately and do not follow that choice.

## Requirements
- RBP-002-10: A recording shall be uploaded only if it belongs to a flight whose audio the pilot
  has selected in the settings. This covers the microphone, the spoken replies and the radio.
- RBP-002-20: A recording belongs to a flight if its UTC time is inside the flight log's time span.
- RBP-002-30: A recording that belongs to no flight shall not be uploaded.
- RBP-002-40: If the selection cannot be read, nothing shall be uploaded.
- RBP-002-50: Selecting an older flight later shall upload its recordings, even if newer ones are
  already on the server.
- RBP-002-60: The settings page shall show, per flight, whether its audio is selected.

## Already there
The `.noupload` marker, `main/cloudflights.go`, `sync_audio()`. Details in
`rb-cloud-upload/docs/audio-privacy.md`.

## Accepted when
Tests cover: nothing selected, one flight selected, an older flight selected after a newer one,
recordings outside any flight, and an unreadable log folder.
