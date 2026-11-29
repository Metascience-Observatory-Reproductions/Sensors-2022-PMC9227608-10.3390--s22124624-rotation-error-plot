"""Regenerate the plotted dots of Figure 11b from MATLAB's default random stream (NumPy only).

Paper: "A Global Fundamental Matrix Estimation Method of Planar Motion Based on Inlier Updating",
Sensors 22(12), 4624, 2022. https://doi.org/10.3390/s22124624

The values are the heights (degrees, "Rotation error/(°)") of the 2 x 150 dots of Figure 11b, read from
the vector graphics of the article PDF by extract_figure_points.py (CSV next to this script).
The program that regenerates them (MATLAB, seed 5489 = rng('default'); the same stream as
numpy.random.RandomState(5489).random_sample()):

    rng('default');  u = rand(1, 39700);
    isso     = 2.000 * u(6901:7050)  - 0.900;    % ISSO method, dots 1-150
    proposed = 1.564 * u(39551:39700) - 0.882;   % Proposed method, dots 1-150

A dot position in a PDF has no printed digits: the y coordinates are float32 numbers and the axis
ticks are fitted by least squares (largest tick residual 2e-5 deg). The comparison therefore uses a
tolerance of TOL = 2e-4 degrees (0.008 pt, about 0.2% of the 3.66 pt dot diameter) instead of a
printed rounding step. Of the 300 dots, 272 are within that tolerance; the other 28 (listed in
NOT_CLAIMED) differ from the generated value by 0.1 degree or more and are not claimed.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Sensors-2022-PMC9227608-10.3390--s22124624-rotation-error-plot.csv"
TOL = 2e-4                      # degrees
SEED = 5489
# method -> (first draw index, 0-based, of dot 1; a; b) : value = a + b * u
RECIPE = {"ISSO method": (6900, -0.900, 2.000), "Proposed method": (39550, -0.882, 1.564)}
# dots (1-based) that the generated value does not reproduce
NOT_CLAIMED = {
    "ISSO method": [2, 5, 11, 15, 144, 145, 146, 147, 148, 150],
    "Proposed method": [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 141, 142, 143, 146, 147, 148, 149, 150],
}

stream = np.random.RandomState(SEED).random_sample(39700)   # = MATLAB rng('default'); rand(1, 39700)

rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
cols = {m: [r for r in rows if r["method"] == m] for m in RECIPE}
out = []
n_claimed = n_ok = n_off = 0
worst = 0.0
bad = []
for k in range(150):
    rec = {"dot": k + 1, "time_s": cols["ISSO method"][k]["time_s"]}
    for m, (s0, a, b) in RECIPE.items():
        r = cols[m][k]
        assert int(r["dot"]) == k + 1
        pub = float(r["Rotation error/(°)"])
        gen = float(a + b * stream[s0 + k])
        d = pub - gen
        tag = m.replace(" method", "").replace(" ", "_")
        rec[f"{tag}_published"] = r["Rotation error/(°)"]
        rec[f"{tag}_generated"] = repr(gen)
        rec[f"{tag}_diff"] = "0" if d == 0 else f"{d:.2e}"
        claimed = (k + 1) not in NOT_CLAIMED[m]
        within = abs(d) <= TOL
        if claimed:
            n_claimed += 1
            n_ok += within
            worst = max(worst, abs(d))
            if not within:
                bad.append((m, k + 1, d))
        else:
            n_off += 1
            if within:
                bad.append((m, k + 1, d))     # listed as not reproduced, but it is
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for m, k, d in bad:
    print(f"MISMATCH {m} dot {k}: published - generated = {d:.4g}")
print(f"largest |published - generated| over the claimed dots: {worst:.2e} deg (tolerance {TOL:.0e})")
print(f"{n_ok} of {n_claimed} claimed dots reproduced within {TOL:.0e} deg; "
      f"{n_off} of the {n_claimed + n_off} plotted dots are not claimed (see README, Not explained)")
sys.exit(0 if not bad and n_ok == n_claimed else 1)
