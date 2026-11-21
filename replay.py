"""Regenerate the plotted points of Fig. 7 of Kang & Liu, "Synergistic enhancement of athletic
performance and psychological resilience through AI-driven personalized exercise regimens
network", Scientific Reports 16, 22659 (2026), https://doi.org/10.1038/s41598-026-47012-9,
from MATLAB's rng(42); randn.

Fig. 7 (page 14 of the article PDF) is a scatter plot of the individual percentage improvements
in API (x axis) and CD-RISC (y axis) of the PER group (blue circles) and the STD group (orange
squares). extract_figure_points.py reads the 20 + 18 plotted points out of the PDF and converts them
to axis units (the CSV next to this script). This script regenerates them with NumPy only:

    rng(42);
    for each group g:   z1 = randn(n,1);  z2 = randn(n,1);
        API    = mean_x + sd_x * z1
        CD-RISC = mean_y + sd_y * (0.68 * z1 + sqrt(1 - 0.68^2) * z2)
    PER: n = 20, API 21.4 + 3.8 z1, CD-RISC 18.6 + 2.5 (...)     stream positions  0-19 (z1), 20-39 (z2)
    STD: n = 19, API 12.0 + 4.5 z1, CD-RISC  8.3 + 2.1 (...)     stream positions 40-58 (z1), 59-77 (z2)

Two of the 19 generated STD points (stream index 14 and 17 of the group) are not drawn in the
figure; 17 of the 18 drawn squares are the other 17, in the same order. The 18th square (drawn last,
with a pale fill) matches no draw and is listed as not reproduced. A point's position in a PDF has no printed digits: the
coordinates are stored to 0.001 pt (0.00012 % on x, 0.00014 % on y) and the axis ticks fit to
7e-5, so the comparison uses a tolerance of TOL = 0.0002 percentage points instead of a printed
rounding step. The means and SDs are not fitted: they are the values the paper reports for each
group (Results, "+ 21.4 +/- 3.8 %", "+ 12.0 +/- 4.5 %", "18.6 +/- 2.5 %", "8.3 +/- 2.1 %"), and 0.68
is the correlation the text reports ("r(38) = 0.68").

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister seeded with 42 (NumPy's legacy RandomState supplies those); the
ziggurat transform follows MATLAB's. replay.m uses MATLAB's own randn.

Run:  python replay.py     (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Scientific-Reports-2026-PMC13385775-10.1038--s41598-026-47012-9-fig7-scatter-points.csv"
TOL = 0.0002          # percentage points; see the docstring
SEED = 42
RHO = 0.68

# group -> (n, first z1 position, mean x, sd x, mean y, sd y, generated indices that are drawn)
GROUPS = {
    "PER": (20, 0, 21.4, 3.8, 18.6, 2.5, list(range(20))),
    "STD": (19, 40, 12.0, 4.5, 8.3, 2.1, [i for i in range(19) if i not in (14, 17)]),
}

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed):
    """n draws of MATLAB's randn after rng(seed). Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


def generate():
    """{group: (api, cdrisc, stream position of each z1 draw)} for all generated points."""
    z = matlab_randn(78, SEED)                     # rng(42); randn(78, 1): 20 + 20 + 19 + 19 draws
    out = {}
    for g, (n, first, mx, sx, my, sy, _) in GROUPS.items():
        z1, z2 = z[first:first + n], z[first + n:first + 2 * n]
        out[g] = (mx + sx * z1, my + sy * (RHO * z1 + math.sqrt(1 - RHO ** 2) * z2), np.arange(first, first + n))
    return out


def main():
    gen = generate()
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    out, tally, worst = [], {}, 0.0
    for g, (n, first, mx, sx, my, sy, drawn) in GROUPS.items():
        sel = [r for r in rows if r["group"] == g]
        assert len(sel) >= len(drawn), (g, len(sel), len(drawn))
        api, cd, pos = gen[g]
        for r in sel[len(drawn):]:                 # plotted points beyond the drawn draws: no generated value
            out.append({"group": g, "point": r["point"], "stream_position_z1": "", "stream_position_z2": "",
                        "x_pt": r["x_pt"], "y_pt": r["y_pt"], "API % improvement_published": r["API % improvement"],
                        "API % improvement_generated": "", "API % improvement_diff": "",
                        "CD-RISC % improvement_published": r["CD-RISC % improvement"],
                        "CD-RISC % improvement_generated": "", "CD-RISC % improvement_diff": ""})
            print(f"plotted, not reproduced: {g} point {r['point']}: API {float(r['API % improvement']):.3f}, "
                  f"CD-RISC {float(r['CD-RISC % improvement']):.3f}")
        for r, i in zip(sel, drawn):
            px, py = float(r["API % improvement"]), float(r["CD-RISC % improvement"])
            dx, dy = px - api[i], py - cd[i]
            ok = abs(dx) <= TOL and abs(dy) <= TOL
            t = tally.setdefault(g, [0, 0])
            t[0] += 2 * ok
            t[1] += 2
            worst = max(worst, abs(dx), abs(dy))
            out.append({"group": g, "point": r["point"], "stream_position_z1": int(pos[i]),
                        "stream_position_z2": int(pos[i]) + n, "x_pt": r["x_pt"], "y_pt": r["y_pt"],
                        "API % improvement_published": r["API % improvement"], "API % improvement_generated": repr(float(api[i])),
                        "API % improvement_diff": "0" if dx == 0 else f"{dx:.2e}",
                        "CD-RISC % improvement_published": r["CD-RISC % improvement"],
                        "CD-RISC % improvement_generated": repr(float(cd[i])),
                        "CD-RISC % improvement_diff": "0" if dy == 0 else f"{dy:.2e}"})
    out.sort(key=lambda r: (r["group"], int(r["point"])))
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for g, (a, n) in tally.items():
        print(f"{g}: {a} of {n} values (API and CD-RISC of {n // 2} plotted points) within {TOL} percentage points")
    for g, (n, first, mx, sx, my, sy, drawn) in GROUPS.items():
        for i in range(n):
            if i not in drawn:
                api, cd, _ = gen[g]
                print(f"generated but not drawn: {g} index {i} (stream position {first + i}): "
                      f"API {api[i]:.3f}, CD-RISC {cd[i]:.3f}")
    tot = sum(a for a, n in tally.values())
    n_all = sum(n for a, n in tally.values())
    print(f"largest |published - generated| = {worst:.5f} percentage points")
    print(f"\n{tot} of {n_all} plotted values (Fig. 7, x and y) within {TOL} percentage points of rng(42) randn draws")
    sys.exit(0 if tot == n_all else 1)


if __name__ == "__main__":
    main()
