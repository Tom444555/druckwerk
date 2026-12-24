#!/usr/bin/env python3
"""Drehbarer Zentrier-Schraubstock, komplett gedruckt (eigener Entwurf 24.12.2026), gebaut mit manifold3d.

  python3 modelle/zentrier_schraubstock.py --ziel /tmp/zs            -> Druckplatten p0_*.stl … p5_*.stl (mit Farbe im Namen)
  python3 modelle/zentrier_schraubstock.py --ziel /tmp/zs --zusammen -> zusätzlich zb_*.stl (Zusammenbau) + Kollisionsprüfung

Funktion: Spindel mit Links-/Rechtsgewinde (Ø12, Steigung 3) fährt beide Backen gleichzeitig zur Mitte (6 mm Öffnung je Umdrehung, 0–52 mm).
Drehtisch: Schnecke eingängig, Modul 1,5, 36 Zähne -> 1 Umdrehung = 10 Grad, 1 Griffwulst = 1 Grad, selbsthemmend.
Koordinaten im Zusammenbau: x = Spannrichtung, z = 0 Tischplatte. Schienenteile werden in eigenen Koordinaten gebaut (z = 0 Schienenunterseite) und um ZS angehoben.

Zusammenbau: 1) Schnecke seitlich in den Fuß, Riegel von oben in den Schlitz (Schräge zum Gewinde, weg vom Griff). 2) Schneckenrad einlegen, dabei leicht drehen.
3) Lagerhälften um den Hals der Spindel legen, alles vom Schienenende bis zur Mitte schieben (Gewindeloch nach unten). 4) Zwei Dübel ins Rad, Schiene aufsetzen,
Bolzen von unten mit einer Münze anziehen. 5) Beide Backen gleichzeitig an den Enden ansetzen und Spindel drehen (sonst sitzt die Mitte versetzt). 6) Griff aufstecken, Querstift durchdrücken.
7) Einsätze einstecken (Rillen oder V-Nut), Spannstifte nach Bedarf oben in die Backen."""
import argparse, math, os
import numpy as np, trimesh, manifold3d as m3
from manifold3d import Manifold as M, CrossSection as CS
# ---- Maße ----
ZS = 27.6                         # Höhe Schienenunterseite über Tisch
AX = 17.0                         # Spindelachse über Schienenunterseite
LB, BB, HB = 120.0, 44.0, 24.0    # Schiene: Länge, Breite der Backen, Höhe
BS = 50.0                         # Breite der Schiene (Wände 10 mm, Belastungstest 24.12.: 44 mm war zu schwach)
S = 0.25                          # Gleitspiel je Seite
MOD, Z2, RW, AL = 1.5, 36, 7.0, math.radians(30)   # Schneckentrieb
P = math.pi * MOD; RG = MOD * Z2 / 2; YW, ZW = -(RG + RW + 0.08), 14.0
RS = 8.25                         # Schneckenschaft

# ---- Grundkörper ----
def ccw(p):
    p = np.array(p, float); a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); return p if a > 0 else p[::-1]
def poly(p): return CS([ccw(p)])
def box(x0, x1, y0, y1, z0, z1): return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def zyl(r, z0, z1, r2=None, x=0, y=0, n=96): return M.cylinder(z1 - z0, r, r if r2 is None else r2, n).translate((x, y, z0))
def dreh(p): return poly(p).revolve(128)                                   # Profil (r, z) um z
def xprisma(p, x0, x1): return poly(p).extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))   # Profil (y, z) entlang x
def yprisma(p, y0, y1): return poly(p).extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))     # Profil (x, z) entlang y
def ver(*t):
    r = t[0]
    for q in t[1:]: r = r + q
    return r
def schraube(ra, tiefe, p, wk, al, z0, z1, links=False, c=0.0, n=180):
    """Gewinde als verdrehter Querschnitt: ra Kopfradius, wk halbe Kopfbreite axial, al Flankenwinkel, c Spiel (>0 = Werkzeug für die Mutter)."""
    ra2, ri, w = ra + c, ra - tiefe + c, wk + c / math.cos(al) - c * math.tan(al)
    u = np.abs((np.arange(n) / n * p + p / 2) % p - p / 2)
    r = np.clip(ra2 - (u - w) / math.tan(al), ri, ra2); a = 2 * np.pi * np.arange(n) / n
    h = z1 - z0; q = CS([np.c_[r * np.cos(a), r * np.sin(a)]])
    k = q.extrude(h, int(h / p * 48), 360 * h / p).translate((0, 0, z0))   # +Drehung = Rechtsgewinde
    return k.mirror((0, 1, 0)) if links else k
