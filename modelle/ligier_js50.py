#!/usr/bin/env python3
"""Ligier JS50 (Facelift, das rot-schwarze Auto auf Toms Foto) als Mini, 60 mm lang.
Neuaufbau 23.12.2026: Karosserie als Abstandsfeld (glatte Rundungen), Fugen/Sicken als Vertiefungskarten,
Farben als 1-mm-Einlagen, die der Oberfläche folgen.
  python3 modelle/ligier_js50.py --ziel /tmp/x [--name LILLY] [--oese 0] [--h 0.1]
Koordinaten: x 0 (vorn) … 60 (hinten), y Mitte 0, z 0 = Straße. 1 mm = 50 mm am Auto (3000 x 1500 x 1467)."""
import argparse, os, time
import numpy as np, cv2, manifold3d as mf, trimesh
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.geometry.polygon import orient
from shapely import affinity
from shapely.ops import unary_union
from scipy.interpolate import splprep, splev
from skimage.measure import marching_cubes

RV, RH, RR, RZ = 10.07, 51.2, 5.95, 5.7          # Radmitten x vorn/hinten, Radius, Höhe (0,25 abgeflacht)
BO = 1.0                                          # Tiefe der Farbeinlagen

# ------------------------------------------------------------------ Umrisse (von Seitenriss und Fotos)
SEITE_U = [(0.9, 3.0), (0.35, 4.2), (0.1, 6.5), (0.0, 9.0), (0.1, 11.5), (0.45, 13.2), (0.6, 14.8), (1.2, 16.3), (2.8, 17.7), (5.5, 18.8), (9.5, 19.8),
           (14.5, 20.8), (18, 21.4), (30, 21.6), (45, 21.4), (55, 20.9), (57.6, 20.5), (58.5, 19.6), (59.0, 17.0), (59.3, 13.5), (59.6, 11.2), (60.0, 9.6),
           (60.0, 7.6), (59.5, 5.0), (58.7, 3.0)]
SEITE_K = [(13.4, 17.0), (13.6, 20.4), (15.3, 21.1), (18.5, 23.4), (22.0, 25.8), (25.2, 27.6), (28.0, 28.7), (32.0, 29.25), (38.0, 29.3), (44.0, 29.0),
           (50.0, 28.4), (53.6, 27.9), (54.3, 27.5), (54.0, 26.9), (54.5, 25.6), (56.0, 22.8), (57.2, 20.6), (57.4, 17.0)]
PLAN_U = [(0.0, 0), (0.1, 4), (0.55, 8), (1.5, 10.8), (3.0, 12.8), (5.2, 14.0), (9.0, 14.6), (16, 14.75), (30, 14.75), (44, 14.75), (52, 14.5), (56, 13.9),
          (58.2, 12.9), (59.4, 11.0), (59.9, 8.0), (60, 4), (60, 0)]
PLAN_K = [(12.0, 0), (12.0, 13.2), (20, 13.45), (30, 13.5), (42, 13.3), (52, 12.6), (56.0, 11.8), (59, 11.0), (59, 0)]
FRONT_U = [(0, 2.0), (13.2, 2.0), (13.9, 4.0), (14.45, 7.0), (14.75, 10.5), (14.7, 14.0), (14.3, 17.0), (13.6, 19.4), (12.6, 21.3), (0, 23.0)]
FRONT_K = [(0, 15), (13.5, 15), (13.3, 19.0), (12.75, 21.5), (11.75, 24.5), (10.75, 27.0), (9.8, 28.3), (8.0, 29.0), (4.0, 29.3), (0, 29.35)]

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

# ------------------------------------------------------------------ Zeichnung der Details (2D)
def kreis(x, z, r): return Point(x, z).buffer(r, 48)
def radlauf(x, r0, r1, z0):                        # schwarze Verbreiterung
    return kreis(x, RZ, r1).difference(kreis(x, RZ, r0)).intersection(sbox(x - 20, z0, x + 20, 40))

