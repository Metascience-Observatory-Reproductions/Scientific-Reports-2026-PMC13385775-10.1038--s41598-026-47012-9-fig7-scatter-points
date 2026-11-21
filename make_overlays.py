"""Overlay the generated values on Fig. 7 (page 14) of the article PDF.

Left: the figure as published. Right: the same figure with
  - a red ring around every plotted point that replay.py reproduces (API on x, CD-RISC on y),
  - a black + at the generated value (both coordinates are generated: x = mean + sd * z1,
    y = mean + sd * (0.68 * z1 + sqrt(1 - 0.68^2) * z2) of MATLAB's rng(42); randn),
  - a grey ring around every extracted point that is not reproduced (the pale-filled STD square),
  - a dashed grey + for each of the two generated STD points that the figure does not draw,
  - each reproduced group labelled with its stream positions and constants.
Writes overlays/figure_7_overlay.png and overlays/figure_7_zoom_per.png (close-up of the PER group).
Needs PyMuPDF, NumPy and matplotlib. Run replay.py first: it writes compare.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import replay  # noqa: E402  (only for the two generated points the figure does not draw)

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41598-026-47012-9.pdf"
OUT = HERE / "overlays"
ZOOM = 6          # render scale (pixels per pt)
PAGE = 14
CROP = fitz.Rect(92, 45, 520, 436)       # the whole figure: both marginal plots, axes, legend, statistics box
RED = "#d62728"

LABELS = {
    "PER": "PER: draws 0-39\nAPI 21.4 + 3.8 z1\nCD-RISC 18.6 + 2.5 (0.68 z1 + 0.733 z2)",
    "STD": "STD: draws 40-77\nAPI 12.0 + 4.5 z1\nCD-RISC 8.3 + 2.1 (0.68 z1 + 0.733 z2)",
}


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def calibration():
    """value -> pt for both axes, from the tick marks (axes.csv)."""
    ax = list(csv.DictReader(open(HERE / "axes.csv")))
    out = {}
    for name in ("x", "y"):
        t = [(float(r["tick_pt"]), float(r["tick_label"])) for r in ax if r["axis"] == name]
        out[name] = np.polyfit([v for _, v in t], [p for p, _ in t], 1)        # pt = a * value + b
    return out


def main():
    OUT.mkdir(exist_ok=True)
    cal = calibration()
    to_x = lambda v: cal["x"][0] * np.asarray(v) + cal["x"][1]
    to_y = lambda v: cal["y"][0] * np.asarray(v) + cal["y"][1]
    comp = list(csv.DictReader(open(HERE / "compare.csv")))
    pts = {g: [r for r in comp if r["group"] == g] for g in ("PER", "STD")}
    TOL = replay.TOL
    ok = lambda r: (r["API % improvement_diff"] != "" and abs(float(r["API % improvement_diff"])) <= TOL
                    and abs(float(r["CD-RISC % improvement_diff"])) <= TOL)
    n_ok = sum(ok(r) for r in comp)
    worst = max(max(abs(float(r["API % improvement_diff"])), abs(float(r["CD-RISC % improvement_diff"])))
                for r in comp if ok(r))
    # published point of every comp row, in pt (from the PDF), and the generated one
    pub = lambda rs: (np.array([float(r["x_pt"]) for r in rs]), np.array([float(r["y_pt"]) for r in rs]))
    genp = lambda rs: (to_x([float(r["API % improvement_generated"]) for r in rs]),
                       to_y([float(r["CD-RISC % improvement_generated"]) for r in rs]))
    good = [r for r in comp if ok(r)]
    bad = [r for r in comp if not ok(r)]
    # generated STD points that the figure does not draw
    gen = replay.generate()
    drawn = set(replay.GROUPS["STD"][6])
    nd = [(gen["STD"][0][i], gen["STD"][1][i]) for i in range(19) if i not in drawn]
    nd_x, nd_y = to_x([p[0] for p in nd]), to_y([p[1] for p in nd])

    page = fitz.open(PDF)[PAGE - 1]
    img = render(page, CROP)
    ext = [CROP.x0, CROP.x1, CROP.y1, CROP.y0]
    w_in = 7.5 * CROP.width / max(CROP.width, CROP.height) + 0.5
    h_in = 7.5 * CROP.height / max(CROP.width, CROP.height) + 0.9
    fig_, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(CROP.x0, CROP.x1)
        ax.set_ylim(CROP.y1, CROP.y0)
        ax.axis("off")
    axes[0].set_title("Figure 7 as published", fontsize=11)
    axes[1].set_title(f"Figure 7: {n_ok} of {len(comp)} plotted points reproduced by MATLAB rng(42); randn()", fontsize=11)
    ax = axes[1]
    if bad:
        ax.scatter(*pub(bad), s=60, facecolors="none", edgecolors="0.55", linewidths=0.7)
    ax.scatter(*pub(good), s=62, facecolors="none", edgecolors=RED, linewidths=1.0)
    ax.scatter(*genp(good), s=20, marker="+", color="black", linewidths=0.8)
    ax.scatter(nd_x, nd_y, s=110, marker="+", color="0.45", linewidths=1.0)
    for g, (lx, ly, ha) in {"PER": (131, 178, "left"), "STD": (402, 252, "right")}.items():
        ax.annotate(LABELS[g], (lx, ly), ha=ha, va="top", fontsize=5.2, color=RED,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=RED, lw=0.4, alpha=0.92))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published point, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published point, not reproduced"),
        Line2D([], [], ls="", marker="+", color="0.45", label="generated, not drawn in the figure"),
    ]
    fig_.legend(handles=handles, loc="lower center", ncol=4, fontsize=8, frameon=False)
    fig_.text(0.5, 0.045, f"largest |published - generated| in this figure: {worst:.5f} percentage points (x and y)",
              ha="center", fontsize=7.5, color="0.3")
    fig_.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig_.savefig(OUT / "figure_7_overlay.png")
    plt.close(fig_)

    # close-up of the PER group, to show that the crosses sit on the dots
    px, py = pub(pts["PER"])
    zc = fitz.Rect(px.min() - 10, py.min() - 10, px.max() + 10, py.max() + 10)
    fz, axz = plt.subplots(figsize=(5, 5 * zc.height / zc.width + 0.6), dpi=220)
    axz.imshow(render(page, zc), extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    axz.scatter(px, py, s=170, facecolors="none", edgecolors=RED, linewidths=0.9)
    axz.scatter(*genp(pts["PER"]), s=90, marker="+", color="black", linewidths=0.9)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title("Figure 7, PER group (close-up): red ring = published point, black + = generated\n"
                  "API 21.4 + 3.8 z1, CD-RISC 18.6 + 2.5 (0.68 z1 + 0.733 z2), draws 0-39", fontsize=7)
    fz.tight_layout()
    fz.savefig(OUT / "figure_7_zoom_per.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
