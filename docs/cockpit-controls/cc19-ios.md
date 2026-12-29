# CC19: the iOS app controls an RB-02

[All packages](README.md) · Repository `rb-avionics-remote-ios` · Requirements RBP-014-50, -52, -54, -56, -58 · Tags `Covers: RBP-014-nn` · Priority P1 · Size L · Safety impact: yes · Needs: Nothing, with a pretend link. CC16 and CC17 for the end

## Goal
The same as [CC18](cc18-android.md), on iPad and iPhone.

## Where
| File | Change |
|---|---|
| `RBAvionics/RB02/` | new: `RB02Line`, `RB02State`, `RB02Link` (a protocol), `BLERB02Link`, `RB02View` |
| `RBAvionics/Views/RootView.swift`, `SplashView.swift` | a new route |
| `RBAvionics/Info.plist`, each `InfoPlist.strings` and `Localizable.strings` | `NSBluetoothAlwaysUsageDescription`, and the texts in the four languages |
| `RBAvionicsTests/` | the tests, with a pretend `RB02Link` |

## Facts
- You need a Mac with Xcode, and an iPhone or iPad: the simulator has no Bluetooth. GitHub Actions runs the unit tests.
- Core Bluetooth only, no other library. Without the text in `Info.plist` iOS ends the app at the first use.
- iOS gives no Bluetooth address and no call to pair: it asks for the digits by itself when a protected characteristic is used. A pairing that the RB-02 forgot is removed by the pilot in the iOS settings: tell them.
- Create the `CBCentralManager` when the screen opens, not at the start of the app: this is when iOS asks for the permission.
- No background mode. Leaving the screen ends the connection.
- Project changes go into `project.yml`; the Xcode project is generated.
- Take the test cases of CC18 one by one, with the same names: two apps that differ are two manuals.

## Tests that must exist
- [ ] the same list as [CC18](cc18-android.md), with the same names
- [ ] `LocalizationTests` passes with the new texts
- [ ] the way to an RB-01 works as before

## Documents
`README.md`, `AGENTS.md` (the table Android to iOS).

## Not included
As CC18. The Apple Watch.
