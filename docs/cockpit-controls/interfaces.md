# Cockpit controls: interfaces

> **For navigation, [the lines of the five steps](../display-control/interfaces.md) replace** part B (`KEY`), `DSPKEY` and `DSPPAGE` in part C, `$RBSTA,DSP` in part D and the permission by serial number in part E. Field 19 of the hello is not used there. `COMSWAP` and `$RBSTA,COM` are replaced too, by parts G and H there. The rest is planned again later.

Proposed 2026-12-28, part H added 2026-12-29. Frozen when the owner sets the requirement that uses it to "ready". If one does not work, say it in the issue: the
owner changes this page, then everybody follows. The hello and the line rules are those of [remote-commands.md](../remote-commands.md).

**Two directions, two tables.** [remote-commands.md](../remote-commands.md) has the commands that RB-01 sends to **set up** a device. This page has
the commands that a control sends to RB-01 to **use** it. No name is in both tables: an RB-09 prints back what it receives, and RB-01
must never obey its own line.

```text
 knobs, keys   RB-11 control node ── $RBCMD,KEY ─────────────────► RB-01 ──► its displays
 RB-12         display with controls ── $RBCMD,DSP… ALTSEL COM… ─► RB-01 ──► its displays, altitude bug, radio
               ◄──────────────────────────────── $RBSTA ────────── RB-01
 browser       #/addons/displays ── PUT /remote/voice ───────────► RB-01 ──► its displays
 phone app     Android, iOS ── Bluetooth LE, $RBCMD of RBP-008 ──► RB-02 without touch (part H; no RB-01 needed)
```

## A. The hello, field 19

`$RBDSP` gets one more field at its end, **19: what this device sends to RB-01 as a control**, hexadecimal.

| Bit | Means | Device |
|---|---|---|
| `1` | `KEY`: knobs and keys | RB-11 control node |
| `2` | the value commands of part C | RB-12 |

Missing, empty or unreadable: the device controls nothing, and RB-01 obeys no command from it. Fields 1 to 18 do not change. The product line of
RB-12 is 12. A device that obeys no command sends `0` in field 16.

## B. Knobs and keys: `KEY`

`$RBCMD,KEY,<control>,<event>,<count>*hh`

| Value | Allowed |
|---|---|
| control | `K1` to `K4`, a knob. `B1` to `B16`, a key |
| event | `CW`, `CCW` (knob only), `PUSH`, `HOLD` |
| count | steps since the last line, 1 to 20. Always 1 for `PUSH` and `HOLD` |

- The device says **what the hand did**, never what it means. RB-01 decides that, in its settings.
- Turning: at most 20 lines a second for each knob; steps in between are added up in `count`.
- `PUSH` is sent when the key is released before 500 ms. `HOLD` is sent once, at 500 ms, and then no `PUSH`.
- **Late is worse than lost.** A line that cannot be sent within 250 ms is thrown away. It is never repeated.
- RB-01 does not confirm it. The pilot sees the result on the display.

### What RB-01 can do with a key

| Function | Does | Priority |
|---|---|---|
| `none` | nothing. Every control starts with it, but `K1`: see below | P1 |
| `prev`, `push`, `next` | the knob of the page shown | P1 |
| `page-prev`, `page-next` | the page before or after | P1 |
| `page:<word>` | opens a page; the words are those of `directKey` in `keypad.json` | P1 |
| `panel:left`, `:right`, `:top`, `:bottom` | opens the panel, or closes it if it is open | P1 |
| `altsel-down`, `altsel-up` | altitude bug, 100 ft for each step | P1 |
| `altsel-off` | altitude bug off | P1 |
| `com-swap` | active and standby frequency of the radio in use | P1 |
| `com-step-down`, `com-step-up` | standby frequency, one channel | P2 |
| `baro-down`, `baro-up` | QNH, 1 hPa. Needs [CC15](cc15-shared-qnh.md) | P2 |

A device allowed for the first time gets `K1`: CCW `prev`, CW `next`, PUSH `push`, HOLD `page-next`.

## C. Commands with a value (RB-12)

| Command | Values | Does | Priority |
|---|---|---|---|
| `DSPKEY` | display id, `PREV` `PUSH` `NEXT` `PGPREV` `PGNEXT` | knob or page change on that display | P1 |
| `DSPPAGE` | display id, word | opens a page | P1 |
| `DSPPNL` | display id, `L` `R` `T` `B`, 0 or 1 | closes or opens a panel | P1 |
| `ALTSEL` | 0 to 30000, whole feet | altitude bug. 0 is off | P1 |
| `COMSBY` | radio from 1, channel | sets the standby frequency | P1 |
| `COMSWAP` | radio from 1, channel | makes this standby channel the active one. **Refused if it is not the standby one now** | P1 |
| `BAROSET` | 900.0 to 1100.0, hPa with one decimal | QNH, by hand | P2 |
| `BAROAUTO` | none | QNH from the GPS altitude again | P2 |