def griff(r, h, n, tiefe=1.1):
    a = np.linspace(0, 2 * np.pi, 240, endpoint=False); rr = r - tiefe * (1 - np.cos(n * a)) / 2
    k = CS([np.c_[rr * np.cos(a), rr * np.sin(a)]]).extrude(h); f = 1.2
    return k ^ dreh([(0, 0), (r - tiefe - f + .4, 0), (r + .1, f + tiefe - .3), (r + .1, h - f - tiefe + .3), (r - tiefe - f + .4, h), (0, h)])
def tropfen(r, l):                                                          # liegendes Loch entlang x, Dach nach +z
    a = np.radians(np.linspace(135, 405, 60)); p = [(r * math.cos(t), r * math.sin(t)) for t in a]; d = 1.12 * r; k = r * math.sqrt(2) - d
    return xprisma(p + [(k, d), (-k, d)], 0, l)
def schrift(t, g):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), t, size=g, prop=FontProperties(family='DejaVu Sans', weight='bold')); q = CS([np.array(x[:-1])[::-1] for x in tp.to_polygons() if len(x) > 3])   # TrueType-Ringe umdrehen (außen positiv)
    b = q.bounds(); return q.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))

# ---- Schiene und Spindel (Schienen-Koordinaten) ----
def fuss(z_oben, s=S):                                                      # Schwalbenschwanz, um s kleiner als die Nut
    k = 30.5 - s * math.sqrt(2); a, b = 15 - s, 9.5 - s
    u, f = (5.2, 2.4) if s else (5, 2.3)                                       # Fase: Fuß gegen Elefantenfuß, Nut gegen Kerbwirkung in der Ecke
    return [(-a, u + f), (-a + f, u), (a - f, u), (a, u + f), (a, k - a), (b, k - b), (b, z_oben), (-b, z_oben), (-b, k - b), (-a, k - a)]
def schiene():
    h = BS / 2; f = 0.8; p = [(-h + f, 0), (h - f, 0), (h, f), (h, 9), (h - .7, 9.7), (h - .7, 12.3), (h, 13), (h, HB - 1.2), (h - 1.2, HB)]
    p = p + [(-y, z) for y, z in p[:1:-1]]
    k = xprisma(p, -LB / 2, LB / 2) - xprisma(fuss(HB + 1, 0), -LB, LB) - tropfen(7.3, 8).rotate((0, -90, 0)).translate((0, 0, -1))   # Dach nach -x: Schiene wird stehend gedruckt
    for s in (-1, 1):
        k -= zyl(4.1, -1, 3.2, x=20 * s)
        k -= yprisma([(s * 60.1, HB - 1.6), (s * 60.1, HB + .1), (s * 58.4, HB + .1)], -30, 30)
    return k
def spindel():                                                              # Achse = x, liegt später auf der Abflachung
    k = ver(zyl(4.3, -4.1, 4.1), schraube(6, 1.0, 3, .25, math.pi / 4, 9, 59, links=True), zyl(6, 4, 9.05), M.cylinder(16, 8.4 / math.sqrt(3), -1, 6).rotate((0, 0, 30)).translate((0, 0, 58.9)))
    g = schraube(6, 1.0, 3, .25, math.pi / 4, 9, 59, links=True).mirror((0, 0, 1)); k = ver(k, g, zyl(6, -9.05, -4))
    huelle = dreh([(0, -59), (4.9, -59), (6.1, -57.8), (6.1, 57.8), (5, 59), (5, 73.7), (4, 74.7), (0, 74.7)])
    k = (k ^ huelle).rotate((0, 90, 0))                                      # z -> x; Sechskant: Fläche nach ±z
    k = k ^ box(-80, 80, -20, 20, -4.2, 4.2)
    return (k - zyl(2.1, -9, 9, x=67.5)).translate((0, 0, AX))
