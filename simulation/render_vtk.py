#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN110758645B, true colour render of the assembly (vtk off screen), the paper figures
Writes 300 dpi PNGs: one isometric view, a four-configuration plate and a sweep strip
"""
import os, sys, math
import vtk
from PIL import Image, ImageDraw, ImageFont
import assembly_3d as A3

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 2200, 1600

def to_actor(shape, color, opacity=1.0):
    verts, tris = shape.tessellate(0.4)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        if len(t) == 3:
            cells.InsertNextCell(3)
            for i in t:
                cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)

    nrm = vtk.vtkPolyDataNormals()
    nrm.SetInputData(pd)
    nrm.SetFeatureAngle(45)
    nrm.ConsistencyOn()
    nrm.SplittingOff()
    nrm.Update()

    m = vtk.vtkPolyDataMapper()
    m.SetInputConnection(nrm.GetOutputPort())
    act = vtk.vtkActor()
    act.SetMapper(m)
    p = act.GetProperty()
    p.SetColor(*color)
    p.SetOpacity(opacity)
    p.SetAmbient(0.28)
    p.SetDiffuse(0.75)
    p.SetSpecular(0.25)
    p.SetSpecularPower(28)
    return act

def add_edges(ren, shape, color=(0.15, 0.15, 0.18), lw=1.6):
    verts, tris = shape.tessellate(0.4)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        if len(t) == 3:
            cells.InsertNextCell(3)
            for i in t:
                cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    fe = vtk.vtkFeatureEdges()
    fe.SetInputData(pd)
    fe.BoundaryEdgesOff()
    fe.NonManifoldEdgesOff()
    fe.ManifoldEdgesOff()
    fe.FeatureEdgesOn()
    fe.SetFeatureAngle(32)
    fe.Update()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(fe.GetOutputPort())
    a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*color)
    a.GetProperty().SetLineWidth(lw)
    ren.AddActor(a)

def render(theta, azim=45, elev=42, size=(W, H), show='all', zoom=1.0,
           focal=(-25, 20, -20), dist=900, ghost=('02_frame',)):
    parts = A3.build(theta)
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    for name, wp in parts.items():
        if show == 'core' and name in ('01_fixed_pier', '02_support_plate', '62_first_motor', '03_shaft'):
            continue
        if name in ghost:
            continue
        sh = wp.val()
        ren.AddActor(to_actor(sh, A3.COLORS.get(name, (0.6, 0.6, 0.6))))
        add_edges(ren, sh)
    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.AddRenderer(ren)
    rw.SetSize(*size)
    rw.SetMultiSamples(8)

    # explicit camera, placed in spherical coordinates, looking at focal, up along +Y
    az, el = math.radians(azim), math.radians(elev)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*focal)
    cam.SetPosition(focal[0] + dist * math.cos(el) * math.cos(az),
                    focal[1] + dist * math.cos(el) * math.sin(az),
                    focal[2] + dist * math.sin(el))
    cam.SetViewUp(0, 1, 0)
    cam.OrthogonalizeViewUp()
    cam.ParallelProjectionOn()
    cam.SetParallelScale(250.0 / zoom)
    ren.ResetCameraClippingRange()

    rw.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(rw)
    w2i.SetScale(1)
    w2i.ReadFrontBufferOff()
    w2i.Update()
    wr = vtk.vtkPNGWriter()
    path = os.path.join(HERE, f'_r_{theta:03d}_{abs(hash((azim, elev, show, zoom)))%9999}.png')
    wr.SetFileName(path)
    wr.SetInputConnection(w2i.GetOutputPort())
    wr.Write()
    return path

def trim(path, margin=48):
    """Trim the white border and keep a uniform margin"""
    im = Image.open(path).convert('RGB')
    gray = im.convert('L')
    w, h = im.size
    px = gray.load()
    xs, ys = [], []
    step = 2
    for y in range(0, h, step):
        for x in range(0, w, step):
            if px[x, y] < 245:
                xs.append(x); ys.append(y)
    if not xs:
        return im
    box = (max(0, min(xs) - margin), max(0, min(ys) - margin),
           min(w, max(xs) + margin), min(h, max(ys) + margin))
    return im.crop(box)

def font(sz):
    for f in ('msyh.ttc', 'msyhbd.ttc', 'simhei.ttf'):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            continue
    return ImageFont.load_default()

def label(img, text, xy, sz=64, color=(25, 25, 28)):
    d = ImageDraw.Draw(img)
    d.text(xy, text, font=font(sz), fill=color, stroke_width=0)

def montage(paths, labels, cols, out, title=None, pad=40):
    ims = [trim(p) for p in paths]
    w = max(i.size[0] for i in ims) + pad * 2
    h = max(i.size[1] for i in ims) + pad * 2
    rows = math.ceil(len(ims) / cols)
    canvas = Image.new('RGB', (w * cols, h * rows), 'white')
    for i, im in enumerate(ims):
        ox = (i % cols) * w
        oy = (i // cols) * h
        canvas.paste(im, (ox + (w - im.size[0]) // 2, oy + (h - im.size[1]) // 2))
    for i, lb in enumerate(labels):
        label(canvas, lb, ((i % cols) * w + 46, (i // cols) * h + 30), 56)
    canvas.save(out, dpi=(300, 300))
    return out

def main():
    A3.COLORS['09b_second_jaw'] = (0.36, 0.20, 0.50)
    CAM = dict(azim=38, elev=24, zoom=0.70, focal=(-262, -195, 0))
    POSES = (57, 100, 138, 222)

    print('rendering the four configurations...')
    paths, labels = [], []
    for th in POSES:
        paths.append(render(th, size=(1500, 1150), **CAM))
        labels.append(f'θ = {th}°')
        print('  ', th)
    montage(paths, labels, 2, os.path.join(HERE, 'fig_3d_poses.png'))

    print('rendering the assembly...')
    p = render(57, size=(3000, 2200), **CAM)
    trim(p).save(os.path.join(HERE, 'fig_3d_overview.png'), dpi=(300, 300))

    print('rendering the moving parts without the frame...')
    p = render(57, size=(3000, 2200), show='core', **CAM)
    trim(p).save(os.path.join(HERE, 'fig_3d_core.png'), dpi=(300, 300))
    print('done')

if __name__ == '__main__':
    main()