S = {}                                             # Seitenansicht (x, z)
S['flare'] = unary_union([radlauf(RV, 5.4, 7.75, 3.0), radlauf(RH, 5.4, 7.75, 3.0)]).difference(sbox(-5, 0, 2.55, 40))
S['sill'] = Polygon([(16.5, 2.0), (45, 2.0), (45, 5.0), (43.2, 8.0), (37.6, 7.5), (30, 6.9), (17.4, 6.3), (16.6, 6.0)]).difference(unary_union([kreis(RV, RZ, 7.7), kreis(RH, RZ, 7.7)]))
S['chrom'] = rund([(18.6, 6.45), (37.0, 7.55), (36.6, 8.25), (18.9, 7.0)], 0.12)
S['tuerglas'] = rund([(20.7, 21.75), (22.6, 23.6), (25.6, 25.75), (28.2, 26.75), (31.0, 27.1), (37.6, 27.0), (38.4, 26.2), (38.6, 21.6), (30, 21.7)], 0.45)
S['eckglas'] = rund([(39.9, 21.55), (39.75, 26.2), (40.4, 26.85), (49.8, 26.0), (51.2, 25.3), (53.3, 21.3)], 0.45)
S['griff'] = rund([(33.6, 16.35), (37.6, 16.75), (37.6, 17.55), (33.6, 17.05)], 0.3)
S['mulde'] = Point(0, 0).buffer(1, 48); S['mulde'] = affinity.translate(affinity.scale(S['mulde'], 1.5, 1.25), 35.7, 16.8)
S['tank'] = kreis(43.4, 13.7, 1.0)
S['lampe'] = rund([(-2, 13.9), (2.0, 13.75), (6.6, 13.9), (9.2, 15.0), (11.6, 17.35), (9.6, 18.05), (5.0, 17.2), (2.0, 16.3), (-2, 15.0)], 0.25)
S['heckl'] = rund([(54.6, 17.4), (56.2, 18.5), (62, 18.6), (62, 13.2), (57.6, 13.3), (56.9, 13.9), (56.6, 15.6)], 0.3)

F = {}                                             # Front (y, z), rechte Hälfte wird gespiegelt
def beide(g): return unary_union([g, spiegel(g)])
F['scheibe'] = rund([(-11.1, 21.55), (-8.9, 27.55), (-6, 28.05), (0, 28.2), (6, 28.05), (8.9, 27.55), (11.1, 21.55), (6, 21.15), (0, 21.0), (-6, 21.15)], 0.5)
F['band'] = rund([(-6.6, 13.0), (-7.6, 14.4), (-6.0, 15.35), (0, 15.65), (6.0, 15.35), (7.6, 14.4), (6.6, 13.0), (0, 12.75)], 0.25)
F['lampe'] = beide(rund([(6.1, 13.35), (7.9, 14.95), (10.5, 16.2), (16, 18.6), (16, 13.0), (11.4, 13.05), (10.6, 13.7), (9.6, 13.2)], 0.2))
F['grill'] = rund([(-7.5, 11.0), (-8.6, 7.4), (-7.4, 4.6), (7.4, 4.6), (8.6, 7.4), (7.5, 11.0)], 0.4)
F['tasche'] = beide(rund([(9.1, 10.2), (12.9, 9.5), (13.4, 8.6), (12.7, 4.6), (8.2, 4.6), (9.5, 7.4)], 0.3))
F['winkel'] = beide(rund([(8.7, 10.95), (12.5, 10.6), (13.6, 9.5), (12.95, 4.9), (12.45, 4.9), (12.95, 8.7), (12.3, 9.65), (8.9, 10.15)], 0.12))
F['nebel'] = beide(kreis(11.4, 8.45, 0.62))
F['lippe'] = sbox(-16, 1.5, 16, 4.6)
F['spange'] = rund([(-8.2, 3.45), (8.2, 3.45), (7.8, 4.0), (-7.8, 4.0)], 0.1)
F['wischer'] = unary_union([LineString([(-8.6, 21.7), (-1.2, 23.0)]).buffer(0.2), LineString([(0.2, 21.6), (7.4, 22.9)]).buffer(0.2)])
F['emblem'] = affinity.scale(Point(0, 0).buffer(1, 48), 1.5, 0.75); F['emblem'] = affinity.translate(F['emblem'], 0, 14.35)