def lager(oben):
    k = xprisma(fuss(HB - .3), -9.5, 9.5); q = ver(zyl(4.55, -4.5, 4.5), zyl(6.4, 3.75, 20), zyl(6.4, -20, -3.75)).rotate((0, 90, 0)).translate((0, 0, AX))
    k -= q
    if oben: k -= ver(box(3.75, 20, -3.5, 3.5, 20, 40), box(-20, -3.75, -3.5, 3.5, 20, 40))   # oben offen statt 0,3-mm-Haut
    if oben: return k ^ box(-20, 20, -30, 30, AX + .05, 40)
    k = k ^ box(-20, 20, -30, 30, 0, AX - .05)
    return k - schraube(7, .6, 2, .2, math.pi / 4, 0, 9.9, c=.18) - zyl(7.3, 5, 5.9, 6.4) - zyl(6.3, 9, 10.75)
def backe():                                                                # rechte Backe (+x, Linksgewinde); links = Spiegelbild
    k = ver(xprisma(fuss(HB + .5), 10, 33.5), xprisma(fuss(HB + .5, S + .35), 33.4, 34)); h = BB / 2; z = HB + .3
    o = yprisma([(4, z), (4, z + 19.7), (20, z + 19.7), (34, z + 5.7), (34, z)], -h, h)
    o = o ^ poly([(4, -h), (28, -h), (34, -h + 6), (34, h - 6), (28, h), (4, h)]).extrude(60)
    o = o ^ xprisma([(-h, 0), (h, 0), (h, z + 18.5), (h - 1.2, z + 19.7), (-h + 1.2, z + 19.7), (-h, z + 18.5)], 0, 60)
    k = ver(k, o); g = schraube(6, 1.0, 3, .25, math.pi / 4, 0, 40, links=True, c=.18).rotate((0, 90, 0)).translate((0, 0, AX))
    k = k - g - ver(zyl(6.2, 9.9, 11, 5.1), zyl(5.1, 33, 34.1, 6.2)).rotate((0, 90, 0)).translate((0, 0, AX))
    for y in (-16, 16): k -= ver(zyl(3.1, 3.9, 10.2), zyl(3.7, 3.9, 4.6, 3.05)).rotate((0, 90, 0)).translate((0, y, z + 5.2))
    t = tropfen(3.1, 9.2).rotate((0, -90, 0))                               # Loch senkrecht im Einsatz, Dach nach -x (Druck: oben)
    for y in (-14, 0, 14): k -= t.translate((13.5, y, z + 10.6))
    return k
def platte(v=False):                                                        # Einsatz rechts, Spannfläche bei x = 0
    z0, z1, h, t = HB + .6, HB + 20, BB / 2, 8.0 if v else 4.0; f = .8
    k = box(0, t, -h, h, z0, z1) ^ yprisma([(f, z0), (t, z0), (t, z1), (f, z1), (0, z1 - f), (0, z0 + f)], -h, h) ^ poly([(f, -h), (t, -h), (t, h), (f, h), (0, h - f), (0, -h + f)]).extrude(80)
    if v:
        k -= poly([(-.01, -6), (6, 0), (-.01, 6)]).extrude(80); k -= yprisma([(-.01, z0 + 10.5), (3, z0 + 13.5), (-.01, z0 + 16.5)], -40, 40)
    else:
        for i in range(7): k -= yprisma([(-.01, z0 + 1.6 + 2.5 * i), (.6, z0 + 2.2 + 2.5 * i), (-.01, z0 + 2.8 + 2.5 * i)], -40, 40)
    for y in (-16, 16): k = ver(k, dreh([(0, 0), (3, 0), (3, 5), (2.4, 5.6), (0, 5.6)]).rotate((0, 90, 0)).translate((t - .02, y, HB + 5.5)))
    return k.translate((-(t - 4), 0, 0))                                    # Rücken immer bei x = 4
def spannstift(): return dreh([(0, 0), (3.8, 0), (4.6, .8), (4.6, 2.6), (3.6, 3.6), (3.6, 4.4), (4.6, 5.4), (4.6, 7.2), (3, 7.2), (2.95, 15.2), (2.4, 15.8), (0, 15.8)])

