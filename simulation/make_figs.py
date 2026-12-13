# -*- coding: utf-8 -*-
"""Figures 2 to 8 of the EGAR configuration-slot paper, English, Times New Roman."""
import csv
import json
import math
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Wedge
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
plt.rcParams.update({
    "font.family": "Times New Roman", "mathtext.fontset": "stix",
    "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.linewidth": 0.6, "savefig.dpi": 300, "axes.unicode_minus": False,
})
NAVY, BLUE, PALE, ORANGE, GREY = "#1F3864", "#2E75B6", "#DEEAF6", "#C00000", "#7F7F7F"


def save(fig, name):
    import matplotlib.text as mtext
    if name != "fig8_clearance.png":
        for t in fig.findobj(mtext.Text):
            t.set_color("black")
    p = os.path.join(HERE, name)
    fig.savefig(p, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("saved", p)


def grid(ax, axis="both"):
    ax.set_axisbelow(True)
    ax.grid(True, axis=axis, color="#D9D9D9", lw=0.4)


def num(s):
    return float(s.replace("%", "").replace("+", "").replace("\u2212", "-"))


# ---------------------------------------------------------------- Fig. 2 graph
def fig2():
    src = os.path.join(ROOT, "units", "FULL", "CN110758645B.json")
    obj = json.load(open(src, encoding="utf-8"))["obj"]
    names = {1: "Fixed pier", 2: "Support plate", 3: "Shaft", 4: "Bearing", 5: "Bracket",
             6: "Drive unit", 7: "Slide bar", 8: "Second rack", 9: "Clamping plate",
             10: "First spring", 11: "Second motor", 12: "Third gear", 61: "Fixing plate",
             62: "First motor", 63: "Turntable", 64: "First rod", 65: "First sleeve",
             66: "First rack", 67: "First gear", 68: "Second gear", 69: "Arc rack",
             13: "Second rod", 14: "Guide rod", 15: "Fixed rod", 16: "Second sleeve",
             17: "Support block", 18: "Lever", 19: "Second spring", 21: "Screw"}
    pos = {11: (0.9, 9.7), 12: (2.9, 9.7), 8: (4.9, 9.7), 7: (6.9, 9.7),
           62: (0.9, 6.7), 63: (2.9, 6.7), 64: (4.7, 7.3), 65: (5.9, 8.4), 66: (6.7, 7.3),
           68: (8.5, 7.3), 67: (9.9, 8.1), 69: (11.2, 6.9), 9: (13.2, 7.5),
           10: (14.9, 5.9), 61: (0.9, 8.3),
           13: (3.9, 4.6), 14: (3.9, 2.7), 16: (5.7, 2.7), 15: (5.7, 1.2),
           17: (2.0, 1.3), 18: (7.3, 1.9), 19: (8.6, 1.0), 21: (9.9, 1.0),
           1: (0.6, -0.5), 2: (1.9, -0.5), 3: (3.2, -0.5), 4: (4.5, -0.5),
           5: (5.8, -0.5), 6: (7.1, -0.5)}

    def mark(s):
        return int(re.search(r"\((\d+)\)", s).group(1))

    roles = {c["mark"]: c.get("role", "") for c in obj["components"]}
    chain_edges = {}
    for ch in obj["chains"]:
        pth = [mark(x) for x in ch["path"]]
        for a, b in zip(pth[:-1], pth[1:]):
            chain_edges[frozenset((a, b))] = ch["id"]
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    for j in obj["joints"]:
        a, b = mark(j["src"]), mark(j["dst"])
        if a not in pos or b not in pos:
            continue
        key = frozenset((a, b))
        col = {"A": ORANGE, "B": NAVY, "C": BLUE}.get(chain_edges.get(key), GREY)
        lw = 1.5 if key in chain_edges else 0.55
        if key in chain_edges and key == frozenset((7, 9)):
            continue
        (x1, y1), (x2, y2) = pos[a], pos[b]
        ax.plot([x1, x2], [y1, y2], color=col, lw=lw, zorder=1, solid_capstyle="round")
    ax.add_patch(FancyArrowPatch(pos[7], pos[9], connectionstyle="arc3,rad=0.22",
                                 color=ORANGE, lw=1.5, zorder=1, arrowstyle="-"))
    ax.plot([pos[63][0], pos[64][0]], [pos[63][1], pos[64][1]], color=ORANGE, lw=2.6, zorder=2)
    for m, (x, y) in pos.items():
        role = roles.get(m, "")
        fc = {"frame": "#D9D9D9", "actuator": PALE}.get(role, "white")
        ec = {"frame": GREY, "actuator": ORANGE}.get(role, NAVY)
        if y == -0.5:
            bw, fs = 1.24, 4.6
        else:
            bw, fs = min(1.9, 0.105 * len(names[m]) + 0.34), 5.3
        ax.add_patch(Rectangle((x - bw / 2, y - 0.24), bw, 0.48, fc=fc, ec=ec, lw=0.7, zorder=3))
        ax.text(x, y, f"{names[m]}\n({m})", ha="center", va="center", fontsize=fs, color="black",
                zorder=4, linespacing=0.95)
    ax.text(0.9, 10.35, "chain A, slide bar station", color=ORANGE, fontsize=7, ha="left")
    ax.text(8.9, 9.0, "chain B, release", color=NAVY, fontsize=7, ha="left")
    ax.text(1.3, 3.6, "chain C, clamp", color=BLUE, fontsize=7, ha="left")
    ax.text(0.3, -1.35, "grey, frame and passive supports", color=GREY, fontsize=6.3, ha="left")
    box = ("fields of the red joint, turntable (63) to first rod (64)\n"
           "F1  endpoints, turntable (63) and first rod (64)\n"
           "F2  joint type, R, revolute\n"
           "F3  axis, coaxial with the eccentric pin\n"
           "F4  layer, not stated\n"
           "F5  driver, first motor (62)\n"
           "F6  event, not stated\n"
           "F7  unstated, eccentricity and rod length")
    ax.text(10.6, 4.7, box, fontsize=5.9, va="top", ha="left", linespacing=1.35,
            bbox=dict(boxstyle="round,pad=0.4", fc=PALE, ec=BLUE, lw=0.6))
    ax.set_xlim(-0.2, 16.9)
    ax.set_ylim(-1.7, 10.8)
    ax.axis("off")
    save(fig, "fig4_graph.png")


# ------------------------------------------------------------- Fig. 2 schematic
def draw_dyad(ax):
    R, e, th = 0.95, 0.62, math.radians(50)
    p1 = (e * math.cos(th), e * math.sin(th))
    p2 = (e * math.cos(th + math.radians(150)), e * math.sin(th + math.radians(150)))
    ax.add_patch(Circle((0, 0), R, fc="white", ec=NAVY, lw=1.0))
    ax.add_patch(Circle((0, 0), e, fc="none", ec=BLUE, lw=0.5, ls=":"))
    ax.plot([0, R], [0, 0], color=GREY, lw=0.6)
    ax.text(R * 0.98, -0.17, r"$\theta=0$", fontsize=7, color=GREY, ha="center")
    ax.add_patch(Wedge((0, 0), 0.42, 0, 50, fc=PALE, ec=BLUE, lw=0.6))
    ax.text(0.33, 0.1, r"$\theta$", fontsize=9)
    ax.add_patch(Wedge((0, 0), 0.34, 50, 200, fc="none", ec=ORANGE, lw=0.7, ls="--"))
    ax.text(-0.3, 0.4, r"$\Delta\theta$", fontsize=8, color=ORANGE, ha="center")
    ax.plot([0, p1[0]], [0, p1[1]], color=BLUE, lw=0.9)
    ax.plot([0, p2[0]], [0, p2[1]], color=ORANGE, lw=0.9)
    ax.text(0.17, 0.27, r"$e$", fontsize=9, color=BLUE)
    # first dyad, rack on a horizontal guide
    L1, y_rack = 2.6, 1.55
    x_rack = p1[0] + math.sqrt(L1 ** 2 - (y_rack - p1[1]) ** 2)
    ax.plot([p1[0], x_rack], [p1[1], y_rack], color=NAVY, lw=1.5)
    ax.plot([-1.1, 3.5], [y_rack, y_rack], color=GREY, lw=0.5, ls=":")
    ax.text(-1.05, y_rack + 0.08, r"$y_{rack}$", fontsize=8)
    ax.add_patch(Rectangle((x_rack - 0.06, y_rack - 0.2), 0.95, 0.4, fc=PALE, ec=NAVY, lw=0.8))
    for k in range(6):
        ax.plot([x_rack + 0.04 + 0.14 * k] * 2, [y_rack - 0.2, y_rack - 0.1], color=NAVY, lw=0.6)
    ax.annotate("", xy=(x_rack + 0.95, y_rack + 0.36), xytext=(x_rack + 0.3, y_rack + 0.36),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=0.7))
    ax.text(x_rack + 0.62, y_rack + 0.45, r"$s(\theta)$", fontsize=8, ha="center", color=BLUE)
    ax.text((p1[0] + x_rack) / 2 + 0.02, (p1[1] + y_rack) / 2 + 0.2, r"$L_1$", fontsize=9)
    ax.plot([p1[0], p1[0] + 0.55], [p1[1], p1[1]], color=GREY, lw=0.5, ls="--")
    ax.text(p1[0] + 0.2, p1[1] - 0.11, r"$\gamma$", fontsize=8)
    # second dyad, guide rod on a vertical guide
    L3, x_rod = 2.4, 0.35
    y_rod = p2[1] - math.sqrt(L3 ** 2 - (x_rod - p2[0]) ** 2)
    ax.plot([p2[0], x_rod], [p2[1], y_rod], color=ORANGE, lw=1.5)
    ax.plot([x_rod, x_rod], [-3.4, 1.9], color=GREY, lw=0.5, ls=":")
    ax.text(x_rod + 0.05, 1.95, r"$x_{rod}$", fontsize=8)
    ax.add_patch(Rectangle((x_rod - 0.17, y_rod - 0.85), 0.34, 0.85, fc=PALE, ec=ORANGE, lw=0.8))
    ax.annotate("", xy=(x_rod + 0.42, y_rod - 0.75), xytext=(x_rod + 0.42, y_rod - 0.1),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=0.7))
    ax.text(x_rod + 0.5, y_rod - 0.5, r"$h(\theta)$", fontsize=8, color=ORANGE, va="center")
    ax.text((p2[0] + x_rod) / 2 - 0.3, (p2[1] + y_rod) / 2, r"$L_3$", fontsize=9)
    ax.add_patch(Circle(p1, 0.06, fc=NAVY, ec=NAVY, zorder=5))
    ax.add_patch(Circle(p2, 0.06, fc=ORANGE, ec=ORANGE, zorder=5))
    ax.text(-0.05, -0.22, "turntable", fontsize=6.5, ha="center", color=GREY)
    ax.set_xlim(-1.2, 3.7)
    ax.set_ylim(-3.5, 2.3)
    ax.set_aspect("equal")
    ax.axis("off")


