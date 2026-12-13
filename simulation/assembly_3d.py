#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN110758645B, parametric three-dimensional assembly with the revised parameters

Every dimension is derived from mooring_kinematics.PARAMS, nothing is hard wired.
With L1 and L3 at 420, y_rack at -315, x_rod at -350 and R_arc at 44.112 the machine is a flat
frame: turntable on top, rack below it, jaw in the middle and a little lower.
"""
import os, sys, math, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from cadquery import exporters

HERE = os.path.dirname(os.path.abspath(__file__))
import mooring_kinematics as kin

P = dict(kin.PARAMS)
P['_phase'] = 0.0
N = P['N']
E, R_T, L1, Y_RACK, RP, R_ARC, L3, X_ROD = (P[k] for k in
    ('e', 'R_t', 'L1', 'y_rack', 'r_p', 'R_arc', 'L3', 'x_rod'))

_ok_x = [kin.rack_x(2 * math.pi * i / N, P) for i in range(N)]
_ok_y = [kin.rod_y(2 * math.pi * i / N, P) for i in range(N)]
X_REF = max(v for v in _ok_x if v is not None)
Y_REF = max(v for v in _ok_y if v is not None)
S_MAX = X_REF - min(v for v in _ok_x if v is not None)

# fixed axes
GX = X_REF + 20.0                 # x of the compound gear centre, fixed
GY = Y_RACK                        # the gear centre sits on the pitch line of the rack
HX, HY = GX, GY + R_ARC + RP      # arc rack and jaw hinge
JAW_L = 1.55 * R_ARC + 60.0       # jaw arm length, scaled with the arc radius

Y_TOP = R_T + 30.0
Y_BOT = min(HY - JAW_L, GY - 60.0) - 40.0
X_LEFT = X_REF - S_MAX - 190.0
X_RIGHT = GX + 90.0


def box(cx, cy, cz, sx, sy, sz):
    return cq.Workplane("XY").box(sx, sy, sz).translate((cx, cy, cz))


def disc(cx, cy, cz, r, t):
    return cq.Workplane("XY").circle(r).extrude(t).translate((cx, cy, cz - t / 2))


def bar(p1, p2, w=16, t=10, zc=0.0):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    return (cq.Workplane("XY").box(L, w, t).rotate((0, 0, 0), (0, 0, 1), ang)
            .translate(((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, zc)))


def gear(cx, cy, cz, r_pitch, z_teeth, t, m=2.0):
    r_tip, r_root = r_pitch + m, r_pitch - 1.25 * m
    pts = []
    for k in range(4 * z_teeth):
        a = 2 * math.pi * k / (4 * z_teeth)
        r = r_tip if k % 4 in (1, 2) else r_root
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return cq.Workplane("XY").polyline(pts).close().extrude(t).translate((0, 0, cz - t / 2))


def arc_rib(cx, cy, cz, R, a0, a1, thickness=10, t=12, n_teeth=0, tooth_h=5.0, rot=0.0):
    """Arc rack: centre (cx, cy), radius R, angles a0 to a1 in degrees, the whole turned by rot
    Trapezoidal teeth are generated on the inner edge at r_in = R to mesh with the gear."""
    r_in, r_out = R, R + thickness
    outer = [(cx + r_out * math.cos(math.radians(a0 + (a1 - a0) * k / 40 + rot)),
              cy + r_out * math.sin(math.radians(a0 + (a1 - a0) * k / 40 + rot)))
             for k in range(41)]
    inner = []
    if n_teeth <= 0:
        inner = [(cx + r_in * math.cos(math.radians(a1 - (a1 - a0) * k / 40 + rot)),
                  cy + r_in * math.sin(math.radians(a1 - (a1 - a0) * k / 40 + rot)))
                 for k in range(41)]
    else:
        da = (a1 - a0) / n_teeth
        inner.append((cx + r_in * math.cos(math.radians(a1 + rot)),
                      cy + r_in * math.sin(math.radians(a1 + rot))))
        for k in range(n_teeth):
            a_s = a1 - k * da
            for frac, rr in ((0.25, r_in - tooth_h), (0.75, r_in - tooth_h), (1.0, r_in)):
                a = math.radians(a_s - frac * da + rot)
                inner.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return cq.Workplane("XY").polyline(outer + inner).close().extrude(t).translate((0, 0, cz - t / 2))


def rack_shape(x0, x1, y_top, y_bot, cz, tooth_h=5.0, n_teeth=40, t=18):
    pts = [(x0, y_top), (x1, y_top), (x1, y_bot)]
    p = (x1 - x0) / n_teeth
    for k in range(n_teeth):
        xk = x1 - k * p
        pts += [(xk - 0.25 * p, y_bot - tooth_h),
                (xk - 0.75 * p, y_bot - tooth_h), (xk - p, y_bot)]
    return cq.Workplane("XY").polyline(pts).close().extrude(t).translate((0, 0, cz - t / 2))


def tube(cx, cy, cz, r_out, r_in, t):
    return cq.Workplane("XY").circle(r_out).circle(r_in).extrude(t).translate((cx, cy, cz - t / 2))


def pose(theta_deg):
    t = math.radians(theta_deg)
    xA = kin.rack_x(t, P)
    yB = kin.rod_y(t, P)
    s = X_REF - xA
    return dict(px=E * math.cos(t), py=E * math.sin(t), xA=xA, yB=yB,
                s=s, phi=math.degrees(s / R_ARC), h=Y_REF - yB)


def build(theta_deg):
    q = pose(theta_deg)
    xA, yB, phi = q['xA'], q['yB'], q['phi']
    parts = {}

    # frame back plate at z -70 to -54, carries every fixed axis
    parts['02_frame'] = box((X_LEFT + X_RIGHT) / 2, (Y_TOP + Y_BOT) / 2, -62,
                           (X_RIGHT - X_LEFT), (Y_TOP - Y_BOT), 16)
    # turntable bracket, main shaft and bearing
    parts['05_bracket'] = tube(0, 0, -37, R_T * 0.55, R_T * 0.30, 34)
    parts['03_shaft'] = disc(0, 0, 0, 12, 90)
    parts['04_bearing'] = tube(0, 0, 7, 24, 12.5, 16)
    # 63 turntable
    parts['63_turntable'] = disc(0, 0, 7, R_T, 14)
    # 64 first link, z 21 to 31
    parts['64_first_link'] = bar((q['px'], q['py']), (xA, Y_RACK), 18, 10, 26)
    # 66 first rack, z 4 to 22, teeth on the lower edge
    parts['66_first_rack'] = rack_shape(xA - 150, xA + 170, Y_RACK + 8, Y_RACK - 8, 13,
                                      n_teeth=44)
    # 67 and 68 compound gear on a fixed axis
    parts['67_first_gear'] = gear(GX, GY, 10, RP, 20, 14)
    parts['68_second_gear'] = gear(GX, GY, 53, RP, 20, 14)
    # 69 arc rack, turns by -phi about H with the jaw, the mesh point stays on the line from H to the gear
    parts['69_arc_rack'] = arc_rib(HX, HY, 62, R_ARC, -90 - 58, -90 + 58, 12, 16,
                                   n_teeth=24, tooth_h=5.0, rot=-phi)
    # 09 and 09b, the two jaws, lifted above the 13 link so the sweep does not interfere
    for tag, splay, zc in (('09_jaw', -11.0, 62), ('09b_second_jaw', 11.0, 68)):
        a = math.radians(-90 + phi + splay)
        end = (HX + JAW_L * math.cos(a), HY + JAW_L * math.sin(a))
        parts[tag] = bar((HX, HY), end, 26, 12, zc)
    # 13 second link, z 35 to 45
    parts['13_second_link'] = bar((q['px'], q['py']), (X_ROD, yB), 16, 10, 40)
    # 14 guide rod, 16 sleeve, 15 fixed rod
    parts['14_guide_rod'] = box(X_ROD, yB - 55, 40, 14, 120, 14)
    parts['16_second_sleeve'] = box(X_ROD, yB - 115, 40, 34, 26, 14)
    parts['15_fixed_rod'] = box(X_ROD, (Y_REF + min(yB for yB in [q['yB']])) / 2 - 55, 40,
                             12, abs(Y_REF - q['yB']) + 220, 12)
    # 101 mooring rope, leaving the jaw tip along +x
    tip_y = HY - JAW_L * math.cos(math.radians(11.0)) - 2.0
    rope = cq.Workplane("YZ").circle(9).extrude(400)
    parts['101_mooring_rope'] = rope.translate((HX - 120, tip_y, 62))
    # 62 first motor
    parts['62_first_motor'] = disc(0, 0, -95, 34, 40)
    return parts


COLORS = {
    '02_frame': (0.66, 0.69, 0.72), '05_bracket': (0.58, 0.62, 0.66),
    '03_shaft': (0.35, 0.38, 0.42), '04_bearing': (0.50, 0.53, 0.57),
    '63_turntable': (0.90, 0.62, 0.30), '64_first_link': (0.80, 0.28, 0.22),
    '66_first_rack': (0.24, 0.35, 0.50), '67_first_gear': (0.20, 0.45, 0.65),
    '68_second_gear': (0.28, 0.55, 0.72), '69_arc_rack': (0.55, 0.30, 0.65),
    '09_jaw': (0.60, 0.35, 0.72), '09b_second_jaw': (0.36, 0.20, 0.50),
    '13_second_link': (0.15, 0.62, 0.52), '14_guide_rod': (0.15, 0.55, 0.48),
    '16_second_sleeve': (0.30, 0.68, 0.58), '15_fixed_rod': (0.45, 0.50, 0.45),
    '101_mooring_rope': (0.85, 0.75, 0.55), '62_first_motor': (0.40, 0.35, 0.30),
}


def export_pose(theta_deg, tag, svg_opts_list):
    parts = build(theta_deg)
    asm = cq.Assembly()
    for name, wp in parts.items():
        asm.add(wp, name=name, color=cq.Color(*COLORS.get(name, (0.6, 0.6, 0.6))))
    step = os.path.join(HERE, f"assembly_theta{tag}.step")
    asm.save(step)
    comp = cq.Compound.makeCompound([w.val() for w in parts.values()])
    outs = []
    for suffix, opt in svg_opts_list:
        f = os.path.join(HERE, f"pose_{suffix}_theta{tag}.svg")
        exporters.export(comp, f, exportType='SVG', opt=opt)
        outs.append(f)
    return step, outs


SVG_ISO = dict(width=1100, height=840, marginLeft=40, marginTop=40, showAxes=False,
               projectionDir=(1.0, -1.1, 0.75), strokeWidth=0.35, strokeColor=(30, 30, 30),
               hiddenColor=(170, 170, 170), showHidden=False)
SVG_FRONT = dict(width=1100, height=840, marginLeft=40, marginTop=40, showAxes=False,
                 projectionDir=(0, 0, 1), strokeWidth=0.35, strokeColor=(30, 30, 30),
                 hiddenColor=(170, 170, 170), showHidden=False)

PAIRS = [
    ('66_first_rack', '69_arc_rack', 'gap', 2.0),
    ('66_first_rack', '16_second_sleeve', 'gap', 2.0),
    ('14_guide_rod', '63_turntable', 'gap', 2.0),
    ('13_second_link', '69_arc_rack', 'gap', 2.0),
    ('13_second_link', '63_turntable', 'gap', 2.0),
    ('64_first_link', '05_bracket', 'gap', 2.0),
    ('16_second_sleeve', '09_jaw', 'gap', 2.0),
    ('09_jaw', '02_frame', 'gap', 2.0),
    ('09_jaw', '66_first_rack', 'gap', 2.0),
    ('09b_second_jaw', '66_first_rack', 'gap', 2.0),
    ('09_jaw', '13_second_link', 'gap', 2.0),
    ('09_jaw', '67_first_gear', 'gap', 2.0),
    ('09_jaw', '101_mooring_rope', 'contact', 0.0),
    ('09b_second_jaw', '101_mooring_rope', 'contact', 0.0),
]


def clearance():
    rows = []
    for th in range(57, 223, 15):
        parts = build(th)
        for a, b, kind, req in PAIRS:
            try:
                d = parts[a].val().distance(parts[b].val())
            except Exception:
                d = float('nan')
            rows.append(dict(theta=th, part_a=a, part_b=b, kind=kind, required=req,
                             clearance=round(d, 3),
                             verdict='PASS' if d >= req else 'FAIL'))
        print(f'  theta {th:>3} deg done')
    with open(os.path.join(HERE, 'clearance.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['theta', 'part_a', 'part_b', 'kind',
                                          'required', 'clearance', 'verdict'])
        w.writeheader(); w.writerows(rows)
    return rows


def main():
    # working range: 57 deg clamped (phi 0), 138 deg releasing (phi 90), 222 deg fully open (phi 180)
    poses = (57, 100, 138, 222)
    print('=== exporting four configurations as STEP and SVG ===')
    for th in poses:
        step, svgs = export_pose(th, f'{th:03d}', [('iso', SVG_ISO), ('front', SVG_FRONT)])
        print(f'  θ={th:>3}° φ={pose(th)["phi"]:.0f}° -> {os.path.basename(step)} , {len(svgs)} svg')
    print('=== clearance scan over 12 configurations and %d pairs ===' % len(PAIRS))
    rows = clearance()
    gaps = [r for r in rows if r['kind'] == 'gap']
    fails = [r for r in gaps if r['verdict'] == 'FAIL']
    cont = [r for r in rows if r['kind'] == 'contact']
    print(f'\n{len(gaps)} clearance pairs, {len(fails)} below 2.0 mm')
    for r in fails[:20]:
        print(f"  θ={r['theta']:>3}° {r['part_a']} × {r['part_b']} = {r['clearance']} mm")
    if not fails:
        print(f"  all pass, smallest clearance {min(g['clearance'] for g in gaps):.2f} mm")
    if cont:
        mx = max(c['clearance'] for c in cont)
        print(f'{len(cont)} contact pairs, largest gap {mx:.2f} mm')


if __name__ == '__main__':
    main()

