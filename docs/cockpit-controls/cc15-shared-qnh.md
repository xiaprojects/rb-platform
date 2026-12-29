# CC15: one QNH for all displays, and a knob for it

[All packages](README.md) · Repository `roastbeef` and `rb-esp` · Requirements to be written: a requirement of its own · Tags to be reserved · Priority P2 · Size L · Safety impact: yes · Needs: CC3, CC7, CC8, and **a decision of the owner**

## Goal
The QNH can be set from a knob or an RB-12, and every display has the same one.

## Where
First a requirement. Then `main/` (the value and its rules), `web/RB-01/services/servicesituation.js`, `$RBSTA,BARO`, `BAROSET`, `BAROAUTO`, and a screen on the RB-12.

## Facts
- **Today each browser has its own QNH**: `situationByPilot.QNH` in `servicesituation.js`. It starts at 1013.25 and automatic. The bridge key `qnh` is what the last display wrote, and no display reads it.
- So two displays can show two altitudes. A knob that sets "the QNH" has nothing to set. RB-01 must own the value first, as it does with the altitude bug.
- To decide: who wins when two displays start; what a restart does; whether automatic is for all; whether the QNH of the RB-02 follows (RBP-008 excludes commands that RB-01 sends by itself).
- The altitude on the screen depends on it: this is the package with the highest safety impact here.

## Tests that must exist
- [ ] to be written with the requirement

## Documents
`docs/settings-reference.md`, `docs/http-api.md`, `docs/certification/fha.md`.

## Not included
Changing how the altitude is computed.
