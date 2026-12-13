# -*- coding: utf-8 -*-
"""Professional CAD render of Fig.11 via CadQuery (OpenCascade) + VTK."""
import os, math
import cadquery as cq
import vtk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY = (0.12, 0.22, 0.39)
PALE = (0.72, 0.82, 0.93)
RED = (0.75, 0.0, 0.0)
GREY = (0.62, 0.62, 0.62)


def teeth_rack(x0, x1, y, z, h, n=10, tw=6, td=6):
    solids = []
    step = (x1 - x0) / n
    for k in range(n):
        xc = x0 + step * (k + 0.5)
        solids.append(cq.Solid.makeBox(tw, td, h, cq.Vector(xc - tw / 2, y - td, z)))
    return solids


def sector_teeth(cx, cy, R, z, h, a0, a1, n=12, tw=5, td=6):
    solids = []
    for k in range(n):
        ang = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
        b = cq.Solid.makeBox(td, tw, h, cq.Vector(0, -tw / 2, 0))
        b = b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(ang))
        b = b.translate(cq.Vector(cx + R * math.cos(ang), cy + R * math.sin(ang), z))
        solids.append(b)
    return solids


def arc_band(cx, cy, r0, r1, z, h, a0, a1):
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
        seg = ann.intersect(pie.val())
    except Exception as e:
        print("band fallback", e)
        return None
    return seg


def build(redesigned):
    parts = []  # (solid, color)
    # frame
    parts.append((cq.Solid.makeBox(560, 240, 8, cq.Vector(-140, -150, -8)), GREY))
    # turntable
    parts.append((cq.Solid.makeCylinder(60, 14, cq.Vector(0, 0, 0)), NAVY))
    p1 = (45 * math.cos(math.radians(40)), 45 * math.sin(math.radians(40)))
    p2 = (45 * math.cos(math.radians(220)), 45 * math.sin(math.radians(220)))
    parts.append((cq.Solid.makeCylinder(8, 30, cq.Vector(p1[0], p1[1], 14)), RED))
    parts.append((cq.Solid.makeCylinder(8, 30, cq.Vector(p2[0], p2[1], 14)), RED))
    # first rod pin1 -> rack
    rack_x0, rack_y = 150, 70
    dx, dy = rack_x0 - p1[0], rack_y - p1[1]
    L = math.hypot(dx, dy)
    rod = cq.Solid.makeBox(L, 14, 10, cq.Vector(0, -7, 0))
    rod = rod.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(math.atan2(dy, dx)))
    rod = rod.translate(cq.Vector(p1[0], p1[1], 44))
    parts.append((rod, NAVY))
    parts.append((cq.Solid.makeBox(10, 10, 8, cq.Vector(rack_x0 - 5, rack_y - 5, 36)), NAVY))
    # rack
    parts.append((cq.Solid.makeBox(120, 20, 12, cq.Vector(rack_x0, rack_y - 10, 24)), PALE))
    for t in teeth_rack(rack_x0, rack_x0 + 120, rack_y - 10, 24, 12):
        parts.append((t, PALE))
    # arc rack: single-colour toothed gear, idle sector as an outer red band
    tooth_line = rack_y - 22
    R = 24.26 if redesigned else 44.112
    cy = tooth_line - R
    parts.append((cq.Solid.makeCylinder(R, 12, cq.Vector(210, cy, 24)), PALE))
    for t in sector_teeth(210, cy, R, 24, 12, 0, 360, n=20):
        parts.append((t, PALE))
    if redesigned:
        band = arc_band(210, cy, R + 9, R + 26, 24, 12, 152, 298)
        if band is not None:
            parts.append((band, RED))
    # clamping plate riding on the gear top face and keyed to the shaft
    parts.append((cq.Solid.makeBox(R + 2, 22, 8, cq.Vector(210, cy - 11, 38)), NAVY))
    # guide rod pin2 -> slider
    sx, sy = -60, -90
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
        # ratchet + pawl + spring
        parts.append((cq.Solid.makeCylinder(20, 10, cq.Vector(140, -70, 24)), RED))
        for t in sector_teeth(140, -70, 20, 24, 10, 0, 360, n=12, tw=4, td=5):
            parts.append((t, RED))
        pawl = cq.Solid.makeBox(30, 8, 8, cq.Vector(0, -4, 0))
        pawl = pawl.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 40)
        pawl = pawl.translate(cq.Vector(158, -52, 30))
        parts.append((pawl, RED))
        try:
            helix = cq.Wire.makeHelix(6, 24, 6)
            spring = cq.Workplane("XY").circle(1.6).sweep(cq.Workplane(obj=helix), isFrenet=True)
            sv = spring.val().translate(cq.Vector(186, -64, 26))
            parts.append((sv, RED))
        except Exception as e:
            print("spring fallback", e)
            parts.append((cq.Solid.makeCylinder(6, 24, cq.Vector(186, -64, 26)), RED))
    return parts


