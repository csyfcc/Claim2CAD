#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""N1, the composite mooring head: assembly and clearance check

N1 is the two-chain layout of case A with vacuum sealing, a ratchet lock and an idle stroke for ordering.

Three things differ from case A:
  1) the motion law: the jaw stays open until the seal is made, an idle stroke of up to 62.36 mm or 45 per cent,
        and the remaining 76.22 mm of stroke carries the 180 degrees of locking
  2) the toothed sector of the arc rack is moved back, the first part is a plain arc with no mesh
  3) new locking parts, ratchet wheel 70, pawl 71 and pawl spring 72, and a pad 73 merged into the jaw

The clearance rule is the one of case A, 2.0 mm for every pair but the ratchet and pawl, which touch by design.
"""
import os, sys, math, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from cadquery import exporters
import assembly_3d as A3

HERE = os.path.dirname(os.path.abspath(__file__))
HX, HY = A3.HX, A3.HY
JAW_L = A3.JAW_L

# ---- motion law of the idle stroke -----------------------------------------
S_MAX = A3.S_MAX
S_SEAL = 0.45 * S_MAX                       # contact counts as a seal, at 45 per cent of the stroke
R_SEL = (S_MAX - S_SEAL) / math.pi          # equivalent radius that turns the remaining stroke into 180 degrees
R_R = 60.0                                  # root circle radius of the ratchet wheel
Z_RATCHET = 86.0                            # height of the ratchet layer, the top layer, clear of the jaw sweep
T_RATCHET = 12.0
R_PAWL = 108.0                              # distance from the pawl pin to the ratchet centre
R_TIP = 71.0                                # radius of the pawl tip, 1 mm outside the tip circle of 70

_pose0 = A3.pose
def pose_n1(th):
    q = _pose0(th)
    s = q['s']
    q['phi_A'] = q['phi']                   # jaw angle of the original topology, kept for the comparison
    q['phi'] = 0.0 if s <= S_SEAL else min(180.0, math.degrees((s - S_SEAL) / R_SEL))
    return q

_build0 = A3.build                          # keep the original builder, the renderer replaces A3.build
A3.pose = pose_n1                           # make A3.build follow the N1 motion law


def ratchet(cx, cy, cz, r_root, n_teeth, t, phi_deg):
    """Ratchet wheel, 18 asymmetric teeth, turning with the jaw angle phi"""
    pts = []
    for k in range(n_teeth):
        a0 = 2 * math.pi * k / n_teeth + math.radians(phi_deg)
        a1 = a0 + 2 * math.pi / n_teeth
        pts.append((cx + r_root * math.cos(a0), cy + r_root * math.sin(a0)))
        pts.append((cx + (r_root + 10.0) * math.cos(a0 + 0.28 * (a1 - a0)),
                    cy + (r_root + 10.0) * math.sin(a0 + 0.28 * (a1 - a0))))
        pts.append((cx + r_root * math.cos(a0 + 0.80 * (a1 - a0)),
                    cy + r_root * math.sin(a0 + 0.80 * (a1 - a0))))
    body = cq.Workplane("XY").polyline(pts).close().extrude(t).translate((0, 0, cz - t / 2))
    hub = cq.Workplane("XY").circle(22).extrude(cz - t / 2 - 72.0).translate((cx, cy, 72.0))
    return body.union(hub)


def build_n1(th):
    parts = _build0(th)
    phi = pose_n1(th)['phi']

    # 70 ratchet wheel, turns with the jaw
    parts['70_ratchet_wheel'] = ratchet(HX, HY, Z_RATCHET, R_R, 18, T_RATCHET, -phi)
    # 71 pawl, pin directly below the ratchet centre, tip reaching the rim
    parts['71_pawl'] = A3.bar((HX, HY - R_PAWL), (HX, HY - R_TIP), 16, T_RATCHET, Z_RATCHET)
    # 72 pawl spring, a schematic part pressing the tail of the pawl
    parts['72_spring'] = A3.disc(HX, HY - R_PAWL - 16, Z_RATCHET, 9, 26)

    # 73 vacuum pad, merged into the jaw body, no pair of its own, contact by design
    a = math.radians(-90 + phi - 11.0)
    tip = (HX + JAW_L * math.cos(a), HY + JAW_L * math.sin(a))
    pad = cq.Workplane("XY").circle(16).extrude(8)
    pad = pad.translate((tip[0], tip[1], 70))
    parts['09_jaw'] = parts['09_jaw'].union(pad)
    return parts


COLORS = dict(A3.COLORS)
COLORS.update({'70_ratchet_wheel': (0.78, 0.58, 0.20), '71_pawl': (0.55, 0.36, 0.16),
               '72_spring': (0.45, 0.45, 0.48)})

PAIRS = [
    ('70_ratchet_wheel', '71_pawl', 0.0),
    ('70_ratchet_wheel', '09_jaw', 2.0),
    ('70_ratchet_wheel', '09b_second_jaw', 2.0),
    ('70_ratchet_wheel', '69_arc_rack', 2.0),
    ('70_ratchet_wheel', '66_first_rack', 2.0),
    ('70_ratchet_wheel', '13_second_link', 2.0),
    ('70_ratchet_wheel', '02_frame', 2.0),
    ('71_pawl', '02_frame', 2.0),
    ('71_pawl', '66_first_rack', 2.0),
    ('71_pawl', '69_arc_rack', 2.0),
    ('72_spring', '02_frame', 2.0),
    ('09_jaw', '13_second_link', 2.0),
    ('09_jaw', '66_first_rack', 2.0),
    ('09_jaw', '67_first_gear', 2.0),
    ('09b_second_jaw', '66_first_rack', 2.0),
]

POSES = [57, 90, 115, 133, 150, 180, 200, 222]


def clearance():
    rows = []
    for th in POSES:
        parts = build_n1(th)
        q = pose_n1(th)
        for a, b, req in PAIRS:
            d = parts[a].val().distance(parts[b].val())
            rows.append(dict(theta=th, phi=round(q['phi'], 1), part_a=a, part_b=b,
                             required=req, clearance=round(d, 3),
                             verdict='PASS' if d >= req else 'FAIL'))
        print(f"  theta {th:>3} deg  phi {q['phi']:6.1f} deg  done")
    with open(os.path.join(HERE, 'n1_clearance.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['theta', 'phi', 'part_a', 'part_b',
                                          'required', 'clearance', 'verdict'])
        w.writeheader(); w.writerows(rows)
    return rows


def export(th):
    parts = {k: v for k, v in build_n1(th).items() if not k.startswith('_')}
    asm = cq.Assembly()
    for name, wp in parts.items():
        asm.add(wp, name=name, color=cq.Color(*COLORS.get(name, (0.6, 0.6, 0.6))))
    asm.save(os.path.join(HERE, f'n1_assembly_theta{th:03d}.step'))
    comp = cq.Compound.makeCompound([w.val() for w in parts.values()])
    exporters.export(comp, os.path.join(HERE, f'n1_iso_theta{th:03d}.svg'),
                     exportType='SVG', opt=A3.SVG_ISO)
    return parts


def main():
    print('=== N1 parameters ===')
    print(f's_max={S_MAX:.2f}  s_seal={S_SEAL:.2f}  R_SEL={R_SEL:.2f}')
    print(f'ratchet R={R_R:.0f}, 18 teeth, at z={Z_RATCHET:.0f}; pawl pin R={R_PAWL:.0f}, tip R={R_TIP:.0f}')
    print('=== clearance scan ===')
    rows = clearance()
    fails = [r for r in rows if r['verdict'] == 'FAIL']
    ok = [r for r in rows if r['required'] >= 2.0 and r['verdict'] == 'PASS']
    print(f'\npairs held to 2.0 mm: {len(ok)} pass, {len([r for r in rows if r["required"]>=2.0])-len(ok)} fail')
    for r in fails:
        print(f"  FAIL theta {r['theta']} deg {r['part_a']} x {r['part_b']} = {r['clearance']}")
    if ok:
        mn = min(ok, key=lambda r: r['clearance'])
        print(f"  smallest clearance {mn['clearance']} mm at theta {mn['theta']} deg, {mn['part_a']} x {mn['part_b']}")
    print('=== export ===')
    for th in (57, 133, 180, 222):
        export(th); print(f'  theta {th} deg done')


if __name__ == '__main__':
    main()
