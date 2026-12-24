# RBP-006: See interference live in a browser

State: in progress · Repository: `rb-emc-scanner` · Owner: xiaprojects

## Problem
RBP-004 answers after minutes of scans. A builder who switches a charger on, or moves along a cable,
wants to see at once what happens, on the laptop or on a phone in the cockpit.

## Requirements
- RBP-006-10: It shall show the level of one selected aircraft band, together with a reference taken
  with everything off, and update it at least every 2 seconds.
- RBP-006-20: It shall show an increase only against a reference made with the same receiver, gain
  and band.
- RBP-006-30: It shall remove the values within 3 seconds when data stops, and shall show lost or
  overloaded data as not available.
- RBP-006-40: It shall lead through the procedure of RBP-004 and write the same scan files and the
  same report as the command line.
- RBP-006-50: It shall state that levels are relative and that only one band is being received,
  and never show a field strength or a pass.
- RBP-006-60: It shall work without internet, be reachable from the local IP network, and refuse other
  computers without the code of the session.
- RBP-006-70: It shall free the receiver when it ends, when it fails, and when no page has been open
  for 30 seconds, except that a scan in progress is completed.

## Impact
| Impact | Answer |
|---|---|
| Safety | For use on the ground. A quiet graph can be read as "no interference": the page says that it is not |
| Pilot | None in flight |
| Shared data | None. Scan and report formats do not change |
| Privacy and security | New: a page on the local network that can start a scan. It only receives. Access with a code, sent without encryption. No aircraft circuit can be reached |
| Manuals | The builder tutorial of `rb-emc-scanner`, later the page in `rb-manuals` |
| Certification records | None: it is not compliance evidence |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-006-10 | test | a fake `rtl_power` that streams; the rate of a real receiver is a bench check |
| RBP-006-20 | test | another gain, another band |
| RBP-006-30 | test | lost samples, silence, unplugged, overload |
| RBP-006-40 | test | files and report against the command line |
| RBP-006-50 | test | words of the page |
| RBP-006-60 | test | requests with and without the code, foreign pages |
| RBP-006-70 | test | end, error, no page open |

## Already there
`scan.py`, `compare.py` and `guide.py` of `rb-emc-scanner`. The web server pattern of `rb-llm`.
Design: `rb-emc-scanner/docs/plan-web.md`.

## Accepted when
Built: all tests pass. Bench: with a real receiver, the 20 MHz of GPS updates for ten minutes without a
gap, and a known noisy supply appears when it is switched on.

## Not included
Listening to the signal: RBP-007. A page inside RB-01: the RB-01 must be off for the reference.