def fig3():
    fig = plt.figure(figsize=(7.2, 4.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.15], hspace=0.42, wspace=0.3)
    a = fig.add_subplot(gs[:, 0])
    draw_dyad(a)
    a.text(-0.06, 1.03, "(a)", transform=a.transAxes, fontsize=9, fontweight="bold")
    e, L, yr, xr = 45.0, 420.0, -315.0, -350.0
    th = [i * 0.5 for i in range(721)]
    gA = [math.degrees(math.asin(abs(yr - e * math.sin(math.radians(t))) / L)) for t in th]
    gB = [math.degrees(math.asin(abs(xr - e * math.cos(math.radians(t))) / L)) for t in th]
    b = fig.add_subplot(gs[0, 1])
    grid(b)
    b.axvspan(0, 165.5, color=PALE, alpha=0.55, zorder=0)
    b.plot([t - 57 for t in th], gA, color=NAVY, lw=1.1, label="first chain $\\gamma_A$")
    b.plot([t - 57 for t in th], gB, color=ORANGE, lw=1.1, label="second chain $\\gamma_B$")
    b.axhline(40, color=GREY, lw=0.7, ls="--")
    b.text(-52, 41.5, "40 deg bound", fontsize=6.5, color=GREY, ha="left")
    b.text(82, 76, "working range", fontsize=6.5, color=GREY, ha="center")
    b.plot([213], [40.0], "o", color=NAVY, ms=4, zorder=5)
    b.text(213, 34.5, "40.0", fontsize=6.5, color=NAVY, ha="center")
    b.set_xlabel("crank angle from home (deg)")
    b.set_ylabel("transmission angle (deg)")
    b.set_xlim(-57, 303)
    b.set_ylim(30, 95)
    b.legend(loc="upper left", frameon=False, fontsize=6.5)
    b.text(-0.16, 1.06, "(b)", transform=b.transAxes, fontsize=9, fontweight="bold")
    sv = list(csv.DictReader(open(os.path.join(HERE, "sensitivity.csv"), encoding="utf-8-sig")))
    c = fig.add_subplot(gs[1, 1])
    grid(c)
    for par, col, mk, lab in (("L1", NAVY, "o", "rod length $L_1$"),
                              ("y_rack", ORANGE, "s", "rack height $y_{rack}$")):
        pts = [(num(r["change"]), float(r["gA"]))
               for r in sv if r["param"] == par]
        pts.sort()
        c.plot([p[0] for p in pts], [p[1] for p in pts], mk, color=col, ms=4, label=lab)
        c.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=0.7, alpha=0.6)
    c.plot([0], [42.66], "D", mfc="white", mec=BLUE, ms=5, zorder=5)
    c.text(-2.0, 42.6, "baseline 42.66", fontsize=6.5, color=BLUE, ha="right")
    c.axhline(40, color=GREY, lw=0.7, ls="--")
    c.text(-10.5, 40.5, "40 deg bound", fontsize=6.5, color=GREY)
    c.text(10, 37.6, "38.40", fontsize=6.5, color=NAVY, ha="center")
    c.text(-10, 36.6, "37.57", fontsize=6.5, color=ORANGE, ha="center")
    c.set_xlabel("parameter change (%)")
    c.set_ylabel("min $\\gamma_A$ over range (deg)")
    c.set_xlim(-12, 12)
    c.set_ylim(35, 50)
    c.legend(loc="upper center", frameon=False, fontsize=6.5)
    c.text(-0.16, 1.06, "(c)", transform=c.transAxes, fontsize=9, fontweight="bold")
    save(fig, "fig2_dyads.png")