H = {}                                             # Heck (y, z)
H['scheibe'] = rund([(-10.2, 20.95), (-8.95, 26.5), (0, 26.85), (8.95, 26.5), (10.2, 20.95), (0, 20.75)], 0.5)
H['wischer'] = unary_union([LineString([(-0.6, 21.5), (4.2, 22.1)]).buffer(0.22), kreis(-0.6, 21.5, 0.45)])
H['lampe'] = beide(rund([(10.1, 13.2), (10.1, 17.5), (10.9, 18.6), (17, 18.6), (17, 13.2)], 0.3))
H['c'] = beide(LineString([(17, 16.95), (11.4, 16.95), (11.0, 16.6), (11.0, 14.75), (11.4, 14.4), (17, 14.4)]).buffer(0.27, join_style=1))
H['mitte'] = beide(sbox(12.0, 15.4, 17, 15.95))
H['schild'] = rund([(-5.3, 12.1), (5.3, 12.1), (5.3, 14.4), (-5.3, 14.4)], 0.15)
H['nische'] = rund([(-6.1, 11.6), (6.1, 11.6), (6.1, 15.0), (-6.1, 15.0)], 0.4)
H['leiste'] = rund([(-6.6, 15.35), (6.6, 15.35), (6.6, 15.95), (-6.6, 15.95)], 0.15)
H['diffusor'] = rund([(-12.9, 8.3), (-9.0, 8.3), (-7.6, 7.3), (7.6, 7.3), (9.0, 8.3), (12.9, 8.3), (12.9, 1.5), (-12.9, 1.5)], 0.25)
H['bremse'] = rund([(-3.2, 27.35), (3.2, 27.35), (3.2, 27.8), (-3.2, 27.8)], 0.1)

SL = dict(tuer=[linie([(17.6, 21.3), (17.25, 17), (16.9, 12), (17.0, 8.5), (17.4, 6.35)]), linie([(39.2, 21.5), (39.9, 18), (40.6, 14.5), (40.3, 12), (39.0, 9.8), (38.0, 7.7)])],
          haube=linie([(11.2, 17.5), (13.5, 18.7), (16.0, 19.9), (17.7, 20.9)]), bogen=linie([(10.8, 15.3), (13.0, 15.75), (15.0, 15.2), (16.3, 13.9)]),
          schulter=linie([(18.0, 16.0), (24, 15.3), (30, 15.4), (33.0, 15.8)]), hinten=linie([(41.6, 16.2), (46, 17.4), (51, 18.1), (54.4, 17.9)]))

