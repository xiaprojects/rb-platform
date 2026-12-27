# WP15: a missing engine value is sent empty, not 0

[All packages](README.md) · Repository `roastbeef` · Requirement RBP-008-37 · Tag RB-HLR-CMD-160 · Size S · Needs nothing

## Goal
RB-01 sends the engine data to RB-04 in `$RBEMS` and `$RBCYL`. A sensor that is not fitted goes out as `0` today, and one that stopped as its last value,
for ever. After this package both are an empty field. With colours on the display (WP13, WP14), a 0 would be a false red, and an old value a false green.

## Where
`main/ems.go`: `makeRBEMSString()` and `makeRBCYLString()`; `main/ems_test.go`.

## Facts
- `emsData["oiltemperature"]` of a Go map gives 0 for a key that is not there. That is the whole cause of the first half.
- For the second half RB-01 needs the time of the last value **of each key**: different senders bring different keys. Use the clock that `checkFeed()` uses. The time that
  counts is that of the last value received, also when it did not change.
- 5 s is a proposal: look how often each sender posts (`rb-ems-go`, RB-11: about once a second) and say in the issue if it is too short.
- **A true 0 stays 0:** the RPM of an engine that stands still, 0 °C outside.
- Empty fields are not new: RB-11 sends them, and `parseRBEMS()` reads them. The number and the order of the fields do not change.
- **Older displays:** a released RB-04 reads an empty field as 0, the same as today. The software that shows "---" is open work of the owner in `rb-esp`.
- `$RBEMS` with every field empty: still send it? No. No engine data at all means no sentence, so that the display shows its warning. RB-11 does the same.

## Tests that must exist
- [ ] a key never received: empty; the fields after it in their place
- [ ] a value 4 s old is sent, 6 s old is empty, and back again
- [ ] a true 0 is sent as 0
- [ ] the same value posted again and again never gets old
- [ ] all empty: no sentence
- [ ] the line goes through `parseRBEMS()` and gives the same keys
- [ ] the existing tests of `ems_test.go` that expect `0` for a missing key: change them, and say so in the pull request

## Documents
`docs/integration/slave-nmea-display-format.md`; the `$RBEMS` row of `rb-platform/docs/contracts.md` if there is one.

## Not included
The JSON on `/ems` and the display of RB-01. The alerts.
