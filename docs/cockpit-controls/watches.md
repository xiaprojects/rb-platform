# Plan: Apple Watch and Android watch, bundled with the phone apps

State: **approved by the owner on 2026-12-31. A plan, no code yet.** It comes after the phone apps of [RBP-014](../../requirements/RBP-014-phone-remote-rb02.md), and is part of them: the watch app is
in the package of the phone app and is installed with it. Repositories: `rb-avionics-remote-ios`, `rb-avionics-remote-android`.

## What it is for
The pilot changes a page or the QNH without reaching for the display or taking the phone out of the pocket. The watch is a small remote control with buttons. **It is no
instrument**: it shows no attitude, no altitude and no speed, and no function may depend on it.

## How it is connected

```text
 watch  <--- link of the system --->  phone app  <--- $RBCMD over Bluetooth --->  RB-02 without touch
                                          |
                                          +--- Wi-Fi, as today ---> RB-01      (step 3)
```

**The watch talks to the phone, and the phone to the instrument.** The reasons:

| | |
|---|---|
| One phone at a time | the RB-02 accepts one connection ([interfaces, H](interfaces.md#h-phone-to-rb-02-over-bluetooth-le)). A watch with a link of its own would push the phone out |
| Pairing | the digits are typed once, on the phone. No second pairing on a small screen |
| Apple | an app on the watch may not open a WebSocket, except for audio, and local network access is limited. So it cannot listen to an RB-01 by itself ([Apple forum, TN3135](https://developer.apple.com/forums/thread/717615)) |
| One protocol | the phone app makes the `$RBCMD` lines, from the same code. The watch only asks for "next page" or "QNH plus 1" |

**What it costs:** the phone must be in the cockpit, with the app connected. And the phone app has to change: today's plan ends the connection when the pilot leaves the screen.
With a watch it must stay connected with the phone locked: the Bluetooth background mode on iOS, a foreground service with a notification on Android
([guide](https://developer.android.com/develop/connectivity/bluetooth/ble/background)).

## What the watch can do

| Function | Step | Notes |
|---|---|---|
| Next and previous page, and a list of the pages | 1 | the crown or bezel turns, a tap confirms: a sleeve must not change a page |
| QNH: plus, minus | 1 | the value shown is the one the RB-02 reports, never the one that was asked for |
| Light | 1 | ends at 5, as on the phone |
| Connected, waiting, not available | 1 | not available after 5 s without a state. Never an old value that looks valid |
| A short vibration when a command was obeyed, a different one when not | 1 | so the pilot need not look |
| Timer: start, stop | 2 | when the RB-02 has the command (P2) |
| RB-01: change the page of a display | 3 | through the phone, with the functions of `#/addons/displays` |
| RB-01: vibration at a traffic or engine alert | 3 | **needs a requirement and a hazard row of its own.** It may come late or not at all, so the manual says that it is only an addition |

**Never on the watch:** the commands marked "Confirm" (mounting, calibrations, resets). They need a large screen and both eyes.

## Proposed requirements
Numbers are given at the start, after the first version of the phone app.

- The app shall offer on the watch only commands that are not marked "Confirm".
- The app shall send a command of the watch by the same code, checks and link as one of the phone.
- The watch shall show a value as set only when the instrument reports it, and as not available 5 s after the last state, when the phone is out of reach, or when the app has ended.
- The watch shall not keep a command that could not be sent, and shall not send it later.
- A command shall need a movement that a sleeve does not make: turn and tap, or two taps.

## Work

| Order | Package | Repository | Size | You need |
|---|---|---|---|---|
| 1 | The phone app stays connected in the background, with a visible sign and a button to end it | both | S each | CC18 or CC19 finished |
| 2 | Watch app, step 1, with a pretend phone: state, screens, tests | both | M each | Android Studio with the watch emulator; a Mac with Xcode and the watch simulator. **No watch, no RB-02** |
| 3 | The real link: Data Layer on Android, WatchConnectivity on Apple | both | S each | a watch and a phone |
| 4 | Bench: delay from tap to page, phone locked in a pocket, a day of battery | – | S | watch, phone, RB-02 |
| 5 | Steps 2 and 3 of the table above | both | M | a new decision |

- Same texts, order and test names in both, as for CC18 and CC19.
- Apple: a watch target in `project.yml`. Android: a module of its own, for example `wear/`, with the same application id and signature.
- **Older watches:** Wear OS only, not Tizen, Garmin, Fitbit or similar ones.

## Tests that must exist
- [ ] no "Confirm" command can be reached from the watch, checked against the command table
- [ ] phone out of reach, app ended, RB-02 silent for 4.9 s and 5.1 s
- [ ] a command during a lost link is dropped, and nothing is sent when it comes back
- [ ] a double tap sends once; turning the crown alone sends nothing
- [ ] smallest and largest watch, round and square, large text

## Impacts
| Impact | Answer |
|---|---|
| Safety | Yes, small. A page or the QNH can change by mistake: turn and tap, no "Confirm" commands, only reported values |
| Pilot | A new way to do what the phone does. Looking at the wrist also takes the eyes from outside |
| Shared data | None: `$RBCMD` does not change |
| Privacy and security | The watch has no pairing with the instrument. It can do only what the phone app allows |
| Manuals | Both apps: a chapter, with what the watch is not |
| Certification records | None in these repositories |

## Decided by the owner, 2026-12-31
| # | Question | Answer |
|---|---|---|
| 1 | The watch works only with the phone in the cockpit. Accepted? | yes. A direct link to the RB-02 can come later, if somebody needs it |
| 2 | The phone app stays connected when the phone is locked? | yes, with a visible sign. It uses more battery |
| 3 | QNH on the watch, or only pages and light? | QNH too: it is shown on the instrument, and the pilot checks it there |
| 4 | Alerts of RB-01 as a vibration? | later, with a requirement of its own |
| 5 | When? | after the measurement rb-esp#200 and the first version of the phone app |

## Not checked
Nothing was tried on a watch. How long the systems keep such a link open, and the delay from tap to page, are to be measured in step 4.
