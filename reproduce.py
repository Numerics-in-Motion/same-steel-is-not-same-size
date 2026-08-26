"""Four people said the comparison was rigged. Their own formula disagrees.

    python -m pip install -r requirements.txt
    python reproduce.py                # under a second
    python reproduce.py --no-plot      # numbers only

Four viewers objected to a column comparison from the same premise: that four
columns made of the same steel ought to be the same SIZE. One of them did the
arithmetic and quoted Euler,

    P_cr = pi^2 E I / (K L)^2

to argue for the opposite ranking.

It is the right formula, and reaching for it is the correct instinct. So put
the numbers in it.

WHAT "THE SAME STEEL" ACTUALLY FIXES

Area. 0.004 m2 in every column. It does not fix the size:

    solid rod        71.4 mm across
    hollow tube     170.0 mm
    box             170.0 mm
    I-section       180.0 mm tall

Same metal, two and a half times the outer dimension -- because a fixed amount
of steel can be spread out thin or bunched up. And `I`, the one term in the
formula that is NOT shared between the four, moves 14.08x.

Put that in and the formula returns box > tube > I-section > rod, which is
exactly the ranking the video gave. The disagreement was never about the
formula. It was about one word.

AND THE FORMULA DOES NOT GIVE THE LOAD

P_cr is what a perfectly straight, infinitely strong, ideal column buckles at.
None of these four is that: every one YIELDS first.

    solid rod   reaches 89% of its Euler load
    I-section           85%
    hollow tube         31%
    box                 24%

The fattest and strongest of the four is the one Euler flatters most, because
its P_cr is so large that yielding arrives long before buckling could. Euler
RANKS them. It does not SIZE them, and anyone using P_cr as a working capacity
here is out by three to four times.

Everything is plain NumPy in one file, re-derived from scratch. The capacities
are the original study's, shipped in `reference/` so this package is checked
against numbers it did not produce rather than marking its own homework.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

AREA = 0.004               # m2 of steel, IDENTICAL in every column
LENGTH = 3.0               # m
E = 200.0e9                # Pa
K_EFF = 1.0                # pinned both ends
NAMES = ("solid_circle", "hollow_tube", "box", "i_section")
LABEL = {"solid_circle": "solid rod", "hollow_tube": "hollow tube",
         "box": "box", "i_section": "I-section"}
TIE = 0.03
HERE = os.path.dirname(os.path.abspath(__file__))


def sections(area=AREA):
    """The four sections, each solved to exactly the same area.

    Outer dimensions are fixed and the wall thickness is whatever makes the
    area come out right. That IS what "the same steel" means, and it is why
    they are not the same size.
    """
    out = {}
    r = np.sqrt(area / np.pi)
    out["solid_circle"] = dict(kind="solid_circle", r=r, area=area,
                               I_min=np.pi * r ** 4 / 4.0, outer_dim=2 * r)
    D = 0.17
    d = np.sqrt(D ** 2 - 4.0 * area / np.pi)
    out["hollow_tube"] = dict(kind="hollow_tube", D=D, d=d, t=(D - d) / 2.0,
                              area=area, outer_dim=D,
                              I_min=np.pi * (D ** 4 - d ** 4) / 64.0)
    B = 0.17
    b_in = np.sqrt(B ** 2 - area)
    out["box"] = dict(kind="box", B=B, b_inner=b_in, t=(B - b_in) / 2.0,
                      area=area, outer_dim=B,
                      I_min=(B ** 4 - b_in ** 4) / 12.0)
    h, b_f = 0.18, 0.09
    t_w = area / (4.0 * b_f + h)
    for _ in range(80):
        t_f = 2.0 * t_w
        t_w = area / (2.0 * b_f * 2.0 + (h - 2.0 * t_f))
    t_f = 2.0 * t_w
    h_web = h - 2.0 * t_f
    # The WEAK axis. A column buckles about whichever axis is weaker, and for
    # an I-section that is the one through the web -- not the one everybody
    # draws it about. Using the strong axis would flatter it by eleven times.
    out["i_section"] = dict(kind="i_section", h=h, b_f=b_f, t_f=t_f, t_w=t_w,
                            area=2 * b_f * t_f + h_web * t_w, outer_dim=h,
                            I_min=(2.0 * t_f * b_f ** 3 + h_web * t_w ** 3) / 12.0)
    return out


def euler_load(I, L=LENGTH, K=K_EFF):
    """The commenter's own formula, written once and used everywhere."""
    return np.pi ** 2 * E * I / (K * L) ** 2


