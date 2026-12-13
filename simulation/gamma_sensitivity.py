#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parameter sensitivity: does the transmission angle rule out the L1=100 baseline

The open question: at L1=100 and a stroke of 106 mm the transmission angle falls to zero in the
middle of the stroke, the dead centre sits at 64 per cent.
Back-solving for gamma of at least 40 degrees forces L1 to be well above the stroke. A few settings
are compared here.
"""
import math
import numpy as np
import mooring_kinematics as kin


def run(e, L1, y_rack, L3, x_rod, N=720):
    p = dict(kin.PARAMS)
    p.update(e=e, L1=L1, y_rack=y_rack, L3=L3, x_rod=x_rod, _phase=0.0, N=N)
    rows, agg = kin.solve(p)
    TH = np.array([r['theta'] for r in rows])
    S = np.array([r['s'] for r in rows])
    H = np.array([r['h'] for r in rows])

    # transmission angle, chain A: first link against the horizontal guide
    t = np.radians(TH)
    dy = e * np.sin(t) - y_rack
    if np.any(np.abs(dy) > L1):
        return None
    gA = np.degrees(np.arctan2(np.abs(dy), np.sqrt(L1**2 - dy**2)))

    i_pk_s = int(np.argmax(S))
    rise = slice(0, i_pk_s + 1)
    th_seal = float(np.interp(0.45 * S.max(), S[rise], TH[rise]))
    i_pk_h = int(np.argmax(H))
    h95 = float(TH[np.where(H >= 0.95 * H.max())[0][0]])
    g_seal = float(np.interp(th_seal, TH, gA))
    g_work = gA[rise][S[rise] >= 0.02 * S.max()]      # working range, the points near zero stroke left out
    return dict(L1=L1, y_rack=y_rack, L3=L3, x_rod=x_rod,
                s_max=S.max(), th_seal=th_seal, h95=h95, gap=h95 - th_seal,
                g_seal=g_seal, g_min=float(g_work.min()),
                ratio=L1 / S.max())


CASES = [
    ('baseline (L1=100)', dict(e=45, L1=100, y_rack=45, L3=110, x_rod=20)),
    ('L1=1.6s', dict(e=45, L1=170, y_rack=45, L3=170, x_rod=20)),
    ('L1=2.0s, rack lowered', dict(e=45, L1=210, y_rack=-150, L3=210, x_rod=0)),
    ('L1=2.7s, rack lowered', dict(e=45, L1=290, y_rack=-245, L3=290, x_rod=0)),
    ('L1=3.2s, rack lowered', dict(e=45, L1=340, y_rack=-289, L3=340, x_rod=0)),
]

print(f"{'case':<20}{'stroke':>7}{'L1/stroke':>9}{'seal':>8}{'h95':>7}"
      f"{'gap':>7}{'g@seal':>9}{'g_min':>8}")
print('-' * 86)
out = []
for name, kw in CASES:
    r = run(**kw)
    if r is None:
        print(f'{name:<20} geometry not feasible')
        continue
    out.append((name, r))
    print(f"{name:<20}{r['s_max']:>7.1f}{r['ratio']:>9.2f}{r['th_seal']:>8.0f}"
          f"{r['h95']:>7.0f}{r['gap']:>7.0f}{r['g_seal']:>8.1f}{r['g_min']:>8.1f}")

print('\ncriterion: gamma of 40 degrees or more is acceptable in practice, and below the friction'
      ' angle of 5.7 degrees the linkage is near a dead centre and cannot be driven')