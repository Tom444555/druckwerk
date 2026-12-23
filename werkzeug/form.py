#!/usr/bin/env python3
"""form.py – Baukasten für runde, detailreiche Mehrfarb-Modelle (Fahrzeuge, Geräte, Figuren aus Formeln, Gehäuse).

Prinzip (erprobt am Ligier JS50, 23.12.2026):
  1. Umrisse in 2D zeichnen (Seite, Draufsicht, Front) → `Karte` = Abstandsfeld je Umriss
  2. Umrisse mit `smax` verschneiden / mit `smin` verschmelzen → weiche Kanten mit wählbarem Radius
  3. Fugen, Sicken, Gitter, Mulden als Vertiefungskarte (`Relief`) auf das Feld addieren
  4. `netz()` / `netz_voll()` → dichter Körper; dasselbe Feld mit −tiefe → Innenkörper
  5. `farben()` → Farbflächen als Einlagen, die der gewölbten Oberfläche folgen, überschneidungsfrei
  6. `ausgeben()` → je Farbe eine STL in Bettkoordinaten + Schnittvolumen

Im Modell-Skript:   import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'werkzeug')); from form import *
Kleinstes vollständiges Muster = `muster()` unten; Selbsttest:  python3 werkzeug/form.py [--ziel /tmp/form]
Achsen: x Länge, y Breite, z hoch (z = 0 Bett). Felder haben immer die Reihenfolge D[y, z, x]; negativ = innen, Einheit mm.
Regeln und Ablauf: anleitung/modellbau.md"""
import os
import numpy as np, cv2, manifold3d as mf, trimesh
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.geometry.polygon import orient
from shapely import affinity
from shapely.ops import unary_union
from scipy.interpolate import splprep, splev
from skimage.measure import marching_cubes

# ------------------------------------------------------------------ 2D: Umrisse und Abstandsfelder
def glatt(p, s=0.02, n=600, zu=False):
    p = np.array(p, float); t, _ = splprep(p.T, s=s, k=3, per=zu); return np.array(splev(np.linspace(0, 1, n), t)).T
def linie(p, n=120, s=0.0):
    p = np.array(p, float)
    if len(p) < 3: return p
    t, _ = splprep(p.T, s=s, k=min(3, len(p) - 1)); return np.array(splev(np.linspace(0, 1, n), t)).T
def rund(p, r):                                    # Polygon mit gerundeten Ecken
    q = Polygon(p).buffer(0); return q.buffer(-r).buffer(2 * r).buffer(-r)
def spiegel(g): return affinity.scale(g, -1, 1, origin=(0, 0))

