# RBP-004: Find interference from your own avionics

State: built · Repository: `rb-emc-scanner` · Owner: xiaprojects

## Problem
A switching supply, a display cable or a computer can cover the GPS, the radio, the VOR or the
traffic receiver. Builders have no simple way to find which device does it. Many already own an
RTL-SDR.

## Requirements
- RBP-004-10: It shall scan the receiver's usable range up to 1 GHz, plus the 1090 MHz and GPS L1
  bands when the receiver reaches them, and state any range it could not scan.
- RBP-004-20: It shall compare a scan with the avionics off against scans with each device on, and
  report what each device added.
- RBP-004-30: It shall rank the findings by the aircraft bands they fall in.
- RBP-004-40: It shall report levels as relative, never as a pass against a standard.
- RBP-004-50: It shall refuse a comparison made with different gain, receiver or antenna.
- RBP-004-60: It shall only receive, work offline, and free the receiver when it ends.

## Impact
| Impact | Answer |
|---|---|
| Safety | For use on the ground. An empty report can be read as "no interference": the report must state what was not scanned and that it proves no compliance |
| Pilot | None in flight; a report for the builder |
| Shared data | None. It takes the receiver from `rb-vor` or `rb-sdr-radio` while it runs |
| Privacy and security | Receives only. Scans stay on the device |
| Manuals | A new page for builders, after the first aircraft trial |
| Certification records | None: it is not compliance evidence |

## Verification
| Requirement | Method | How, or why not automated |
|---|---|---|
| RBP-004-10 | test | fake receiver with a limited range |
| RBP-004-20 | test | synthetic scans with known additions |
| RBP-004-30 | test | known findings in known bands |
| RBP-004-40 | test | words of the report |
| RBP-004-50 | test | mismatched scan files |
| RBP-004-60 | test | no network, receiver freed after an error |

## Already there
The plan, in `rb-emc-scanner/docs/plan.md`. RTL-SDR handling in `rb-sdr-radio` and `rb-vor`. General scanners exist (RTLSDR-Scanner, EMI_mapper);
none found does the off/on comparison per device for aircraft bands.

## Accepted when
With a known noisy device, the report names it and the band. With nothing changed between two
scans, the report is empty.
