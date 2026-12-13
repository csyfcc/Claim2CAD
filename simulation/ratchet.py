#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""N1 fail-safe element (ratchet and pawl): the quantitative check

Input : design tension of the mooring rope T, lever arm of the jaw hinge r_j, ratchet radius r_r,
        pressure angle of the tooth flank alpha
Output: release torque, normal force, tooth flank contact and root bending stress,
        self-locking margin, pawl spring preload
Figure: fig11_ratchet, the tooth flank free body on the left, the utilisation on the right
"""
import os
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10
plt.rcParams['savefig.dpi'] = 300
C1, C2, C3 = '#7b2d8e', '#12876f', '#b03a2e'

# ---------------------------------------------------------------- design input
T = 50e3              # design tension of the rope, N, the order of the working load of a small to medium mooring line
R_J = 128.4e-3        # lever arm from the jaw hinge H to the rope contact point, m (= JAW_L)
R_R = 60e-3           # root circle radius of the ratchet wheel, m
ALPHA = 8.0           # pressure angle of the tooth flank against the radial line, deg
MU = 0.15             # dry friction coefficient, steel on steel
B, H_T, T_ROOT = 60e-3, 10e-3, 20e-3   # tooth width, tooth height, root thickness, m

# ---------------------------------------------------------------- loads
M_OPEN = T * R_J
a = math.radians(ALPHA)
N = M_OPEN / (R_R * math.cos(a))
F_T = N * math.cos(a)          # tangential component, the one that resists rotation
F_R = N * math.sin(a)          # radial component, the one that pushes the pawl outwards
F_FRIC = MU * N
A_BEAR = B * H_T
SIG_BEAR = N / A_BEAR
SIG_BEND = 6 * F_T * H_T / (B * T_ROOT ** 2)
A_SELF = math.degrees(math.atan(MU))
SPRING = 300.0                 # force holding the pawl on the tooth, N, friction and inertia plus 50 per cent

print(f'release torque M = {M_OPEN/1e3:.2f} kN m')
print(f'normal force N = {N/1e3:.1f} kN (tangential {F_T/1e3:.1f}, radial {F_R/1e3:.1f})')
print(f'tooth flank contact {SIG_BEAR/1e6:.0f} MPa over {A_BEAR*1e6:.0f} mm2')
print(f'tooth root bending {SIG_BEND/1e6:.0f} MPa')
print(f'self-locking limit arctan(mu) = {A_SELF:.2f} deg, working pressure angle {ALPHA:.1f} deg -> '
      + ('self-locking holds' if ALPHA < A_SELF else 'does not self-lock'))
print(f'friction hold {F_FRIC/1e3:.1f} kN against radial splay {F_R/1e3:.1f} kN -> '
      f'margin {(F_FRIC/F_R-1)*100:.0f} per cent')

# ---------------------------------------------------------------- check table
ITEMS = [
    ('tooth flank contact stress', SIG_BEAR / 1e6, 400.0, 'MPa'),
    ('tooth root bending stress', SIG_BEND / 1e6, 300.0, 'MPa'),
    ('tooth pressure angle', ALPHA, A_SELF, '°'),
    ('pawl splay load', F_R / 1e3, F_FRIC / 1e3, 'kN'),
]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0),
                               gridspec_kw=dict(width_ratios=[1, 1.15]))

# ---- left: free body of one tooth, x radial and y tangential
ax1.set_aspect('equal')
hw, hh = 1.0, 0.30
ax1.fill([0, hw, hw, 0.0], [0, 0, -hh, -hh], color='0.94', ec='0.6', lw=1.0, zorder=1)
# the flank makes the angle alpha with the radius
L = 1.0
fx, fy = L * math.cos(a), L * math.sin(a)
ax1.plot([0, fx], [0, fy], color=C1, lw=2.4, zorder=3)
# the pawl, pressed on the flank
m, n_ = 0.45, 0.45
cp = np.array([m * fx, m * fy])
nv = np.array([-math.sin(a), math.cos(a)])
LEN = 0.62
ax1.add_patch(FancyArrowPatch(cp, cp + nv * LEN, arrowstyle='-|>', mutation_scale=15,
                              color=C3, lw=2.2, zorder=5))
ax1.text(*(cp + nv * (LEN + 0.05) + np.array([-0.05, 0.0])), '$N$', color=C3, fontsize=12)
# the two components
ax1.plot([cp[0], cp[0] + nv[0] * LEN], [cp[1], cp[1]], color=C2, lw=1.6,
         ls=(0, (3, 2)))
ax1.plot([cp[0] + nv[0] * LEN, cp[0] + nv[0] * LEN], [cp[1], cp[1] + nv[1] * LEN],
         color='0.35', lw=1.4, ls=(0, (3, 2)))
ax1.add_patch(FancyArrowPatch(cp, (cp[0], cp[1] + nv[1] * LEN), arrowstyle='-|>',
                              mutation_scale=12, color='0.35', lw=1.6))
ax1.text(cp[0] + 0.035, cp[1] + nv[1] * (LEN + 0.02), '$N\\cos\\alpha\\approx0.99N$',
         fontsize=9.2, color='0.3')
ax1.annotate('$N\\sin\\alpha\\approx0.14N$\n(radial, pushes the pawl out)',
             xy=(cp[0] + nv[0] * LEN * 0.9, cp[1]), xytext=(-0.28, 0.30),
             fontsize=9.2, color=C2,
             arrowprops=dict(arrowstyle='->', color=C2, lw=.9))
# radial direction plus the angle alpha
ax1.annotate('', xy=(1.28, 0), xytext=(0, 0),
             arrowprops=dict(arrowstyle='-|>', color='0.62', lw=1.0, ls=':'))
ax1.text(1.30, -0.02, 'radial direction', fontsize=8.5, color='0.45', va='top')
ax1.add_patch(Arc((0, 0), 0.42, 0.42, theta1=0, theta2=ALPHA * 3.2, color=C1, lw=1.0))
ax1.text(0.24, 0.055, r'$\alpha$', color=C1, fontsize=11)
ax1.text(0.02, -0.42, 'tooth body, fixed to the jaw shaft', fontsize=8.5, color='0.45')
ax1.set_xlim(-0.36, 1.62); ax1.set_ylim(-0.52, 0.80)
ax1.axis('off')
ax1.set_title('flank load: the smaller $\\alpha$, the smaller the radial splay', fontsize=11)

# ---- right: utilisation of each check
names = [i[0] for i in ITEMS]
util = [i[1] / i[2] * 100 for i in ITEMS]
vals = [(f'{i[1]:.1f} / {i[2]:.1f} {i[3]}' if i[3] == '°' else f'{i[1]:.0f} / {i[2]:.0f} {i[3]}')
        for i in ITEMS]
ypos = np.arange(len(ITEMS))[::-1]
bars = ax2.barh(ypos, util, height=.55,
                color=[C2 if u <= 100 else C3 for u in util], alpha=.9, edgecolor='white')
for y, u, v in zip(ypos, util, vals):
    ax2.text(max(u, 8) + 2, y, f'{u:.0f}%   ({v})', va='center', fontsize=8.6,
             color='0.25')
ax2.axvline(100, color=C3, ls='--', lw=1.2)
ax2.text(101, ypos[0] + .42, 'allowable', color=C3, fontsize=8.5)
ax2.set_yticks(ypos); ax2.set_yticklabels(names, fontsize=9.5)
ax2.set_xlim(0, 165); ax2.set_xlabel('utilisation / per cent')
ax2.grid(axis='x', alpha=.22, lw=.6)
ax2.set_title('the four checks at $T=50$ kN, all pass', fontsize=11)

fig.tight_layout()
for ext in ('png', 'pdf'):
    fig.savefig(os.path.join(HERE, f'fig11_ratchet.{ext}'), bbox_inches='tight',
                facecolor='white')
plt.close(fig)

with open(os.path.join(HERE, 'ratchet_check.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    f.write('item,computed,allowable_or_reference,unit,utilisation_pct\n')
    for n, v, lim, u in ITEMS:
        f.write(f'{n},{v:.1f},{lim:.1f},{u},{v/lim*100:.0f}\n')
    f.write(f'release torque,{M_OPEN/1e3:.2f},-,"kN·m",-\n')
    f.write(f'normal force,{N/1e3:.1f},-,"kN",-\n')
print('wrote fig11_ratchet / ratchet_check.csv')