class Karte:                                       # 2D-Abstandsfeld, abtastbar
    A = 0.025
    def __init__(s, poly, lo, hi):
        s.lo = np.array(lo, float); n = np.ceil((np.array(hi) - s.lo) / s.A).astype(int) + 1
        m = np.zeros((n[1], n[0]), np.uint8)
        cv2.fillPoly(m, [np.round((np.asarray(poly) - s.lo) / s.A * 16).astype(np.int32)], 255, shift=4)
        d = (cv2.distanceTransform(255 - m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) - cv2.distanceTransform(m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)) * s.A
        s.d = cv2.GaussianBlur(d, (0, 0), 3)
    def __call__(s, u, v):
        u, v = np.broadcast_arrays(u, v)
        return cv2.remap(s.d, ((u - s.lo[0]) / s.A).astype(np.float32), ((v - s.lo[1]) / s.A).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def smax(a, b, r): h = np.maximum(r - np.abs(a - b), 0) / r; return np.maximum(a, b) + h * h * r * 0.25
def smin(a, b, r): return -smax(-a, -b, r)
def stufe(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

class Relief:                                      # Vertiefungskarte (mm, + = tiefer) auf dem Raster u,v
    F = 6
    def __init__(s, u0, v0, nu, nv, h): s.u0, s.v0, s.n, s.h = u0, v0, (nu, nv), h; s.b = np.zeros((nv, nu), np.float32)
    def _px(s, g): return np.round(((np.asarray(g) - [s.u0, s.v0]) / s.h * s.F + (s.F - 1) / 2) * 16).astype(np.int32)
    def _leer(s): return np.zeros((s.n[1] * s.F, s.n[0] * s.F), np.uint8)
    def _zu(s, m, weich):
        m = cv2.resize(m, s.n, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), weich / s.h) if weich else m
    def fuge(s, p, tief=0.3, breit=0.32, weich=0.05):
        m = s._leer(); g = LineString(p).buffer(breit / 2); cv2.fillPoly(m, [s._px(g.exterior.coords)], 255, shift=4)
        s.b = np.maximum(s.b, tief * s._zu(m, weich)); return s
    def flaeche(s, g, tief, weich=0.05):
        m = s._leer()
        for q in ([g] if g.geom_type == 'Polygon' else g.geoms):
            if q.is_empty: continue
            t = s._leer(); cv2.fillPoly(t, [s._px(q.exterior.coords)], 255, shift=4)
            for i in q.interiors: cv2.fillPoly(t, [s._px(i.coords)], 0, shift=4)
            m = np.maximum(m, t)
        s.b = s.b + tief * s._zu(m, weich); return s

def _setze(s, g, wert, weich=0.04):               # Höhe fest vorgeben (glattes Plateau statt Summe)
    a = s.b; s.b = np.zeros_like(a); s.flaeche(g, 1.0, weich); m = s.b; s.b = a * (1 - m) + wert * m; return s
Relief.setze = _setze
def kreis(x, z, r): return Point(x, z).buffer(r, 48)

# ------------------------------------------------------------------ 3D: Feld → Körper
def netz(D, x, y, z, stufe_=0.0):                  # D(y>=0, z, x) → gespiegeltes, geschlossenes Netz
    V = np.concatenate([D[:0:-1], D], 0)
    h = x[1] - x[0]; v, f, _, _ = marching_cubes(V, stufe_, spacing=(h, h, h), allow_degenerate=False)
    p = np.column_stack([v[:, 2] + x[0], v[:, 0] - y[-1], v[:, 1] + z[0]]).astype(np.float32)
    m = mf.Manifold(mf.Mesh(p, f.astype(np.uint32)))
    if m.volume() < 0 or m.is_empty(): m = mf.Manifold(mf.Mesh(p, f[:, ::-1].astype(np.uint32)))
    return m

def netz_voll(D, x, y, z, stufe_=0.0):             # wie netz(), aber ohne Spiegelung (y beliebig)
    h = x[1] - x[0]; v, f, _, _ = marching_cubes(D, stufe_, spacing=(h, h, h), allow_degenerate=False)
    p = np.column_stack([v[:, 2] + x[0], v[:, 0] + y[0], v[:, 1] + z[0]]).astype(np.float32)
    m = mf.Manifold(mf.Mesh(p, f.astype(np.uint32)))
    if m.volume() < 0 or m.is_empty(): m = mf.Manifold(mf.Mesh(p, f[:, ::-1].astype(np.uint32)))
    return m

def normalen(D, h):                                # Richtung der Oberfläche (nx, ny, nz) – sagt, welche Reliefkarte wo gilt
    gy, gz, gx = np.gradient(D, h); l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-6
    return gx / l, gy / l, gz / l

# ------------------------------------------------------------------ Körper-Helfer
def cs(g):
    g = g.buffer(0); out = []
    for q in ([g] if g.geom_type == 'Polygon' else g.geoms):
        if q.area < 1e-4: continue
        q = orient(q, 1.0); out += [np.array(q.exterior.coords[:-1])] + [np.array(i.coords[:-1]) for i in q.interiors]
    return mf.CrossSection(out)
def pr_x(g, x0, x1): return cs(g).extrude(x1 - x0).rotate([90, 0, 90]).translate([x0, 0, 0])          # (y,z) → entlang x
def pr_y(g, y0, y1): return cs(g).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])           # (x,z) → entlang y
def quader(x0, x1, y0, y1, z0, z1): return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def spy(m): return m + m.mirror([0, 1, 0])
def summe(l): return mf.Manifold.batch_boolean(l, mf.OpType.Add)
def pr_z(g, z0, z1): return cs(g).extrude(z1 - z0).translate([0, 0, z0])                              # (x,y) → entlang z

def ohne_splitter(m, klein=0.02):                  # Reste < klein mm³ entfernen; Hohlräume (negatives Volumen) bleiben
    t = m.decompose()
    if len(t) < 2: return m
    weg = [p for p in t if 0 <= p.volume() <= klein]
    return summe([p for p in t if p.volume() > klein]) if weg and all(p.volume() >= 0 for p in t) else (m - summe(weg) if weg else m)

def farben(koerper, innen, zonen, grund):
    """Farbflächen als Einlagen: zonen = {farbe: Körper, der die Fläche durchstößt}, Reihenfolge = Vorrang (zuerst gewinnt).
    Eingefärbt wird nur die Schale (koerper − innen); alles Übrige bekommt die Farbe `grund`."""
    schale = koerper - innen; aus = {}; rest = schale
    for f, z in zonen.items(): aus[f] = z ^ rest; rest = rest - aus[f]
    g = koerper
    for m in aus.values(): g = g - m
    aus[grund] = aus[grund] + g if grund in aus else g
    return aus

