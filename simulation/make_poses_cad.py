# -*- coding: utf-8 -*-
"""Regenerate mechanism source PNGs (poses, lock) as professional CadQuery+VTK renders."""
import os, math, csv
import cadquery as cq
import vtk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY = (0.12, 0.22, 0.39); PALE = (0.72, 0.82, 0.93)
RED = (0.75, 0.0, 0.0); GREY = (0.62, 0.62, 0.62)


def _teeth_rack(x0, x1, y, z, h, n=10, tw=6, td=6):
    out = []
    step = (x1 - x0) / n
    for k in range(n):
        xc = x0 + step * (k + 0.5)
        out.append(cq.Solid.makeBox(tw, td, h, cq.Vector(xc - tw / 2, y - td, z)))
    return out


def _sector_teeth(cx, cy, R, z, h, a0, a1, n=12, tw=5, td=6):
    out = []
    for k in range(n):
        ang = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
        b = cq.Solid.makeBox(td, tw, h, cq.Vector(0, -tw / 2, 0))
        b = b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(ang))
        b = b.translate(cq.Vector(cx + R * math.cos(ang), cy + R * math.sin(ang), z))
        out.append(b)
    return out


def _arc_band(cx, cy, r0, r1, z, h, a0, a1):
    """One solid ring segment between r0 and r1, cut from an annulus by a wedge."""
    ann = cq.Solid.makeCylinder(r1, h, cq.Vector(cx, cy, z)).cut(
        cq.Solid.makeCylinder(r0, h, cq.Vector(cx, cy, z)))
    n = 24
    pts = [(0.0, 0.0)]
    for k in range(n + 1):
        ang = math.radians(a0 + (a1 - a0) * k / n)
        pts.append((r1 * 1.4 * math.cos(ang), r1 * 1.4 * math.sin(ang)))
    pie = cq.Workplane("XY").polyline(pts).close().extrude(h)
    pie = pie.translate(cq.Vector(cx, cy, z))
    try:
        return ann.intersect(pie.val())
    except Exception as e:
        print("band fallback", e)
        return None


def build_pose(theta, s, h, redesigned=False, phi=None):
    parts = []
    parts.append((cq.Solid.makeBox(560, 240, 8, cq.Vector(-140, -150, -8)), GREY))
    parts.append((cq.Solid.makeCylinder(60, 14, cq.Vector(0, 0, 0)), NAVY))
    dth = theta - 57.0
    a1 = math.radians(40 + dth); a2 = math.radians(220 + dth)
    p1 = (45 * math.cos(a1), 45 * math.sin(a1)); p2 = (45 * math.cos(a2), 45 * math.sin(a2))
    parts.append((cq.Solid.makeCylinder(8, 30, cq.Vector(p1[0], p1[1], 14)), RED))
    parts.append((cq.Solid.makeCylinder(8, 30, cq.Vector(p2[0], p2[1], 14)), RED))
    dx = s
    rack_x0, rack_y = 150 + dx, 70
    dxr, dyr = rack_x0 - p1[0], rack_y - p1[1]
    L = math.hypot(dxr, dyr)
    rod = cq.Solid.makeBox(L, 14, 10, cq.Vector(0, -7, 0))
    rod = rod.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(math.atan2(dyr, dxr)))
    rod = rod.translate(cq.Vector(p1[0], p1[1], 44))
    parts.append((rod, NAVY))
    parts.append((cq.Solid.makeBox(10, 10, 8, cq.Vector(rack_x0 - 5, rack_y - 5, 36)), NAVY))
    parts.append((cq.Solid.makeBox(120, 20, 12, cq.Vector(rack_x0, rack_y - 10, 24)), PALE))
    for t in _teeth_rack(rack_x0, rack_x0 + 120, rack_y - 10, 24, 12):
        parts.append((t, PALE))
    tooth_line = rack_y - 22
    R = 24.26 if redesigned else 44.112
    cy = tooth_line - R
    if phi is None:
        phi = math.degrees(s / R)
    if redesigned:
        # single-colour arc-rack gear: full toothed ring, no sector split
        parts.append((cq.Solid.makeCylinder(R, 12, cq.Vector(210, cy, 24)), PALE))
        for t in _sector_teeth(210, cy, R, 24, 12, phi, 360 + phi, n=20):
            parts.append((t, PALE))
        # idle sector as a separate red band outside the tooth tips, held at the
        # take-up position beside the ratchet so it never crosses the linear rack
        band = _arc_band(210, cy, R + 9, R + 26, 24, 12, 205, 295)
        if band is not None:
            parts.append((band, RED))
    else:
        parts.append((cq.Solid.makeCylinder(R, 12, cq.Vector(210, cy, 24)), PALE))
        for t in _sector_teeth(210, cy, R, 24, 12, phi, 360 + phi, n=20):
            parts.append((t, PALE))
    # clamping plate riding on the gear top face and keyed to the shaft, kept at the
    # arc-rack angular position so it never sweeps into the linear rack bar
    clamp = cq.Solid.makeBox(R + 2, 22, 8, cq.Vector(210, cy - 11, 38))
    clamp = clamp.rotate(cq.Vector(210, cy, 0), cq.Vector(210, cy, 1), phi)
    parts.append((clamp, NAVY))
    dy = -h
    sx, sy = -60, -90 + dy
    dx2, dy2 = sx - p2[0], sy - p2[1]
    L2 = math.hypot(dx2, dy2)
    rod2 = cq.Solid.makeBox(L2, 14, 10, cq.Vector(0, -7, 0))
    rod2 = rod2.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(math.atan2(dy2, dx2)))
    rod2 = rod2.translate(cq.Vector(p2[0], p2[1], 44))
    parts.append((rod2, NAVY))
    parts.append((cq.Solid.makeBox(10, 10, 4, cq.Vector(sx - 5, sy - 5, 40)), NAVY))
    parts.append((cq.Solid.makeBox(24, 40, 16, cq.Vector(sx - 12, sy - 20, 24)), PALE))
    parts.append((cq.Solid.makeBox(6, 90, 10, cq.Vector(sx - 20, sy - 45, 20)), GREY))
    parts.append((cq.Solid.makeBox(6, 90, 10, cq.Vector(sx + 14, sy - 45, 20)), GREY))
    if redesigned:
        parts.append((cq.Solid.makeCylinder(20, 10, cq.Vector(140, -70, 24)), RED))
        for t in _sector_teeth(140, -70, 20, 24, 10, 0, 360, n=12, tw=4, td=5):
            parts.append((t, RED))
        pawl = cq.Solid.makeBox(30, 8, 8, cq.Vector(0, -4, 0))
        pawl = pawl.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 40)
        pawl = pawl.translate(cq.Vector(158, -52, 30))
        parts.append((pawl, RED))
    return parts