# ------------------------------------------------------------------ Fig. 4 data
def fig4():
    fig = plt.figure(figsize=(7.2, 5.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], hspace=0.45, wspace=0.32)
    a = fig.add_subplot(gs[0, 0])
    b = fig.add_subplot(gs[0, 1])
    grid(a)
    grid(b)
    rows = list(csv.DictReader(open(os.path.join(HERE, "kinematics.csv"), encoding="utf-8-sig")))
    th = [float(r["theta"]) - 57.0 for r in rows]
    s = [float(r["s"]) for r in rows]
    h = [float(r["h"]) for r in rows]
    a.plot(th, s, color=NAVY, lw=1.2, label="rack stroke $s$")
    a.plot(th, h, color=ORANGE, lw=1.2, label="guide travel $h$")
    for x, lab, dy in [(0, "clamp opens", 0), (81, "released", 0),
                       (123.5, "hold", 0), (165, "closed", 0)]:
        a.axvline(x, color=GREY, lw=0.5, ls="--")
        a.text(x + 2, 188, lab, fontsize=6.5, color=GREY, ha="left", va="top")
    a.plot([81], [111.3], "o", color=ORANGE, ms=4, zorder=5)
    a.plot([123.5], [154.5], "s", color=NAVY, ms=4, zorder=5)
    a.annotate("", xy=(123.5, 30), xytext=(81, 30),
               arrowprops=dict(arrowstyle="<->", color=BLUE, lw=0.8))
    a.text(102, 34, r"$\Delta$ = 42.5$^\circ$", ha="center", fontsize=8, color=BLUE)
    a.set_xlabel("crank angle from home (deg)")
    a.set_ylabel("travel (mm)")
    a.set_xlim(0, 230)
    a.set_ylim(0, 190)
    a.legend(loc="lower right", frameon=False)
    a.text(-0.12, 1.04, "(a)", transform=a.transAxes, fontsize=9, fontweight="bold")

    sc = list(csv.DictReader(open(os.path.join(HERE, "scenario.csv"), encoding="utf-8-sig")))
    ph = [float(r["phase_deg"]) for r in sc]
    gap = [float(r["gap"]) for r in sc]
    b.plot(ph, gap, color=NAVY, lw=1.2, marker="o", ms=2.5)
    b.axhline(0, color=GREY, lw=0.5)
    b.axvline(0, color=GREY, lw=0.5, ls="--")
    b.axvline(180, color=GREY, lw=0.5, ls="--")
    b.plot([0], [42.5], "o", color=ORANGE, ms=5, zorder=5)
    b.plot([180], [-137.5], "s", color=ORANGE, ms=5, zorder=5)
    b.text(4, 52, "coincident pins\n42.5 deg", fontsize=7, color=ORANGE)
    b.text(95, -128, "opposed pins\n$-$137.5 deg", fontsize=7, color=ORANGE, ha="center")
    b.text(95, 30, r"synchronous $\Delta\theta^{*}$ = 42.5$^\circ$", fontsize=7, color=BLUE)
    b.plot([42.5], [0], "o", mfc="white", mec=BLUE, ms=5, zorder=5)
    b.set_xlabel("phase offset $\\Delta\\theta$ (deg)")
    b.set_ylabel("interval $\\Delta$ (deg)")
    b.set_xlim(-10, 275)
    b.set_ylim(-160, 150)
    b.text(-0.18, 1.04, "(b)", transform=b.transAxes, fontsize=9, fontweight="bold")

    sv = list(csv.DictReader(open(os.path.join(HERE, "sensitivity.csv"), encoding="utf-8-sig")))
    c = fig.add_subplot(gs[1, 0])
    grid(c, axis="x")
    order = ["e", "L1", "y_rack", "R_arc", "L3", "x_rod", "R_t"]
    disp = {"e": "$e$", "L1": "$L_1$", "y_rack": "$y_{rack}$", "R_arc": "$R_{arc}$",
            "L3": "$L_3$", "x_rod": "$x_{rod}$", "R_t": "$R_t$"}
    for i, par in enumerate(order):
        vals = [float(r["gap"]) for r in sv if r["param"] == par]
        lo, hi = min(vals), max(vals)
        c.plot([lo, hi], [i, i], color=BLUE, lw=3.5, solid_capstyle="round", zorder=2)
        c.plot([lo, hi], [i, i], "o", color=NAVY, ms=3, zorder=3)
        c.text(hi + 0.6, i, f"{lo:.1f} to {hi:.1f}", fontsize=6.3, va="center", color=GREY)
    c.axvline(42.5, color=ORANGE, lw=0.8, ls="--", zorder=1)
    c.text(42.5, -0.7, "baseline 42.5", fontsize=6.5, color=ORANGE, ha="center")
    c.set_yticks(range(len(order)))
    c.set_yticklabels([disp[p] for p in order])
    c.invert_yaxis()
    c.set_xlabel("interval $\\Delta$ (deg)")
    c.set_xlim(24, 58)
    c.set_ylim(6.9, -0.9)
    c.text(-0.12, 1.04, "(c)", transform=c.transAxes, fontsize=9, fontweight="bold")

    d = fig.add_subplot(gs[1, 1])
    grid(d)
    for par, col, mk, lab in (("L3", NAVY, "o", "second rod $L_3$"),
                              ("x_rod", ORANGE, "s", "guide axis $x_{rod}$")):
        pts = [(num(r["change"]), num(r["d_h"]))
               for r in sv if r["param"] == par]
        pts.sort()
        d.plot([p[0] for p in pts], [p[1] for p in pts], mk + "-", color=col, ms=4, lw=0.8, label=lab)
    d.axhline(0, color=GREY, lw=0.5)
    d.plot([0], [0], "D", mfc="white", mec=BLUE, ms=4, zorder=5)
    d.text(10, 69, "+65.7%", fontsize=6.5, color=ORANGE, ha="center")
    d.set_xlabel("parameter change (%)")
    d.set_ylabel("change of guide travel $h_{max}$ (%)")
    d.set_xlim(-12, 12)
    d.set_ylim(-30, 78)
    d.legend(loc="upper left", frameon=False, fontsize=6.5)
    d.text(-0.2, 1.04, "(d)", transform=d.transAxes, fontsize=9, fontweight="bold")
    save(fig, "fig6_kinematics.png")