- **Channel**: six digits, kHz, as the radio shows it: `118105` is 118.105. From 118000 to 136990, on the names of the 8.33 kHz or 25 kHz grid.
- Values are absolute, so the same line twice does no harm. That is why `COMSWAP` names the channel.
- **Not here, on purpose:** autopilot, electrical switches, push to talk, shutdown, settings. A new one needs the owner's yes before the code.

## D. The status: `$RBSTA`

RB-01 to a device with bit `2` in field 19, on its port only, every second. A line that changed goes within 200 ms.

| Line | Fields |
|---|---|
| `$RBSTA,LINK` | 1 = this device may command, 0 = the pilot has not allowed it |
| `$RBSTA,DSP` | number, how many, id, name, page, open panels (letters of `LRTB`). One line for each display, at most 8 |
| `$RBSTA,ALT` | altitude bug, feet. 0 = off |
| `$RBSTA,COM` | radio, how many, active channel, standby channel, active label, standby label, 1 = in use |
| `$RBSTA,BARO` | hPa with one decimal, `A` automatic or `M` by hand (P2) |

- **An empty field is "not known"**, shown as `---`. No line of a kind for 3 s: the same.
- No display connected: `$RBSTA,DSP,0,0,,,,`. No radio: `$RBSTA,COM,0,0,,,,,`.
- Texts: letters, digits, space, `.`, `-`, `_`, `/`; anything else becomes a space. Name and labels at most 16 characters.
- **The device never shows what it sent as if it were set.** It shows the new value as waiting, until `$RBSTA` has it. After 2 s without it:
  "not set", and the value of RB-01 again.
- A device may skip a kind it does not know. New kinds and fields at the end can come.

## E. The gate in RB-01

One function decides, for every command from a device. In this order; the first "no" drops the line:

1. checksum, name, number of values and range;
2. a hello younger than 30 s on **the same port**, with the bit for this command in field 19;
3. the pilot has allowed this device, by its serial number, on RB-01. **Not allowed is the default**;
4. not more than 40 commands a second from the port; the rest is dropped.

A device without a serial number cannot be allowed. After a cable was pulled, commands wait for the next hello, at most 10 s: old lines in a
buffer do nothing.

## F. Inside RB-01

`KeyEvent` in `main/keypad.go`, the message to the displays, gets two optional fields:

```json
{"source": "device", "targetId": "3f9a1c27b0d4e5f6", "panel": "left", "open": true}
```

| Field | Rule |
|---|---|
| `panel` | `left`, `right`, `top`, `bottom`. Only with `targetId` |
| `open` | true or false, always sent with `panel`: the state wanted, not "change it" |
| `source` | `device` for a control. `remote` stays for the browser page, and `voice` for speech |

An old display ignores the message, because its `key` is empty. `PUT /remote/voice` takes the same fields.

The settings, by serial number. In the settings of RB-01, **not in `keypad.json`: an update replaces that file**:

```json
"ControlDevices": {"A1B2C3D4E5F8": {"Allowed": true, "Target": "", "Keys": {"K1:CW": "next", "B1:PUSH": "page:map"}}}
```

`Target` is the name of a display, as for voice; empty is every display. `GET /devices` gets `controls` (field 19, as text) and `allowed`.

## G. Lines to test with

The checksums are correct.

