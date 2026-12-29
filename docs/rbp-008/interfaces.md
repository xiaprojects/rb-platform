# RBP-008: interfaces between the packages

Frozen on 2026-12-25, so that each side can be built and tested alone. If one does not work, say it in
[#7](https://github.com/xiaprojects/rb-platform/issues/7): the owner changes this page, then everybody follows.

## A. On the wire

The hello, the handshake, the groups, the priorities and every command: [remote-commands.md](../remote-commands.md).

**Lines to test with.** The checksums are correct.

```text
# rb-esp 1.7.4, 14 fields: obeys nothing
$RBDSP,2,28,1.7.4,TMI,F412FA9C1E20,0,0,3600,1,12.31,ATT,7,183420,29812*26
# RB-02 with all P1 groups, no compass
$RBDSP,2,28,1.7.5,TMIAGU,F412FA9C1E20,0,0,3600,1,12.31,ATT,7,183420,29812,1,21F,esp32s3,RB-02-TOUCH-30hz-USB-2.8-20MHz*7C
# RB-02 with WP1 and not WP4
$RBDSP,2,28,1.7.5,TMIAGU,F412FA9C1E20,0,0,3600,1,12.31,ATT,7,183420,29812,1,0,esp32s3,RB-02-TOUCH-30hz-USB-2.8-20MHz*09
# RB-11 sensor node
$RBDSP,11,,1.0,,A1B2C3D4E5F6,,,120,1,,,,,,1,2AF0,esp32c3,RB-11-C3-GY91-GNSS-USB*6F
# RB-11 engine node
$RBDSP,11,,1.0,,A1B2C3D4E5F7,,,120,1,,,,,,1,3000,esp32c3,RB-11-C3-EMS-K9*37
# RB-04 with all P1 groups
$RBDSP,4,28,1.7.5,TUE,F412FA9C1E21,0,0,3600,1,12.31,EMS,0,183420,29812,1,1001,esp32s3,RB-04-TOUCH-30hz-EMS-USB-2.8-20MHz*14
# RB-04 when its numbers have colours (WP14)
$RBDSP,4,28,1.7.6,TUE,F412FA9C1E21,0,0,3600,1,12.31,EMS,0,183420,29812,1,5001,esp32s3,RB-04-TOUCH-30hz-EMS-USB-2.8-20MHz*13
# RB-01
$RBDSP,1,,v2.4.3,,,,,5400,,,,,,,1,0,,*25
# a setting
$RBCMD,LIGHT,60*02
# an action
$RBCMD,MAGCAL,GROUND*5A
# a value out of range: dropped
$RBCMD,LIGHT,101*34
# engine colours, and one with yellow above red: dropped
$RBCMD,EMSBAR,CHT,40,280,65,224,260*1E
$RBCMD,EMSBAR,CHT,40,170,40,150,135*16
# engine numbers
$RBCMD,EMSNUM,OILP,25,55,95,95*4A
$RBCMD,EMSNUM,VOLT,12.0,13.0,14.8,15.5*5B
# confirmation
$RBDIA,0,SYS, RBCMD;LIGHT;60 02*19
# refusal
$RBDIA,1,MAG,no compass chip*69
```

**Cleaning the confirmation.** The device sends the command line back without its line ending:
`,` becomes `;`, each of `$ * ! \ ^ ~` and each control character becomes a space, and the text is cut at 62 characters. RB-01 does
the same to the line it sent, and compares.

```text
sent       $RBCMD,LIGHT,60*02
confirmed  $RBDIA,0,SYS, RBCMD;LIGHT;60 02*19
```

## B. The parser of rb-esp (WP3 makes it, WP4 uses it)

`main/RB/RB_Cmd.h`. No LVGL, no NVS, no FreeRTOS.

```c
typedef enum
{
    RB_CMD_NONE = 0,
    RB_CMD_SCR,           /* code */
    RB_CMD_LIGHT,         /* i[0] 0..100 */
    RB_CMD_UNITSPD,       /* i[0] 0 KT, 1 KMH */
    RB_CMD_UNITQNH,       /* i[0] 0 HPA, 1 INHG */
    RB_CMD_QNH,           /* f, hPa, 850..1100 */
    RB_CMD_QNHAUTO,       /* i[0] 0, 1 */
    RB_CMD_ARC,           /* i[0..7] degStart degEnd spdStart spdEnd white green yellow red; limits: remote-commands.md */
    RB_CMD_HDG,           /* i[0] an RB02_HeadingSourceMode: 0 MAG, 1 TRK, 2 GYR */
    RB_CMD_CAGE,
    RB_CMD_PANEL,         /* v[0..2] roll, pitch, yaw, degrees */
    RB_CMD_MAGCAL_START,
    RB_CMD_MAGCAL_GROUND,
    RB_CMD_MAGCAL_LEVEL,
    RB_CMD_MAGCAL_ACCEPT,
    RB_CMD_MAGCAL_CANCEL,
    RB_CMD_MAGMOUNT,      /* i[0] 0..47 */
    RB_CMD_NMEAOUT,       /* i[0] 0, 1 */
    RB_CMD_EMSBAR,        /* i[0] 0 CHT, 1 EGT; i[1..5] bottom top green yellow red, C; limits: remote-commands.md */
    RB_CMD_EMSNUM,        /* i[0] an RB04_EmsGauge; i[1..4] low red, low yellow, high yellow, high red; VOLT in tenths */
} RB_CmdId;

typedef struct
{
    RB_CmdId id;
    int16_t i[8];
    float f;
    float v[3];
    char code[4];         /* screen code, three letters and the end */
} RB_Cmd;

/* The groups of remote-commands.md, field 16 of the hello */
#define RB_CMD_GROUP_DISPLAY    0x0001
#define RB_CMD_GROUP_ALTIMETER  0x0002
#define RB_CMD_GROUP_INSTRUMENT 0x0004
#define RB_CMD_GROUP_HEADING    0x0008
#define RB_CMD_GROUP_ATTITUDE   0x0010
#define RB_CMD_GROUP_COMPASS    0x0020
#define RB_CMD_GROUP_LINK       0x0200
#define RB_CMD_GROUP_ENGINE     0x1000
#define RB_CMD_GROUP_GAUGES     0x4000
#define RB_CMD_PROTOCOL_VERSION 1

/* One received line, without its line ending. true: a P1 command, whole and in range. false: cmd->id is RB_CMD_NONE. */
bool RB_Cmd_Parse(const uint8_t *line, uint16_t len, RB_Cmd *cmd);
/* The one group a command belongs to */
uint16_t RB_Cmd_Group(RB_CmdId id);
/* "$RBDIA,0,SYS,<line cleaned>*hh" into buf. Returns its length, 0 if it does not fit. */
int RB_Cmd_Confirm(char *buf, size_t size, const uint8_t *line, uint16_t len);
/* "$RBDIA,1,<component>,<reason>*hh", cleaned the same way */
int RB_Cmd_Refuse(char *buf, size_t size, const char *component, const char *reason);
```

### The engine colours (WP13 makes the first part, WP14 the numbers, WP4 uses them)

`main/RB/RB04_EmsBand.h`. The first part has no LVGL and no NVS.

```c
typedef enum { RB04_EMS_CHT = 0, RB04_EMS_EGT = 1 } RB04_EmsBarKind;
typedef struct { int16_t bottom, top, green, yellow, red; } RB04_EmsScale; /* C */
typedef enum { RB04_BAND_WHITE = 0, RB04_BAND_GREEN, RB04_BAND_YELLOW, RB04_BAND_RED } RB04_EmsBand;

/* The one place with the limits of EMSBAR. WP3 calls it, and so does the reading of the NVS. */
bool RB04_EmsScale_Valid(RB04_EmsBarKind kind, const RB04_EmsScale *scale);
RB04_EmsBand RB04_EmsScale_Band(const RB04_EmsScale *scale, int16_t celsius);
void RB04_EmsScale_Default(RB04_EmsBarKind kind, RB04_EmsScale *scale);

/* LVGL task only. Uses and stores the scale. false: not valid, or not stored (then the old one stays in use). */
bool RB04_EMS_SetScale(RB04_EmsBarKind kind, const RB04_EmsScale *scale);

/* The numbers, EMSNUM */
typedef enum { RB04_OILT = 0, RB04_OILP, RB04_RPM, RB04_MAP, RB04_VOLT, RB04_GAUGES } RB04_EmsGauge;
typedef struct { int16_t lowRed, lowYellow, highYellow, highRed; } RB04_EmsLimits; /* VOLT in tenths */

/* In the pure part, made by WP3 or WP13 with the function above */
bool RB04_EmsLimits_Valid(RB04_EmsGauge gauge, const RB04_EmsLimits *limits);
/* WHITE: no limits (all four at the ends of the range), or not available */
RB04_EmsBand RB04_EmsLimits_Band(RB04_EmsGauge gauge, const RB04_EmsLimits *limits, bool available, int16_t value);

/* WP14. LVGL task only. */
/* NOT_SHOWN: this software cannot show the gauge. One that is only not selected now is stored: OK. */
typedef enum { RB04_SET_OK = 0, RB04_SET_NOT_SHOWN, RB04_SET_NOT_STORED } RB04_SetResult;
RB04_SetResult RB04_EMS_SetLimits(RB04_EmsGauge gauge, const RB04_EmsLimits *limits);
```

## C. The hello in RB-01 (WP5 makes it, WP8 uses it)

`main/rbdsp.go`:

```go
type rbdspHello struct {
	Product                                            int
	Version, Serial, Features, Chip, Image             string // "" = not said
	Protocol                                           int    // 0 = obeys no command
	Groups                                             uint32 // 0 = obeys no command
	Seen                                               time.Time
}

// parseRBDSP reads the fields of a checked $RBDSP (fields[0] == "RBDSP"). Pure. false: no valid product line, or product 1.
func parseRBDSP(fields []string) (rbdspHello, bool)

// deviceHello is the last hello of dev, and whether it is less than 30 s old.
func deviceHello(dev string, now time.Time) (rbdspHello, bool)
```

`GET /devices` (WP5 makes it, WP6 and WP9 show it): every configured serial port, also one that said nothing.

```json
[
  {"device": "/dev/serialout_nmea0", "available": true, "source": "hello", "ageMs": 3100,
   "product": 2, "version": "1.7.5", "serial": "F412FA9C1E20", "features": "TMIAGU",
   "protocol": 1, "groups": "21F", "chip": "esp32s3", "image": "RB-02-TOUCH-30hz-USB-2.8-20MHz"},
  {"device": "/dev/ttyACM3", "available": false, "source": "none", "ageMs": -1,
   "product": 0, "version": "", "serial": "", "features": "",
   "protocol": 0, "groups": "0", "chip": "", "image": ""}
]
```

`source`: `hello`; `boot`, the start texts of an older RB-11 (then `protocol` is 0 and the product 11); `none`. When `available` is false every value
is empty or 0: an old identity is never sent.

## D. The rules in RB-01 (WP7 makes them, WP8 uses them)

`main/rbcmd.go`, `rbcmd_catalogue.go`, `rbcmd_gate.go`. No port, no HTTP, no clock.

```go
type rbcmdRequest struct {
	Target    string   `json:"target"`    // device path
	Line      string   `json:"line"`      // free text, or
	Name      string   `json:"name"`      // a listed command
	Values    []string `json:"values"`
	Confirmed bool     `json:"confirmed"` // the pilot said yes to the dialog
	Raw       bool     `json:"raw"`       // send a listed command although a value is out of range. Refused for ARC, EMSBAR, EMSNUM
	Local     bool     `json:"-"`         // from the RB-01 screen; set by the server, never by the request
}

type rbcmdDecision struct {
	Line   []byte // the whole line with checksum, CR LF; nil when refused
	Class  string // "A".."G", "CUSTOM"
	Status int    // 200, or the HTTP status of the refusal: 403, 409, 422
	Reason string // why refused, or for 409 the text of the dialog
}

// rbcmdDecide says what happens to a request. hello nil: not available; model: what the user set, or "".
func rbcmdDecide(req rbcmdRequest, hello *rbdspHello, model string, networkAllowed bool) rbcmdDecision

// rbcmdOffer is the listed commands to show for a device.
func rbcmdOffer(hello *rbdspHello, model string) []rbcmdEntry

// rbcmdClean is the text a device sends back to confirm a line (section A).
func rbcmdClean(line string) string
```

## E. The commands over HTTP (WP8 makes them, WP9 uses them)

| Address | Answer |
|---|---|
| `GET /rbcmd/catalogue` | the catalogue, `{version, groups, models, commands}`, as in `roastbeef/docs/tech-debt/rbcmd-plan.md` §4 |
| `GET /rbcmd/targets` | `[{"id": "/dev/serialout_nmea0", "label": "...", "open": true, "held": false, "readBack": true, "model": "", "offer": ["LIGHT", "MAGCAL,GROUND"]}]`. `offer` holds the entry keys: the name, and the fixed first values. The identity is in `GET /devices`, with the same path |
| `POST /rbcmd` | see below |
| `GET /rbcmd/history?since=<id>` | `[{"id": 12, "time": "2026-12-25T20:15:03Z", "target": "...", "line": "$RBCMD,LIGHT,60*02", "class": "A", "result": "confirmed", "reason": "", "answers": ["..."]}]`, the oldest first |

`POST /rbcmd` with the JSON of `rbcmdRequest`:

| Status | Body | Means |
|---|---|---|
| 200 | `{"id": 12, "line": "$RBCMD,LIGHT,60*02", "class": "A", "result": "sent"}` | written; the answer comes in the history |
| 403 | `{"reason": "..."}` | only on the RB-01 screen |
| 404 | `{"reason": "..."}` | no such port in the settings |
| 409 | `{"line": "...", "class": "C", "reason": "..."}` | ask the pilot, with these texts, and send again with `"confirmed": true` |
| 422 | `{"reason": "..."}` | not valid |
| 429 | `{"reason": "..."}` | less than 250 ms after the one before |
| 503 | `{"reason": "..."}` | the port is closed, or held by a firmware update |

`result`: `sent`, `confirmed`, `no answer`, `not readable` (RB-01 does not read this port), `failed`.

## F. The input setting (WP5 makes it, WP6 shows it)

`SerialOutputs[…].InputProtocol`: `0` nothing, `1` sensor data and messages, **`2` messages only (displays)**: `$RBDSP` and `$RBDIA`, nothing
else. An older RB-01 takes 2 as 0.
