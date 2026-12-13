# -*- coding: utf-8 -*-
"""Three novelty-defence figures: capability audit, representation contrast, mechanism evolution.
Style matches make_figs.py: Times New Roman, navy/blue/pale/deep-red, black text, grey grid."""
import csv, json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Wedge, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
plt.rcParams.update({
    "font.family": "Times New Roman", "mathtext.fontset": "stix",
    "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.linewidth": 0.6, "savefig.dpi": 300, "axes.unicode_minus": False,
})
NAVY, BLUE, PALE, RED, GREY = "#1F3864", "#2E75B6", "#DEEAF6", "#C00000", "#7F7F7F"


def save(fig, name):
    import matplotlib.text as mtext
    for t in fig.findobj(mtext.Text):
        t.set_color("black")
    p = os.path.join(HERE, name)
    fig.savefig(p, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("saved", p)


def grid(ax, axis="both"):
    ax.set_axisbelow(True)
    ax.grid(True, axis=axis, color="#D9D9D9", lw=0.4)


# ============================================================ Fig A capability audit
def figA():
    fig = plt.figure(figsize=(7.2, 3.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.85, 1], wspace=0.28)
    ax = fig.add_subplot(gs[0, 0])
    ax.axis("off")
    classes = [
        ("Reaction self-synchronisation", "No", "No", 0),
        ("Gear-pair clamping", "No", "No", 0),
        ("Hydraulic pressure equalisation", "No", "No", 0),
        ("Deliberate phase offset", "Yes", "No", 1),
        ("Measure-and-adjust ratio coupling", "No", "No", 0),
        ("Dual-shaft decoupling", "No", "No", 0),
        ("Designable phase coupling (case)", "Yes", "Yes", 3),
    ]
    cols = ["Phase\ndesignable", "Order\nconflict", "Decisive\ncomputations"]
    n = len(classes)
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.6, n + 0.9)
    ax.text(0.0, n + 0.45, "Mechanism class", fontsize=8, fontweight="bold", va="center")
    ax.text(5.55, n + 0.45, cols[0], fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(7.15, n + 0.45, cols[1], fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(8.95, n + 0.45, cols[2], fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.plot([0, 10], [n + 0.05, n + 0.05], color=NAVY, lw=0.8)
    for i, (name, ph, oc, k) in enumerate(classes):
        y = n - 1 - i
        hard = (k == 3)
        if hard:
            ax.add_patch(Rectangle((0, y - 0.42), 10, 0.84, fc=PALE, ec="none", zorder=0))
        ax.text(0.05, y, name, fontsize=7.3, va="center",
                fontweight="bold" if hard else "normal")
        ax.text(5.55, y, ph, fontsize=7.5, ha="center", va="center",
                color=RED if ph == "Yes" else "black")
        ax.text(7.15, y, oc, fontsize=7.5, ha="center", va="center",
                color=RED if oc == "Yes" else "black")
        lab = {0: "none", 1: "event angle", 3: "all three"}[k]
        ax.add_patch(FancyBboxPatch((8.05, y - 0.26), 1.8, 0.52,
                     boxstyle="round,pad=0.02", fc=RED if hard else "white",
                     ec=NAVY if hard else GREY, lw=0.6))
        ax.text(8.95, y, lab, fontsize=7, ha="center", va="center",
                color="white" if hard else "black", fontweight="bold" if hard else "normal")
        ax.plot([0, 10], [y - 0.42, y - 0.42], color="#D9D9D9", lw=0.4)
    ax.text(-0.02, 1.02, "(a)", transform=ax.transAxes, fontsize=9, fontweight="bold")

    b = fig.add_subplot(gs[0, 1])
    grid(b, axis="y")
    labs = ["conjunction or\nparallel", "symmetric\noutputs", "opposed outputs,\norder matters"]
    vals = [6, 1, 1]
    cols = [GREY, BLUE, RED]
    bars = b.bar(range(3), vals, color=cols, edgecolor=NAVY, lw=0.6, width=0.62)
    for i, v in enumerate(vals):
        b.text(i, v + 0.12, str(v), ha="center", fontsize=8, fontweight="bold")
    b.set_xticks(range(3))
    b.set_xticklabels(labs, fontsize=6.6)
    b.set_ylabel("simultaneity assertions")
    b.set_ylim(0, 7.2)
    b.set_title("8 assertions in 4 of 66 patents", fontsize=7.5)
    b.text(-0.22, 1.02, "(b)", transform=b.transAxes, fontsize=9, fontweight="bold")
    save(fig, "fig10_capability.png")


# ============================================================ Fig B representation contrast
def figB():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 4.6))
    for ax in (a, b):
        ax.set_xlim(-0.6, 10.4); ax.set_ylim(0, 11); ax.axis("off")

    nodes = {"turntable (63)": (3.0, 9.7), "first rod (64)": (3.0, 7.9),
             "first rack (66)": (3.0, 6.1), "arc rack (69)": (3.0, 4.3),
             "clamping plate (9)": (3.0, 2.5), "guide rod (14)": (8.0, 7.9)}
    edges = [("turntable (63)", "first rod (64)", "R"),
             ("first rod (64)", "first rack (66)", "P"),
             ("first rack (66)", "arc rack (69)", "G"),
             ("arc rack (69)", "clamping plate (9)", "FIX"),
             ("turntable (63)", "guide rod (14)", "R")]

    def draw_nodes(ax, slot):
        for name, (x, y) in nodes.items():
            ax.add_patch(FancyBboxPatch((x - 1.45, y - 0.32), 2.9, 0.64,
                         boxstyle="round,pad=0.02", fc=PALE if slot else "white",
                         ec=NAVY, lw=0.7))
            ax.text(x, y, name, fontsize=6.2, ha="center", va="center")

    def draw_edges(ax, slot):
        pred = {"R": "revolute joint", "P": "sliding joint", "G": "meshes with", "FIX": "fixed to"}
        for s, d, t in edges:
            (x1, y1), (x2, y2) = nodes[s], nodes[d]
            col = RED if (slot and (s, d) == ("turntable (63)", "first rod (64)")) else (NAVY if slot else GREY)
            ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                        mutation_scale=9, color=col, lw=1.3 if col == RED else 0.9,
                        shrinkA=7, shrinkB=7))
            if x1 == x2:
                lx, ly, ha = x1 + 0.45, (y1 + y2) / 2, "left"
            else:
                lx, ly, ha = (x1 + x2) / 2 + 0.7, (y1 + y2) / 2 + 0.62, "center"
            lab = t if slot else pred[t]
            ax.text(lx, ly, lab, fontsize=6.2 if slot else 6.0, color=col, ha=ha, va="center")

    # (a) triple / SAO
    draw_nodes(a, False); draw_edges(a, False)
    a.text(5.0, 10.6, "(a) knowledge triple / SAO", fontsize=8.5, fontweight="bold", ha="center")
    a.add_patch(FancyBboxPatch((0.3, 0.2), 9.4, 1.55, boxstyle="round,pad=0.05",
                fc="#F2F2F2", ec=GREY, lw=0.6))
    a.text(0.5, 1.5, "keeps subject, predicate, object", fontsize=6.8, va="top")
    a.text(0.5, 1.02, "drops axis, layer, driver, event, unstated quantity", fontsize=6.8, va="top", color=RED)
    a.text(0.5, 0.55, "no event and no axis, so the interval cannot be computed", fontsize=6.8, va="top", color=RED)

    # (b) configuration slot
    draw_nodes(b, True); draw_edges(b, True)
    b.text(5.0, 10.6, "(b) configuration slot", fontsize=8.5, fontweight="bold", ha="center")
    b.add_patch(FancyBboxPatch((4.55, 3.6), 5.35, 2.05, boxstyle="round,pad=0.05",
                fc=PALE, ec=RED, lw=0.7))
    b.text(4.72, 5.42, "red joint carries F1 to F7", fontsize=6.6, va="top", fontweight="bold")
    b.text(4.72, 4.97, "F1 endpoints, F3 axis, F6 event", fontsize=6.1, va="top")
    b.text(4.72, 4.55, "F7 records the unstated rod length", fontsize=6.1, va="top")
    b.text(4.72, 4.13, "the fields the triple drops", fontsize=6.1, va="top", color=RED)
    b.add_patch(FancyBboxPatch((0.3, 0.2), 9.4, 1.55, boxstyle="round,pad=0.05",
                fc=PALE, ec=NAVY, lw=0.6))
    b.text(0.5, 1.5, r"$\Delta=\theta_B-\theta_A$ on the graph", fontsize=7.2, va="top", fontweight="bold")
    b.text(0.5, 1.02, r"release $81^\circ$, hold $123.5^\circ$", fontsize=6.8, va="top")
    b.text(0.5, 0.55, r"the claim is false by $42.5^\circ$, computable", fontsize=6.8, va="top", color=RED)
    save(fig, "fig11_repcontrast.png")


