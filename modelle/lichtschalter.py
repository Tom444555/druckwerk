#!/usr/bin/env python3
"""Lichtschalter-Rahmen + Wippe für Gira System 55 / Standard 55 in Mikrofonhalter-Optik (12.12.2026, Entwurf – nur Vorderseite).
Rahmen außen 80,7 × 80,7 × 11,4, R 4 (Gira-Datenblatt), Öffnung 55 + Spiel; Wippe 55 × 55.
Zopf: zwei Stränge laufen erhaben (0,7) um die Öffnung und kreuzen sich über/unter; Doppellinie als Rille; läuft ohne Unterbrechung um die Ecken (keine Eck-Augen, Tom 12.12.).
Wippe: runder Zopf (Kreis Ø 34) mit Bordeaux-Mitte (Triskele). Rückseiten/Rastnasen fehlen noch (Toms Maße abwarten).
  python3 modelle/lichtschalter.py --ziel /tmp/ls --bild /tmp/ls/v.png"""
import argparse, sys, numpy as np, manifold3d as mf, trimesh
from pathlib import Path
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, str(Path(__file__).parent))
import mikrohalter_zier as mz

A, R, T = 80.7, 4.0, 11.4          # Rahmen außen, Eckradius, Tiefe
OEFF = 55.6                         # Öffnung (Wippe 55 + 0,3 je Seite) – mit echtem Rahmen abgleichen
BW, ERH, RILLE = 2.6, 0.7, 0.55     # Strangbreite, Erhöhung, Rillenbreite

def rr(a, r):
    return box(-a / 2 + r, -a / 2 + r, a / 2 - r, a / 2 - r).buffer(r, 32)

def cs(g):
    from manifold3d import CrossSection
    out = []
    for q in getattr(g, 'geoms', [g]):
        if q.is_empty or q.area < 0.02: continue
        out.append(CrossSection([list(q.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in q.interiors], mf.FillRule.EvenOdd))
    return out

def platte(g, h, z0=0.0):
    return mf.Manifold.batch_boolean([c.extrude(h).translate((0, 0, z0)) for c in cs(g)], mf.OpType.Add)

def zopf_um(mitte_linie, amp, P, ecken=()):
    """Zwei Stränge um eine geschlossene Mittellinie, abwechselnd über/unter; liefert (stränge, rillen)."""
    L = mitte_linie.length; n = int(round(L / P)) * 2; P = 2 * L / n
    s = np.linspace(0, L, 1600, endpoint=False)
    pts = np.array([mitte_linie.interpolate(v).coords[0] for v in s])
    tang = np.roll(pts, -1, 0) - np.roll(pts, 1, 0); nor = np.c_[-tang[:, 1], tang[:, 0]]; nor /= np.linalg.norm(nor, axis=1)[:, None]
    off = amp * np.sin(2 * np.pi * s / P)
    a = LineString(np.r_[pts + nor * off[:, None], pts[:1] + nor[:1] * off[0]])
    b = LineString(np.r_[pts - nor * off[:, None], pts[:1] - nor[:1] * off[0]])
    A_, B_ = a.buffer(BW / 2), b.buffer(BW / 2)
    for k in range(n):
        p = Point(mitte_linie.interpolate(k * P / 2).coords[0])
        if any(p.distance(e) < 5 for e in ecken): continue
        f = p.buffer(P * 0.3)
        if k % 2: A_ = A_.difference(B_.intersection(f).buffer(0.6))
        else:     B_ = B_.difference(A_.intersection(f).buffer(0.6))
    r = unary_union([a.buffer(RILLE / 2).intersection(A_.buffer(-0.5)), b.buffer(RILLE / 2).intersection(B_.buffer(-0.5))])
    return unary_union([A_, B_]), r

def rahmen():
    aussen, innen = rr(A, R), rr(OEFF, 0.8)
    korpus = platte(aussen.difference(innen), T - 1.2)
    deck = mf.Manifold.batch_hull([platte(rr(A, R).difference(innen).buffer(0), 0.01, T - 1.21), platte(rr(A - 2.4, R - 1.2), 0.01, T - 0.01)]) - platte(innen, T + 1, -0.5)
    k = korpus + deck
    mitte = (A - 3 + OEFF) / 4                       # halbe Kantenlänge der Zopf-Mittellinie
    lin = rr(2 * mitte, 6).exterior
    ecken = [Point(sx * (mitte - 1.8), sy * (mitte - 1.8)) for sx in (-1, 1) for sy in (-1, 1)]
    # Toms Wunsch 12.12.: keine roten Eck-Augen – der Zopf läuft ohne Unterbrechung um die Ecken
    str_, ril = zopf_um(lin, (A - 3 - OEFF) / 4 - BW / 2 - 0.2, 19.0)
    k = k + platte(str_, ERH, T) - platte(ril, 0.41, T + ERH - 0.4)
    return k, None

def wippe():
    w = platte(rr(55.0, 0.5), 3.0)
    kreis = Point(0, 0).buffer(17.5, 128).exterior
    str_, ril = zopf_um(kreis, 3.0, 15.0)
    w = w + platte(str_, ERH, 3.0) - platte(ril, 0.41, 3.0 + ERH - 0.4)
    mitte = platte(Point(0, 0).buffer(9.2, 96), 0.4, 3.0) + mz.zu_manifold(mz.triskele(8.2), 0.6, 3.4)
    return w, mitte

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--ziel', required=True); ap.add_argument('--bild'); a = ap.parse_args()
    Path(a.ziel).mkdir(parents=True, exist_ok=True)
    r, rb = rahmen(); w, wb = wippe(); w = w.translate((0, 0, T - 2.6)); wb = wb.translate((0, 0, T - 2.6))   # Wippe steht leicht über der Rahmenkante wie beim Original
    if a.bild:
        import pyvista as pv; pv.OFF_SCREEN = True
        def pm(m):
            q = m.to_mesh(); t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts); return pv.PolyData(t.vertices, np.hstack([np.full((len(t.faces), 1), 3), t.faces]))
        p = pv.Plotter(shape=(1, 2), window_size=(1600, 820)); p.set_background('#d9cfc0')
        for i, pos in enumerate([(0, -25, 190), (110, -150, 120)]):
            p.subplot(0, i)
            p.add_mesh(pm(r), color='#262626', specular=0.4); p.add_mesh(pm(w), color='#262626', specular=0.4)
            p.add_mesh(pm(wb), color='#6a1226', specular=0.4)
            p.add_light(pv.Light(position=(-80, -60, 160), intensity=0.6))
            p.camera_position = [pos, (0, 0, 6), (0, 1, 0)]; p.reset_camera(); p.camera.zoom(1.35)
        p.screenshot(a.bild)

if __name__ == '__main__':
    main()