# ---- Drehtisch ----
def schneckenrad():
    ra, rf, rb = RG + 1.25, RG - 1.5, RG * math.cos(AL); inv = lambda a: math.tan(a) - a
    halb = (P / 2 - .12) / 2 / RG + inv(AL); pts = []
    for i in range(Z2):
        m = 2 * math.pi * i / Z2; rs = np.linspace(max(rb, rf), ra, 10); w = [halb - inv(math.acos(min(1, rb / r))) for r in rs]
        pts += [(r * math.cos(m - q), r * math.sin(m - q)) for r, q in zip(rs, w)] + [(r * math.cos(m + q), r * math.sin(m + q)) for r, q in zip(rs[::-1], w[::-1])]
    z0, z1 = 9.3, 23.2; dw = lambda h: math.degrees(h * P / (2 * math.pi * RW) / RG)
    z = CS([np.array(pts)]).rotate(8.0 - dw(ZW - z0) * DREH).extrude(z1 - z0 + .1, 24, dw(z1 - z0 + .1) * DREH).translate((0, 0, z0))
    z = z ^ dreh([(0, z0), (ra - .7, z0), (ra + .1, z0 + .8), (ra + .1, 30), (0, 30)])
    k = ver(z, dreh([(0, z1), (31.4, z1), (32, z1 + .6), (32, ZS - .8), (31.2, ZS), (0, ZS)])) - zyl(7.3, 0, 40)
    for s in (-1, 1):
        k -= zyl(4.1, ZS - 3.2, 40, x=20 * s)
        k -= poly([(-1.3, s * 33), (0, s * 29.6), (1.3, s * 33)]).extrude(5).translate((0, 0, ZS - 1.2))      # Zeigerkerben vorn und hinten
    return k
DREH, RADW, W0, BOLW = 1, 0, 0, 240                                   # Drehsinn, Stellungen im Zusammenbau (nur für die Kollisionsprüfung)
def schnecke():                                                             # Zusammenbau: Achse x, Griff bei +x
    k = ver(griff(12.5, 12, 10).translate((0, 0, -3)), zyl(9.5, 8.9, 9.9, RS), zyl(RS, 9, 22.6), zyl(5, 22.5, 23.75), zyl(5, 23.65, 26.9, RS), zyl(RS, 26.89, 31.05))
    k = ver(k, schraube(RW + 1.25, 2.75, P, P / 4 - .03 - 1.25 * math.tan(AL), AL, 31, 55), zyl(4, 54.5, 65))
    k = k ^ dreh([(0, -3), (20, -3), (20, 10), (RS, 11), (RS, 51.6), (5.45, 54.4), (4, 55.9), (4, 65.2), (3.2, 66), (0, 66)])
    k -= box(6, 14, -.6, .6, -4, -2.3); k -= dreh([(0, -3.1), (5, -3.1), (3.6, -1.8), (0, -1.8)])
    return k.rotate((0, -90, 0)).translate((43, YW, ZW))
def riegel():
    x0, x1 = 16.35, 20.15; k = box(x0, x1, YW - 9.4, YW + 9.4, 4.8, 26.95) - zyl(32.7, 22.85, 40)
    prof = lambda w: [(-w, -20), (w, -20), (w, 0)] + [(w * math.cos(t), w * math.sin(t)) for t in np.linspace(0, math.pi, 40)[1:]]
    k -= xprisma(prof(5.2), 0, 40).translate((0, YW, ZW))
    for i in range(12):                                                     # 45-Grad-Anlauf passend zum Kegel, in feinen Stufen
        a = x1 - 1.0 - i * .24; w = 5.2 + (i + 1) * .24
        k -= xprisma(prof(w), a - .24 if i < 11 else 0, a).translate((0, YW, ZW))
    return k
