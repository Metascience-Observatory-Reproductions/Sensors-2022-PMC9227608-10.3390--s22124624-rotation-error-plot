"""Overlay the generated values on Figure 11b of the article PDF.

Left: the figure as published. Right: the same crop with
  - a red ring around every dot that replay.py reproduces,
  - a black + at each generated value (at the dot's own x position, and at the height of the
    generated value on the y axis),
  - a grey ring around every dot that is not reproduced,
  - a label on each reproduced series with its stream positions and constants.

Writes overlays/figure_11_overlay.png. Needs PyMuPDF, NumPy and matplotlib; run replay.py first
(it writes compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s22124624.pdf"
DOTS = HERE / "Sensors-2022-PMC9227608-10.3390--s22124624-rotation-error-plot.csv"
OUT = HERE / "overlays"
ZOOM = 6                  # pixels per pt
TOL = 2e-4                # degrees, as in replay.py
PAGE = 15
CLIP = fitz.Rect(298, 92, 540, 296)     # Figure 11b with its axes, labels and legend
TAG = {"ISSO method": "ISSO", "Proposed method": "Proposed"}
LABEL = {"ISSO method": "ISSO: draws 6900-7049\n2.000 u - 0.900",
         "Proposed method": "Proposed: draws 39550-39699\n1.564 u - 0.882"}
LABEL_X = {"ISSO method": 0.03, "Proposed method": 0.33}     # fraction of the plot width


def main():
    OUT.mkdir(exist_ok=True)
    comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    dots = list(csv.DictReader(open(DOTS, encoding="utf-8")))
    ticks = [(float(r["tick_pt"]), float(r["tick_label"])) for r in csv.DictReader(open(HERE / "axes.csv"))
             if r["axis"] == "y"]
    slope, icpt = np.polyfit([t[1] for t in ticks], [t[0] for t in ticks], 1)   # y_pt = icpt + slope * degrees
    rows = []
    for m, tag in TAG.items():
        for r, c in zip([d for d in dots if d["method"] == m], comp):
            gen, diff = float(c[f"{tag}_generated"]), float(c[f"{tag}_published"]) - float(c[f"{tag}_generated"])
            rows.append({"m": m, "x": float(r["x_pt"]), "y": float(r["y_pt"]), "ok": abs(diff) <= TOL,
                         "y_gen": icpt + slope * gen, "diff": diff})
    page = fitz.open(PDF)[PAGE - 1]
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=CLIP)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    n_ok = sum(r["ok"] for r in rows)
    w_in = 7.0 * CLIP.width / CLIP.height + 0.3
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, 7.3), dpi=170)
    for ax in axes:
        ax.imshow(img, extent=[CLIP.x0, CLIP.x1, CLIP.y1, CLIP.y0], interpolation="lanczos")
        ax.set_xlim(CLIP.x0, CLIP.x1)
        ax.set_ylim(CLIP.y1, CLIP.y0)
        ax.axis("off")
    axes[0].set_title("Figure 11b as published", fontsize=10)
    axes[1].set_title(f"Figure 11b: {n_ok} of {len(rows)} dots reproduced by MATLAB rng('default'); rand", fontsize=10)
    ax = axes[1]
    xy = lambda sel, k="y": ([r["x"] for r in sel], [r[k] for r in sel])
    ax.scatter(*xy([r for r in rows if not r["ok"]]), s=70, facecolors="none", edgecolors="0.45", linewidths=0.8)
    ax.scatter(*xy([r for r in rows if r["ok"]]), s=70, facecolors="none", edgecolors="#ff2020", linewidths=0.8)
    ax.scatter(*xy([r for r in rows if r["ok"]], "y_gen"), s=9, marker="+", color="black", linewidths=0.5)
    xs = [r["x"] for r in rows]
    for m in TAG:
        ax.annotate(LABEL[m], (min(xs) + LABEL_X[m] * (max(xs) - min(xs)), icpt + slope * 1.75),
                    ha="left", va="center", fontsize=6, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#d62728", lw=0.4, alpha=0.95))
    handles = [Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
               Line2D([], [], ls="", marker="+", color="black", label="generated value"),
               Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", label="published dot, not reproduced")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    worst = max(abs(r["diff"]) for r in rows if r["ok"])
    fig.text(0.5, 0.045, f"largest |published - generated| among the reproduced dots: {worst:.1e} degrees",
             ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_11_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")), f"({n_ok} of {len(rows)} dots reproduced)")


if __name__ == "__main__":
    main()