# ------------------------------------------------------------------ Fig. 5 data
def fig7():
    fig = plt.figure(figsize=(7.2, 5.9))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.4], height_ratios=[0.7, 1],
                          hspace=0.35, wspace=0.4)
    a = fig.add_subplot(gs[0, 0])
    b = fig.add_subplot(gs[0, 1])
    grid(a)
    s_max, R0, R1, s_idle = 138.58, 44.112, 24.26, 62.36
    s0 = [s_max * i / 200 for i in range(201)]
    a.plot(s0, [x / R0 * 180 / 3.1415926 for x in s0], color=GREY, lw=1.0, ls="--",
           label="uniform gearing, $R$ = 44.1 mm")
    s1 = [s_idle + (s_max - s_idle) * i / 200 for i in range(201)]
    a.plot([0, s_idle], [0, 0], color=NAVY, lw=1.4, label="idle stroke design, $R$ = 24.3 mm")
    a.plot(s1, [(x - s_idle) / R1 * 180 / 3.1415926 for x in s1], color=NAVY, lw=1.4)
    a.axvline(s_idle, color=ORANGE, lw=0.6, ls=":")
    a.text(78, 6, "sealing contact\n62.4 mm, 45 percent", fontsize=6.5, color=ORANGE)
    a.set_xlabel("rack travel (mm)")
    a.set_ylabel("plate rotation $\\varphi$ (deg)")
    a.set_xlim(0, 145)
    a.set_ylim(0, 200)
    a.legend(loc="upper left", frameon=False)
    a.text(-0.14, 1.04, "(a)", transform=a.transAxes, fontsize=9, fontweight="bold")

    im = Image.open(os.path.join(HERE, "fig_n1_lock.png")).convert("RGB")
    w, h = im.size
    im = im.crop((0, int(h * 0.1), w, h))
    from PIL import ImageChops
    bbox = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    if bbox:
        im = im.crop((max(0, bbox[0] - 10), max(0, bbox[1] - 10),
                      min(im.width, bbox[2] + 10), min(im.height, bbox[3] + 10)))
    b.imshow(im)
    b.axis("off")
    b.text(0.2, -0.07, "released, $\\varphi$ = 0", transform=b.transAxes, fontsize=7, ha="center")
    b.text(0.8, -0.07, "locked, $\\varphi$ = 180$^\\circ$", transform=b.transAxes, fontsize=7, ha="center")
    b.text(-0.05, 1.04, "(b)", transform=b.transAxes, fontsize=9, fontweight="bold")

    dz = list(csv.DictReader(open(os.path.join(HERE, "n1_v2_design.csv"), encoding="utf-8-sig")))
    lam = [float(r["sealing_stroke_fraction"].replace("%", "")) for r in dz]
    Rr = [float(r["arc_rack_radius_R_mm"]) for r in dz]
    rem = [float(r["remaining_stroke_mm"]) for r in dz]
    seal = [float(r["seal_crank_angle_deg"]) for r in dz]
    span = [float(r["lock_segment_deg"]) for r in dz]
    rate = [180.0 / x for x in rem]
    c = fig.add_subplot(gs[1, 0])
    grid(c)
    c.plot(lam, Rr, "o-", color=NAVY, ms=3.5, lw=0.9, label="arc radius $R$")
    c.set_xlabel("idle fraction of stroke (%)")
    c.set_ylabel("arc rack radius $R$ (mm)", color=NAVY)
    c.tick_params(axis="y", labelcolor=NAVY)
    c.axvline(45, color=GREY, lw=0.6, ls=":")
    c2 = c.twinx()
    c2.plot(lam, rate, "s--", color=ORANGE, ms=3.5, lw=0.9, label="locking rate")
    c2.set_ylabel("locking rate (deg/mm)", color=ORANGE)
    c2.tick_params(axis="y", labelcolor=ORANGE)
    c.text(46.5, 28.3, "selected design\n45%, 24.3 mm", fontsize=6.3, color=GREY)
    c2.text(48, 2.02, "2.362 deg/mm", fontsize=6.3, color=ORANGE)
    c.set_xlim(27, 73)
    c.text(-0.16, 1.05, "(c)", transform=c.transAxes, fontsize=9, fontweight="bold")
    d = fig.add_subplot(gs[1, 1])
    grid(d)
    d.plot(lam, seal, "o-", color=NAVY, ms=3.5, lw=0.9)
    d.set_xlabel("idle fraction of stroke (%)")
    d.set_ylabel("sealing crank angle (deg)", color=NAVY)
    d.tick_params(axis="y", labelcolor=NAVY)
    d.axvline(45, color=GREY, lw=0.6, ls=":")
    d2 = d.twinx()
    d2.plot(lam, span, "s--", color=ORANGE, ms=3.5, lw=0.9)
    d2.set_ylabel("locking span (deg)", color=ORANGE)
    d2.tick_params(axis="y", labelcolor=ORANGE)
    d.text(46, 62, "76 deg", fontsize=6.3, color=NAVY)
    d2.text(46, 92, "90 deg", fontsize=6.3, color=ORANGE)
    d.set_xlim(27, 73)
    d.text(-0.2, 1.05, "(d)", transform=d.transAxes, fontsize=9, fontweight="bold")
    save(fig, "fig7_idle.png")


