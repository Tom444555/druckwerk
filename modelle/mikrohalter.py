#!/usr/bin/env python3
"""Wandhalter für Handmikrofon (Prodipe TT1 Lanen, 11.12.2026, Fassung 2 – Toms Wunsch „so offen wie möglich, Öffnung größer, Platte eleganter“).
Offener Ring (kegelig, vorn weit offen): Mikro mit dem schmalen Griffende (Ø 25) vorn durch die Öffnung schieben und absenken,
es sitzt dort, wo der Griff so dick ist wie der Ring (Ø ≈ 36). Kabel bleibt eingesteckt. Schlanke, nach oben spitz zulaufende Wandplatte
mit Fase, zwei Senkschrauben 4 mm. Druck: Ring und Platte stehen auf dem Bett, ohne Stützen.
Toms Maße: Griff direkt unter dem Korb Ø 42, unten Ø 25.
  python3 modelle/mikrohalter.py --ziel /tmp/mikro [--bild v.png]"""
import argparse, numpy as np, manifold3d as mf, trimesh
from pathlib import Path

RO, RU, H = 19.0, 17.0, 12.0          # Ring innen oben/unten (Ø 38/34), Höhe
W = 3.2                                # Ringwand
OFFEN = 27.0                           # Öffnung vorn (Griffende Ø 25 passt durch)
ABST = 34.0                            # Ringmitte bis Wand (Korb bis Ø 64 frei)
PT = 4.5                               # Plattendicke
SEG = 160

def ring():
    a = mf.Manifold.cylinder(H, RU + W, RO + W, SEG)
    i = mf.Manifold.cylinder(H + 0.02, RU, RO, SEG).translate((0, 0, -0.01))
    r = a - i
    # Öffnung vorn (+y) als Keil durch die Achse -> Enden stehen radial, keine spitzen Kanten.
    # Halber Winkel so, dass unten innen (r = RU) die Sehne OFFEN breit ist.
    from manifold3d import CrossSection
    w = np.arcsin(OFFEN / 2 / RU); L = 60
    keil = CrossSection([[(0, 0), (L * np.sin(w), L * np.cos(w)), (-L * np.sin(w), L * np.cos(w))]]).extrude(H + 2).translate((0, 0, -1))
    r = r - keil
    return r

def platte():
    # schlanke Tropfenform von vorn (x,z): unten r 14, oben r 7. Sichtseite = Raumseite bei y = -ABST (dort sitzt der Ring),
    # Wandseite bei y = -ABST - PT. Fase 1,2 an der Sichtseite.
    k = []
    for z, r in ((14, 14.0), (92, 7.0)):
        k.append(mf.Manifold.cylinder(PT - 1.2, r, r, 96).rotate((90, 0, 0)).translate((0, -ABST - 1.2, z)))        # Wandseite, volle Breite
        k.append(mf.Manifold.cylinder(1.2, r, r - 1.2, 96).rotate((-90, 0, 0)).translate((0, -ABST - 1.2, z)))      # Fase zur Raumseite
    return mf.Manifold.batch_hull(k)

def arm():
    # Draufsicht: verjüngt von der Platte (Breite 20) zum Ring (Breite 10), volle Ringhöhe
    from manifold3d import CrossSection
    y1, y2 = -ABST, -(RU + W) + 1.0
    cs = CrossSection([[(-10, y1), (10, y1), (5, y2), (-5, y2)]])
    return cs.extrude(H)


RAND, BW, BOSS = 3.4, 2.8, 7.0          # Randstrang, Strangbreite, Ring um die Schrauben
Z0, NH = 17.0, 6                        # Zopf beginnt bei Z0, NH halbe Perioden bis zum oberen Auge
SCHRAUBEN = (Z0 + 2 * 55 / 6, 82.0)     # unteres Auge sitzt auf einer Kreuzung, oberes schließt den Zopf ab
RILLE, RT = 0.6, 0.5
KAPPE_D, KAPPE_T = 10.4, 1.0             # Senke für die Bordeaux-Augenkappen (Ø, Tiefe; 0 = keine)                    # Mittelrille der Stränge (Breite, Tiefe) – Doppellinie wie in der Buchmalerei