def render(parts, path, size=(1000, 800)):
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    allpts = []
    for solid, color in parts:
        verts, tris = solid.tessellate(0.2)
        pts = vtk.vtkPoints()
        for v in verts:
            pts.InsertNextPoint(v.x, v.y, v.z)
            allpts.append((v.x, v.y, v.z))
        cells = vtk.vtkCellArray()
        for t in tris:
            cells.InsertNextCell(3)
            for i in t:
                cells.InsertCellPoint(i)
        pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        a = vtk.vtkActor(); a.SetMapper(m)
        pr = a.GetProperty()
        pr.SetColor(*color); pr.SetAmbient(0.35); pr.SetDiffuse(0.75)
        pr.SetSpecular(0.15); pr.SetSpecularPower(20)
        ren.AddActor(a)
    xs = [p[0] for p in allpts]; ys = [p[1] for p in allpts]; zs = [p[2] for p in allpts]
    cx, cy, cz = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2
    rw = vtk.vtkRenderWindow(); rw.AddRenderer(ren); rw.SetOffScreenRendering(1); rw.SetSize(*size)
    cam = ren.GetActiveCamera()
    cam.ParallelProjectionOn()
    cam.SetFocalPoint(cx, cy, cz)
    cam.SetPosition(cx + 300, cy - 300, cz + 260)
    cam.SetViewUp(0, 0, 1)
    ren.ResetCamera()
    cam.Zoom(1.15)
    rw.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(rw); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()


def compose():
    from PIL import Image, ImageChops
    def crop(p):
        im = Image.open(p).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bbox = ImageChops.difference(im, bg).getbbox()
        if bbox:
            pad = 12
            bbox = (max(0, bbox[0]-pad), max(0, bbox[1]-pad),
                    min(im.size[0], bbox[2]+pad), min(im.size[1], bbox[3]+pad))
            im = im.crop(bbox)
        return im
    ia = crop(os.path.join(HERE, "_cad_a.png"))
    ib = crop(os.path.join(HERE, "_cad_b.png"))
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6))
    for ax, im, title, sub in (
        (axes[0], ia, "(a) patent configuration", r"release $81^\circ$ before hold $123.5^\circ$, $\Delta=42.5^\circ$"),
        (axes[1], ib, "(b) redesigned configuration", r"release $105^\circ$ before hold $123.5^\circ$, $\Delta=18.5^\circ$, order by teeth"),
    ):
        ax.imshow(im); ax.axis("off")
        ax.set_title(title, fontsize=8.5, fontweight="bold", color="#1F3864")
        ax.text(0.5, -0.02, sub, transform=ax.transAxes, fontsize=6.6, ha="center", color="#C00000" if "42.5" in sub else "#1F3864")
    handles = [Patch(facecolor="#1F3864", label="turntable, rods, clamp"),
               Patch(facecolor="#B8D0ED", label="rack and arc rack"),
               Patch(facecolor="#C00000", label="crank pins, idle sector, ratchet, pawl, spring"),
               Patch(facecolor="#9E9E9E", label="frame and guide rail")]
    fig.legend(handles=handles, loc="lower center", ncol=2, fontsize=6.4, frameon=False,
               bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.14, wspace=0.02)
    for t in fig.findobj(matplotlib.text.Text):
        t.set_color("black")
    fig.savefig(os.path.join(HERE, "fig12_mechevol.png"), dpi=600, facecolor="white")
    plt.close(fig)
    print("saved fig12_mechevol.png")


if __name__ == "__main__":
    render(build(False), os.path.join(HERE, "_cad_a.png"))
    render(build(True), os.path.join(HERE, "_cad_b.png"))
    compose()