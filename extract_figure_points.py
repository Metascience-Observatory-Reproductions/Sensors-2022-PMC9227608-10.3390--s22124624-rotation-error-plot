"""Read the plotted dots of Figure 11b (page 15) out of the article PDF and convert them to degrees.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--s22124624.pdf (open access, not redistributed with this repository).
Writes:

  axes.csv                                   the tick marks used for the axis calibration
  Sensors-2022-PMC9227608-...-rotation-error-plot.csv
                                             one row per plotted dot: method, dot number, time (s),
                                             PDF x and y (pt) and the value read off the y axis (deg)

How it works: Figure 11b is a MATLAB-style stem plot. Each dot is a filled circle (four Bezier
curves, 3.66 pt wide); the PDF stores the circle's start point at the centre height, so the dot's
y coordinate is that point's y (float32). Dots are kept in drawing order, per colour: green
("Proposed method"), purple ("ISSO method"). Each colour has 151 circles: 150 data dots at
x = 0, 0.2, ..., 29.8 s (30 s at 0.2 s steps) and, drawn last, the circle of the legend entry (the
one circle whose time is off that grid, x about 21.4 s). The legend circles are not exported.
The tick labels of the figure are glyph outlines, not text, so the labels -2, -1, 0, 1, 2 (bottom to
top) and 0, 5, ..., 30 (left to right) are read from the picture; the tick marks themselves are the
short rectangles at the left and bottom edge of the plot frame. value = a + b * y_pt is fitted by
least squares to the five y ticks (the largest tick residual is printed).

Run:  python extract_figure_points.py
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s22124624.pdf"
OUT = HERE / "Sensors-2022-PMC9227608-10.3390--s22124624-rotation-error-plot.csv"
AXES = HERE / "axes.csv"
PAGE = 15
PANEL = (300.0, 90.0, 540.0, 260.0)            # x0, y0, x1, y1 of Figure 11b on the page, pt
Y_LABELS = [-2, -1, 0, 1, 2]                   # bottom to top, read from the figure
X_LABELS = [0, 5, 10, 15, 20, 25, 30]
SERIES = {(0.19, 0.5, 0.08): "Proposed method", (0.34, 0.12, 0.52): "ISSO method"}


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    x0p, y0p, x1p, y1p = PANEL
    ytick, xtick, dots = [], [], []
    for d in page.get_cdrawings(extended=True):
        if d.get("type") in ("clip", "group"):
            continue
        x0, y0, x1, y1 = d["rect"]
        if not (x0p < x0 and x1 < x1p and y0p < y0 and y1 < y1p + 5):
            continue
        ops = tuple(it[0] for it in d["items"])
        if d["type"] == "f" and ops == ("re",) and abs((x1 - x0) - 2.128) < 0.01 and abs(x0 - 323.535) < 0.01:
            ytick.append((y0 + y1) / 2)                      # left tick marks
        elif d["type"] == "f" and ops == ("re",) and abs((y1 - y0) - 2.15) < 0.01 and y0 > 250:
            xtick.append((x0 + x1) / 2)                      # bottom tick marks
        elif d["type"] == "f" and ops == ("c",) * 4 and x1 - x0 > 3.5:
            colour = tuple(round(float(v), 2) for v in d["fill"])
            if colour in SERIES:
                dots.append((SERIES[colour], (x0 + x1) / 2, float(d["items"][0][1][1])))
    ytick, xtick = sorted(ytick, reverse=True), sorted(xtick)
    assert len(ytick) == 5 and len(xtick) == 7, (len(ytick), len(xtick))
    by, ay = np.polyfit(ytick, Y_LABELS, 1)
    bx, ax = np.polyfit(xtick, X_LABELS, 1)
    print(f"y axis: value = {ay:.6f} + {by:.7f} * y_pt, largest tick residual "
          f"{np.abs(ay + by * np.array(ytick) - Y_LABELS).max():.5f} deg")
    print(f"x axis: time = {ax:.6f} + {bx:.7f} * x_pt, largest tick residual "
          f"{np.abs(ax + bx * np.array(xtick) - X_LABELS).max():.5f} s")
    rows, axes = [], []
    for k, (yy, lab) in enumerate(zip(ytick, Y_LABELS)):
        axes.append({"axis": "y", "tick_pt": f"{yy:.4f}", "tick_label": lab})
    for xx, lab in zip(xtick, X_LABELS):
        axes.append({"axis": "x", "tick_pt": f"{xx:.4f}", "tick_label": lab})
    for name in ("Proposed method", "ISSO method"):
        ds = [d for d in dots if d[0] == name]
        grid = [d for d in ds if abs(ax + bx * d[1] - 0.2 * round((ax + bx * d[1]) / 0.2)) < 0.005]
        legend = [d for d in ds if d not in grid]
        assert len(legend) == 1 and ds[-1] is legend[0] and len(grid) == 150, (name, len(ds), len(grid))
        print(f"{name}: legend circle at time {ax + bx * legend[0][1]:.2f} s, not exported")
        ds = grid
        for i, (_, x, y) in enumerate(ds, 1):
            rows.append({"method": name, "dot": i, "time_s": f"{ax + bx * x:.4f}", "x_pt": f"{x:.4f}",
                         "y_pt": repr(y), "Rotation error/(°)": f"{ay + by * y:.6f}"})
        print(f"{name}: {len(ds)} dots")
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes[0]))
        w.writeheader()
        w.writerows(axes)
    print(f"wrote {OUT.name} ({len(rows)} dots) and {AXES.name}")


if __name__ == "__main__":
    main()
