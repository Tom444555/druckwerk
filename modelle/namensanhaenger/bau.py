import sys, numpy as np, trimesh, manifold3d as mf
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
FP = FontProperties(fname=__import__("os").path.join(__import__("os").path.dirname(__file__), "f_Knewave-Regular.ttf"))

def glyph(ch):
    tp = TextPath((0, 0), ch, size=10, prop=FP)
    polys = [Polygon(p) for p in tp.to_polygons() if len(p) > 2]
    polys.sort(key=lambda p: -p.area); g = None
    for p in polys:
        p = p.buffer(0)
        if g is None: g = p
        elif g.contains(p.representative_point()): g = g.difference(p)
        else: g = g.union(p)
    return g

def text(wort, hoehe, sperr):
    gs, x = [], 0.0
    for ch in wort:
        g = glyph(ch); b = g.bounds
        from shapely.affinity import translate, scale
        gs.append(translate(g, x - b[0], 0)); x += (b[2] - b[0]) + sperr
    alle = unary_union(gs); b = alle.bounds; f = hoehe / (b[3] - b[1])
    from shapely.affinity import translate, scale
    return [scale(translate(g, -b[0], -b[1]), f, f, origin=(0, 0)) for g in gs]

def ext(poly, h, z0=0):
    ps = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    cs = mf.CrossSection([np.array(p.exterior.coords[:-1])[::1 if p.exterior.is_ccw else -1] for p in ps] +
                         [np.array(i.coords[:-1])[::-1 if i.is_ccw else 1] for p in ps for i in p.interiors]) if not hasattr(mf, 'FillRule') else mf.CrossSection([np.array(p.exterior.coords[:-1])[::1 if p.exterior.is_ccw else -1] for p in ps] +
                         [np.array(i.coords[:-1])[::-1 if i.is_ccw else 1] for p in ps for i in p.interiors], mf.FillRule.Positive)   # manifold3d 4.x: Positive ist Standard
    return mf.Manifold.extrude(cs, h).translate((0, 0, z0))

OESE_A, OESE_I, OESE_H = 10.0, 5.0, 3.6

def bauen(wort, aus, B=0.3, sp=-0.3, H=16.18):
    from shapely.affinity import translate
    m = trimesh.load('/tmp/malte/z/Malte.stl')
    def sec(z):
        s = m.section([0, 0, 1], [0, 0, z]); pl, _ = s.to_2D(to_2D=np.eye(4)); return unary_union(list(pl.polygons_full)).buffer(0)
    o1, o5 = sec(1), sec(5)
    ring = o1.difference(o5.buffer(0.02))
    ring = max(ring.geoms, key=lambda p: p.area) if hasattr(ring, 'geoms') else ring
    links = o5.bounds[0]; ry = o5.bounds[1]
    while True:   # Abstand verkleinern, bis alle Buchstaben zusammenhängen (je Paar >= 2 mm² Überlappung)
        gs = [g.buffer(B, join_style=1) for g in text(wort, H - 2 * B, sp)]
        if all(gs[i].intersection(gs[i + 1]).area >= 0.8 for i in range(len(gs) - 1)) or sp < -3: break
        sp -= 0.1
    print("Abstand", round(sp, 2))
    tb = unary_union(gs).bounds
    gs = [translate(g, links - tb[0], ry - tb[1]) for g in gs]
    erst = gs[0]
    from shapely.geometry import Point
    eb = erst.bounds; cy = (eb[1] + eb[3]) / 2
    RA, RI = OESE_A / 2, OESE_I / 2
    cx = eb[0] + 1.6 - RA                       # Öse greift ~1,6 mm in den ersten Buchstaben
    while Point(cx, cy).buffer(RI + 0.4).intersects(erst): cx -= 0.1   # Loch bleibt frei
    from shapely.geometry import box
    steg = box(cx, cy - 2.6, eb[0] + 3.0, cy + 2.6).intersection(erst.buffer(0.01).union(box(cx, cy - 2.6, eb[0] + 1.0, cy + 2.6)))
    steg = box(cx, cy - 2.6, eb[0] + 3.0, cy + 2.6).difference(box(eb[0] + 3.0, -99, 999, 99))
    oese = Point(cx, cy).buffer(RA, 96).union(steg).difference(Point(cx, cy).buffer(RI, 96))
    print("Öse außen", OESE_A, "Loch", OESE_I, "Überlappung", round(oese.intersection(erst).area, 1), "mm²")
    teile = [ext(oese, OESE_H)]
    for i, g in enumerate(gs):
        teile.append(ext(g, 9.0 if i % 2 else 7.0))
    k = mf.Manifold.batch_boolean(teile, mf.OpType.Add)
    q = k.to_mesh(); t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts); t.merge_vertices()
    t.apply_translation(-t.bounds[0] * [1, 1, 0]); t.export(aus)
    print(aus, t.extents.round(2).tolist(), "dicht", t.is_watertight, "Körper", len(k.decompose()), round(t.volume / 1000, 2), "cm³")
    return t