OHREN = [(45, 25), (-45, 25), (21, -56), (-21, -56)]
def fuss_teil():
    turm = ver(zyl(41, 0, 27), box(-27, 33, YW - 14, YW + 14, 0, 27))
    um = CS.batch_hull([CS.circle(8.5, 96).translate(o) for o in OHREN] + [CS.circle(41, 128)])
    grund = M.batch_hull([um.offset(-.6, m3.JoinType.Miter).extrude(.05), um.extrude(4.4).translate((0, 0, .6))])   # Bettkante 45 Grad, Aussparung für den Griff unten
    k = ver(turm ^ box(-99, 99, -99, 99, .6, 99), grund)
    rand = ver(dreh([(0, 0), (41, 0), (41, 26), (40, 27), (0, 27)]), box(-27, 33, YW - 14, YW + 14, 0, 27) ^ xprisma([(YW - 14, 0), (0, 0), (0, 27), (YW - 13, 27), (YW - 14, 26)], -40, 40), box(-99, 99, -99, 99, 0, 5))
    k = k ^ rand
    k = k - zyl(32.35, 23, 40) - zyl(29.3, 8.9, 40) - zyl(9.2, 0, 10)
    k -= dreh([(0, -.1), (14.4, -.1), (14.4, 1.65), (9.2, 6.85), (0, 6.85)])
    k -= box(33, 60, YW - 14, YW + 14, -1, 40)                              # Platz für den Schneckengriff
    r = RS + .3
    k -= tropfen(r, 60).translate((-12.4, YW, ZW)); k -= zyl(4.3, 0, 4.25, r).rotate((0, 90, 0)).translate((-16.6, YW, ZW))
    k -= tropfen(4.3, 12).translate((-23.6, YW, ZW))
    k -= box(16.1, 20.4, YW - 9.6, YW + 9.6, 4.6, 40)
    k -= poly([(31.5, YW - .6), (31.5, YW + .6), (34, YW + .6), (34, YW - .6)]).extrude(3).translate((0, 0, 24.6))   # Marke zum Griff
    for x, y in OHREN: k = k - zyl(2.35, -1, 9, x=x, y=y) - zyl(2.35, 2.7, 5.02, 4.7, x=x, y=y)
    w = []
    for g in range(0, 360, 5):
        l, b = (2.9, .7) if g % 45 == 0 else (2.3, .5) if g % 15 == 0 else (1.5, .4); w.append(CS.square((l, b)).translate((33.3, -b / 2)).rotate(g - 90))
    for g in range(0, 360, 45): w.append(schrift(str(g), 3.9).translate((0, -38.3)).rotate(g))
    skala = CS.batch_boolean(w, m3.OpType.Add).extrude(.6).translate((0, 0, 26.4)) ^ k
    return k - skala, skala
def bolzen():
    k = ver(dreh([(0, .6), (13.2, .6), (14, 1.4), (14, 1.6), (8.9, 6.7), (8.9, 9.3), (0, 9.3)]), zyl(6.35, 9.2, 32), schraube(7, .6, 2, .2, math.pi / 4, 31, 37.1))
    k = k ^ dreh([(0, 0), (20, 0), (20, 30), (6.4, 30), (6.4, 31.4), (7.1, 32.1), (7.1, 36.5), (6.4, 37.1), (0, 37.1)])
    return k - box(-13, 13, -1.6, 1.6, 0, 4)
def spindelgriff(): 
    k = griff(15, 14, 8, 1.4) - M.cylinder(20, 8.75 / math.sqrt(3), -1, 6).rotate((0, 0, 30)).translate((0, 0, -1)); k -= dreh([(0, -.01), (5.9, -.01), (4.9, 1), (0, 1)])
    return k - tropfen(2.1, 40).rotate((0, 0, 0)).translate((-20, 0, 7))