def ausgeben(teile, ziel, name, mitte=(128, 128), fein=0.006, klein=0.02):
    """Schnittvolumen aller Farbpaare melden, je Farbe <ziel>/<name>_<farbe>.stl schreiben (Mitte auf der Platte). mitte=None: Lage lassen."""
    os.makedirs(ziel, exist_ok=True); T = {k: ohne_splitter(m, klein) for k, m in teile.items()}; n = list(T); gut = True
    for i in range(len(n)):
        for j in range(i):
            q = T[n[i]] ^ T[n[j]]; v = q.volume()
            if v > 0.01: gut = False; print(f'  ÜBERSCHNEIDUNG {n[j]}/{n[i]}: {v:.3f} mm³ bei', [np.round(c.bounding_box(), 1).tolist() for c in q.decompose() if c.volume() > 0.01][:4])
    b = np.array([m.bounding_box() for m in T.values()]); lo, hi = b[:, :3].min(0), b[:, 3:].max(0)
    v = [mitte[0] - (lo[0] + hi[0]) / 2, mitte[1] - (lo[1] + hi[1]) / 2, -lo[2]] if mitte is not None else [0, 0, 0]
    for k, m in T.items():
        g = m.simplify(fein).to_mesh(); q = trimesh.Trimesh(g.vert_properties[:, :3] + v, g.tri_verts, process=False); q.export(f'{ziel}/{name}_{k}.stl')
        print(f'  {k}: {m.volume():.1f} mm³, {len(q.faces)} Dreiecke')
    print(f'  Größe {np.round(hi - lo, 1).tolist()} mm,', 'keine Überschneidung' if gut else 'ÜBERSCHNEIDUNGEN BEHEBEN'); return gut

def schrift(name, yc, zc, hoehe, bmax, von_vorn):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    fp = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
    if not os.path.exists(fp): fp = '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'
    t = Polygon()
    for q in sorted([Polygon(q).buffer(0) for q in TextPath((0, 0), name, size=10, prop=FontProperties(fname=fp)).to_polygons() if len(q) > 2], key=lambda q: -q.area): t = t.symmetric_difference(q)
    b = t.bounds; f = min(hoehe / (b[3] - b[1]), bmax / (b[2] - b[0])); t = affinity.scale(t, -f if von_vorn else f, f, origin=(0, 0)); b = t.bounds
    return affinity.translate(t, yc - (b[0] + b[2]) / 2, zc - (b[1] + b[3]) / 2)

# ------------------------------------------------------------------ Muster und Selbsttest
def muster(h=0.2):
    """Kleines Gehäuse 40 x 24 x 14 mm: weiche Kanten, Fuge rundum, vertiefte Fläche, runder Knopf als Einlage. Vorlage zum Kopieren."""
    x = np.arange(-1, 41.01, h, np.float32); y = np.arange(0, 13.01, h, np.float32); z = np.arange(-1, 15.01, h, np.float32)
    seite = Karte(glatt([(0, -9), (0, -3), (0, 3), (0.6, 8), (4, 12.6), (14, 14), (28, 13), (37, 9), (40, 3), (40, -3), (40, -9)], 0.05), (-6, -12), (46, 20))
    oben = Karte(rund([(0, -12), (40, -12), (40, 12), (0, 12)], 6).exterior.coords, (-6, -18), (46, 18))
    Z, X = np.meshgrid(z, x, indexing='ij'); s = seite(X, Z)
    D = np.stack([smax(s, oben(X, np.full_like(X, yy)), 5.0) for yy in y]).astype(np.float32)                 # 5 mm weicher Übergang
    D = np.maximum(D, -Z[None])                                                                              # unten plan aufs Bett (Umriss reicht bis z −9, damit die weiche Kante nicht als Überhang endet)
    nx, ny, nz = normalen(D, h)
    r = Relief(x[0], z[0], len(x), len(z), h).fuge(linie([(-1, 4.0), (20, 4.6), (41, 4.0)]), 0.35, 0.35)      # Seite: Fuge
    t = Relief(x[0], -y[-1], len(x), 2 * len(y) - 1, h).flaeche(kreis(20, 0, 4.6), 0.4, 0.1)                 # oben: Mulde
    d = r.b[None] * stufe(np.hypot(nx, ny), 0.5, 0.8) + t.b[len(y) - 1:][:, None, :] * stufe(nz, 0.4, 0.7)
    K, I = netz(D + d, x, y, z), netz(D + d, x, y, z, -1.0)
    return farben(K, I, dict(grau=pr_z(kreis(20, 0, 3.4), 6, 20), schwarz=pr_y(sbox(-2, -2, 42, 2.2), -20, 20)), 'bordeaux')

if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(); a.add_argument('--ziel', default='/tmp/form'); a.add_argument('--h', type=float, default=0.2); a = a.parse_args()
    T = muster(a.h); ok = ausgeben(T, a.ziel, 'muster')
    ok = ok and all(m.volume() > 1 for m in T.values()) and all(trimesh.load(f'{a.ziel}/muster_{k}.stl').is_volume for k in T)
    print('Selbsttest', 'bestanden' if ok else 'FEHLER'); raise SystemExit(0 if ok else 1)
