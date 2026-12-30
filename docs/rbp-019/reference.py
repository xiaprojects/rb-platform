#!/usr/bin/env python3
"""The collision check of RBP-019, as a reference to test other languages against. It is not used in the aircraft.

    reference.py            writes the cases with their results, cases.csv
    reference.py --check    fails if cases.csv is not what this file calculates
"""
import csv
import io
import math
import pathlib
import sys

RED_NM, RED_FT = 0.5, 400.0
AMBER_NM, AMBER_FT = 1.0, 850.0
# Seconds before the limits, (amber, red). FLARM: levels 1 and 2 of its data port document. TCAS: tau of table 2 of the FAA booklet,
# up to an altitude in ft; below 1000 ft TCAS gives no order, here red stays at 15 s.
FLARM = (20, 15)
TCAS = ((1000, 20, 15), (2350, 25, 15), (5000, 30, 20), (10000, 40, 25), (20000, 45, 30), (math.inf, 48, 35))
NOT_CHECKED, NONE, AMBER, RED = 0, 1, 2, 3


def timing(setting, altitude_ft, own_amber=60, own_red=30):
    """(amber, red) in seconds for the setting, None when switched off."""
    if setting == "flarm":
        return FLARM
    if setting == "tcas":
        return next((amber, red) for below, amber, red in TCAS if altitude_ft < below)
    return (own_amber, min(own_red, own_amber)) if setting == "own" else None


def horizontal(east, north, ve, vn, radius):
    """(from, to) in seconds while the target is inside the circle, None if never. Positions in NM, speeds in NM/s."""
    a = ve * ve + vn * vn
    b = east * ve + north * vn
    c = east * east + north * north - radius * radius
    if a < (1 / 3600) ** 2:                      # less than 1 kt between them: the distance stays as it is
        return (-math.inf, math.inf) if c < 0 else None
    d = b * b - a * c
    if d <= 0:
        return None
    return ((-b - math.sqrt(d)) / a, (-b + math.sqrt(d)) / a)


def vertical(dz, w, height):
    """The same for the height. dz in ft, w in ft/s."""
    if abs(w) < 1 / 60:                          # less than 1 ft/min
        return (-math.inf, math.inf) if abs(dz) < height else None
    t = sorted(((-height - dz) / w, (height - dz) / w))
    return t[0], t[1]


def entry(h, v, seconds):
    """When both are true for the first time from now until the end, in seconds, None if never."""
    if h is None or v is None:
        return None
    start, end = max(0.0, h[0], v[0]), min(float(seconds), h[1], v[1])
    return start if start < end else None


def check(east, north, dz, own_trk, own_kt, own_fpm, trk, kt, fpm, amber_s, red_s):
    """(level, seconds until it enters or None). None for an unknown dz, trk, kt, fpm. The own values are known here."""
    always = (-math.inf, math.inf)
    if kt is None or (trk is None and kt > 0):   # where it goes is not known: only where it is now
        near = math.hypot(east, north) < AMBER_NM and (dz is None or abs(dz) < AMBER_FT)
        return (AMBER, 0.0) if near else (NOT_CHECKED, None)
    o, t = math.radians(own_trk), math.radians(trk or 0)
    ve = (kt * math.sin(t) - own_kt * math.sin(o)) / 3600
    vn = (kt * math.cos(t) - own_kt * math.cos(o)) / 3600
    if dz is None:                               # height not known: amber at most, and with the small circle
        s = entry(horizontal(east, north, ve, vn, RED_NM), always, amber_s)
        return (NONE, None) if s is None else (AMBER, s)
    w = ((fpm or 0) - (own_fpm or 0)) / 60
    for level, radius, height, seconds in ((RED, RED_NM, RED_FT, red_s), (AMBER, AMBER_NM, AMBER_FT, amber_s)):
        s = entry(horizontal(east, north, ve, vn, radius), vertical(dz, w, height), seconds)
        if s is not None:
            return level, s
    return NONE, None


