# -*- coding: utf-8 -*-
"""Figure 13 and the numbers for the second case, CN116767425B.

Panel (a) the event sequence of the claim with the enforcement of each transition
Panel (b) holding force against pad diameter at 80 kPa, with the case A duty
Panel (c) hold horizon against leak rate for two sealed volumes, log axes
"""
import os, csv, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from matplotlib import rcParams

HERE = os.path.dirname(os.path.abspath(__file__))
rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 7.4,
    "axes.linewidth": 0.6,
    "savefig.dpi": 300,
    "axes.unicode_minus": False,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
})
NAVY, BLUE, PALE, ORANGE, GREY = "#1F3864", "#2E75B6", "#DEEAF6", "#C00000", "#7F7F7F"
GRID = "#D9D9D9"

DP = 80e3            # Pa, working vacuum
F_DUTY = 50e3        # N, the mooring duty of case A
N_PAD = 8


def force(d_mm, n=N_PAD, dp=DP):
    return n * dp * math.pi * (d_mm / 1000.0) ** 2 / 4.0


def diameter_for(f, n=N_PAD, dp=DP):
    return 1000.0 * math.sqrt(4.0 * f / (n * dp * math.pi))


def t_evac(v_l, s_lps, p_kpa, p0=101.325):
    return (v_l / s_lps) * math.log(p0 / p_kpa)


def t_hold(v_l, q, dp=DP):
    return (v_l * 1e-3) * dp / q


d_need = diameter_for(F_DUTY)
a_need = F_DUTY / DP
f8_100 = force(100)
t_evac_20 = t_evac(2.0, 10.0, 20.0)
v24 = 0.1 * 86400.0 / DP        # m3 needed for 24 h at 0.1 Pa m3/s
t13 = 5000.0 * 5e-3 / (2 * math.pi * 0.30)   # N m, screw torque if the vent lags

rows = [
    ("Sealed area required by the 50 kN duty", round(a_need, 4), "m2", "computed"),
    ("Pad diameter required at eight points", round(d_need, 1), "mm", "computed"),
    ("Holding force of eight pads of 100 mm", round(f8_100, 0), "N", "computed"),
    ("Ratio of the duty to eight pads of 100 mm", round(F_DUTY / f8_100, 1), "-", "computed"),
    ("Evacuation time to 20 kPa absolute", round(t_evac_20, 3), "s", "computed, 2 L at 10 L/s"),
    ("Sealed volume for a 24 h hold at 0.1 Pa m3/s", round(v24, 4), "m3", "computed"),
    ("Screw torque if the vent lags by 5 mm", round(t13, 1), "N m", "computed, 5 mm lead, 0.30 efficiency"),
]

with open(os.path.join(HERE, "case2_b.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["item", "value", "unit", "note"])
    w.writerows(rows)
for r in rows:
    print(r)

fig, axes = plt.subplots(1, 3, figsize=(7.24, 2.42))
ax = axes[0]

# ---------------- panel (a): the sequence and what enforces it ----------------
ax.set_xlim(0, 11.7)
ax.set_ylim(0, 10)
ax.axis("off")
steps = [("seat", 8.6, "the operator, by hand", ORANGE),
         ("evacuate", 6.4, "a check valve", NAVY),
         ("hold", 4.2, "", NAVY),
         ("vent and\nretract", 2.0, "a spring rod, stroke unstated", NAVY)]
for i, (label, y, note, col) in enumerate(steps):
    ax.add_patch(Rectangle((0.2, y - 0.62), 3.1, 1.24, fc=PALE, ec=NAVY, lw=0.7))
    ax.text(1.75, y, label, ha="center", va="center", fontsize=6.4, color=NAVY, linespacing=1.15)
    if i < len(steps) - 1:
        ax.add_patch(FancyArrowPatch((1.75, y - 0.66), (1.75, steps[i + 1][1] + 0.66),
                                     arrowstyle="-|>", mutation_scale=7,
                                     lw=0.8, color=steps[i + 1][3],
                                     ls="--" if steps[i + 1][3] == ORANGE else "-"))
    if note:
        ax.text(3.55, y, note, ha="left", va="center", fontsize=6.5,
                color=col, linespacing=1.25)
ax.text(0.2, 0.35, "the first transition is left to the operator", fontsize=6.4, color=GREY, ha="left")
ax.set_title("(a) event order of the claim", fontsize=7.6, color="black", pad=3)

# ---------------- panel (b): force against diameter ----------------
ax = axes[1]
ds = [40 + k for k in range(461)]
ax.plot(ds, [force(d) / 1e3 for d in ds], color=NAVY, lw=1.1)
ax.plot(ds, [force(d, 16) / 1e3 for d in ds], color=BLUE, lw=0.9, ls="--")
ax.axhline(F_DUTY / 1e3, color=ORANGE, lw=0.9, ls="-")
ax.text(52, F_DUTY / 1e3 + 3.6, "case A duty, 50 kN", fontsize=6.5, color=ORANGE)
ax.plot([d_need], [F_DUTY / 1e3], "o", ms=3.4, mfc=ORANGE, mec=ORANGE, zorder=5)
ax.annotate("%.0f mm" % d_need, (d_need, F_DUTY / 1e3), textcoords="offset points",
            xytext=(7, -10), fontsize=6.5, color=ORANGE)
ax.text(178, 7.4, "eight pads", fontsize=6.4, color=NAVY)
ax.annotate("", xy=(158, 11.5), xytext=(186, 8.0),
            arrowprops=dict(arrowstyle="-", color=NAVY, lw=0.5))
ax.text(178, 27.2, "sixteen pads", fontsize=6.4, color=BLUE)
ax.annotate("", xy=(158, 23.0), xytext=(186, 27.8),
            arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.5))
ax.set_xlabel("pad diameter (mm)")
ax.set_ylabel("holding force (kN)")
ax.set_xlim(40, 500)
ax.set_ylim(0, 90)
ax.grid(color=GRID, lw=0.5)
ax.set_title("(b) force at 80 kPa", fontsize=7.6, pad=3)

# ---------------- panel (c): hold horizon ----------------
ax = axes[2]
qs = [10 ** (-2 + 0.02 * k) for k in range(151)]
ax.loglog(qs, [t_hold(2.0, q) for q in qs], color=NAVY, lw=1.1)
ax.loglog(qs, [t_hold(v24 * 1e3, q) for q in qs], color=BLUE, lw=1.0, ls="--")
ax.axhline(86400, color=GREY, lw=0.6, ls=":")
ax.text(1.4, 1.15e5, "24 h", fontsize=6.4, color=GREY, ha="right")
ax.text(5.4, 6.8e2, "108 L", fontsize=6.5, color=BLUE, ha="right")
ax.text(5.4, 62, "2 L", fontsize=6.5, color=NAVY, ha="right")
ax.set_xlabel("leak rate $Q$ (Pa m$^3$/s)")
ax.set_ylabel("hold horizon (s)")
ax.set_xlim(1e-2, 10)
ax.set_ylim(1, 1e6)
ax.grid(color=GRID, lw=0.5, which="major")
ax.set_title("(c) a hold that decays", fontsize=7.6, pad=3)

fig.subplots_adjust(wspace=0.34)
p = os.path.join(HERE, "fig13_case2.png")
fig.savefig(p, bbox_inches="tight", pad_inches=0.03)
print("saved", p)