def querstift(): return (xprisma([(1.95 * math.cos(t), 1.95 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], -13, 13) ^ box(-13, 13, -3, 3, -1.45, 1.45)).translate((0, 0, 1.45))

def tm(k): q = k.to_mesh(); return trimesh.Trimesh(np.array(q.vert_properties)[:, :3], np.array(q.tri_verts), process=False)
def bett(k, x=0, y=0):
    b = k.bounding_box(); return k.translate((x - (b[0] + b[3]) / 2, y - (b[1] + b[4]) / 2, -b[2]))

def main():
    a = argparse.ArgumentParser(); a.add_argument('--ziel', required=True); a.add_argument('--zusammen', action='store_true'); a.add_argument('--offen', type=float, default=10.0); a = a.parse_args()
    os.makedirs(a.ziel, exist_ok=True); fb, skala = fuss_teil(); rad, wurm, ri, bo = schneckenrad().rotate((0, 0, RADW)), schnecke(), riegel(), bolzen()
    sch, sp, lu, lo, ba, pl, pv, gr = schiene(), spindel(), lager(0), lager(1), backe(), platte(), platte(True), spindelgriff()
    dueb = dreh([(0, 0), (3.35, 0), (3.95, .6), (3.95, 5.4), (3.35, 6), (0, 6)]); sm = lambda k: k.mirror((1, 0, 0))
    if a.zusammen:
        hoch = lambda k, dx=0: k.translate((dx, 0, ZS)); o = a.offen
        # Gewindestellung: Spindel so gedreht, dass die Backen bei Öffnung o stehen (1 Umdrehung = 3 mm je Backe)
        w = o / 3 * 360; spd = sp.translate((0, 0, -AX))
        rund = lambda k, g: k.rotate((g, 0, 0))
        spr = rund(spd, W0 + w).translate((0, 0, AX))
        gs = gr.rotate((0, 90, 0)).translate((60.5, 0, 0)); gs = rund(gs, W0 + w).translate((0, 0, AX))
        st = rund(querstift().translate((0, 0, -1.45)).rotate((0, 90, 0)).translate((67.5, 0, 0)), W0 + w).translate((0, 0, AX))
        T = dict(fuss_schwarz=fb, skala_weiss=skala, rad_grau=rad, schnecke_bordeaux=wurm, riegel_schwarz=ri, bolzen_grau=bo.rotate((0, 0, BOLW)), schiene_grau=hoch(sch), spindel_grau=hoch(spr), lagerunten_schwarz=hoch(lu), lageroben_schwarz=hoch(lo),
                 backer_schwarz=hoch(ba, o), backel_schwarz=hoch(sm(ba), -o), platter_bordeaux=hoch(pl, o), plattel_bordeaux=hoch(sm(pl), -o), griff_bordeaux=hoch(gs), stift_weiss=hoch(st),
                 dueb1_grau=dueb.translate((20, 0, ZS - 3)), dueb2_grau=dueb.translate((-20, 0, ZS - 3)))
        for n, k in T.items(): tm(k).export(f'{a.ziel}/zb_{n}.stl')
        ks = list(T); 
        for i, n in enumerate(ks):
            for m in ks[i + 1:]:
                v = (T[n] ^ T[m]).volume()
                if v > .01: print(f'  Überschneidung {n} / {m}: {v:.2f} mm³')
        for n, k in T.items(): print(n, 'Körper', len(k.decompose()), f'{k.volume()/1000*1.24:.1f} g voll')
    # Druckplatten
    lieg = lambda k: k.rotate((0, 90, 0))                                   # +x nach unten
    P1 = [bett(sp, 0, 4), bett(rad.rotate((180, 0, 0)), -34, 48), bett(bo, 18, 30), bett(lu, 18, 62), bett(lo.rotate((180, 0, 0)), 46, 62), bett(dueb, 42, 32), bett(dueb, 58, 32)]
    ox, oy = 0, 25; b = fb.bounding_box(); dz = (ox - (b[0] + b[3]) / 2, oy - (b[1] + b[4]) / 2, 0)
    P2 = [fb.translate(dz), bett(ri.rotate((0, 90, 0)), 54, -45)]
    P4 = [bett(lieg(sch))]                                                  # stehend und voll gefüllt: Schichten quer zur Wand (Belastungstest)
    P5 = [bett(lieg(ba), -26, 0), bett(lieg(sm(ba).rotate((0, 0, 180))), 26, 0)]
    P3 = [bett(wurm.rotate((0, 90, 0)), -45, 22), bett(gr, -45, -14), bett(querstift(), -45, -38)] + [bett(p.rotate((0, 90, 0)).rotate((180, 0, 0)), x, y) for p, x, y in ((pl, -14, 0), (pl, 12, 0), (pv, 38, 0), (pv, 64, 0))] + [bett(spannstift(), -14 + 18 * i, -36) for i in range(4)]
    # Passprobe: kurzes Schienenstück, Backenfuß mit Linksgewinde, Spindelende
    pr = [bett(lieg(sch ^ box(36, 60, -40, 40, -1, 40)), 0, 0), bett(lieg(ba ^ box(9, 23, -12 - 5, 17, 0, HB)), 0, 36), bett(sp ^ box(32, 80, -20, 20, 0, 40), 4, -32)]
    for n, l in dict(p0_grau=pr, p1_grau=P1, p2_schwarz=P2, p2_weiss=[skala.translate(dz)], p3_bordeaux=P3, p4_grau=P4, p5_schwarz=P5).items():
        k = M.batch_boolean([q.simplify(.004) for q in l], m3.OpType.Add); tm(k).export(f'{a.ziel}/{n}.stl'); bb = k.bounding_box(); print(n, f'{k.volume()/1000*1.24:.0f} g voll', 'Größe', [round(bb[i + 3] - bb[i], 1) for i in range(3)])
if __name__ == '__main__': main()
