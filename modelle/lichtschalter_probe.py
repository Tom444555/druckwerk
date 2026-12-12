#!/usr/bin/env python3
"""Probe-Rahmen für Toms Merten-Einsatz (System M, 12.12.2026): nur dünne Rahmenplatte + 4 federnde Zungen, die seitlich
am Tragring klemmen. Drei Weiten nebeneinander (Zungen innen 70,6 / 71,2 / 71,8 mm), Kennung = 1/2/3 Kerben an der Ecke.
Tom steckt jede auf und meldet, welche sitzt; danach entsteht der echte Rahmen mit Zopf. Druck: Vorderseite aufs Bett, ohne Stützen.
Rahmen außen 80,5 (Merten 1-M), Öffnung 56,1 (Wippe 55,5 + 0,3 je Seite)."""
import argparse, numpy as np, manifold3d as mf, trimesh
from pathlib import Path

A, OEFF, DICK = 80.5, 56.1, 1.6
ZB, ZD, ZL = 14.0, 1.2, 4.0       # Zunge Breite, Dicke, Länge nach hinten

def rr(a, r, h):
    from shapely.geometry import box
    from manifold3d import CrossSection
    from shapely.geometry.polygon import orient
    g = orient(box(-a / 2 + r, -a / 2 + r, a / 2 - r, a / 2 - r).buffer(r, 24), 1.0)   # gegen den Uhrzeigersinn
    return CrossSection([list(g.exterior.coords)[:-1]]).extrude(h)

def probe(weite, kerben):
    p = rr(A, 4, DICK) - rr(OEFF, 0.8, DICK + 2).translate((0, 0, -1))
    for ang in (0, 90, 180, 270):
        z = mf.Manifold.cube((ZB, ZD, ZL)).translate((-ZB / 2, weite / 2, DICK))
        nase = mf.Manifold.cube((ZB - 2, 0.35, 1.2)).translate((-(ZB - 2) / 2, weite / 2 - 0.35, DICK + ZL - 1.6))   # kleine Rastkante innen
        p = p + (z + nase).rotate((0, 0, ang))
    for k in range(kerben):   # Kennung: Kerben an der Außenkante oben links
        p = p - mf.Manifold.cube((1.2, 3, DICK + 2)).translate((-A / 2 + 8 + k * 3, A / 2 - 2, -1))
    return p

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--ziel', required=True); ap.add_argument('--bild'); a = ap.parse_args()
    z = Path(a.ziel); z.mkdir(parents=True, exist_ok=True)
    teile = [probe(w, i + 1).translate(((i - 1) * 84, 0, 0)) for i, w in enumerate((70.6, 71.2, 71.8))]
    m = mf.Manifold.batch_boolean(teile, mf.OpType.Add).to_mesh()
    t = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts); t.apply_translation((128, 128, 0)); t.export(z / 'lichtschalter_probe.stl')
    print('Maße', t.extents.round(1), 'dicht', t.is_watertight)
    if a.bild:
        import pyvista as pv; pv.OFF_SCREEN = True
        pd = pv.PolyData(t.vertices, np.hstack([np.full((len(t.faces), 1), 3), t.faces]))
        p = pv.Plotter(window_size=(1400, 600)); p.set_background('white'); p.add_mesh(pd, color='#303030')
        p.camera_position = [(128, -60, 160), (128, 128, 0), (0, 0, 1)]; p.reset_camera(); p.camera.zoom(1.3); p.screenshot(a.bild)

if __name__ == '__main__':
    main()