# ============================================================ Fig C mechanism evolution
def _balloon(ax, n, x, y):
    ax.add_patch(Circle((x, y), 0.20, fc="white", ec=NAVY, lw=0.7, zorder=6))
    ax.text(x, y, str(n), fontsize=5.6, ha="center", va="center", zorder=7)


def _mech(ax, redesigned):
    ax.set_xlim(0, 10); ax.set_ylim(0, 9.0); ax.set_aspect("equal"); ax.axis("off")
    # frame / ground
    ax.plot([0.4, 9.6], [2.6, 2.6], color=GREY, lw=1.0)
    for k in range(24):
        x = 0.5 + 0.38 * k
        ax.plot([x, x - 0.18], [2.6, 2.42], color=GREY, lw=0.5)
    # turntable
    ax.add_patch(Circle((2.3, 5.6), 1.5, fc="white", ec=NAVY, lw=1.2))
    pin1 = (2.3 + 1.0 * math.cos(math.radians(45)), 5.6 + 1.0 * math.sin(math.radians(45)))
    pin2 = (2.3 + 1.0 * math.cos(math.radians(235)), 5.6 + 1.0 * math.sin(math.radians(235)))
    ax.add_patch(Circle(pin1, 0.09, fc=RED, ec=RED, zorder=5))
    ax.add_patch(Circle(pin2, 0.09, fc=RED, ec=RED, zorder=5))
    # first rod + rack
    ax.plot([pin1[0], 5.0], [pin1[1], 7.0], color=NAVY, lw=1.6)
    ax.add_patch(Rectangle((5.0, 6.75), 1.9, 0.5, fc=PALE, ec=NAVY, lw=0.9))
    for k in range(8):
        ax.plot([5.12 + 0.22 * k] * 2, [6.75, 6.6], color=NAVY, lw=0.5)
    # arc rack
    if redesigned:
        ax.add_patch(Wedge((7.7, 5.6), 1.1, 200, 340, fc=PALE, ec=NAVY, lw=1.0))
        ax.add_patch(Wedge((7.7, 5.6), 1.1, 340, 560, fc="white", ec=GREY, lw=0.7, ls="--"))
        for k in range(8):
            ang = math.radians(200 + k * 18)
            ax.plot([7.7 + 1.1 * math.cos(ang), 7.7 + 1.24 * math.cos(ang)],
                    [5.6 + 1.1 * math.sin(ang), 5.6 + 1.24 * math.sin(ang)], color=NAVY, lw=0.6)
    else:
        ax.add_patch(Wedge((7.7, 5.6), 1.1, 200, 560, fc=PALE, ec=NAVY, lw=1.0))
        for k in range(20):
            ang = math.radians(200 + k * 18)
            ax.plot([7.7 + 1.1 * math.cos(ang), 7.7 + 1.24 * math.cos(ang)],
                    [5.6 + 1.1 * math.sin(ang), 5.6 + 1.24 * math.sin(ang)], color=NAVY, lw=0.6)
    # clamp + rope + workpiece
    ax.add_patch(Rectangle((8.9, 5.2), 1.0, 0.8, fc="white", ec=NAVY, lw=1.0))
    ax.plot([9.4, 9.4], [5.2, 3.4], color=GREY, lw=0.9, ls="--")
    ax.add_patch(Circle((9.4, 3.3), 0.12, fc="white", ec=GREY, lw=0.8))
    ax.add_patch(Rectangle((8.6, 2.75), 1.3, 0.35, fc="#F2F2F2", ec=GREY, lw=0.7))
    # guide rod + slider + rail
    ax.plot([pin2[0], 1.7], [pin2[1], 3.2], color=RED, lw=1.6)
    ax.add_patch(Rectangle((1.45, 2.9), 0.5, 0.6, fc=PALE, ec=RED, lw=0.9))
    ax.plot([1.7, 1.7], [2.6, 4.3], color=GREY, lw=0.7, ls=":")
    if redesigned:
        ax.add_patch(Circle((6.3, 3.6), 0.55, fc="white", ec=GREY, lw=0.9))
        for k in range(10):
            ang = math.radians(k * 36)
            ax.plot([6.3 + 0.55 * math.cos(ang), 6.3 + 0.68 * math.cos(ang)],
                    [3.6 + 0.55 * math.sin(ang), 3.6 + 0.68 * math.sin(ang)], color=GREY, lw=0.6)
        ax.plot([6.85, 7.3], [4.0, 4.4], color=GREY, lw=1.1)
        ax.plot([7.3, 7.45, 7.3, 7.45, 7.3], [3.9, 3.75, 3.6, 3.45, 3.3], color=GREY, lw=0.8)
    # balloons
    _balloon(ax, 1, 2.3, 5.6)
    _balloon(ax, 2, 4.0, 6.65)
    _balloon(ax, 3, 5.9, 7.0)
    _balloon(ax, 4, 7.7, 5.6)
    _balloon(ax, 5, 9.4, 5.6)
    _balloon(ax, 6, 1.7, 3.2)
    if redesigned:
        _balloon(ax, 7, 6.3, 3.6)
        _balloon(ax, 8, 7.15, 4.25)
        _balloon(ax, 9, 9.4, 4.2)
        _balloon(ax, 10, 7.0, 4.75)
    else:
        _balloon(ax, 7, 9.4, 4.2)
        _balloon(ax, 8, 0.8, 2.6)
    # legend strip
    ax.plot([0.2, 9.8], [2.3, 2.3], color="#D9D9D9", lw=0.5)
    if redesigned:
        entries = ["turntable, input crank", "first rod", "first rack",
                   "arc rack, R = 24.3 mm", "clamping plate", "guide rod, second chain",
                   "ratchet", "pawl + spring", "rope to workpiece", "idle sector, first 45%"]
    else:
        entries = ["turntable, input crank", "first rod", "first rack",
                   "arc rack, R = 44.1 mm", "clamping plate", "guide rod, second chain",
                   "rope to workpiece", "frame / ground"]
    for i, e in enumerate(entries):
        col = i // 5
        row = i % 5
        x = 0.3 + col * 4.9
        y = 2.0 - row * 0.40
        ax.text(x, y, "%d  %s" % (i + 1, e), fontsize=5.9, va="center")


def figC():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 4.4))
    _mech(a, False)
    a.set_title("(a) patent configuration", fontsize=8.5, fontweight="bold", color=NAVY)
    a.text(5.0, 8.5, r"release $81^\circ$ before hold $123.5^\circ$, $\Delta=42.5^\circ$",
           fontsize=6.6, ha="center", color=RED)
    _mech(b, True)
    b.set_title("(b) redesigned configuration", fontsize=8.5, fontweight="bold", color=NAVY)
    b.text(5.0, 8.5, r"release $105^\circ$ before hold $123.5^\circ$, $\Delta=18.5^\circ$, order by teeth",
           fontsize=6.6, ha="center", color=NAVY)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.02, wspace=0.06)
    save(fig, "fig12_mechevol.png")


if __name__ == "__main__":
    figA(); figB(); figC()