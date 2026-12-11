#!/usr/bin/env python3
"""Bordeaux-Zierteile zum Mikrofon-Wandhalter (11.12.2026, Toms Wahl „B – aufgesteckt“): eigener Druck in PLA bordeaux, kein Kopfwechsel.
 - 2 Augenkappen: Scheibe Ø KAPPE_D-0,1 in der Senke vor dem Schraubenkopf, 6 Quetschrippen (+0,25) halten sie, darauf ein erhabener
   keltischer Dreifachwirbel (Triskele) 0,6 mm.
 - Schlussstein: füllt den Bogen oben in der Platte (Spiel 0,08 je Seite), mit Rille als Doppellinie.
  python3 modelle/mikrohalter_zier.py --ziel /tmp/mikro"""
import argparse, sys, numpy as np, manifold3d as mf, trimesh
from pathlib import Path
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
sys.path.insert(0, str(Path(__file__).parent))
import mikrohalter as mh

def triskele(R, bw=0.55):
    linien = []
    for k in range(3):
        th = np.linspace(0, 2.6 * np.pi, 220); r = 0.15 * R + (R * 0.8) * th / th[-1]
        a = th + k * 2 * np.pi / 3
        linien.append(LineString(np.c_[r * np.cos(a), r * np.sin(a)]).buffer(bw / 2, cap_style=1))
    return unary_union(linien).intersection(Point(0, 0).buffer(R))

def zu_manifold(g, h, z0=0.0):
    from manifold3d import CrossSection
    st = []
    for q in getattr(g, 'geoms', [g]):
        if q.area < 0.02: continue
        st.append(CrossSection([list(q.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in q.interiors], mf.FillRule.EvenOdd).extrude(h).translate((0, 0, z0)))
    return mf.Manifold.batch_boolean(st, mf.OpType.Add)

def kappe():
    d = mh.KAPPE_D - 0.1
    k = mf.Manifold.cylinder(mh.KAPPE_T, d / 2, d / 2, 96)
    for i in range(6):   # Quetschrippen
        a = i * np.pi / 3
        k = k + mf.Manifold.cylinder(mh.KAPPE_T, 0.35, 0.35, 16).translate(((d / 2 - 0.1) * np.cos(a), (d / 2 - 0.1) * np.sin(a), 0))
    k = k + zu_manifold(triskele(d / 2 - 0.9), 0.6, mh.KAPPE_T)
    k = k + zu_manifold(Point(0, 0).buffer(d / 2 - 0.15).exterior.buffer(0.3), 0.6, mh.KAPPE_T)   # Randlinie
    return k

def schlussstein():
    loch, _ = mh._flaechen()
    g = max((q for q in loch.geoms if q.centroid.y > mh.SCHRAUBEN[1]), key=lambda q: q.area).buffer(-0.08)
    st = zu_manifold(g, mh.PT)   # liegt flach: Sichtseite oben
    from shapely.geometry import LineString as L
    rille = g.buffer(-1.0).exterior.buffer(0.3)
    return st - zu_manifold(rille, 0.51, mh.PT - 0.5), g

def zierring(spiel=0.08, wand=0.9, tief=3.0, deck=1.2, arm_frei=20.0):
    """Bordeaux-Zierring, oben auf den Mikrofonring gesteckt: Deckband + Innenwand ringsum, Außenwand nur außerhalb des Stegs
    (±arm_frei° hinten frei), vorn so weit offen wie der Ring. Deckband mit Mittelrille (Doppellinie). Druck kopfüber."""
    H, RO, W = mh.H, mh.RO, mh.W
    r_i0 = RO - (RO - mh.RU) * tief / H          # Innenradius des Rings 'tief' mm unter der Oberkante
    ri, ra = RO - spiel - wand, RO + W + spiel + wand
    seg = 180
    deckband = mf.Manifold.cylinder(deck, ra, ra, seg) - mf.Manifold.cylinder(deck + 1, ri, ri, seg).translate((0, 0, -0.5))
    innen = mf.Manifold.cylinder(tief, r_i0 - spiel, RO - spiel, seg) - mf.Manifold.cylinder(tief + 1, r_i0 - spiel - wand, RO - spiel - wand, seg).translate((0, 0, -0.5))
    aussen = mf.Manifold.cylinder(tief, ra, ra, seg) - mf.Manifold.cylinder(tief + 1, ra - wand, ra - wand, seg).translate((0, 0, -0.5))
    from manifold3d import CrossSection
    L = 60
    def keil(halb, mitte):   # Keil um die Achse, Mitte als Winkel (0 = +y), halber Öffnungswinkel in Grad
        a0, a1 = np.radians(mitte - halb), np.radians(mitte + halb)
        pts = [(0, 0)] + [(L * np.sin(a), L * np.cos(a)) for a in np.linspace(a1, a0, 24)]   # gegen den Uhrzeigersinn
        return CrossSection([pts]).extrude(20).translate((0, 0, -5))
    w = np.degrees(np.arcsin(mh.OFFEN / 2 / mh.RU))
    aussen = aussen - keil(arm_frei, 180)
    teil = (deckband.translate((0, 0, tief)) + innen + aussen) - keil(w, 0)
    rille = (mf.Manifold.cylinder(0.5, (ri + ra) / 2 + 0.3, (ri + ra) / 2 + 0.3, seg) - mf.Manifold.cylinder(1, (ri + ra) / 2 - 0.3, (ri + ra) / 2 - 0.3, seg).translate((0, 0, -0.2))).translate((0, 0, tief + deck - 0.5))
    teil = teil - (rille - keil(w + 4, 0))
    return teil   # Unterkante z=0 = 'tief' mm unter der Ringoberkante

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--ziel', required=True); ap.add_argument('--bild'); a = ap.parse_args()
    z = Path(a.ziel); z.mkdir(parents=True, exist_ok=True)
    zr = zierring().mirror((0, 0, 1))   # kopfüber drucken: Deckband aufs Bett
    zr = zr.translate((0, 0, -zr.bounding_box()[2]))
    # zwei Augenkappen (Sichtseite oben) neben den Ring
    teile = [zr] + [kappe().translate((x, -28, 0)) for x in (-7, 7)]
    m = mf.Manifold.batch_boolean(teile, mf.OpType.Add).to_mesh()
    t = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts); t.apply_translation((128 - t.bounds.mean(0)[0], 128 - t.bounds.mean(0)[1], -t.bounds[0][2]))
    t.export(z / 'mikrohalter_zier.stl'); print('Zierteile', t.extents.round(1), 'Volumen cm³', round(t.volume / 1000, 2), 'dicht', t.is_watertight)
    if a.bild:
        import pyvista as pv; pv.OFF_SCREEN = True
        pd = pv.PolyData(t.vertices, np.hstack([np.full((len(t.faces), 1), 3), t.faces]))
        p = pv.Plotter(window_size=(1000, 600)); p.set_background('white'); p.add_mesh(pd, color='#7a1028', specular=0.3)
        p.camera_position = [(128, 60, 90), (128, 128, 0), (0, 0, 1)]; p.reset_camera(); p.camera.zoom(1.4); p.screenshot(a.bild)

if __name__ == '__main__':
    main()