def reliefs(NX, NY2, NZ, x0, z0, h):
    s = Relief(x0, z0, NX, NZ, h); f = Relief(-(NY2 - 1) * h, z0, 2 * NY2 - 1, NZ, h); r = Relief(-(NY2 - 1) * h, z0, 2 * NY2 - 1, NZ, h); t = Relief(x0, -(NY2 - 1) * h, NX, 2 * NY2 - 1, h)
    s.flaeche(S['flare'], -0.42, 0.07).flaeche(S['sill'], -0.18, 0.1)
    s.flaeche(Polygon([(17.6, 7.2), (36.8, 8.6), (38.2, 10.2), (36.6, 12.0), (34, 11.2), (19, 8.9)]), -0.42, 0.2)      # Wulst unten an der Tür
    s.flaeche(Polygon([(18.2, 16.0), (24, 15.3), (33, 15.8), (33.0, 14.6), (24, 13.2), (18.2, 13.6)]), 0.22, 0.45)     # Hohlkehle unter der Schulterlinie
    s.flaeche(S['mulde'], 0.4, 0.12).flaeche(S['griff'], -0.75, 0.05)
    s.flaeche(S['tuerglas'], 0.16, 0.05).flaeche(S['eckglas'], 0.16, 0.05).flaeche(S['chrom'], -0.12, 0.04)
    s.flaeche(kreis(43.4, 13.7, 1.0).difference(kreis(43.4, 13.7, 0.72)), 0.25, 0.04).flaeche(kreis(43.4, 13.7, 0.3), 0.2, 0.04)
    for p in SL['tuer']: s.fuge(p, 0.34, 0.3)
    s.fuge(SL['haube'], 0.3, 0.3).fuge(SL['bogen'], 0.2, 0.45, 0.14).fuge(SL['schulter'], 0.18, 0.4, 0.12).fuge(SL['hinten'], 0.2, 0.5, 0.15)
    f.flaeche(F['scheibe'], 0.18, 0.05)
    f.flaeche(F['band'], 0.28, 0.06)
    for z in (13.45, 14.0, 14.55, 15.05): f.fuge([(-6.4, z - 0.1), (0, z), (6.4, z - 0.1)], 0.55, 0.24, 0.03)
    f.flaeche(F['grill'], 0.25, 0.06).flaeche(F['tasche'], 0.35, 0.06)
    waben = []                                      # Wabengitter unten
    for j, z in enumerate(np.arange(5.25, 10.8, 0.95)):
        for y in np.arange(-9, 9.1, 1.7) + (0.85 if j % 2 else 0):
            w = Polygon([(y - 0.72, z), (y - 0.36, z + 0.36), (y + 0.36, z + 0.36), (y + 0.72, z), (y + 0.36, z - 0.36), (y - 0.36, z - 0.36)])
            if F['grill'].buffer(-0.3).contains(w): waben.append(w)
    f.flaeche(unary_union(waben), 0.5, 0.03)
    for z in (5.4, 6.2, 7.0):
        for q in (1, -1): f.fuge([(q * (9.75 if z > 6.5 else 9.3), z), (q * 12.2, z)], 0.75, 0.3, 0.03)
    f.setze(F['spange'].buffer(0.08), -0.2).setze(F['winkel'].buffer(0.1), -0.18).setze(F['nebel'].buffer(0.1), 0.05).setze(F['emblem'].buffer(0.12), -0.12)
    f.flaeche(beide(rund([(3.4, 15.9), (14, 21), (14, 24), (0, 24), (0, 15.9)], 0.3)), 0.0)
    r.flaeche(H['scheibe'], 0.18, 0.05).flaeche(H['nische'], 0.45, 0.08).flaeche(H['schild'], -0.2, 0.03).flaeche(H['leiste'], -0.35, 0.05)
    r.fuge(linie([(-9.75, 20.4), (-9.6, 15), (-9.0, 11.0)]), 0.32, 0.3).fuge(linie([(9.75, 20.4), (9.6, 15), (9.0, 11.0)]), 0.32, 0.3).fuge([(-9.0, 11.0), (-7.6, 10.4), (7.6, 10.4), (9.0, 11.0)], 0.32, 0.3)
    r.flaeche(H['diffusor'], 0.25, 0.06)
    for z in (5.0, 5.7, 6.4):
        r.fuge([(-6.4, z), (6.4, z)], 0.5, 0.3, 0.03)
        for q in (1, -1): r.fuge([(q * 9.0, z + 0.8), (q * 12.2, z + 0.8)], 0.5, 0.3, 0.03)
    t.flaeche(Polygon([(-2, -4.6), (4.5, -5.6), (15.5, -8.6), (15.5, 8.6), (4.5, 5.6), (-2, 4.6)]), -0.42, 0.22)      # Höcker auf der Haube
    t.flaeche(Polygon([(28, -7.6), (50, -7.0), (50, -6.3), (28, -6.9)]), 0.2, 0.12).flaeche(Polygon([(28, 7.6), (50, 7.0), (50, 6.3), (28, 6.9)]), 0.2, 0.12)
    return s, f, r, t

