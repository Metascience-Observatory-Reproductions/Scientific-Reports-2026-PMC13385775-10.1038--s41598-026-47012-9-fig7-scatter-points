"""Read the plotted points of Fig. 7 (page 14 of the article PDF) and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.1038--s41598-026-47012-9.pdf (open access, not redistributed with this repository).
Writes the two CSV files that the other scripts read:

  axes.csv     the tick marks used for the calibration (PDF coordinate in pt, tick label)
  <name>.csv   one row per plotted point: group, point number, drawing order, PDF x and y (pt)
               and the values read off the axes (API improvement in %, CD-RISC improvement in %)

How it works: every blue circle is a white-filled circle (four Bezier curves) under a blue ring
(eight curves); every orange square is a rectangle with an orange outline (white fill; one square has a pale orange fill). A point's
centre is the centre of its bounding box. The axes are calibrated from the tick marks (the short
filled rectangles on the frame of the plot): value = a + b * coordinate, by least squares. The tick
labels (0 to 35 on x, 0 to 30 on y, every 5) are drawn as outlines, not as text, so they are
read off the picture (overlays/figure_7_overlay.png shows them). Points are kept in the order
in which the PDF draws them.

Run:  python extract_figure_points.py
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41598-026-47012-9.pdf"
OUT = HERE / "Scientific-Reports-2026-PMC13385775-10.1038--s41598-026-47012-9-fig7-scatter-points.csv"
AXES = HERE / "axes.csv"
PAGE = 14
PLOT = (123.0, 105.0, 409.0, 324.0)      # x0, y0, x1, y1 of the scatter panel (pt)
X_LABELS = [0, 5, 10, 15, 20, 25, 30, 35]   # tick labels read from the figure, left to right
Y_LABELS = [0, 5, 10, 15, 20, 25, 30]       # tick labels read from the figure, bottom to top
BLUE = (0.0, 0.451, 0.741)
ORANGE = (0.851, 0.329, 0.102)


def close(a, b, tol=0.01):
    return a is not None and all(abs(p - q) < tol for p, q in zip(a, b))


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    circles, squares, xt, yt = [], [], [], []
    order = 0
    for d in page.get_drawings(extended=True):
        if d.get("type") in ("clip", "group"):
            continue
        order += 1
        r, ops = d["rect"], "".join(i[0] for i in d["items"])
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        inside = PLOT[0] < cx < PLOT[2] and PLOT[1] < cy < PLOT[3]
        if d["type"] == "f" and ops == "cccccccc" and close(d["fill"], BLUE) and 6.5 < r.width < 7.5 and inside:
            circles.append((order, cx, cy))
        elif d["type"] == "s" and ops == "re" and close(d["color"], ORANGE) and 4.0 < r.width < 4.6 and inside:
            squares.append((order, cx, cy))
        elif d["type"] == "f" and ops == "re" and r.width < 1 and 5.0 < r.height < 5.3 and abs(r.y0 - 105.08) < 0.05:
            xt.append(cx)                                        # tick marks on the top frame
        elif d["type"] == "f" and ops == "re" and r.height < 1 and 5.0 < r.width < 5.3 and r.x0 > 400:
            yt.append(cy)                                        # tick marks on the right frame
    xt, yt = sorted(set(round(v, 3) for v in xt)), sorted(set(round(v, 3) for v in yt), reverse=True)
    assert len(xt) == len(X_LABELS) and len(yt) == len(Y_LABELS), (xt, yt)
    bx, ax_ = np.polyfit(xt, X_LABELS, 1)
    by, ay = np.polyfit(yt, Y_LABELS, 1)
    print(f"x axis: value = {ax_:.5f} + {bx:.6f} * x_pt, largest tick residual "
          f"{np.abs(ax_ + bx * np.array(xt) - X_LABELS).max():.5f}")
    print(f"y axis: value = {ay:.5f} + {by:.6f} * y_pt, largest tick residual "
          f"{np.abs(ay + by * np.array(yt) - Y_LABELS).max():.5f}")
    rows = []
    for grp, pts in (("PER", circles), ("STD", squares)):
        for i, (o, x, y) in enumerate(pts, 1):
            rows.append({"group": grp, "point": i, "draw_order": o, "x_pt": f"{x:.3f}", "y_pt": f"{y:.3f}",
                         "API % improvement": f"{ax_ + bx * x:.5f}", "CD-RISC % improvement": f"{ay + by * y:.5f}"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["axis", "tick_pt", "tick_label"])
        for t, lab in zip(xt, X_LABELS):
            w.writerow(["x", f"{t:.3f}", lab])
        for t, lab in zip(yt, Y_LABELS):
            w.writerow(["y", f"{t:.3f}", lab])
    print(f"wrote {OUT.name}: {len(circles)} PER circles, {len(squares)} STD squares; wrote {AXES.name}")


if __name__ == "__main__":
    main()