def ranking(vals):
    """Order by load, grouping anything within TIE. Two columns 1% apart are
    not first and second."""
    order = sorted(vals, key=lambda k: -vals[k])
    groups, cur = [], [order[0]]
    for k in order[1:]:
        if abs(vals[k] - vals[cur[-1]]) / max(vals[cur[-1]], 1e-30) <= TIE:
            cur.append(k)
        else:
            groups.append(cur)
            cur = [k]
    groups.append(cur)
    return groups


def fmt(groups):
    return " > ".join(" = ".join(LABEL[k] for k in g) for g in groups)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-plot", action="store_true")
    ap.add_argument("--out-dir", default="results")
    a = ap.parse_args(argv)
    t0 = time.time()
    secs = sections()
    ref = json.load(open(os.path.join(HERE, "reference",
                                      "reference_canonical.json"),
                         encoding="utf-8"))

    print("Same steel is not same size")
    print("   four columns, %.4f m2 of steel each, %.1f m long, same ends"
          % (AREA, LENGTH))
    print()
    areas = {round(secs[n]["area"], 12) for n in NAMES}
    ok = len(areas) == 1
    print("   [%s] every column is the same steel   %.6f m2"
          % ("OK " if ok else "FAIL", list(areas)[0]))

    print()
    print("   what the same steel gives you")
    print("      %-13s %10s %14s" % ("", "outer", "I"))
    for n in NAMES:
        print("      %-13s %8.1f mm %12.4e m4"
              % (LABEL[n], 1000 * secs[n]["outer_dim"], secs[n]["I_min"]))
    I = {n: secs[n]["I_min"] for n in NAMES}
    i_ratio = max(I.values()) / min(I.values())
    print("      same area, and I moves %.2fx" % i_ratio)

    print()
    print("   their formula, with I in it")
    euler = {n: euler_load(I[n]) for n in NAMES}
    worst = 0.0
    for n in NAMES:
        want = ref["euler_N"][n]
        rel = abs(euler[n] - want) / want
        worst = max(worst, rel)
        print("      [%s] %-13s %12.2f N  vs the original %12.2f N  (%.1e)"
              % ("OK " if rel < 1e-9 else "FAIL", LABEL[n], euler[n], want, rel))
    ok &= worst < 1e-9
    print("      ranking: %s" % fmt(ranking(euler)))
    print("      spread:  %.2fx -- exactly the I ratio, because E, K and L "
          "are shared" % (max(euler.values()) / min(euler.values())))

    print()
    print("   what they actually carry (the original study's own solver)")
    real = {n: float(ref["real_N"][n]) for n in NAMES}
    for n in NAMES:
        print("      %-13s %12.2f N   reaches %3.0f%% of its Euler load"
              % (LABEL[n], real[n], 100.0 * real[n] / euler[n]))
    print("      ranking: %s" % fmt(ranking(real)))
    print("      spread:  %.2fx" % (max(real.values()) / min(real.values())))

    same = fmt(ranking(euler)) == fmt(ranking(real))
    ok &= same
    print()
    print("   [%s] Euler's ranking IS the ranking the video reported"
          % ("OK " if same else "FAIL"))

    os.makedirs(a.out_dir, exist_ok=True)
    json.dump(dict(area_m2=AREA, length_m=LENGTH, E_pa=E,
                   outer_dim_m={n: secs[n]["outer_dim"] for n in NAMES},
                   inertia={n: I[n] for n in NAMES}, inertia_ratio=i_ratio,
                   euler_N=euler, real_N=real,
                   euler_spread=max(euler.values()) / min(euler.values()),
                   real_spread=max(real.values()) / min(real.values()),
                   reach_of_euler={n: real[n] / euler[n] for n in NAMES},
                   rankings_agree=bool(same), verified=bool(ok),
                   runtime_s=round(time.time() - t0, 3)),
              open(os.path.join(a.out_dir, "results.json"), "w",
                   encoding="utf-8"), indent=1)
    print()
    print("   Saved: %s" % os.path.join(a.out_dir, "results.json"))

    if not a.no_plot:
        p = os.path.join(a.out_dir, "sections.png")
        make_plot(secs, euler, real, p)
        print("   Saved: %s" % p)

    print()
    print("=" * 70)
    print("MAIN CONCLUSION")
    print("=" * 70)
    print()
    print("The same %.4f m2 of steel gives outer sizes from %.0f mm to %.0f mm,"
          % (AREA, 1000 * min(secs[n]["outer_dim"] for n in NAMES),
             1000 * max(secs[n]["outer_dim"] for n in NAMES)))
    print("and an I ratio of %.2fx. Put that into pi^2 E I / (K L)^2 -- the"
          % i_ratio)
    print("formula the objection was made with -- and it returns:")
    print()
    print("   %s" % fmt(ranking(euler)))
    print()
    print("which is exactly the ranking that was being disputed. The")
    print("disagreement was never about the formula. \"Same steel\" fixes AREA,")
    print("and area does not fix I, because I is about WHERE the steel is.")
    print()
    print("AND: P_cr is not a capacity. All four yield first, reaching %.0f%%"
          % (100 * min(real[n] / euler[n] for n in NAMES)))
    print("to %.0f%% of it. Euler ranks them; it does not size them."
          % (100 * max(real[n] / euler[n] for n in NAMES)))
    print()
    print("LIMITATIONS: no local buckling of the thin walls -- 7.9 mm on a")
    print("170 mm tube -- which is the next check a real design would do and")
    print("which would hurt the two winners most. One end condition, one")
    print("length, one imperfection, weak-axis buckling only, no residual")
    print("stresses. The capacities are the original study's own.")
    print()
    print("   %.2f s" % (time.time() - t0))
    return 0 if ok else 1