# ------------------------------------------------------------------ Feld
def feld(h):
    x = np.arange(-1.2, 61.21, h, np.float32); y = np.arange(0, 16.01, h, np.float32); z = np.arange(-0.6, 30.61, h, np.float32)
    lo, hi = (-6, -6), (66, 36)
    zu = lambda p, ende: np.vstack([p, ende])
    ks = Karte(glatt(SEITE_U), lo, hi); kc = Karte(glatt(SEITE_K, 0.05), lo, hi)
    pu = glatt(PLAN_U); ku = Karte(np.vstack([pu, pu[::-1] * [1, -1]]), (-6, -20), (66, 20))
    kk = Karte(np.vstack([np.array(PLAN_K), np.array(PLAN_K)[::-1] * [1, -1]]), (-6, -20), (66, 20))
    fu = linie(FRONT_U[1:-1], 300); fu = np.vstack([[0, 2.0], fu, [0, 23]]); fv = Karte(np.vstack([fu, fu[::-1] * [-1, 1]]), (-20, -6), (20, 36))
    fk = linie(FRONT_K[2:], 300); fk = np.vstack([[0, 15], [13.5, 15], fk]); fw = Karte(np.vstack([fk, fk[::-1] * [-1, 1]]), (-20, -6), (20, 36))
    Z, X = np.meshgrid(z, x, indexing='ij'); D = np.empty((len(y), len(z), len(x)), np.float32)
    sch = np.interp(X, [0, 18, 34, 60], [0.004, 0.012, 0.0, -0.006]); scU = np.interp(X, [0, 30, 60], [0.0, 0.0, 0.0])
    for i, yy in enumerate(y):
        u = smax(ks(X, Z + 0.0062 * yy * yy * stufe(Z, 12, 18)), ku(X, np.full_like(X, yy)), 2.6)
        u = smax(u, fv(np.full_like(Z, yy), Z), 1.6)
        c = smax(kc(X - sch * yy * yy, Z), kk(X, np.full_like(X, yy)), 1.6); c = smax(c, fw(np.full_like(Z, yy), Z), 1.8)
        D[i] = smin(u, c, 0.55)
    return x, y, z, D

def netz(D, x, y, z, stufe_=0.0):                  # D(y>=0, z, x) → gespiegeltes, geschlossenes Netz
    V = np.concatenate([D[:0:-1], D], 0)
    h = x[1] - x[0]; v, f, _, _ = marching_cubes(V, stufe_, spacing=(h, h, h), allow_degenerate=False)
    p = np.column_stack([v[:, 2] + x[0], v[:, 0] - y[-1], v[:, 1] + z[0]]).astype(np.float32)
    m = mf.Manifold(mf.Mesh(p, f.astype(np.uint32)))
    if m.volume() < 0 or m.is_empty(): m = mf.Manifold(mf.Mesh(p, f[:, ::-1].astype(np.uint32)))
    print('  Netz', m.status(), m.num_tri()); return m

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

def rad(xm):                                       # rechtes Rad (y > 0), Felge nach Toms Foto: 6 große Fenster mit Silberkante
    ya, yi = 14.45, 11.0
    pro = [(0, yi), (RR, yi), (RR, 13.55), (RR - 0.12, 13.95), (RR - 0.4, 14.28), (RR - 0.8, ya), (4.75, ya), (4.62, ya - 0.18), (4.5, ya - 0.18), (4.5, ya - 0.3), (0, ya - 0.3)]
    t = mf.CrossSection([np.array(pro)]).revolve(128)                                                # um z → auf y legen
    t = t.rotate([-90, 0, 0])
    if t.bounding_box()[1] < 0 and t.bounding_box()[4] <= 0.01: t = t.mirror([0, 1, 0])
    fen, kan = [], []
    for i in range(6):
        w = lambda r, a: (r * np.cos(np.radians(a + 60 * i + 90)), r * np.sin(np.radians(a + 60 * i + 90)))
        q = Polygon([w(1.75, -9), w(2.55, -23), w(3.75, -22.5), w(3.95, -12), w(3.98, 0), w(3.95, 12), w(3.75, 22.5), w(2.55, 23), w(1.75, 9)]).buffer(-0.1).buffer(0.1)
        fen.append(q.buffer(-0.02)); kan.append(q.buffer(0.3).difference(q))
    ring = kreis(0, 0, 4.5).difference(kreis(0, 0, 4.18))
    silber = unary_union(kan + [ring]).intersection(kreis(0, 0, 4.5)); sterne = unary_union([kreis(1.15 * np.cos(a), 1.15 * np.sin(a), 0.2) for a in np.radians([45, 135, 225, 315])])
    fl = ya - 0.3
    t = t - pr_y(unary_union(fen), fl - 0.75, fl + 1)
    grau = (pr_y(unary_union([silber, sterne]), fl - 0.8, fl + 0.02)); t = t - pr_y(unary_union(fen), fl - 0.75, fl + 1)
    sattel = pr_y(Polygon([(-3.7, 0.3), (-3.6, 1.7), (-2.4, 1.35), (-2.5, 0.2)]).intersection(unary_union(fen).buffer(0.3)), fl - 1.5, fl - 0.55)
    boden = mf.Manifold.cube([40, 40, 40]).translate([-20, 0, -40 - RZ])
    grau = grau - pr_y(unary_union(fen), fl - 2, fl + 1)
    t = (t + grau + sattel) - boden; sch = lambda m: m.translate([xm, 0, RZ])
    return sch(t), sch(grau), sch(sattel - grau)