FIELDS = "what,east_nm,north_nm,dz_ft,own_trk,own_kt,own_fpm,trk,kt,fpm,amber_s,red_s".split(",")
CASES = [
    ("head-on, same height", 0, 4, 0, 0, 120, 0, 180, 120, 0, 60, 60),
    ("head-on, not yet within the time", 0, 6, 0, 0, 120, 0, 180, 120, 0, 60, 60),
    ("the same with 2 minutes", 0, 6, 0, 0, 120, 0, 180, 120, 0, 120, 120),
    ("head-on, passes 0.7 NM to the right", 0.7, 3, 0, 0, 120, 0, 180, 120, 0, 60, 60),
    ("head-on, passes 1.2 NM to the right", 1.2, 3, 0, 0, 120, 0, 180, 120, 0, 60, 60),
    ("from the right, constant bearing", 1.5, 1.5, 0, 0, 120, 0, 270, 120, 0, 60, 60),
    ("from the right, passes behind", 1.5, 0, 0, 0, 120, 0, 270, 120, 0, 60, 60),
    ("overtaken from behind", 0, -1.5, 100, 0, 100, 0, 0, 180, 0, 60, 60),
    ("goes away, 2 NM ahead", 0, 2, 0, 0, 100, 0, 0, 160, 0, 60, 60),
    ("goes away, but still inside", 0, 0.3, 0, 0, 100, 0, 0, 160, 0, 60, 60),
    ("in formation, 0.3 NM", 0.3, 0, 0, 0, 100, 0, 0, 100, 0, 60, 60),
    ("in formation, 0.8 NM", 0.8, 0, 0, 0, 100, 0, 0, 100, 0, 60, 60),
    ("in formation, 1.5 NM", 1.5, 0, 0, 0, 100, 0, 0, 100, 0, 60, 60),
    ("head-on, 500 ft above, level", 0, 3, 500, 0, 120, 0, 180, 120, 0, 60, 60),
    ("head-on, 1000 ft above, level", 0, 3, 1000, 0, 120, 0, 180, 120, 0, 60, 60),
    ("head-on, 1000 ft above, descends at 1000 ft/min", 0, 3, 1000, 0, 120, 0, 180, 120, -1000, 60, 60),
    ("the same, and we climb at 500 ft/min", 0, 3, 1000, 0, 120, 500, 180, 120, -1000, 60, 60),
    ("300 ft above, climbs at 2000 ft/min", 0, 3, 300, 0, 120, 0, 180, 120, 2000, 60, 60),
    ("passes 0.98 NM to the side", 0.98, 3, 0, 0, 120, 0, 180, 120, 0, 60, 60),
    ("passes 1.02 NM to the side", 1.02, 3, 0, 0, 120, 0, 180, 120, 0, 60, 60),
    ("height not known, head-on", 0, 3, None, 0, 120, 0, 180, 120, 0, 60, 60),
    ("height not known, passes 0.7 NM to the right", 0.7, 3, None, 0, 120, 0, 180, 120, 0, 60, 60),
    ("climb rate not known, 300 ft above", 0, 3, 300, 0, 120, 0, 180, 120, None, 60, 60),
    ("track not known, 0.8 NM away", 0.8, 0, 0, 0, 120, 0, None, 120, 0, 60, 60),
    ("track not known, 3 NM away", 0, 3, 0, 0, 120, 0, None, 120, 0, 60, 60),
    ("speed not known, 3 NM away", 0, 3, 0, 0, 120, 0, 180, None, 0, 60, 60),
    ("a balloon ahead: 0 kt, no track", 0, 1.5, 0, 0, 120, 0, None, 0, 0, 60, 60),
    ("tracks 350 and 010, across north", 0.8, 0, 0, 10, 120, 0, 350, 120, 0, 120, 120),
    ("head-on, FLARM times, 24 s before red", 0, 2.1, 0, 0, 120, 0, 180, 120, 0, 20, 15),
    ("head-on, FLARM times, 18 s before red", 0, 1.7, 0, 0, 120, 0, 180, 120, 0, 20, 15),
    ("head-on, FLARM times, 12 s before red", 0, 1.3, 0, 0, 120, 0, 180, 120, 0, 20, 15),
    ("head-on, TCAS times at 3000 ft, 24 s before red", 0, 2.1, 0, 0, 120, 0, 180, 120, 0, 30, 20),
    ("head-on, TCAS times at 3000 ft, 18 s before red", 0, 1.7, 0, 0, 120, 0, 180, 120, 0, 30, 20),
    ("head-on, TCAS times at 3000 ft, 39 s before red", 0, 3.1, 0, 0, 120, 0, 180, 120, 0, 30, 20),
    ("height not known, FLARM times, 18 s before", 0, 1.7, None, 0, 120, 0, 180, 120, 0, 20, 15),
]


def table():
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(FIELDS + ["level", "enters_s"])
    for case in CASES:
        level, s = check(*case[1:])
        w.writerow(["" if v is None else v for v in case] + [level, "" if s is None else "%.1f" % s])
    return out.getvalue()


if __name__ == "__main__":
    file = pathlib.Path(__file__).with_name("cases.csv")
    if "--check" in sys.argv:
        sys.exit(0 if file.read_text() == table() else "cases.csv is not what reference.py calculates")
    file.write_text(table())
