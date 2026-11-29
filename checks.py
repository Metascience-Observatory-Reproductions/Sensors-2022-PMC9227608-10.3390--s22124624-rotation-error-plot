"""Consistency checks on the Figure 11b dots that need no random-number generator.

Reads the dots (CSV written by extract_figure_points.py), axes.csv and compare.csv (written by
replay.py; run that first). Prints numbered observations.

Run:  python checks.py
"""

import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
dots = list(csv.DictReader(open(HERE / "Sensors-2022-PMC9227608-10.3390--s22124624-rotation-error-plot.csv", encoding="utf-8")))
axes = list(csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")))
cmp_ = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
TOL = 2e-4
SERIES = {"ISSO method": "ISSO", "Proposed method": "Proposed"}
PAPER_MEAN = {"ISSO method": 0.517, "Proposed method": 0.362}      # Section 5, text about Figure 11b

pub = {m: np.array([float(r["Rotation error/(°)"]) for r in dots if r["method"] == m]) for m in SERIES}
gen = {m: np.array([float(r[f"{t}_generated"]) for r in cmp_]) for m, t in SERIES.items()}
diff = {m: pub[m] - gen[m] for m in SERIES}
ok = {m: np.abs(diff[m]) <= TOL for m in SERIES}

print("1. Dots and axes (the legend circle of each colour, at about 21.4 s, is not a data dot and is not exported)")
for m in SERIES:
    print(f"   {m}: {len(pub[m])} dots, range {pub[m].min():.3f} to {pub[m].max():.3f} deg, "
          f"mean {pub[m].mean():+.4f}, mean |error| {np.abs(pub[m]).mean():.4f}")
yt = np.array([float(r["tick_pt"]) for r in axes if r["axis"] == "y"])
yl = np.array([float(r["tick_label"]) for r in axes if r["axis"] == "y"])
b, a = np.polyfit(yt, yl, 1)
print(f"   y axis: {1 / abs(b):.4f} pt per degree, largest tick residual {np.abs(a + b * yt - yl).max():.1e} deg")
t = np.array([float(r["time_s"]) for r in dots if r["method"] == "ISSO method"])
print(f"   time axis: dots at {t.min():.1f} to {t.max():.1f} s, largest deviation from 0.2 s steps "
      f"{np.abs(t - 0.2 * np.arange(150)).max():.1e} s")

print("2. Reproduction by position (published - generated, degrees)")
for m in SERIES:
    d = np.abs(diff[m])
    print(f"   {m}: {int(ok[m].sum())} of 150 dots within {TOL:g}; largest of those {d[ok[m]].max():.2e}; "
          f"smallest of the other {int((~ok[m]).sum())}: {d[~ok[m]].min():.3f}")
    first = np.where(ok[m])[0]
    runs, s = [], first[0]
    for p, q in zip(first, first[1:]):
        if q != p + 1:
            runs.append((int(s) + 1, int(p) + 1)); s = q
    runs.append((int(s) + 1, int(first[-1]) + 1))
    print(f"   {m}: reproduced dot runs (1-based) {runs}")

print("3. The dots that are not reproduced")
for m in SERIES:
    idx = np.where(~ok[m])[0]
    d = diff[m][idx]
    tenths = np.abs(d * 10 - np.round(d * 10)) < 0.005
    print(f"   {m}: dots {[int(i) + 1 for i in idx]}")
    print(f"      differences in tenths of a degree: {[round(float(x), 2) for x in d * 10]}")
    print(f"      {int(tenths.sum())} of {len(idx)} are within 0.0005 deg of a whole multiple of 0.1 deg")
    inside = (pub[m][idx] >= (gen[m].min() - 1e-9)) & (pub[m][idx] <= gen[m].max() + 1e-9)
    print(f"      {int((~inside).sum())} of them lie outside the range of the generated values "
          f"[{gen[m].min():.3f}, {gen[m].max():.3f}]")

print("4. How likely is a chance match? (rough, for a uniform value spread over the width of the map)")
for m, width in (("ISSO method", 2.000), ("Proposed method", 1.564)):
    p = 2 * TOL / width
    n = int(ok[m].sum())
    print(f"   {m}: one dot lands within {TOL:g} of a given generated value with probability about {p:.1e}; "
          f"{n} dots at their own positions: about 10^{n * math.log10(p):.0f}")

print("5. The paper's averages (Section 5: 0.517 deg ISSO, 0.362 deg proposed) against the plotted dots")
for m in SERIES:
    v = np.abs(pub[m])
    print(f"   {m}: mean |error| of the 150 dots {v.mean():.4f}; RMS {math.sqrt((pub[m] ** 2).mean()):.4f}; "
          f"mean of the signed values {pub[m].mean():+.4f}; paper {PAPER_MEAN[m]}")
    g = np.abs(gen[m])
    print(f"      mean |generated value| over the same 150 positions {g.mean():.4f}")

print("6. Relation between the two series")
print(f"   correlation of the 150 ISSO and 150 Proposed values: {np.corrcoef(pub['ISSO method'], pub['Proposed method'])[0, 1]:+.3f}")
print(f"   dots where both series are reproduced: {int((ok['ISSO method'] & ok['Proposed method']).sum())} of 150")