def schrift(name, yc, zc, hoehe, bmax, von_vorn):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    fp = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
    if not os.path.exists(fp): fp = '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'
    t = Polygon()
    for q in sorted([Polygon(q).buffer(0) for q in TextPath((0, 0), name, size=10, prop=FontProperties(fname=fp)).to_polygons() if len(q) > 2], key=lambda q: -q.area): t = t.symmetric_difference(q)
    b = t.bounds; f = min(hoehe / (b[3] - b[1]), bmax / (b[2] - b[0])); t = affinity.scale(t, -f if von_vorn else f, f, origin=(0, 0)); b = t.bounds
    return affinity.translate(t, yc - (b[0] + b[2]) / 2, zc - (b[1] + b[3]) / 2)

# ------------------------------------------------------------------ Bau
def bauen(h=0.1, oese=True, name=None):
    t0 = time.time(); x, y, z, D = feld(h); NX, NY, NZ = len(x), len(y), len(z)
    gy, gz, gx = np.gradient(D, h); l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-6; nx, ny, nz = gx / l, gy / l, gz / l; del gx, gy, gz, l
    s, f, r, t = reliefs(NX, NY, NZ, x[0], z[0], h)
    ws = stufe(ny, 0.35, 0.6); wf = stufe(-nx, 0.22, 0.42); wr = stufe(nx, 0.3, 0.5); wt = stufe(nz, 0.3, 0.55)
    X3 = x[None, None, :]; Z3 = z[None, :, None]
    d = s.b[None] * ws * (y[:, None, None] > 7)
    d = d + f.b[:, NY - 1:].T[:, :, None] * wf * np.where(Z3 > 20, X3 < 32, X3 < 8)
    d = d + r.b[:, NY - 1:].T[:, :, None] * wr * (X3 > 50) + t.b[NY - 1:][:, None, :] * wt * np.where(X3 < 25, Z3 < 21.6, Z3 > 26)
    del nx, ny, nz
    K = netz(D + d, x, y, z); I = netz(D + d, x, y, z, -BO); del D, d
    print('  Feld fertig', round(time.time() - t0)); schale = K - I
    # ---- Radhäuser, Unterboden
    pl_u = glatt(PLAN_U, n=120); pl_u = Polygon(np.vstack([pl_u, pl_u[::-1] * [1, -1]])).buffer(0)      # Unterboden: 45°-Schräge bis unter Bug, Heck und Schweller
    unten = mf.Manifold.batch_hull([cs(pl_u.buffer(-0.75)).extrude(0.1).translate([0, 0, 3.2]), cs(pl_u.buffer(-3.9)).extrude(0.1)]) ^ quader(-5, 65, -20, 20, 0, 3.3)
    K = K ^ quader(-5, 65, -20, 20, 3.2, 40)
    hs = lambda xm: spy(mf.Manifold.cylinder(2.6, 6.02, 6.62, 128).rotate([-90, 0, 0]).translate([xm, 12.9, RZ]) + mf.Manifold.cylinder(3, 6.62, 6.62, 128).rotate([-90, 0, 0]).translate([xm, 15.4, RZ]))
    haus = hs(RV) + hs(RH); K = K - haus
    innen = summe([spy(mf.Manifold.cylinder(3.6, 7.3, 7.3, 96).rotate([-90, 0, 0]).translate([m, 10.4, RZ])) for m in (RV, RH)])
    seite = lambda g: spy(pr_y(g, 7, 18)); vorn = lambda g, x1=9.0: pr_x(g, -3, x1); heck = lambda g, x0=50.0: pr_x(g, x0, 64)
    dachl = Polygon([(12, 21.0), (15.0, 21.0), (17.6, 21.2), (30, 21.35), (39.4, 21.25), (54.2, 20.75), (55.0, 20.75), (64, 20.55), (64, 40), (12, 40)])
    ob = pr_y(dachl, -20, 20) + (vorn(F['scheibe'].buffer(0.5), 30) ^ quader(12, 40, -20, 20, 20, 40)) + (heck(H['scheibe'].buffer(0.35)))
    lampe = vorn(F['lampe'], 14) ^ seite(S['lampe']); rl = heck(H['lampe']) ^ seite(S['heckl'])
    band, grill, tasche = vorn(F['band']), vorn(F['grill']), vorn(F['tasche'])
    weiss = [vorn(F['nebel'])]
    led = vorn(beide(LineString([(7.6, 14.6), (10.5, 15.85), (15.5, 17.95)]).buffer(0.32))) if False else None
    # Scheinwerfer: schwarzes Gehäuse, weiße Leuchte oben entlang, runde Linse (weiß in Silberring)
    dach = spy(pr_y(LineString([(1.0, 15.35), (5.0, 16.5), (9.4, 17.35), (10.4, 17.2)]).buffer(0.26), 5, 18)); linse = spy(pr_y(kreis(6.5, 15.35, 0.62), 5, 18)); lring = spy(pr_y(kreis(6.5, 15.35, 1.05), 5, 18))
    haken = spy(pr_y(LineString([(7.9, 14.75), (9.0, 15.6), (9.7, 16.35)]).buffer(0.26), 5, 18)); inl = spy(pr_y(LineString([(1.2, 14.35), (4.4, 14.5)]).buffer(0.28), 5, 18))
    hell = (dach + linse) ^ lampe; silber_l = ((lring + haken + inl) ^ lampe) - hell
    # Heckleuchten: schwarzes Gehäuse, C in Bordeaux, Mittelstrich weiß
    rot_h = heck(H['c']) ^ rl; weiss_h = heck(H['mitte']) ^ rl
    glas = (seite(unary_union([S['tuerglas'], S['eckglas']]))) + (vorn(F['scheibe'].difference(F['wischer']), 34) ^ quader(12, 34, -20, 20, 20, 40)) + (heck(H['scheibe'].difference(H['wischer'])))
    grau_z = glas + seite(S['chrom']) + vorn(F['winkel'].buffer(0.08), 3.3) + vorn(F['spange']) + vorn(F['emblem']) + heck(H['leiste']) + silber_l
    weiss_z = hell + weiss[0] + weiss_h + heck(H['schild'])
    schwarz_z = seite(unary_union([S['flare'], S['sill'], S['griff'], S['tank']])) + ob + band + grill + tasche + lampe + rl + vorn(F['lippe'], 5) + heck(H['diffusor'], 55) + pr_y(sbox(-3, 0, 64, 3.6), -20, 20)
    bord_z = rot_h + heck(H['bremse'])
    if name:
        sv = schrift(name, 0, 8.35, 1.75, 8.6, True); sh = schrift(name, 0, 13.25, 1.6, 8.8, False); pl = rund([(-5.2, 7.2), (5.2, 7.2), (5.2, 9.5), (-5.2, 9.5)], 0.15)
        weiss_z = weiss_z + vorn(pl); txt = vorn(sv) + heck(sh)
    schale = schale ^ K
    if name:
        platte = pr_x(pl, -3, 1.4) - pr_x(pl, -3, -0.12); K = K + platte; schale = schale + platte
    grau = grau_z ^ schale; weiss = (weiss_z ^ schale) - grau
    bord_i = (bord_z ^ schale) - grau - weiss
    sw = schwarz_z ^ schale
    if name: tx = txt ^ weiss; weiss = weiss - tx; sw = sw + tx
    sw = sw - grau - weiss - bord_i
    kern_oben = (K - schale) ^ pr_y(dachl, -20, 20); sw = sw + kern_oben + (K ^ quader(-5, 65, -20, 20, 3.2, 3.5))
    sw = sw + unten + ((innen ^ quader(-5, 65, -20, 20, 3.2, 30)) ^ (K + haus)) - haus
    sw = sw - grau - weiss - bord_i
    bord = K - sw - grau - weiss
    # ---- Räder
    for m in (RV, RH):
        a, b, c = rad(m); a, b, c = spy(a), spy(b), spy(c); sw = (sw - b - c) + (a - b - c); grau = (grau - a) + b; weiss = weiss - a; bord = (bord - a) + c
        if m == RV: r_all = a
        else: r_all = r_all + a
    # ---- Spiegel: verchromte Kappe auf schwarzem Fuß, Unterseite schräg zur Tür (stützfrei)
    kappe = mf.Manifold.sphere(1, 64).scale([1.25, 1.95, 1.2]).translate([20.7, 15.75, 21.6])
    fuss = mf.Manifold.batch_hull([quader(20.2, 21.3, 12.6, 13.2, 19.0, 19.1), quader(19.7, 21.7, 12.2, 12.6, 21.2, 21.6), mf.Manifold.sphere(1, 48).scale([0.95, 1.75, 0.95]).translate([20.7, 15.6, 21.45])])
    glasS = quader(21.45, 23, 14.6, 18.2, 20, 23) ^ kappe
    k2 = spy(kappe - glasS); f2 = spy(fuss + glasS) - k2; aussen = K + r_all
    grau = grau + (k2 - aussen); sw = sw + (f2 - aussen - k2)
    if oese:                                       # Öse als Finne hinten auf dem Dach
        o = cs(unary_union([kreis(43.5, 30.9, 2.7), Polygon([(38.2, 28.6), (41.2, 32.0), (45.9, 31.8), (48.4, 28.3)])]).buffer(-0.3).buffer(0.3).difference(kreis(43.5, 31.1, 1.5))).extrude(2.4).rotate([90, 0, 0]).translate([0, 1.2, 0])
        sw = sw + (o - K)
    T = dict(bordeaux=bord, schwarz=sw, grau=grau, weiss=weiss)
    for n in T:                                    # Splitter < 0,02 mm³ weg
        teile = T[n].decompose(); T[n] = summe([p for p in teile if p.volume() > 0.02]) if len(teile) > 1 else T[n]
    print('  Farben fertig', round(time.time() - t0)); return T

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--ziel', default='/tmp/ligier'); a.add_argument('--h', type=float, default=0.1); a.add_argument('--oese', type=int, default=1); a.add_argument('--name'); a = a.parse_args()
    os.makedirs(a.ziel, exist_ok=True); T = bauen(a.h, bool(a.oese), a.name); n = list(T)
    for i in range(4):
        for j in range(i): q = T[n[i]] ^ T[n[j]]; print('  Schnitt', n[j], n[i], round(q.volume(), 3), [np.round(c.bounding_box(), 1).tolist() for c in q.decompose() if c.volume() > 0.05][:6])
    for k, m in T.items():
        m = m.simplify(0.006); g = m.to_mesh(); q = trimesh.Trimesh(g.vert_properties[:, :3] + [98, 128, 0], g.tri_verts, process=False); q.export(f'{a.ziel}/ligier_{k}.stl')
        print(k, len(q.faces), 'mm³', round(m.volume(), 1), np.round(q.bounds, 1).tolist())
