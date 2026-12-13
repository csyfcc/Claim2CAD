#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""N1, revised topology: the suction chain takes x from the rack, both chains in phase,
ordering left to the idle stroke

The crank angle is measured from the zero of the rack travel, at theta 305 degrees in the old
numbering, so that an open jaw and a retracted pad fall on one home position.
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

p = dict(kin.PARAMS); p['_phase'] = 0.0
rows, agg = kin.solve(p)
TH = np.array([r['theta'] for r in rows])
S = np.array([r['s'] for r in rows])
S_MAX = S.max()

# take the smallest s as home and renumber the crank angle
i0 = int(np.argmin(S))
TH = (TH - TH[i0]) % 360.0
order = np.argsort(TH)
TH, S = TH[order], S[order]
# close the loop so the plot runs continuously
TH = np.append(TH, 360.0); S = np.append(S, S[0])
print(f'home sits at crank {TH[0]:.0f} deg in the old numbering, renumbered to zero, s_max = {S_MAX:.2f} mm')

# interpolate on the push-out segment only, where s rises monotonically, since both the seal
# and the lock happen there
i_pk = int(np.argmax(S))
RISE_TH = TH[:i_pk + 1]
RISE_S = S[:i_pk + 1]
assert np.all(np.diff(RISE_S) >= -1e-9), 's is not monotonic on the push-out segment'

S_SEAL_FRAC = 0.45
S_SEAL = S_SEAL_FRAC * S_MAX
S_LEFT = S_MAX - S_SEAL
R_SEL = S_LEFT / np.pi
TH_SEAL = float(np.interp(S_SEAL, RISE_S, RISE_TH))
TH_DONE = float(RISE_TH[-1])
print(f's rises from 0 to {S_MAX:.1f} mm over {RISE_TH[-1]:.0f} deg of push-out, the peak at {TH_DONE:.0f} deg')
print(f'the seal sits at {S_SEAL_FRAC*100:.0f} per cent of the stroke, s = {S_SEAL:.1f} mm, crank {TH_SEAL:.0f} deg')
print(f'the remaining {S_LEFT:.1f} mm turns through 180 deg, so R = {R_SEL:.2f} mm and the lock segment is'
      f' {TH_DONE-TH_SEAL:.0f} deg')

# ---------------------------------------------------------------- figure 8, timing
h_pct = S / S_MAX * 100
phi = np.clip((S - S_SEAL) / R_SEL * 180 / np.pi, 0, 180)

fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.plot(TH, h_pct, color=C2, lw=2.3, label='pad travel, x taken from the rack')
ax2 = ax.twinx()
ax2.plot(TH, phi, color=C1, lw=2.3, label='jaw angle, meshing after the idle stroke')
ax2.set_ylabel('jaw angle $\\varphi$ / deg', color=C1)
ax2.tick_params(axis='y', colors=C1)
ax2.set_ylim(0, 210)
ax.axvline(TH_SEAL, color=C2, ls=':', lw=1.3)
ax.annotate(f'seal complete\n{TH_SEAL:.0f} deg', (TH_SEAL, 45), xytext=(TH_SEAL - 62, 62),
            fontsize=9, color=C2, ha='center',
            arrowprops=dict(arrowstyle='->', color=C2, lw=.9))
ax.axvspan(0, TH_SEAL, color=C2, alpha=.07)
ax.text(TH_SEAL * .48, 92, 'idle stroke\nthe jaw stays open', ha='center', va='center',
        fontsize=9, color=C2)
ax.annotate('', xy=(TH_SEAL, 6), xytext=(TH_DONE, 6),
            arrowprops=dict(arrowstyle='<->', color=C1, lw=1.1))
ax.text((TH_SEAL + TH_DONE) / 2, 10, f'lock segment {TH_DONE-TH_SEAL:.0f} deg',
        ha='center', fontsize=9, color=C1)
ax.set_xlim(0, 360); ax.set_ylim(0, 118)
ax.set_xticks(range(0, 361, 45))
ax.set_xlabel('crank angle $\\theta$ / deg, zero at the start of the stroke')
ax.set_ylabel('pad travel, per cent of full stroke')
ax.grid(alpha=.22, lw=.6)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc='upper center', ncol=2, frameon=False, fontsize=9,
          bbox_to_anchor=(.5, -.16))
ax.set_title('revised topology: both chains in phase plus an idle stroke, so the order comes from the mechanism itself', fontsize=11, pad=10)
for ext in ('png', 'pdf'):
    fig.savefig(os.path.join(HERE, f'fig8_n1_timing.{ext}'), bbox_inches='tight',
                facecolor='white')
plt.close(fig)