def rund(poly, h, R=0.6, F=0.4, schritt=0.12):
    """Prisma mit gerundeter Oberkante (Radius R) und kleiner Fase unten (F, 45°) – als dünne Scheiben."""
    teile = [ext(poly.buffer(-F, join_style=1), F + 0.01, 0)]
    n = int(np.ceil(F / schritt))
    for i in range(n):                                   # Fase unten
        z = i * F / n; teile.append(ext(poly.buffer(-(F - z - F / n), join_style=1), F / n + 0.01, z))
    teile.append(ext(poly, h - R - F + 0.01, F))
    n = int(np.ceil(R / schritt))
    for i in range(n):                                   # Rundung oben
        z0 = h - R + i * R / n; zm = z0 + R / n
        e = R - np.sqrt(max(R * R - (zm - (h - R)) ** 2, 0))
        q = poly.buffer(-e, join_style=1)
        if not q.is_empty: teile.append(ext(q, R / n + (0.01 if i < n - 1 else 0), z0))
    return mf.Manifold.batch_boolean(teile, mf.OpType.Add)


FEIN = 22
LUECKE, SOCKEL_RAND, SOCKEL_H = 0.5, 1.6, 3.0
BERUEHR = 3.0   # mm² Überlappung je Buchstabenpaar
STEG = 1.2      # mm: schmalste Stelle der Verbindung

def adern(bb, saat=7):
    """Marmor-Adern: geschwungene Linien schräg über die Fläche, mit Verzweigungen, 0,5–0,9 mm breit."""
    from shapely.geometry import LineString
    rng = np.random.default_rng(saat); x0, y0, x1, y1 = bb; teile = []
    def linie(xa, ya, winkel, laenge, breite, tiefe=0):
        t = np.linspace(0, laenge, 160); a = np.deg2rad(winkel)
        ph = rng.uniform(0, 6.3, 3); amp = rng.uniform(0.6, 1.6, 3)
        q = sum(amp[k] * np.sin(t / (4 + 5 * k) + ph[k]) for k in range(3))
        xs = xa + t * np.cos(a) - q * np.sin(a); ys = ya + t * np.sin(a) + q * np.cos(a)
        pts = np.c_[xs, ys]
        for j in range(0, len(pts) - 8, 8):          # Breite schwankt entlang der Ader
            w = breite * (0.7 + 0.6 * rng.random())
            teile.append(LineString(pts[j:j + 9]).buffer(w / 2, cap_style=1))
        if tiefe < 1:
            for _ in range(rng.integers(1, 3)):
                j = rng.integers(20, 140)
                linie(xs[j], ys[j], winkel + rng.choice([-1, 1]) * rng.uniform(15, 30), laenge * rng.uniform(0.25, 0.45), breite * 0.75, tiefe + 1)
    for k in range(6):                                   # Hauptadern
        linie(x0 - 8 + k * (x1 - x0 + 10) / 6 + rng.uniform(-3, 3), y0 - 3, rng.uniform(55, 75), 30, rng.uniform(0.55, 0.8))
    from shapely.geometry import LineString
    for k in range(FEIN):                                # feine Haarrisse: kurz, unruhig, gleiche Grundrichtung
        xa, ya = rng.uniform(x0 - 3, x1), rng.uniform(y0 - 2, y1)
        w = rng.uniform(55, 80) + rng.normal(0, 12); a = np.deg2rad(w); L = rng.uniform(5, 14)
        t = np.linspace(0, L, 60); q = np.cumsum(rng.normal(0, 0.12, 60)) + 0.5 * np.sin(t * rng.uniform(0.8, 1.6))
        pts = np.c_[xa + t * np.cos(a) - q * np.sin(a), ya + t * np.sin(a) + q * np.cos(a)]
        teile.append(LineString(pts).buffer(rng.uniform(0.42, 0.5) / 2, cap_style=1))
        if rng.random() < 0.5:                           # kleine Abzweigung
            j = rng.integers(10, 50); a2 = a + rng.choice([-1, 1]) * np.deg2rad(rng.uniform(25, 50)); L2 = L * 0.4
            t2 = np.linspace(0, L2, 20); q2 = np.cumsum(rng.normal(0, 0.1, 20))
            teile.append(LineString(np.c_[pts[j, 0] + t2 * np.cos(a2) - q2 * np.sin(a2), pts[j, 1] + t2 * np.sin(a2) + q2 * np.cos(a2)]).buffer(0.21, cap_style=1))
    return unary_union(teile)


