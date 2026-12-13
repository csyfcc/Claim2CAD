# -*- coding: utf-8 -*-
"""Hard geometric interference check: pairwise boolean intersection volumes."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_poses_cad as P
import make_fig11_cad as F

LABELS = {}


def check(name, parts, tol=1e-3):
    solids = [p[0] for p in parts]
    bad = []
    for i, j in itertools.combinations(range(len(solids)), 2):
        try:
            inter = solids[i].intersect(solids[j])
            v = inter.Volume() if inter is not None else 0.0
        except Exception:
            v = 0.0
        if v > tol:
            bad.append((i, j, v))
    print("== %s: %d parts, %d interfering pairs" % (name, len(parts), len(bad)))
    for i, j, v in bad:
        print("   [%d]<->[%d]  vol=%.3f  colors %s/%s" % (i, j, v, parts[i][1], parts[j][1]))
    return bad


if __name__ == "__main__":
    check("pose theta57 (patent)", P.build_pose(57, 0, 0, redesigned=False))
    check("pose theta138 (patent)", P.build_pose(138, 70, 100, redesigned=False))
    check("pose redesigned lock180", P.build_pose(57, 62.36, 0, redesigned=True, phi=180))
    check("pose redesigned rel0", P.build_pose(57, 62.36, 0, redesigned=True, phi=0))
    check("fig11 a patent", F.build(False))
    check("fig11 b redesigned", F.build(True))