```text
# RB-11 control node, two knobs and three keys
$RBDSP,11,,1.1,,A1B2C3D4E5F8,,,120,1,,,,,,1,0,esp32c3,RB-11-C3-CTRL-K2B3,1*3F
# RB-12
$RBDSP,12,28,1.8.0,TU,F412FA9C1E22,0,0,3600,1,12.31,COM,0,183420,29812,1,0,esp32s3,RB-12-TOUCH-30hz-USB-2.8-20MHz,2*2A
# good
$RBCMD,KEY,K1,CW,3*50
$RBCMD,KEY,K1,PUSH,1*58
$RBCMD,KEY,B2,HOLD,1*43
$RBCMD,DSPKEY,3f9a1c27b0d4e5f6,NEXT*39
$RBCMD,DSPPAGE,3f9a1c27b0d4e5f6,map*06
$RBCMD,DSPPNL,3f9a1c27b0d4e5f6,L,1*6A
$RBCMD,ALTSEL,3500*5F
$RBCMD,COMSBY,1,118105*42
$RBCMD,COMSWAP,1,118105*1F
# dropped: count too high; a key cannot turn; feet out of range; not a channel
$RBCMD,KEY,K1,CW,21*60
$RBCMD,KEY,B1,CW,1*5B
$RBCMD,ALTSEL,30001*6B
$RBCMD,COMSBY,1,118020*44
# status
$RBSTA,LINK,1*67
$RBSTA,DSP,1,2,3f9a1c27b0d4e5f6,primario,map,LT*11
$RBSTA,DSP,2,2,a0b1c2d3e4f50617,,addons/displays,*0E
$RBSTA,DSP,0,0,,,,*3D
$RBSTA,ALT,3500*09
$RBSTA,ALT,*0F
$RBSTA,COM,1,1,122800,118105,Club,Tower,1*40
$RBSTA,COM,0,0,,,,,*17
```

## H. Phone to RB-02 over Bluetooth LE

The phone talks to the RB-02 itself. The commands are those of [remote-commands.md](../remote-commands.md), **the same lines as on USB**, read by the same
parser. Only the way in is new. RB-01 has no part in it and forwards nothing.

| | |
|---|---|
| Roles | RB-02 is the peripheral, the phone the central. One phone connected at a time |
| Name | `RB-02-` and the last 4 characters of the serial number |
| Service | `1be6b8f0-335d-4a84-8330-81e0c951da40` |
| Command, phone to RB-02 | `1be6b8f1-335d-4a84-8330-81e0c951da40`, write with response |
| Answer, RB-02 to phone | `1be6b8f2-335d-4a84-8330-81e0c951da40`, notify |
| Security | both need an encrypted link **with an authenticated pairing** (LE Secure Connections, passkey). Without it they answer "insufficient authentication" |

- **A stream of bytes.** Lines end with CR LF and can be cut at any place: put them together again. Over 160 bytes with no line end: throw it away. At a disconnection both
  sides empty their buffer.
- **Answers go to the one who asked**: `$RBDIA` for a phone's command only to the phone, for a USB command only to USB. Otherwise RB-01 takes the phone's
  confirmation for its own.

**Pairing.** An RB-02 without touch cannot type, but it can show. It shows six random digits, and the pilot types them on the phone.

- A new phone can pair only in the first 120 s after power-on. A paired one connects at any time.
- The digits are in a band at the lower edge for at most 30 s, never over the horizon or a number of the instrument. Three wrong tries: no more pairing until the next power-on.
- Up to 4 phones are remembered; a fifth replaces the one that was not used for the longest time.

**Which commands.** Every P1 command of the groups in the hello, but never `RESET`, `OFF`, `GPSBAUD`, `NMEAOUT` and `BT`: they can cut a link that the
phone cannot repair. The device's own checks stay.

**The state.** After the connection, and within 200 ms of a change, else every 2 s. The rules of [part D](#d-the-status-rbsta) hold: empty is not known, and silent for
5 s is not known.

| Line | Fields |
|---|---|
| `$RBDSP` | the hello, at once and every 10 s |
| `$RBSTA,SCR` | screen shown, then every screen of this image, with `;` between them |
| `$RBSTA,QNH` | hPa, `A` automatic or `M` by hand |
| `$RBSTA,LIGHT` | 0 to 100 |
| `$RBSTA,UNIT` | `KT` or `KMH`, `HPA` or `INHG` |
| `$RBSTA,HDG` | `MAG`, `TRK` or `GYR` |
| `$RBSTA,MAGCAL` | `NONE` (no chip), `IDLE`, `RUN`, `DONE` (waits for accept or cancel), `FAIL`; and percent while it runs |

A line is sent only for a group that the device announces.

```text
# lines to test with; the checksums are correct
$RBCMD,SCR,ALT*41
$RBCMD,QNH,1018*05
$RBDIA,0,SYS, RBCMD;QNH;1018 05*19
$RBSTA,SCR,ALT,SPD;ATT;ALT;TRN;TRK;VAR*45
$RBSTA,QNH,1018,M*68
$RBSTA,LIGHT,60*0E
$RBSTA,UNIT,KMH,HPA*6B
$RBSTA,HDG,MAG*56
$RBSTA,MAGCAL,RUN,40*32
$RBSTA,MAGCAL,IDLE,*7B
```