def bauen_marmor(wort, ziel, RAND=0.8, KAPPE=0.6, B=0.3, sp=-0.3, H=16.18, saat=7):
    from shapely.affinity import translate
    from shapely.geometry import Point, box
    from shapely.affinity import translate as _tr
    roh = [g.buffer(B, join_style=1) for g in text(wort, H - 2 * B, 2.0)]
    gs = [roh[0]]
    for g in roh[1:]:                     # jedes Paar einzeln zusammenschieben, bis es sich knapp berührt
        vor = unary_union(gs); dx = vor.bounds[2] - g.bounds[0] + 0.5; g = _tr(g, dx, 0)
        for _ in range(400):
            u = g.intersection(vor)
            if u.area >= BERUEHR:
                r = u.minimum_rotated_rectangle; xy = np.array(r.exterior.coords)
                kurz = min(np.linalg.norm(xy[1] - xy[0]), np.linalg.norm(xy[2] - xy[1]))
                if kurz >= STEG: break
            g = _tr(g, -0.05, 0)
        gs.append(g)
    tb = unary_union(gs).bounds; gs = [translate(g, 12 - tb[0], -tb[1]) for g in gs]
    sockel = unary_union(gs).buffer(SOCKEL_RAND, join_style=1)      # schwarzer Sockel verbindet die Buchstaben
    sockel = Polygon(sockel.exterior) if not hasattr(sockel, 'geoms') else unary_union([Polygon(q.exterior) for q in sockel.geoms])
    erst = sockel; eb = gs[0].bounds; RA, RI = OESE_A / 2, OESE_I / 2
    best = None
    for cy in np.arange(eb[1] + RA - 1, eb[3] - RA + 1.01, 0.25):       # Ring so legen, dass er satt am S hängt,
        for cx in np.arange(eb[0] - RA, eb[0] + RA, 0.1):              # das Loch aber rundum frei bleibt
            if Point(cx, cy).buffer(RI + 1.2).intersects(erst): break
            ov = Point(cx, cy).buffer(RA, 96).intersection(erst).area
            if ov >= 3.0 and (best is None or cx < best[0] - 0.05 or (abs(cx - best[0]) < 0.05 and abs(cy - (eb[1]+eb[3])/2) < abs(best[1] - (eb[1]+eb[3])/2))):
                best = (cx, cy, ov); break
    if best is None:   # Ersatz: weniger Überlappung erlauben
        for cy in np.arange(eb[1] + RA - 2, eb[3] - RA + 2.01, 0.25):
            for cx in np.arange(eb[0] - RA, eb[0] + RA, 0.1):
                if Point(cx, cy).buffer(RI + 0.9).intersects(erst): break
                ov = Point(cx, cy).buffer(RA, 96).intersection(erst).area
                if ov >= 1.5 and (best is None or cx < best[0] - 0.05): best = (cx, cy, ov); break
    cx, cy, ov = best
    oese = Point(cx, cy).buffer(RA, 128).difference(Point(cx, cy).buffer(RI, 128))
    print("Öse bei", round(cx, 2), round(cy, 2), "Überlappung", round(ov, 1), "mm²")
    hoeh = [9.0 if i % 2 else 7.0 for i in range(len(gs))]
    hoch = unary_union([g for g, h in zip(gs, hoeh) if h == 9.0])
    koerper = mf.Manifold.batch_boolean([rund(oese, OESE_H, 0.8), rund(sockel, SOCKEL_H, 0.8)] + [rund(g, h) for g, h in zip(gs, hoeh)], mf.OpType.Add)
    ad = adern(unary_union(gs).bounds, saat)
    # jeder Buchstabe bekommt genug Adern: wo zu wenig, feine Risse gezielt hineinlegen
    from shapely.geometry import LineString
    rng = np.random.default_rng(saat + 100)
    for i, g in enumerate(gs):
        f = g.buffer(-RAND, join_style=1)
        if i % 2 == 0: f = f.difference(hoch.buffer(RAND, join_style=1))   # nur der sichtbare Teil
        for _ in range(16):
            anteil = f.intersection(ad).area / max(f.area, 1e-6)
            if anteil >= 0.16: break
            pt = f.representative_point() if rng.random() < 0.2 else None
            b = f.bounds
            for _v in range(50):
                xa, ya = rng.uniform(b[0], b[2]), rng.uniform(b[1], b[3])
                if f.contains(Point(xa, ya)): break
            a = np.deg2rad(rng.uniform(55, 80)); L = rng.uniform(5, 10)
            t = np.linspace(-L / 2, L / 2, 50); q = np.cumsum(rng.normal(0, 0.12, 50)) + 0.4 * np.sin(t * rng.uniform(0.8, 1.6))
            ad = ad.union(LineString(np.c_[xa + t * np.cos(a) - q * np.sin(a), ya + t * np.sin(a) + q * np.cos(a)]).buffer(rng.uniform(0.42, 0.5) / 2, cap_style=1))
    kappen, weiss, grau = [], [], []
    for g, h in zip(gs, hoeh):
        flaeche = g.buffer(-RAND, join_style=1)
        if h == 7.0: flaeche = flaeche.difference(hoch.buffer(RAND, join_style=1))
        if flaeche.is_empty: continue
        kappen.append(ext(flaeche, KAPPE + 0.02, h - KAPPE))
        w = flaeche.difference(ad).buffer(-0.01); a = flaeche.intersection(ad).buffer(-0.01)
        if not w.is_empty: weiss.append(ext(w, KAPPE, h - KAPPE))
        if not a.is_empty and a.area > 0.05: grau.append(ext(a, KAPPE, h - KAPPE))
    schwarz = koerper - mf.Manifold.batch_boolean(kappen, mf.OpType.Add)
    weiss = mf.Manifold.batch_boolean(weiss, mf.OpType.Add); grau = mf.Manifold.batch_boolean(grau, mf.OpType.Add)
    aus = {}
    for n, k in (("schwarz", schwarz), ("weiss", weiss), ("grau", grau)):
        q = k.to_mesh(); t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts); t.merge_vertices()
        aus[n] = t
        if ziel: t.export(f"{ziel}_{n}.stl")
        print(n, t.bounds.round(2).tolist(), "dicht", t.is_watertight, round(t.volume, 1), "mm³")
    print("Schnitt weiß/schwarz", round((weiss ^ schwarz).volume(), 3), "grau/schwarz", round((grau ^ schwarz).volume(), 3), "weiß/grau", round((weiss ^ grau).volume(), 3))
    return aus
