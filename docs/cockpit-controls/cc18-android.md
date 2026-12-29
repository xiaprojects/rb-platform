# CC18: the Android app controls an RB-02

[All packages](README.md) · Repository `rb-avionics-remote-android` · Requirements RBP-014-30, -32, -34, -36, -38 · Tags `Covers: RBP-014-nn` · Priority P1 · Size L · Safety impact: yes · Needs: Nothing, with a pretend link. CC16 and CC17 for the end

## Goal
From the first screen of the app the pilot opens "RB-02 without touch", chooses the unit, types the digits once, and has pages, light, QNH, units, heading source and the compass calibration.

## Where
| File | Change |
|---|---|
| `app/src/main/java/com/xiaprojects/rb/rb02/` | new: `Rb02Line` (lines), `Rb02State` (what is known, waiting, old), `Rb02Link` (an interface), `BleRb02Link`, the screen |
| `SplashScreenActivity.kt`, `SettingsActivity.kt` | a way to the new screen |
| `AndroidManifest.xml`, `res/values*/strings.xml` | permissions; texts in every language the app has |
| `app/src/test/` | the tests, with a pretend `Rb02Link` |

## Facts
- **Only `app/src` is built.** The `src/` folder at the top is an old copy.
- The app stops at the first screen when no RB-01 answers. The RB-02 must be reachable from there, with no Wi-Fi.
- `Rb02Line` and `Rb02State` have no Android class in them: then `./gradlew test` tests them. Today the project has only the template test.
- Permissions: Android 12 and later `BLUETOOTH_SCAN` with `neverForLocation`, and `BLUETOOTH_CONNECT`; before 12 a scan needs the location permission: say why on the screen. Ask only when the pilot opens this screen.
- Android starts the pairing when a protected characteristic is used, and shows its own window for the digits. Do one operation at a time and wait for its answer.
- Three looks: set, waiting, not available. Buttons at least 12 mm; portrait and landscape.
- The question for a "Confirm" command names the unit and says what can go wrong.
- Compass: offer `GROUND`, turned by hand, first. `START` is for flight: the RB-02 takes samples only above 55 km/h, so say so when the percentage stands still. After `DONE` the pilot must choose accept or cancel.
- `LIGHT,0` is a dark instrument. The slider ends at 5.
- `ARC`, the speed dial, works from the next power-on: say so.
- Leaving the screen ends the connection. Nothing runs in the background.
- Agree the texts and the order on the screen with [CC19](cc19-ios.md): the first of the two shows a sketch to the owner.

## Tests that must exist
- [ ] each line of [interfaces, H](interfaces.md#h-phone-to-rb-02-over-bluetooth-le), cut at every byte, wrong checksum
- [ ] hello with each group missing, with no field 15, with a later field at the end
- [ ] confirmed, refused, late, never; 4.9 s and 5.1 s without a state
- [ ] link lost between the push and the write: nothing is sent after the connection comes back
- [ ] each "Confirm" row asks; Cancel sends nothing; a double tap sends once
- [ ] permission refused, Bluetooth off, no unit found: a text that helps
- [ ] the way to an RB-01 works as before

## Documents
`README.md`, `AGENTS.md`.

## Not included
Flight data on the phone. More than one RB-02 at a time.
