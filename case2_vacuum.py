#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experiment 5: the two cases side by side, vacuum hold against mechanical lock

Three quantities: the ceiling on holding force, the time to build the pressure
difference, and the hold time after the power is lost. Every formula is the
textbook one, the parameter values are stated in the table and nothing is
extrapolated past them.
"""
import os, csv, math

HERE = os.path.dirname(os.path.abspath(__file__))
P_ATM = 101325.0
DP = 80000.0                 # attainable vacuum, 80 kPa, the usual -0.08 MPa in practice
F_NEED = 50000.0             # mooring load required by case A

rows = []

# 1) holding force against pad diameter
print('=== 1 ceiling on the holding force of one pad (dp = 80 kPa) ===')
for d_mm in (50, 100, 150, 200, 300):
    a = math.pi * (d_mm / 1000) ** 2 / 4
    f = DP * a
    print(f'  D={d_mm:3d} mm  A={a*1e4:7.2f} cm2  F={f:8.0f} N')
    rows.append(dict(item=f'holding force, D = {d_mm} mm', value=round(f, 1), unit='N'))

d_need = math.sqrt(4 * F_NEED / (DP * math.pi)) * 1000
print(f'  50 kN needs one pad of D={d_need:.0f} mm (A={F_NEED/DP*1e4:.0f} cm2)')
rows.append(dict(item='single-pad diameter for 50 kN', value=round(d_need, 1), unit='mm'))

# 2) the eight pads of case 2
for d_mm in (80, 100, 120):
    a8 = 8 * math.pi * (d_mm / 1000) ** 2 / 4
    print(f'  case 2, eight pads D={d_mm} mm  total A={a8*1e4:.1f} cm2  F={DP*a8:.0f} N')
    rows.append(dict(item=f'case 2, eight pads, D = {d_mm} mm', value=round(DP * a8, 1), unit='N'))

# 3) build-up time t = (V/S) ln(p0/p)
print('\n=== 3 build-up time (V = 2 L, S = 10 L/s) ===')
V, S = 2e-3, 1e-2
for p_target in (50000, 30000, 20000, 10000):
    t = (V / S) * math.log(P_ATM / p_target)
    print(f'  {p_target/1000:5.0f} kPa absolute (gauge -{(P_ATM-p_target)/1000:.0f} kPa)   t={t:.2f} s')
    rows.append(dict(item=f'build-up time, {p_target/1000:.0f} kPa absolute', value=round(t, 3), unit='s'))

# 4) hold time after power loss, t = V dp / Q
print('\n=== 4 hold time after power loss (V dp / Q) ===')
Vh = 2e-3
for q in (0.01, 0.1, 1.0, 10.0):
    t = Vh * DP / q
    print(f'  leak rate Q={q:5.2f} Pa m3/s  t={t:8.1f} s ({t/60:.1f} min)')
    rows.append(dict(item=f'hold time after power loss, Q = {q} Pa m3/s', value=round(t, 1), unit='s'))

# 5) the two failure modes
print('\n=== 5 the two failure modes ===')
print('  vacuum: power lost, pump stops, air leaks, dp falls to zero, the force goes to')
print('  zero with it and the hold time is set by Q')
print('  ratchet: power lost, the spring presses the pawl, the moment runs through the')
print('  tooth flank into the frame, and the holding force does not decay with time')
print(f'  ratio: case A needs {F_NEED/1000:.0f} kN, case 2 with eight 100 mm pads gives '
      f'{DP*8*math.pi*0.05**2:.0f} N, that is {(F_NEED/(DP*8*math.pi*0.05**2)):.1f} times')

with open(os.path.join(HERE, 'case2_vacuum.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['item', 'value', 'unit'])
    w.writeheader()
    w.writerows(rows)
print('\nwrote case2_vacuum.csv')