# -------------------------------------------------------------- Fig. 5 3-D poses
def fig5():
    from PIL import ImageChops
    im = Image.open(os.path.join(HERE, "fig_3d_poses.png")).convert("RGB")
    w, h = im.size
    quads = [(0, 0, w // 2, h // 2), (w // 2, 0, w, h // 2),
             (0, h // 2, w // 2, h), (w // 2, h // 2, w, h)]
    fig = plt.figure(figsize=(7.2, 6.2))
    gs = fig.add_gridspec(3, 12, height_ratios=[0.5, 0.5, 1.0], hspace=0.25, wspace=0.6)
    for qi, box in enumerate(quads):
        q = im.crop(box)
        bbox = ImageChops.difference(q, Image.new("RGB", q.size, (255, 255, 255))).getbbox()
        if bbox:
            q = q.crop((max(0, bbox[0] - 8), max(0, bbox[1] - 8),
                        min(q.width, bbox[2] + 8), min(q.height, bbox[3] + 8)))
        tax = fig.add_subplot(gs[qi // 2, (qi % 2) * 6:(qi % 2) * 6 + 6])
        tax.imshow(q)
        tax.axis("off")
        if qi == 0:
            tax.text(-0.08, 1.05, "(a)", transform=tax.transAxes, fontsize=9, fontweight="bold")
    rows = list(csv.DictReader(open(os.path.join(HERE, "kinematics.csv"), encoding="utf-8-sig")))
    th = [float(r["theta"]) - 57.0 for r in rows]
    s = [float(r["s"]) for r in rows]
    h = [float(r["h"]) for r in rows]
    ds = [(s[i + 1] - s[i - 1]) / (th[i + 1] - th[i - 1]) for i in range(1, len(s) - 1)]
    dh = [(h[i + 1] - h[i - 1]) / (th[i + 1] - th[i - 1]) for i in range(1, len(h) - 1)]
    tm = th[1:-1]
    marks = [(0, "57"), (43, "100"), (81, "138"), (165, "222")]
    panels = [(s, "stroke $s$ (mm)", NAVY, None), (h, "travel $h$ (mm)", ORANGE, None),
              (None, "rate (mm/deg)", NAVY, "rates")]
    for k, (vals, lab, col, kind) in enumerate(panels):
        ax = fig.add_subplot(gs[2, k * 4:k * 4 + 4])
        grid(ax)
        if kind == "rates":
            ax.plot(tm, ds, color=NAVY, lw=1.0, label="$ds/d\\theta$")
            ax.plot(tm, dh, color=ORANGE, lw=1.0, ls="--", label="$dh/d\\theta$")
            ipk_s = max(range(len(ds)), key=lambda i: ds[i] if 0 <= tm[i] <= 230 else -9)
            ipk_h = max(range(len(dh)), key=lambda i: dh[i] if 0 <= tm[i] <= 230 else -9)
            ax.plot([tm[ipk_s]], [ds[ipk_s]], "o", color=NAVY, ms=3)
            ax.plot([tm[ipk_h]], [dh[ipk_h]], "s", color=ORANGE, ms=3)
            ax.legend(loc="lower left", frameon=False, fontsize=5.8)
        else:
            ax.plot(th, vals, color=col, lw=1.0)
            for t, lab2 in marks:
                j = min(range(len(th)), key=lambda i: abs(th[i] - t))
                ax.plot([t], [vals[j]], "o", color=NAVY if col == ORANGE else ORANGE, ms=3, zorder=5)
        for t, lab2 in marks:
            ax.axvline(t, color=GREY, lw=0.5, ls=":")
        ax.set_xlim(0, 230)
        ax.set_xlabel("crank angle (deg)", fontsize=7)
        ax.set_ylabel(lab, fontsize=7)
        ax.tick_params(labelsize=6.5)
        if k == 0:
            for t, lab2 in marks:
                ax.text(t / 230.0, 1.03, lab2 + "$^\\circ$", fontsize=6, color=GREY,
                        ha="center", va="bottom", transform=ax.transAxes)
            ax.text(-0.15, 1.16, "(b)", transform=ax.transAxes, fontsize=9, fontweight="bold")
    save(fig, "fig5_poses.png")


# --------------------------------------------------------- Fig. 8 field availability
def fig8():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 2.8), gridspec_kw={"width_ratios": [1.6, 1]})
    grid(a, axis="y")
    grid(b, axis="y")
    fields = ["F2 type", "F7 gap record", "F3 axis", "F4 layer", "F5 driver", "F6 event"]
    v16 = [1.000, 0.797, 0.468, 0.482, 0.364, 0.070]
    vA = [0.985, 0.819, 0.326, 0.293, 0.208, 0.134]
    vB = [0.985, 0.843, 0.321, 0.330, 0.204, 0.102]
    x = range(len(fields))
    w = 0.26
    a.bar([i - w for i in x], v16, w, color=PALE, edgecolor=BLUE, lw=0.6, label="16 patents")
    a.bar(list(x), vA, w, color=BLUE, label="66 patents, run A")
    a.bar([i + w for i in x], vB, w, color=NAVY, label="66 patents, run B")
    a.set_xticks(list(x))
    a.set_xticklabels(fields, rotation=20, ha="right")
    a.set_ylabel("availability")
    a.set_ylim(0, 1.1)
    a.legend(frameon=False, loc="upper right", ncol=1)
    a.text(-0.11, 1.04, "(a)", transform=a.transAxes, fontsize=9, fontweight="bold")

    lab = ["all four", "two or three", "one or none"]
    val = [7, 21, 38]
    cols = [NAVY, BLUE, PALE]
    b.bar(lab, val, color=cols, edgecolor=NAVY, lw=0.6, width=0.6)
    for i, v in enumerate(val):
        b.text(i, v + 1, str(v), ha="center", fontsize=8)
    b.set_ylabel("patents")
    b.set_ylim(0, 45)
    b.tick_params(axis="x", labelsize=7.5)
    b.text(-0.22, 1.04, "(b)", transform=b.transAxes, fontsize=9, fontweight="bold")
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig3_availability.png")


# -------------------------------------------------------------- Fig. 8 clearance
def fig8c():
    tr = {"70_ratchet_wheel": "ratchet wheel", "71_pawl": "pawl", "09_jaw": "clamping plate",
          "09b_second_jaw": "second plate", "69_arc_rack": "arc rack", "66_first_rack": "first rack",
          "13_second_link": "second rod", "02_frame": "frame", "72_spring": "spring",
          "67_first_gear": "first gear"}
    rows = list(csv.DictReader(open(os.path.join(HERE, "n1_clearance.csv"), encoding="utf-8-sig")))
    thetas = sorted(set(int(r["theta"]) for r in rows))
    pairs = []
    for r in rows:
        k = tuple(sorted((tr[r["part_a"]], tr[r["part_b"]])))
        if k not in pairs:
            pairs.append(k)
    M = [[None] * len(thetas) for _ in pairs]
    req = [None] * len(pairs)
    for r in rows:
        k = tuple(sorted((tr[r["part_a"]], tr[r["part_b"]])))
        i, j = pairs.index(k), thetas.index(int(r["theta"]))
        M[i][j] = float(r["clearance"])
        req[i] = float(r["required"])
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    im = ax.imshow(M, cmap="Blues", aspect="auto", vmin=0, vmax=40)
    for i in range(len(pairs)):
        for j in range(len(thetas)):
            v = M[i][j]
            flag = v < req[i]
            ax.text(j, i, f"{v:.0f}" if v >= 10 else f"{v:.1f}", ha="center", va="center",
                    fontsize=7, color="white" if v > 24 else "black",
                    fontweight="bold" if flag else "normal")
    ax.set_xticks(range(len(thetas)))
    ax.set_xticklabels([str(t) for t in thetas])
    ax.set_yticks(range(len(pairs)))
    ax.set_yticklabels([f"{p[0]} / {p[1]}" for p in pairs], fontsize=7)
    ax.set_xlabel("crank angle (deg)")
    ax.set_title("minimum distance (mm)", fontsize=7)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("mm", fontsize=8)
    fig.tight_layout()
    save(fig, "fig8_clearance.png")


# ------------------------------------------------- Fig. 9 configuration comparison
def _autocrop(im, pad=10):
    from PIL import ImageChops
    im = im.convert("RGB")
    bbox = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    if bbox:
        im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                      min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad)))
    return im