def outline(sec, n=240):
    """The section boundary, in metres, for the figure."""
    k = sec["kind"]
    if k == "solid_circle":
        t = np.linspace(0, 2 * np.pi, n)
        return [np.column_stack([sec["r"] * np.cos(t), sec["r"] * np.sin(t)])]
    if k == "hollow_tube":
        t = np.linspace(0, 2 * np.pi, n)
        ro, ri = 0.5 * sec["D"], 0.5 * sec["d"]
        return [np.column_stack([ro * np.cos(t), ro * np.sin(t)]),
                np.column_stack([ri * np.cos(t), ri * np.sin(t)])]
    if k == "box":
        def sq(h):
            return np.array([(h, h), (h, -h), (-h, -h), (-h, h), (h, h)])
        return [sq(0.5 * sec["B"]), sq(0.5 * sec["b_inner"])]
    h, bf, tf, tw = sec["h"], sec["b_f"], sec["t_f"], sec["t_w"]
    H, B, W, y = h / 2.0, bf / 2.0, tw / 2.0, h / 2.0 - tf
    return [np.array([(B, H), (B, y), (W, y), (W, -y), (B, -y), (B, -H),
                      (-B, -H), (-B, -y), (-W, -y), (-W, y), (-B, y), (-B, H),
                      (B, H)])]


def make_plot(secs, euler, real, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cols = ["#e63946", "#457b9d", "#2ecc71", "#ffb703"]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    # ONE shared scale and an equal aspect: normalising the four to a common
    # width would draw exactly the mistake this study is about
    x = 0.0
    for n, c in zip(NAMES, cols):
        for i, loop in enumerate(outline(secs[n])):
            ax[0].plot(x + loop[:, 0], loop[:, 1], color=c,
                       lw=2.0 if i == 0 else 1.2)
        ax[0].text(x, -0.125, "%s\n%.0f mm"
                   % (LABEL[n], 1000 * secs[n]["outer_dim"]),
                   ha="center", va="top", fontsize=8, color=c)
        x += 0.24
    ax[0].set_aspect("equal")
    ax[0].axis("off")
    ax[0].set_title("all four hold the same %.4f m$^2$ of steel" % AREA)

    xs = np.arange(4)
    ax[1].bar(xs - 0.2, [euler[n] for n in NAMES], width=0.4, color=cols,
              alpha=0.55, label="Euler $P_{cr}$")
    ax[1].bar(xs + 0.2, [real[n] for n in NAMES], width=0.4, color=cols,
              label="what it actually carries")
    ax[1].set_yscale("log")
    ax[1].set_xticks(xs)
    ax[1].set_xticklabels([LABEL[n] for n in NAMES], rotation=12)
    ax[1].set_ylabel("load [N]")
    ax[1].set_title("same ranking; not the same number")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    sys.exit(main())