def render(parts, path, size=(900, 760), zoom=1.15, focus=None, pscale=80):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    allpts = []
    for solid, color in parts:
        verts, tris = solid.tessellate(0.2)
        pts = vtk.vtkPoints()
        for v in verts:
            pts.InsertNextPoint(v.x, v.y, v.z); allpts.append((v.x, v.y, v.z))
        cells = vtk.vtkCellArray()
        for t in tris:
            cells.InsertNextCell(3)
            for i in t: cells.InsertCellPoint(i)
        pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        a = vtk.vtkActor(); a.SetMapper(m)
        pr = a.GetProperty(); pr.SetColor(*color)
        pr.SetAmbient(0.35); pr.SetDiffuse(0.75); pr.SetSpecular(0.15); pr.SetSpecularPower(20)
        ren.AddActor(a)
    xs = [p[0] for p in allpts]; ys = [p[1] for p in allpts]; zs = [p[2] for p in allpts]
    if focus:
        cx, cy, cz = focus
    else:
        cx, cy, cz = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2
    rw = vtk.vtkRenderWindow(); rw.AddRenderer(ren); rw.SetOffScreenRendering(1); rw.SetSize(*size)
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOn()
    cam.SetViewUp(0, 0, 1)
    if focus:
        cx, cy, cz = focus
        cam.SetFocalPoint(cx, cy, cz); cam.SetPosition(cx + 300, cy - 300, cz + 260)
        cam.SetParallelScale(pscale)
        ren.ResetCameraClippingRange()
    else:
        cam.SetFocalPoint(cx, cy, cz); cam.SetPosition(cx + 300, cy - 300, cz + 260)
        ren.ResetCamera(); cam.Zoom(zoom)
    rw.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(rw); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()


def crop(p, pad=10):
    im = Image.open(p).convert("RGB")
    bbox = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    if bbox:
        bbox = (max(0, bbox[0]-pad), max(0, bbox[1]-pad), min(im.size[0], bbox[2]+pad), min(im.size[1], bbox[3]+pad))
        im = im.crop(bbox)
    return im


def poses():
    rows = list(csv.DictReader(open(os.path.join(HERE, "kinematics.csv"), encoding="utf-8-sig")))
    targets = [57, 100, 138, 222]
    imgs = []
    for t in targets:
        r = min(rows, key=lambda r: abs(float(r["theta"]) - t))
        s = float(r["s"]) - float(min(rows, key=lambda r: abs(float(r["theta"])-57))["s"])
        h = float(r["h"]) - float(min(rows, key=lambda r: abs(float(r["theta"])-57))["h"])
        p = os.path.join(HERE, "_pose_%d.png" % t)
        render(build_pose(t, s, h), p)
        imgs.append((t, crop(p)))
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 6.4))
    for ax, (t, im) in zip(axes.ravel(), imgs):
        ax.imshow(im); ax.axis("off")
        ax.text(0.02, 0.98, r"$\theta = %d^\circ$" % t, transform=ax.transAxes,
                fontsize=11, va="top", ha="left", color="black")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01, wspace=0.02, hspace=0.02)
    fig.savefig(os.path.join(HERE, "fig_3d_poses.png"), dpi=300, facecolor="white")
    plt.close(fig)
    print("saved fig_3d_poses.png")


def lock():
    # released phi=0 and locked phi=180, redesigned clamp+ratchet close-up
    imgs = []
    for phi, tag in ((0, "rel"), (180, "lock")):
        parts = build_pose(57 + phi * 0.0, 62.36 + (76.22 if phi else 0), 0, redesigned=True, phi=phi)
        # keep only clamp / arc / ratchet region by focusing camera there
        p = os.path.join(HERE, "_lock_%s.png" % tag)
        render(parts, p, size=(700, 700), focus=(182, -22, 26), pscale=118)
        imgs.append(crop(p))
    w = max(i.width for i in imgs); h = max(i.height for i in imgs)
    canvas = Image.new("RGB", (w * 2 + 30, h), (255, 255, 255))
    canvas.paste(imgs[0], (0, 0)); canvas.paste(imgs[1], (w + 30, 0))
    canvas.save(os.path.join(HERE, "fig_n1_lock.png"))
    print("saved fig_n1_lock.png")


if __name__ == "__main__":
    poses(); lock()