#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experiment 6: design A under a ten per cent change of one parameter

Each of e, R_t, L1, L3, x_rod, y_rack and R_arc is moved by plus or minus ten per cent in turn,
and s_max, phi_max, h_max, the smallest transmission angle of either chain and the angle between
the two events are recomputed.
"""
import os, csv, math
import numpy as np
import mooring_kinematics as kin

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = dict(kin.PARAMS)


def metrics(p):
    try:
        rows, agg = kin.solve({**p, '_phase': 0.0})
    except ValueError as e:
        return dict(stroke=None, phi=None, h=None, gA=None, gB=None,
                    gap=None, note=str(e))
    TH = np.array([r['theta'] for r in rows])
    S = np.array([r['s'] for r in rows])
    i0 = int(np.argmin(S))
    SH = (TH - TH[i0]) % 360.0
    order = np.argsort(SH)
    SH, Ss = SH[order], S[order]
    i_pk = int(np.argmax(Ss))
    seg = slice(0, i_pk + 1)                       # push-out segment
    T = np.radians(TH[order])
    dy = np.abs(p['e'] * np.sin(T) - p['y_rack'])
    dx = np.abs(p['e'] * np.cos(T) - p['x_rod'])
    if np.any(dy > p['L1']) or np.any(dx > p['L3']):
        return dict(stroke=None, phi=None, h=None, gA=None, gB=None,
                    gap=None, note='working range outside the reach of the links')
    gA = np.degrees(np.arctan2(dy, np.sqrt(p['L1'] ** 2 - dy ** 2)))
    gB = np.degrees(np.arctan2(dx, np.sqrt(p['L3'] ** 2 - dx ** 2)))
    tm = kin.timing(rows, p)
    return dict(stroke=agg['stroke'], phi=agg['phi_max'], h=agg['h_max'],
                gA=float(gA[seg].min()), gB=float(gB[seg].min()),
                gap=(tm['gap'] if tm else None), note='')


base = metrics(BASE)
PARAMS = ['e', 'R_t', 'L1', 'L3', 'x_rod', 'y_rack', 'R_arc']

print(f"baseline  s_max={base['stroke']:.2f}  phi_max={base['phi']:.2f}  "
      f"h_max={base['h']:.2f}  gA_min={base['gA']:.2f}  gB_min={base['gB']:.2f}  "
      f"event gap={base['gap']:.1f} deg")

rows_out = []
for k in PARAMS:
    for f, tag in ((0.95, '−5%'), (1.05, '+5%'), (0.9, '−10%'), (1.1, '+10%')):
        p = dict(BASE); p[k] = BASE[k] * f
        m = metrics(p)
        dev = {key: (None if m[key] is None or base[key] in (None, 0)
                     else (m[key] - base[key]) / base[key] * 100)
               for key in ('stroke', 'phi', 'h', 'gap')}
        rows_out.append(dict(
            param=k, change=tag, value=round(p[k], 3),
            stroke=None if m['stroke'] is None else round(m['stroke'], 2),
            d_stroke='' if dev['stroke'] is None else f"{dev['stroke']:+.1f}%",
            phi=None if m['phi'] is None else round(m['phi'], 2),
            h=None if m['h'] is None else round(m['h'], 2),
            d_h='' if dev['h'] is None else f"{dev['h']:+.1f}%",
            gA=None if m['gA'] is None else round(m['gA'], 2),
            gB=None if m['gB'] is None else round(m['gB'], 2),
            gap=None if m['gap'] is None else round(m['gap'], 2),
            d_gap='' if dev['gap'] is None else f"{dev['gap']:+.1f}%",
            note=m['note']))
        print(f"  {k:7s} {tag}  value={p[k]:8.2f}  s={m['stroke']}  gA={m['gA']}  "
              f"gB={m['gB']}  event gap={m['gap']}  {m['note']}")

with open(os.path.join(HERE, 'sensitivity.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
    w.writeheader(); w.writerows(rows_out)

# summary: the largest excursion of each measure and whether it reaches a threshold
def worst(key):
    vals = [r for r in rows_out if r['note'] == '']
    return max(vals, key=lambda r: abs(float(r[key].rstrip('%')))) if vals else None

print('\n=== summary ===')
for key in ('d_stroke', 'd_h', 'd_gap'):
    w_ = worst(key)
    print(f'  {key}: largest {w_["d_gap"] if key=="d_gap" else w_[key]}  ({w_["param"]}{w_["change"]})' if w_ else '  n/a')
gmin = min((r['gA'] for r in rows_out if r['gA'] is not None), default=None)
print(f'  gA lowest {gmin:.2f} deg against a threshold of 40 deg' if gmin else '  gA n/a')
print('  wrote sensitivity.csv')