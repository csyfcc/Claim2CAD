#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CN110758645B, a ship mooring device: planar kinematics of the mechanism
Standard library only, no third-party dependency, runs on any Python 3.8+.

Mechanism (claim 1, paragraphs [0008] and [0009], and figure 2):
  chain A: first motor -> turntable (eccentricity e) -> first link (L1) -> first rack (horizontal)
           -> compound gear (r_p) -> arc rack (R) -> jaw angle phi
  chain B: same turntable eccentric -> second link (L3) -> guide rod (vertical)
           -> second sleeve moves down by h -> presses the rope
  switch SAME_PIN: True puts both links on one eccentric pin, False offsets the second pin by phase_deg

Output:
  1) kinematics.csv    crank angle against rack stroke, jaw angle and guide travel
  2) fig_mechanism.svg the mechanism at four crank angles
  3) fig_timing.svg    jaw angle and rope travel against crank angle, with release and press marks
  4) scenario.csv      the crank interval between release and press for several phase offsets

Frame: millimetres, origin at the turntable centre, +x right, +y up.
"""
import math, csv, os

# ---------------------------------------------------------------- parameters
PARAMS = dict(
    e=45.0,       # turntable eccentricity
    R_t=60.0,     # turntable radius
    L1=420.0,     # first link length, back-solved for gamma >= 40 deg, 100 dead-centres in the working range
    y_rack=-315.0,  # height of the first rack centre line, moved out so that |dy| stays away from zero
    r_p=20.0,     # pitch radius of the compound gear (z=20, m=2)
    R_arc=44.112,  # pitch radius of the arc rack, back-solved so that the computed stroke gives phi_max = 180 deg
    L3=420.0,     # second link length
    x_rod=-350.0,  # x position of the guide rod axis, moved out for the same reason
    N=720,        # number of crank angle samples
    SAME_PIN=True,
    phase_deg=0.0,
    jaw_release_deg=90.0,   # the rope is taken to leave the jaw at this opening angle
    press_ready_frac=0.90,  # this fraction of the rope travel counts as pressed home
)

def rack_x(theta, p):
    """x coordinate of the upper pin A on the first rack"""
    px = p['e'] * math.cos(theta)
    py = p['e'] * math.sin(theta)
    dy = py - p['y_rack']
    if abs(dy) > p['L1']:
        return None
    return px - math.sqrt(p['L1'] ** 2 - dy ** 2)

def rod_y(theta, p):
    """y coordinate of the top end B of the guide rod, with the phase of the second pin shifted by theta"""
    return _rod_y_raw(theta + p['_phase'], p)

def _rod_y_raw(theta, p):
    px = p['e'] * math.cos(theta)
    py = p['e'] * math.sin(theta)
    dx = px - p['x_rod']
    if abs(dx) > p['L3']:
        return None
    return py - math.sqrt(p['L3'] ** 2 - dx ** 2)

def solve(p):
    """Return the sample table: theta (deg), s (rack travel), phi (jaw angle, deg), h (guide travel)"""
    N = p['N']
    ths = [2 * math.pi * i / N for i in range(N + 1)]
    xs, ys = [], []
    for t in ths:
        xs.append(rack_x(t, p))
        ys.append(rod_y(t, p))
    ok_x = [v for v in xs if v is not None]
    ok_y = [v for v in ys if v is not None]
    if not ok_x or not ok_y:
        raise ValueError('geometry not feasible: the links are too short for the eccentricity, '
                         'relax L1/L3 or reduce e')
    x_ref, y_ref = max(ok_x), max(ok_y)   # zero of the travel
    rows = []
    for t, x, y in zip(ths, xs, ys):
        if x is None or y is None:
            continue
        s = x_ref - x                      # rack travel to the left, >= 0
        phi = s / p['R_arc']               # jaw angle in rad, the arc rack and the gear share the pitch directly
        h = y_ref - y                      # guide travel down, >= 0
        rows.append(dict(theta=math.degrees(t), s=s, phi_deg=math.degrees(phi), h=h))
    return rows, dict(stroke=max(r['s'] for r in rows),
                      phi_max=max(r['phi_deg'] for r in rows),
                      h_max=max(r['h'] for r in rows))

def timing(rows, p):
    """Find the crank angle of jaw release and of full press, and return the interval between them"""
    target = p['jaw_release_deg']
    h_need = p['press_ready_frac'] * max(r['h'] for r in rows)
    th_rel = next((r['theta'] for r in rows if r['phi_deg'] >= target), None)
    th_prs = next((r['theta'] for r in rows if r['h'] >= h_need), None)
    if th_rel is None or th_prs is None:
        return None
    return dict(theta_release=th_rel, theta_press=th_prs, gap=th_prs - th_rel,
                h_at_release=next(r['h'] for r in rows if r['theta'] == th_rel),
                phi_at_press=next(r['phi_deg'] for r in rows if r['theta'] == th_prs))

# ---------------------------------------------------------------- svg helpers
def svg_doc(w, h, body, title=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="serif">\n'
            f'<rect width="100%" height="100%" fill="#ffffff"/>\n'
            f'<text x="{w/2}" y="26" text-anchor="middle" font-size="17">{title}</text>\n'
            f'{body}\n</svg>\n')

def poly(pts, color, width=1.6, fill='none', dash=''):
    d = ' '.join(f'{x:.2f},{y:.2f}' for x, y in pts)
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<polyline points="{d}" fill="{fill}" stroke="{color}" '
            f'stroke-width="{width}" stroke-linejoin="round"{dash_attr}/>')

def circle(cx, cy, r, color, width=1.6, fill='none', dash=''):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" '
            f'stroke="{color}" stroke-width="{width}"{dash_attr}/>')

def txt(x, y, s, size=11, anchor='start', color='#333'):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{color}">{s}</text>')

def draw_mechanism(theta_deg, p, ox, oy, scale, label):
    """Draw one configuration at (ox, oy); moving parts only, the frame is dashed"""
    t = math.radians(theta_deg)
    e = p['e']
    g = []
    # frame reference
    g.append(f'<line x1="{ox-90*scale:.1f}" y1="{oy:.1f}" x2="{ox+40*scale:.1f}" y2="{oy:.1f}" stroke="#bbb" stroke-dasharray="3,3"/>')
    # turntable
    g.append(circle(ox, oy, p['R_t'] * scale, '#888', 1.2, dash='4,3'))
    # eccentric pin
    px, py = e * math.cos(t), e * math.sin(t)
    P = (ox + px * scale, oy - py * scale)
    # first link to pin A on the rack
    xA = rack_x(t, p)
    if xA is None:
        return ''
    A = (ox + xA * scale, oy - p['y_rack'] * scale)
    g.append(poly([P, A], '#c0392b', 2.2))
    g.append(circle(P[0], P[1], 2.6, '#c0392b', 1.2, fill='#fff'))
    g.append(circle(A[0], A[1], 2.6, '#c0392b', 1.2, fill='#fff'))
    # rack, a short horizontal bar hung on A
    g.append(poly([(A[0] - 55 * scale, A[1] - 4 * scale), (A[0] + 55 * scale, A[1] - 4 * scale),
                   (A[0] + 55 * scale, A[1] + 4 * scale), (A[0] - 55 * scale, A[1] + 4 * scale)],
                  '#2c3e50', 1.2, fill='#eef2f5'))
    # gear
    gx, gy = A[0] - 55 * scale, A[1]
    g.append(circle(gx, gy, p['r_p'] * scale, '#2c3e50', 1.4, fill='#f7f9fa'))
    # arc rack and jaw
    s = max(0.0, (max(rack_x(2*math.pi*i/p['N'], p) for i in range(p['N'])) or 0) - xA)
    phi = s / p['R_arc']
    hinge = (gx, gy + p['R_arc'] * scale + 0 * scale)
    arc_pts = []
    for k in range(25):
        a = math.radians(-60 + 120 * k / 24) - phi
        arc_pts.append((hinge[0] + p['R_arc'] * scale * math.cos(a),
                        hinge[1] - p['R_arc'] * scale * math.sin(a)))
    g.append(poly(arc_pts, '#8e44ad', 2.0))
    jaw_end = (hinge[0] + 150 * scale * math.cos(-math.pi/2 - phi),
               hinge[1] - 150 * scale * math.sin(-math.pi/2 - phi))
    g.append(poly([hinge, jaw_end], '#8e44ad', 3.0))
    g.append(circle(hinge[0], hinge[1], 2.4, '#8e44ad', 1.2, fill='#fff'))
    # second link and guide rod
    yB = rod_y(t, p)
    B = (ox + p['x_rod'] * scale, oy - yB * scale) if yB is not None else None
    if B:
        g.append(poly([P, B], '#16a085', 2.2, dash=''))
        g.append(poly([(B[0], B[1]), (B[0], B[1] + 60 * scale)], '#16a085', 3.0))
        g.append(f'<rect x="{B[0]-5*scale:.1f}" y="{B[1]+55*scale:.1f}" width="{10*scale:.1f}" '
                 f'height="{22*scale:.1f}" fill="#d5f5ee" stroke="#16a085"/>')
    g.append(txt(ox, oy + 118 * scale, f'θ={theta_deg:.0f}°  φ={math.degrees(phi):.0f}°', 12, 'middle'))
    g.append(txt(ox, oy - 135 * scale, label, 12, 'middle', '#555'))
    return '\n'.join(g)

def fig_mechanism(rows, p, out):
    panels = [0, 90, 180, 270]
    scale = 0.62
    W, H = 1160, 700
    body = []
    for i, th in enumerate(panels):
        ox = 160 + (i % 2) * 560
        oy = 200 + (i // 2) * 340
        body.append(draw_mechanism(th, p, ox, oy, scale, f'crank {th} deg'))
    body.append(txt(W/2, H - 12, 'red first link   blue rack and compound gear   purple arc rack and jaw   green second link and guide rod', 12, 'middle', '#666'))
    open(out, 'w', encoding='utf-8').write(svg_doc(W, H, '\n'.join(body),
        'Fig. A  CN110758645B mooring mechanism, four configurations (schematic, teeth not to shape)'))

def fig_timing(rows, p, out, gaps):
    W, H = 900, 520
    L, R, T, B = 90, 60, 60, 70
    pw, ph = W - L - R, H - T - B
    phi_max = max(r['phi_deg'] for r in rows) or 1
    h_max = max(r['h'] for r in rows) or 1
    def X(th): return L + pw * th / 360.0
    def Y(v, vmax): return T + ph * (1 - v / vmax)
    body = []
    # grid
    for th in range(0, 361, 45):
        body.append(f'<line x1="{X(th):.1f}" y1="{T}" x2="{X(th):.1f}" y2="{T+ph}" stroke="#eee"/>')
        body.append(txt(X(th), T + ph + 16, f'{th}', 10, 'middle', '#888'))
    for frac in [0, .25, .5, .75, 1.0]:
        body.append(f'<line x1="{L}" y1="{Y(frac*phi_max,phi_max):.1f}" x2="{L+pw}" y2="{Y(frac*phi_max,phi_max):.1f}" stroke="#f2f2f2"/>')
        body.append(txt(L - 8, Y(frac*phi_max, phi_max) + 4, f'{frac*phi_max:.0f}°', 10, 'end', '#888'))
    body.append(poly([(X(r['theta']), Y(r['phi_deg'], phi_max)) for r in rows], '#8e44ad', 2.2))
    body.append(poly([(X(r['theta']), Y(r['h'], h_max)) for r in rows], '#16a085', 2.2))
    tn = timing(rows, p)
    if tn:
        for key, col, lbl in [('theta_release', '#8e44ad', 'jaw release 90 deg'),
                              ('theta_press', '#16a085', 'rope pressed 90%')]:
            x = X(tn[key])
            body.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{T+ph}" stroke="{col}" stroke-dasharray="5,4"/>')
            body.append(txt(x + 4, T + 14, f'{lbl} {tn[key]:.0f}°', 11, 'start', col))
        body.append(txt(L + pw/2, T - 18,
                        f'same pin: release and press {tn["gap"]:.1f} deg of crank apart', 13, 'middle', '#c0392b'))
    body.append(txt(W/2, H - 14, 'crank angle (deg)   purple jaw angle   green guide travel, each normalised', 11, 'middle', '#666'))
    open(out, 'w', encoding='utf-8').write(svg_doc(W, H, '\n'.join(body), 'Fig. B  timing of the two chains'))

# ---------------------------------------------------------------- main
def run():
    here = os.path.dirname(os.path.abspath(__file__))
    p = dict(PARAMS)
    p['_phase'] = 0.0
    rows, agg = solve(p)
    print('=== shared pin (SAME_PIN=True, phase=0) ===')
    print(f"rack stroke {agg['stroke']:.2f} mm | jaw angle {agg['phi_max']:.2f} deg | guide travel {agg['h_max']:.2f} mm")
    tn = timing(rows, p)
    if tn:
        print(f"jaw at {p['jaw_release_deg']} deg, crank {tn['theta_release']:.1f} deg, "
              f"rope travel then {tn['h_at_release']:.2f}/{agg['h_max']:.2f} mm")
        print(f"rope pressed at crank {tn['theta_press']:.1f} deg, jaw then {tn['phi_at_press']:.1f} deg")
        print(f"-> release to press {tn['gap']:.1f} deg of crank")
    with open(os.path.join(here, 'kinematics.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['theta', 's', 'phi_deg', 'h'])
        w.writeheader(); w.writerows(rows)
    fig_mechanism(rows, p, os.path.join(here, 'fig_mechanism.svg'))
    fig_timing(rows, p, os.path.join(here, 'fig_timing.svg'), None)

    print('\n=== two pins: phase scan ===')
    sc = []
    for pd in [0, 15, 30, 45, 60, 90, 120, 150, 165, 180, 195, 210, 240, 270]:
        q = dict(PARAMS); q['SAME_PIN'] = (pd == 0); q['_phase'] = math.radians(pd)
        r2, a2 = solve(q)
        t2 = timing(r2, q)
        if t2:
            sc.append(dict(phase_deg=pd, gap=t2['gap'], h_at_release=t2['h_at_release'],
                           phi_at_press=t2['phi_at_press'], phi_max=a2['phi_max']))
            print(f"phase {pd:>3} deg  gap {t2['gap']:>6.1f} deg  rope at release {t2['h_at_release']:>6.2f} mm "
                  f"| jaw at press {t2['phi_at_press']:>6.1f} deg")
    with open(os.path.join(here, 'scenario.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['phase_deg', 'gap', 'h_at_release', 'phi_at_press', 'phi_max'])
        w.writeheader(); w.writerows(sc)
    print('\nwrote kinematics.csv / scenario.csv / fig_mechanism.svg / fig_timing.svg')

if __name__ == '__main__':
    run()