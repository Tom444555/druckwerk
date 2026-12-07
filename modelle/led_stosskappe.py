#!/usr/bin/env python3
"""Stoßkappe (Manschette) für die LED-Leiste Keltenzopf (07.12.2026, Toms Wunsch: Stöße sind nicht schlüssig, Diffusor entfällt).

Eine 30 mm breite Manschette wird von der freien Kante her über den Knotenschenkel geschoben und deckt den Stoß ab:
Platte unter der Sichtseite (mit demselben Zopf, eine Periode = 30 mm -> das Muster läuft optisch weiter),
Steg um die freie Kante, Haken rastet hinter den Diffusor-Halter (der ohne Diffusor frei ist).
Nachträglich montierbar, die Leiste bleibt angeschraubt. Gedruckt mit der Sichtseite auf dem Bett (wie die Profile).

  python3 modelle/led_stosskappe.py --ziel /tmp/kappe [--breite 30] [--bild /tmp/kappe/v.png]
"""
import argparse, sys
from pathlib import Path
import numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
import led_winkel as lw

PL = 1.4      # Plattenstärke (Zopf-Rillen 0,4 tief -> 1,0 bleibt)
G = 0.2       # Spiel zur Leiste rundum
WS = 1.4      # Wandstärke Steg und Haken
X0 = 0.5      # Platte beginnt so weit vor der Holzfläche
RAST = 1.3    # so weit greift der Haken hinter den Scheitel des Diffusor-Halters (in x)


def bauen(breite=30.0, zopf=True):
    lw.setze_duese(0.4)
    S = lw.SCH
    profil, _, q, einlage, _ = lw.bauen(60, knoten=True, tasche=False, zapfen=False, loecher=())
    qc = Polygon(q.exterior).buffer(1.0).buffer(-1.0)                # Diffusor-Nut schließen (sonst dünne Finne im Haken)
    scheitel = max((p for p in qc.exterior.coords if p[0] > S - 8), key=lambda p: p[1])
    ring = qc.buffer(G + WS).difference(qc.buffer(G))
    haken = ring.intersection(box(scheitel[0] - RAST, -G - 0.01, 60, 60))
    haken = max(getattr(haken, 'geoms', [haken]), key=lambda g: g.area)
    platte_q = box(X0, -(PL + G), S + G + WS, -G)
    kq = unary_union([haken, platte_q]).buffer(0.01).buffer(-0.01)
    kq = max(getattr(kq, 'geoms', [kq]), key=lambda g: g.area).simplify(0.01)
    y0 = -breite / 2
    kappe = lw.prisma(kq, y0, -y0)
    linien = None
    if zopf:
        # Sichtfläche: unterste PL mm eines Profilstücks (Rillen + Grund), eine halbe Periode versetzt -> Stoß liegt in der Mitte
        zone = mf.Manifold.cube((S - X0, breite, PL)).translate((X0, 30 - breite / 2, 0))
        sicht = (profil ^ zone).translate((0, -30, -(PL + G)))
        linien = (einlage ^ zone).translate((0, -30, -(PL + G)))
        weg = mf.Manifold.cube((S - X0, breite + 1, PL)).translate((X0, y0 - 0.5, -(PL + G)))
        kappe = (kappe - weg) + sicht
        kappe = mf.Manifold.batch_boolean([k for k in kappe.decompose() if k.volume() > 1.0], mf.OpType.Add)
    leiste = lw.prisma(q, -40, 40)
    return kappe, linien, leiste, dict(scheitel=scheitel, hoehe=round(kq.bounds[3] + PL + G, 2), breite_x=round(kq.bounds[2] - kq.bounds[0], 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ziel', required=True)
    ap.add_argument('--breite', type=float, default=30.0)
    ap.add_argument('--zopf', type=int, default=1)
    ap.add_argument('--bild')
    a = ap.parse_args()
    z = Path(a.ziel); z.mkdir(parents=True, exist_ok=True)
    kappe, linien, leiste, info = bauen(a.breite, bool(a.zopf))
    print(info)
    print('Schnitt Kappe/Leiste', round((kappe ^ leiste).volume(), 4), 'mm³')
    if linien is not None:
        print('Schnitt Kappe/Linien', round((kappe ^ linien).volume(), 4), 'mm³')
    hoch = (0, 0, PL + G)                                            # Sichtseite aufs Bett
    for nm, m in (('led_stosskappe.stl', kappe), ('led_stosskappe_linien.stl', linien)):
        if m is None:
            continue
        t = lw.to_tri(m.translate(hoch)); t.export(z / nm)
        print(nm, t.extents.round(2), f'{t.volume:.0f} mm³', 'dicht', t.is_watertight, 'zmin', round(float(t.bounds[0][2]), 3))
    if a.bild:
        import pyvista as pv
        pv.OFF_SCREEN = True
        def pm(m):
            t = lw.to_tri(m); return pv.PolyData(t.vertices, np.hstack([np.full((len(t.faces), 1), 3), t.faces]))
        # zwei Leistenstücke mit 2 mm Spalt, Kappe darüber
        l1 = lw.prisma(lw.querschnitt(), -45, -1); l2 = lw.prisma(lw.querschnitt(), 1, 45)
        p = pv.Plotter(shape=(1, 3), window_size=(2100, 800)); p.set_background('white')
        for i, (pos, up, mit) in enumerate([((70, -55, -60), (-1, 0, 0), True), ((70, 55, 45), (-1, 0, 0), True), ((14, -120, 3), (0, 0, 1), True)]):
            p.subplot(0, i)
            for l in (l1, l2):
                p.add_mesh(pm(l), color='#2b2b2b')
            p.add_mesh(pm(kappe), color='#5a5a5a')
            if linien is not None:
                p.add_mesh(pm(linien), color='#7a1028')
            p.camera_position = [pos, (14, 0, 2), up]
            if i == 2:
                p.enable_parallel_projection()
            p.reset_camera(); p.camera.zoom(1.5 if i < 2 else 1.3)
        p.screenshot(a.bild)


if __name__ == '__main__':
    main()