def fig9():
    poses = Image.open(os.path.join(HERE, "fig_3d_poses.png"))
    w, h = poses.size
    im_old = _autocrop(poses.crop((0, h // 2, w // 2, h)))
    lock = Image.open(os.path.join(HERE, "fig_n1_lock.png"))
    w2, h2 = lock.size
    lock = lock.crop((0, int(h2 * 0.1), w2, h2))
    im_new = _autocrop(lock.crop((w2 // 2, 0, w2, lock.height)))

    fig = plt.figure(figsize=(7.2, 4.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 2.4], height_ratios=[1, 1],
                          hspace=0.55, wspace=0.12, left=0.02, right=0.98,
                          top=0.93, bottom=0.2)
    t1 = fig.add_subplot(gs[0, 0]); t1.imshow(im_old); t1.axis("off")
    t2 = fig.add_subplot(gs[1, 0]); t2.imshow(im_new); t2.axis("off")
    t1.set_title("patent configuration", fontsize=7.5, color=NAVY)
    t2.set_title("redesigned configuration", fontsize=7.5, color=NAVY)

    a = fig.add_subplot(gs[0, 1])
    b = fig.add_subplot(gs[1, 1], sharex=a)
    krows = list(csv.DictReader(open(os.path.join(HERE, "kinematics.csv"), encoding="utf-8-sig")))
    kth = [float(r["theta"]) - 57.0 for r in krows]
    ks = [float(r["s"]) for r in krows]
    rel = next(t for t, v in zip(kth, ks) if t > 76 and v >= 62.36 + 38.11)
    rel = round(rel)
    margin = rel - 76
    for ax in (a, b):
        ax.set_xlim(0, 232)
        ax.set_ylim(0, 3.1)
        ax.set_yticks([])
        grid(ax, axis="x")
        for sp in ("left", "right", "top"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7)
    a.axvspan(81, 123.5, color=PALE, zorder=0)
    a.broken_barh([(0, 164)], (1.85, 0.4), facecolors=ORANGE, alpha=0.85)
    a.broken_barh([(0, 165)], (0.75, 0.4), facecolors=NAVY, alpha=0.9)
    a.plot([81], [0.95], "o", color=ORANGE, ms=5, zorder=5)
    a.plot([165], [0.95], "s", color="white", mec=NAVY, ms=5, zorder=5)
    a.plot([123.5], [2.05], "s", color="white", mec=ORANGE, ms=5, zorder=5)
    a.text(2, 2.42, "guide rod, presses rope", fontsize=6.8, color=ORANGE)
    a.text(2, 1.32, "clamping plate, releases rope", fontsize=6.8, color=NAVY)
    a.text(81, 0.32, "release, 81$^\\circ$", fontsize=6.5, color=ORANGE, ha="center")
    a.text(165, 0.32, "plate closed, 165$^\\circ$", fontsize=6.5, color=NAVY, ha="right")
    a.text(123.5, 1.62, "hold, 123.5$^\\circ$", fontsize=6.5, color=ORANGE, ha="center")
    a.annotate("", xy=(123.5, 2.78), xytext=(81, 2.78),
               arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=0.8))
    a.text(102, 2.86, "rope free before hold, $\\Delta$ = 42.5$^\\circ$",
           fontsize=6.8, color=ORANGE, ha="center")
    a.text(-0.055, 1.06, "(a)", transform=a.transAxes, fontsize=9, fontweight="bold")

    b.broken_barh([(0, 164)], (1.85, 0.4), facecolors=ORANGE, alpha=0.85)
    b.broken_barh([(0, 76)], (0.75, 0.4), facecolors=PALE, edgecolor=NAVY,
                  hatch="///", lw=0.4)
    b.broken_barh([(76, 90)], (0.75, 0.4), facecolors=NAVY, alpha=0.9)
    b.broken_barh([(166, 64)], (0.75, 0.4), facecolors=GREY, alpha=0.55)
    b.plot([76], [0.95], "o", color="white", mec=NAVY, mew=1.4, ms=5, zorder=5)
    b.plot([rel], [0.95], "o", color=ORANGE, ms=5, zorder=5)
    b.plot([123.5], [2.05], "s", color="white", mec=ORANGE, ms=5, zorder=5)
    b.plot([166], [0.95], "s", color="white", mec=NAVY, ms=5, zorder=5)
    b.text(2, 2.42, "guide rod, presses rope", fontsize=6.8, color=ORANGE)
    b.text(76, 1.72, "clamp contact, 76$^\\circ$", fontsize=6.5, color=NAVY, ha="center")
    b.text(38, 1.32, "idle stroke, $\\varphi$ = 0", fontsize=6.5, color=NAVY, ha="center")
    b.text(121, 1.32, "locking, 90$^\\circ$ span", fontsize=6.5, color=NAVY, ha="center")
    b.text(198, 1.32, "ratchet hold", fontsize=6.5, color=GREY, ha="center")
    b.text(123.5, 1.62, "hold, 123.5$^\\circ$", fontsize=6.5, color=ORANGE, ha="center")
    b.text(rel, 0.32, f"release, {rel}$^\\circ$", fontsize=6.5, color=ORANGE, ha="center")
    b.annotate("", xy=(123.5, 2.78), xytext=(rel, 2.78),
               arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=0.8))
    b.text((rel + 123.5) / 2, 2.86, "rope free before hold, $\\Delta$ = 18.5$^\\circ$",
           fontsize=6.8, color=ORANGE, ha="center")
    b.set_xlabel("crank angle from home (deg)")
    b.text(-0.055, 1.06, "(b)", transform=b.transAxes, fontsize=9, fontweight="bold")

    save(fig, "fig9_compare.png")


if __name__ == "__main__":
    fig2()
    fig3()
    fig4()
    fig5()
    fig7()
    fig8()
    fig8c()
    fig9()