def _flaechen():
    """Ansicht von vorn (x,z). Liefert (ausschnitt, rillen): Durchbrüche und die Mittelrillen auf der Sichtseite."""
    from shapely.geometry import Point, LineString, MultiPoint
    from shapely.ops import unary_union
    from shapely import affinity
    umriss = unary_union([Point(0, 14).buffer(14, 96), Point(0, 92).buffer(7, 96)]).convex_hull
    unten = MultiPoint([(-30, Z0), (30, Z0), (30, 120), (-30, 120)]).convex_hull
    innen = umriss.buffer(-RAND).intersection(unten)
    z1 = SCHRAUBEN[1]; P = 2 * (z1 - BOSS * 0.6 - Z0) / NH
    def hw(z):
        sl = innen.intersection(LineString([(-30, z), (30, z)]))
        return sl.length / 2 if not sl.is_empty else 0
    zs = np.linspace(Z0, z1, 700)
    mA = LineString([(max(hw(z) - 0.2, 0) * np.sin(2 * np.pi * (z - Z0) / P), z) for z in zs])
    mB = affinity.scale(mA, xfact=-1, origin=(0, 0))
    A = mA.buffer(BW / 2, cap_style=1); B = mB.buffer(BW / 2, cap_style=1)
    augen = [Point(0, z).buffer(BOSS, 96) for z in SCHRAUBEN]
    for k in range(1, NH):                       # Kreuzungen: abwechselnd über/unter, Lücke 0,8 im unteren Strang
        zc = Z0 + k * P / 2
        if any(abs(zc - zs_) < BOSS for zs_ in SCHRAUBEN): continue
        f = Point(0, zc).buffer(P * 0.32)
        if k % 2: A = A.difference(B.intersection(f).buffer(0.8))
        else:     B = B.difference(A.intersection(f).buffer(0.8))
    # Augen liegen über den Strängen: Stränge vor dem Auge kurz absetzen
    # Stränge laufen fest in die Augen (tragen sie); das "darunter" zeigt nur die Rille, die vor dem Auge endet
    stege = unary_union([A, B] + augen)
    loch = innen.difference(stege)
    # Rillen: Mittellinie jedes Strangs, nur wo der Strang sichtbar ist (bricht an den Lücken mit)
    rand_mitte = umriss.buffer(-RAND / 2 - 0.3).exterior
    aug = unary_union(augen).buffer(0.9)
    r = [mA.buffer(RILLE / 2).intersection(A.buffer(-0.55)).difference(aug), mB.buffer(RILLE / 2).intersection(B.buffer(-0.55)).difference(aug)]
    r.append(LineString(rand_mitte.coords).buffer(RILLE / 2).intersection(unten.buffer(-1.5)))
    for au, z in zip(augen, SCHRAUBEN):
        r.append(Point(0, z).buffer(BOSS - 1.1, 96).exterior.buffer(RILLE / 2))
    return loch, unary_union(r)

def _koerper(flaeche, tiefe, y_vorn):
    """2D-Fläche (x,z) als Körper von der Vorderseite y_vorn um tiefe nach hinten (+y)."""
    from manifold3d import CrossSection
    st = []
    for g in getattr(flaeche, 'geoms', [flaeche]):
        if g.is_empty or g.area < 0.05: continue
        ring = [list(g.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in g.interiors]
        st.append(CrossSection(ring, mf.FillRule.EvenOdd).extrude(tiefe).rotate((90, 0, 0)).translate((0, y_vorn + tiefe, 0)))
    return mf.Manifold.batch_boolean(st, mf.OpType.Add)



def bauen():
    t = ring() + arm() + platte()
    t = t - mf.Manifold.cylinder(H + 0.02, RU, RO, SEG).translate((0, 0, -0.01))   # Ring innen frei halten
    loch, rillen = _flaechen()
    t = t - _koerper(loch, PT + 2, -ABST - PT - 1) - _koerper(rillen, RT + 0.01, -ABST - RT)
    for z in SCHRAUBEN:   # Senkschrauben 4 mm, Kopf auf der Raumseite
        loch = mf.Manifold.cylinder(PT + 2, 2.3, 2.3, 48).rotate((90, 0, 0)).translate((0, -ABST + 1, z))
        # Senkung liegt KAPPE_T tiefer; davor eine Senke Ø KAPPE_D für die aufgesteckte Bordeaux-Zierkappe
        senk = mf.Manifold.cylinder(2.4, 2.3, 4.7, 48).rotate((-90, 0, 0)).translate((0, -ABST - KAPPE_T - 2.39, z))
        bett = mf.Manifold.cylinder(KAPPE_T + 0.01, KAPPE_D / 2, KAPPE_D / 2, 96).rotate((-90, 0, 0)).translate((0, -ABST - KAPPE_T, z))
        t = t - loch - senk - (bett if KAPPE_T > 0 else mf.Manifold())
    return t

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--ziel', required=True); ap.add_argument('--bild'); a = ap.parse_args()
    z = Path(a.ziel); z.mkdir(parents=True, exist_ok=True)
    m = bauen().to_mesh(); t = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)
    t = max(t.split(only_watertight=False), key=lambda k: abs(k.volume))   # Splitter weg
    t.apply_translation((128, 128, 0)); t.export(z / 'mikrohalter.stl')
    print('Maße', t.extents.round(1), 'Volumen cm³', round(t.volume / 1000, 1), 'dicht', t.is_watertight)
    if a.bild:
        import pyvista as pv; pv.OFF_SCREEN = True
        pd = pv.PolyData(t.vertices, np.hstack([np.full((len(t.faces), 1), 3), t.faces]))
        mik = pv.Cone(center=(128, 128, 55), direction=(0, 0, -1), height=110, radius=21, resolution=80)
        p = pv.Plotter(shape=(1, 3), window_size=(2100, 760)); p.set_background('white')
        for i, (pos, mit) in enumerate([((220, 230, 110), True), ((128, 260, 45), False), ((128, 128, 220), False)]):
            p.subplot(0, i); p.add_mesh(pd, color='#2b2b2b')
            if mit: p.add_mesh(mik, color='#aaaaaa', opacity=0.35)
            up = (0, 1, 0) if i == 2 else (0, 0, 1)
            p.camera_position = [pos, (128, 115, 40 if i < 2 else 0), up]; p.reset_camera(); p.camera.zoom(1.25)
        p.screenshot(a.bild)

if __name__ == '__main__':
    main()
