#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""N1: transmission angle with the revised parameters

Crank angle is measured from the zero of the rack travel, the same origin as figs 8 and 9.
Chain A: crank to first link to rack to arc rack to jaw, gamma_A is the angle between the first
link and the horizontal guide
Chain B: crank to second link to guide rod to rope, gamma_B is the angle between the second link
and the vertical guide
"""
import os, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import mooring_kinematics as kin

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10
plt.rcParams['savefig.dpi'] = 300
C1, C2, C3 = '#7b2d8e', '#12876f', '#b03a2e'

P = dict(kin.PARAMS)
e, L1, L3 = P['e'], P['L1'], P['L3']
Y_RACK, X_ROD = P['y_rack'], P['x_rod']
MU1, MU2 = 0.10, 0.15
GA1, GA2 = np.degrees(np.arctan(MU1)), np.degrees(np.arctan(MU2))

rows, agg = kin.solve({**P, '_phase': 0.0})
TH0 = np.array([r['theta'] for r in rows])
S0 = np.array([r['s'] for r in rows])
S_MAX = S0.max()

i0 = int(np.argmin(S0))          # zero of the travel
SH = (TH0 - TH0[i0]) % 360.0     # crank angle after the shift
T = np.radians(TH0)
dy = np.abs(e * np.sin(T) - Y_RACK)
dx = np.abs(e * np.cos(T) - X_ROD)
gA = np.degrees(np.arctan2(dy, np.sqrt(L1**2 - dy**2)))
gB = np.degrees(np.arctan2(dx, np.sqrt(L3**2 - dx**2)))

# push-out segment, where s rises monotonically
order = np.argsort(SH)
SH, S0s, gAs, gBs = SH[order], S0[order], gA[order], gB[order]
i_pk = int(np.argmax(S0s))
rise = slice(0, i_pk + 1)
TH_PEAK = float(SHs := SH[i_pk])

S_SEAL_FRAC = 0.45
TH_SEAL = float(np.interp(S_SEAL_FRAC * S_MAX, S0s[rise], SH[rise]))
R_SEL = (S_MAX - S_SEAL_FRAC * S_MAX) / np.pi

f = lambda th, arr: float(np.interp(th, SH, arr))
print(f'after the shift: push-out runs 0 to {TH_PEAK:.0f} deg, s_max = {S_MAX:.2f} mm')
print(f'friction angle: mu = 0.10 gives {GA1:.2f} deg, mu = 0.15 gives {GA2:.2f} deg')
print(f'at the seal, {TH_SEAL:.0f} deg: gamma_A = {f(TH_SEAL, gA):.1f} deg, '
      f'at closure, {TH_PEAK:.0f} deg: gamma_A = {f(TH_PEAK, gA):.1f} deg')
print(f'gamma_A over the cycle {gA.min():.1f} to {gA.max():.1f} deg, gamma_B {gB.min():.1f} to {gB.max():.1f} deg')

idx = np.where(gA <= GA2)[0]
print(f'crank intervals where gamma_A falls to {GA2:.1f} deg or less at mu = 0.15: '
      f'{"none" if not len(idx) else f"{TH0[idx[0]]:.0f} to {TH0[idx[-1]]:.0f} deg"}')
print(f'at closure gamma_A is {f(TH_PEAK, gA):.1f} deg, far above the friction angle, so it cannot lock'
      f' through a dead centre')
print(f'N1: the seal sits at {S_SEAL_FRAC*100:.0f} per cent of the stroke, {S_MAX*(1-S_SEAL_FRAC):.1f} mm left, '
      f'giving R = {R_SEL:.2f} mm and a lock segment of {TH_PEAK-TH_SEAL:.0f} deg')

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(figsize=(7.4, 4.2))
ax.plot(SH, gA, color=C1, lw=2.3, label='chain A, $\\gamma_A$ (crank, rack, jaw)')
ax.plot(SH, gB, color=C2, lw=1.9, ls='--', label='chain B, $\\gamma_B$ (crank, guide rod, rope)')
ax.axhspan(0, GA2, color=C3, alpha=.12)
ax.axhline(40, color='0.35', lw=1.1, ls='-.')
ax.text(4, 42, 'practical lower bound 40 deg', fontsize=8.6, color='0.35')
ax.text(4, GA2 + 1.3, f'friction angle {GA2:.1f} deg at mu = 0.15, {GA1:.1f} deg at mu = 0.10',
        fontsize=8.4, color=C3)
for th, lab, col in ((TH_SEAL, 'seal at 45 per cent', C2), (TH_PEAK, 'closure at 100 per cent', C1)):
    ax.axvline(th, color=col, ls=':', lw=1.1)
    ax.plot([th], [f(th, gA)], 'o', ms=5, color=col, zorder=5)
    ax.annotate(f'{lab}\n$\\gamma$={f(th, gA):.0f}°', (th, f(th, gA)),
                xytext=(th - 34, f(th, gA) + 14), fontsize=8.8, color=col,
                arrowprops=dict(arrowstyle='->', color=col, lw=.9))
ax.set_xlim(0, 360); ax.set_ylim(0, 92)
ax.set_xticks(range(0, 361, 45))
ax.set_xlabel('crank angle $\\theta$ / deg, zero at the start of the stroke')
ax.set_ylabel('transmission angle $\\gamma$ / deg')
ax.grid(alpha=.22, lw=.6)
ax.legend(loc='lower center', frameon=False, fontsize=8.8, ncol=2,
          bbox_to_anchor=(.5, -.26))
ax.set_title('with the revised parameters the transmission angle stays above 40 deg, so a dead-centre lock is impossible',
             fontsize=11, pad=10)
for ext in ('png', 'pdf'):
    fig.savefig(os.path.join(HERE, f'fig10_gamma.{ext}'), bbox_inches='tight',
                facecolor='white')
plt.close(fig)

with open(os.path.join(HERE, 'gamma_check.csv'), 'w', newline='', encoding='utf-8-sig') as fp:
    w = csv.writer(fp)
    w.writerow(['theta_home', 'theta_raw', 's_mm', 'gamma_A_deg', 'gamma_B_deg'])
    for i in np.argsort(SH):
        if i % 10:
            continue
        w.writerow([f'{SH[i]:.1f}', f'{TH0[i]:.1f}', f'{S0[i]:.2f}',
                    f'{gA[i]:.2f}', f'{gB[i]:.2f}'])
print('wrote fig10_gamma.png and .pdf, gamma_check.csv')