# ---------------------------------------------------------------- figure 9, the two topologies side by side
fig, ax = plt.subplots(figsize=(7.4, 3.4))

# original topology: the pad took the y component of the eccentric pin, that is the guide chain,
# and contact counted as a seal at 45 per cent of the stroke
import mooring_kinematics as _k
_p = dict(_k.PARAMS); _p['_phase'] = 0.0
_r, _a = _k.solve(_p)
_th = np.array([r['theta'] for r in _r])
_h = np.array([r['h'] for r in _r])
_phi = np.array([r['phi_deg'] for r in _r])
_s = np.array([r['s'] for r in _r])
_off = -_th[int(np.argmin(_s))]              # align with the zero of s
_th_home = (_th + _off) % 360.0
_order = np.argsort(_th_home)
_th_home, _h, _phi = _th_home[_order], _h[_order], _phi[_order]
TH_SEAL_Y = float(_th_home[np.where(_h >= 0.45 * _h.max())[0][0]])
TH_LOCK0_Y = float(_th_home[np.where(_phi > 0.5)[0][0]])

ROWS = [
    ('original\npad takes $y$', TH_SEAL_Y, TH_LOCK0_Y, '#b03a2e'),
    ('revised\npad takes $x$ plus idle stroke', TH_SEAL, TH_SEAL, '#12876f'),
]
for i, (name, t_seal, t_lock, col) in enumerate(ROWS):
    y = 1 - i
    ax.plot([0, 180], [y, y], color='#cccccc', lw=8, solid_capstyle='butt', zorder=1)
    ax.plot([0, max(t_seal, t_lock)], [y, y], color=col, lw=8, alpha=.35,
            solid_capstyle='butt', zorder=2)
    ax.plot([t_seal], [y], marker='v', ms=9, color='#12876f', zorder=4)
    ax.plot([t_lock], [y], marker='o', ms=9, color=col, zorder=4)
    ax.text(t_seal, y + .20, f'seal contact\n{t_seal:.0f} deg', ha='center', va='bottom',
            fontsize=8.6, color='#12876f')
    ax.text(t_lock, y - .20, f'lock starts\n{t_lock:.0f} deg', ha='center', va='top',
            fontsize=8.6, color=col)
    if t_lock < t_seal:      # the lock starts before the seal, so the order is inverted
        ax.annotate('', xy=(t_seal, y), xytext=(t_lock, y),
                    arrowprops=dict(arrowstyle='<->', color='#b03a2e', lw=1.5))
        ax.text((t_seal + t_lock) / 2, y + .02, f'inverted by {t_seal-t_lock:.0f} deg',
                ha='center', va='center', fontsize=9, color='#b03a2e',
                fontweight='bold',
                bbox=dict(fc='white', ec='none', pad=1.5, alpha=.92))
    else:
        ax.annotate('', xy=(180, y), xytext=(t_seal, y),
                    arrowprops=dict(arrowstyle='->', color='#12876f', lw=1.3))
        ax.text((t_seal + 180) / 2, y + .02, f'the lock waits for the {TH_SEAL:.0f} deg idle stroke',
                ha='center', va='center', fontsize=9, color='#12876f')

ax.set_yticks([1, 0]); ax.set_yticklabels([r[0] for r in ROWS], fontsize=9)
ax.set_xlim(0, 180); ax.set_ylim(-.62, 1.62)
ax.set_xticks(range(0, 181, 30))
ax.set_xlabel('crank angle on the push-out segment / deg, zero at the start of the stroke')
ax.grid(axis='x', alpha=.22, lw=.6)
ax.set_title('the two take-off topologies: the lock has to start after the seal makes contact', fontsize=11, pad=10)
for ext in ('png', 'pdf'):
    fig.savefig(os.path.join(HERE, f'fig9_n1_topology.{ext}'), bbox_inches='tight',
                facecolor='white')
plt.close(fig)

# ---------------------------------------------------------------- table
with open(os.path.join(HERE, 'n1_v2_design.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['sealing_stroke_fraction', 'seal_point_s_mm', 'remaining_stroke_mm',
                'arc_rack_radius_R_mm', 'seal_crank_angle_deg', 'lock_segment_deg'])
    for f_ in (0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70):
        s_s = f_ * S_MAX
        w.writerow([f'{f_*100:.0f}%', f'{s_s:.1f}', f'{S_MAX-s_s:.1f}',
                    f'{(S_MAX-s_s)/np.pi:.1f}',
                    f'{np.interp(s_s, RISE_S, RISE_TH):.0f}',
                    f'{TH_DONE-np.interp(s_s, RISE_S, RISE_TH):.0f}'])
print('wrote fig8_n1_timing, fig9_n1_tradeoff and n1_v2_design.csv')