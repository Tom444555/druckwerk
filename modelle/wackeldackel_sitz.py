#!/usr/bin/env python3
"""wackeldackel_sitz.py – sitzender Rauhaardackel mit Wackelkopf (Armaturenbrett Ligier JS50), eigener Entwurf, 25.12.2026.
Toms Vorgabe: sitzend, süßer, mehr Fellstruktur, ein richtiger Dackel. Fassung 1 (liegend, glatt) = wackeldackel.py.
Teile: Körper (hohl, unten offen) · Kopf · Halsstück · Hebel · Matte mit Lagerböcken.
Zukauf: Stahlstift 3 x 24 mm, 1 Mutter M16 (SW 24, 13 dick, rund 33 g), 4 Blechschrauben 2,9 x 9,5, Klebepads.
Mechanik wie Fassung 1 (Achse rollt in runden Mulden), hier hängt das Gewicht im Brustkorb senkrecht unter dem Kopf.
Merkmale: großer Kopf, lange Schnauze mit Bart, buschige Brauen, Kulleraugen, tief hängende Ohren, tiefe Brust, kurze Beine, Fell in Strähnen."""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wackeldackel as W
from wackeldackel import *
from scipy.ndimage import gaussian_filter
W.P = P = np.array([4., 0, 54.]); W.d = d = np.array([.156, 0, .9878])
Y0 = 75.0; MUTTER = 33.0; SZ = 17.6; SW = 24.2; SL = (-26.5, 15.5); SCHR = [(-16, 19.5), (-16, -19.5), (29.5, 12.3), (29.5, -12.3)]; TIEF = 3.0
PX, PZ, DX, DZ = float(P[0]), float(P[2]), float(d[0]), float(d[2])

# ---------------------------------------------------------------- Fell: Rauschen, entlang der Haarrichtung gestreckt
_r = np.random.default_rng(5); N = 96
RN = gaussian_filter(_r.normal(size=(N, N, N)).astype(np.float32), 1.1, mode='wrap'); RN /= RN.std()
def _tast(a, b, c):                                   # periodisch, trilinear
    a, b, c = a % N, b % N, c % N; i, j, k = a.astype(np.int32), b.astype(np.int32), c.astype(np.int32); u, v, w = a-i, b-j, c-k; o = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                o = o + RN[(i+x) % N, (j+y) % N, (k+z) % N]*(u if x else 1-u)*(v if y else 1-v)*(w if z else 1-w)
    return o
def straehnen(x, y, z, r, breit, lang):               # r: Haarrichtung je Punkt (3 Felder)
    l = np.sqrt(r[0]**2 + r[1]**2 + r[2]**2) + 1e-6; t = (x*r[0] + y*r[1] + z*r[2])/l; q = 2.6/breit; e = 2.6/lang
    px, py, pz = [(c - t*ri/l)*q + t*ri/l*e for c, ri in ((x, r[0]), (y, r[1]), (z, r[2]))]
    return _tast(px + 7, py + 31, pz + 13)
def fell(D, x, y, z, richtung, maske, staerke=1.0):
    """D um Strähnen verschieben, nur nahe der Oberfläche gerechnet. Feine Haare 1,0 mm breit, Büschel 3,4 mm breit."""
    iy, iz, ix = np.nonzero(np.abs(D) < 2.6); X, Y, Z = x[ix], y[iy], z[iz]; r = richtung(X, Y, Z)
    wx, wy = X + 1.3*np.sin(Z/5.1 + Y/7), Y + 1.3*np.sin(Z/4.3 + X/6)                 # leichte Wellen
    f = 1 - np.minimum(np.abs(straehnen(wx, wy, Z, r, 1.05, 9)), 1.6)*1.25             # scharfe Grate
    g = straehnen(wx + 40, wy, Z + 20, r, 3.6, 13)
    D[iy, iz, ix] -= ((.30*f + .42*np.clip(g, -1.6, 1.6))*staerke*maske(X, Y, Z)).astype(np.float32); return D
def zone(D, x, y, z, feld, saum=1.3):                 # Farbzone mit ausgefranstem Fellrand
    iy, iz, ix = np.nonzero(np.abs(D) < 2.0); F = np.full(D.shape, 5, np.float32); X, Y, Z = x[ix], y[iy], z[iz]
    F[iy, iz, ix] = np.clip(feld(X, Y, Z) + saum*straehnen(X, Y, Z, (0*X - .3, 0*X, 0*X - 1), 1.5, 9), -5, 5)
    F[[0, -1]] = 5; F[:, [0, -1]] = 5; F[:, :, [0, -1]] = 5
    m = netz_voll(F, x, y, z); return summe([q for q in m.decompose() if q.volume() > 25])   # keine Sprenkel
def ep(X, Y, Z, c, r): return ell(X, Y, Z, c, r)
def spitz(X, Y, Z, a, b, r0, r1): return kap(X, Y, Z, a, b, r0, r1)

def koerper(h):
    x, y, z, X, Y, Z = gitter((-60, -34, -1.4), (44, 34, 73), h); A = np.abs(Y)
    D = ep(X, Y, Z, (-19, 0, 14), (25, 21.5, 22))                                      # Po
    D = smin(D, kap(X, Y, Z, (-16, 0, 20), (1, 0, 46), 20.5, 18.2), 9)                 # Rücken schräg hoch
    D = smin(D, ep(X, Y, Z, (10, 0, 26), (20.5, 18, 36)), 8)                         # tiefe Brust
    D = smin(D, ep(X, Y, Z, (6, 0, 6), (19, 20, 24)), 6)                                # Bauch zwischen den Beinen, Platz für die Lagerböcke
    D = smin(D, kap(X, Y, Z, (PX, 0, 50), (PX + 15*DX, 0, 50 + 18*DZ), 17.6, 14.6), 6) # Hals
    D = smin(D, ep(X, A, Z, (-14, 17, 13), (18, 10.5, 16)), 2.6)                       # Keulen
    vb = kap(X, A, Z, (16, 11.5, 34), (23, 12, 5), 8.6, 6.4); vb = smin(vb, ep(X, A, Z, (28.5, 12.2, 3.2), (9, 7.2, 6.4)), 2.5)
    hb = smin(kap(X, A, Z, (-12, 23, 3), (4, 24, 3), 5.4), ep(X, A, Z, (7.5, 24, 3), (8, 6.4, 6)), 2.5)
    for c, zx, f in ((12.2, 32.5, vb), (24, 11, hb)):
        for o in (-2.2, 2.2): f += .85*np.exp(-((A-c-o)/.5)**2)*stufe(X, zx-2, zx+1)
    D = smin(D, smin(vb, hb, 1), 1.8)
    D = smin(D, kette(X, Y, Z, [((-36, 0, 8), 6), ((-46, 5, 5), 4.8), ((-50, 14, 3.4), 4.2), ((-46, 23, 3), 3.7), ((-36, 29, 2.6), 2.4)]), 3)
    t = (X-PX)*DX + (Z-PZ)*DZ; r = np.sqrt(np.maximum((X-PX)**2 + Y**2 + (Z-PZ)**2 - t*t, 0))
    def richtung(a, b, c): return (-.55 + .9*stufe(a, 8, 24), .45*np.sign(b)*np.minimum(np.abs(b)/9, 1), 0*a - .85)
    def maske(a, b, c):
        pf = (1 - .85*stufe(a, 27, 32)*(1 - stufe(c, 7, 11)))*(1 - .85*stufe(a, 5, 9)*(1 - stufe(c, 7, 11))*stufe(np.abs(b), 17, 20))
        tt = (a-PX)*DX + (c-PZ)*DZ; return pf*(1 - stufe(tt, 5.2, 7.2))*stufe(c, .3, 1.6)
    glatt_ = np.where(np.abs(D) < 6, D, D)
    D = np.array(np.broadcast_to(D, (len(y), len(z), len(x))), np.float32); D = fell(D, x, y, z, richtung, maske, 1.0)
    D = smax(D, t - 13.2, 1.2); kr = np.hypot(np.maximum(np.abs(t-9.4) - 2.0, 0), r - 15.2) - 1.5; D = smin(D, kr, .3); D = smax(D, -Z, .3)
    dach = np.maximum((Z + A - 70)*.707, (r + t - 17.2)*.707)                          # über den Achsenden zum Kragen hin 45°
    H = np.maximum(glatt_ + 2.9, np.maximum(dach, A - 14)); u = np.maximum(A - 14, np.maximum(X - 25, -35 - X)); H = np.maximum(H, u)
    H = np.where(Z < 1, np.maximum(u, glatt_ + 2.9), H); H = np.minimum(H, np.maximum(r - 11.2, -t + 2)); del glatt_, dach, u
    K = netz_voll(np.maximum(D, -H), x, y, z)
    for sx, sy in SCHR: K = K - zyl((sx, sy, -1), (sx, sy, 7.5), 1.15)
    I = netz_voll(np.maximum(D + 1.1, -H), x, y, z); del H
    ring = (zyl(P + 5.7*d, P + 13.05*d, 30) - zyl(P + 4*d, P + 15*d, 14.4)) ^ (zyl(P + 5*d, P + 14*d, 17.5)) ^ K
    sattel = lambda a, b, c: np.minimum(ell(a, b, c, (-27, 0, 47), (27, 17.5, 28)), kap(a, b, c, (-42, 2, 12), (-50, 14, 5), 7))
    hell = lambda a, b, c: np.minimum(np.minimum(ell(a, b, c, (29, 0, 38), (10, 9.5, 17)), ell(a, np.abs(b), c, (31, 12, 1), (13, 10.5, 11))), ell(a, np.abs(b), c, (10, 24, 1), (11, 10, 10)))
    Z1, Z2 = zone(D, x, y, z, hell), zone(D, x, y, z, sattel)
    T = farben(K - ring, I - ring, dict(weiss=Z1, schwarz=Z2), 'grau'); T['bordeaux'] = ring; return T

C = (12., 0., 92.)
def kopf(h):
    x, y, z, X, Y, Z = gitter((-10, -29, Y0 - 1), (62, 29, 113), h); A = np.abs(Y)
    D = ep(X, Y, Z, C, (19, 18, 17.6))
    D = smin(D, ep(X, A, Z, (22, 8, 85), (12, 9.5, 10)), 5)                             # Backen
    D = smin(D, kap(X, Y, Z, (26, 0, 88), (43, 0, 85.8), 10.6, 8.0), 7)                 # lange Schnauze
    D = smin(D, ep(X, A, Z, (40, 4.4, 83), (9.5, 5.6, 6)), 3)                          # Lefzen
    for s, (a, b, c, l) in enumerate([(22, 10.4, 82, 9), (27, 10, 81.5, 9), (32, 9.4, 81, 9), (37, 8.4, 80.4, 9), (42, 6, 80, 8), (45, 2.4, 80, 7.6)]):   # Bart
        D = smin(D, kap(X, A, Z, (a, b - .8, c), (a + 1.5, b + 1.8, c - l), 3.6, 1.1), 2.0)
    for a, b, c, e in ((22, 11.6, 101.2, 2.6), (23.8, 8.8, 102.6, 3.2), (24.2, 5.8, 102.4, 3.2)):                                                       # Brauen
        D = smin(D, kap(X, A, Z, (a - 3, b, c + .5), (a + e, b + .9, c + 1.2), 2.7, 1.1), 1.5)
    # Ohren: hoch angesetzt, breite runde Lappen
    s = np.clip((103 - Z)/27, 0, 1); my = 14.4 + 8.0*np.sin(np.clip(s*1.9, 0, 1.57)) ; vx = 7.5 + 2.5*s; br = 5.6 + 5.4*stufe(s, 0, .62)
    ohr = smax(np.maximum(np.hypot(np.maximum(np.abs(X-vx) - br + 7, 0), np.maximum(83.5 - Z, 0)) - 7.6, np.hypot(X-vx, np.maximum(Z-96, 0)) - br - 1.5), np.abs(A - my) - 2.0, 2.4)
    D = smin(D, ohr, 2.0)
    aug, r_a = (26.6, 9.2, 95.4), 5.2
    def richtung(a, b, c):
        s = np.sign(b)*np.minimum(np.abs(b)/6, 1); v = stufe(a, 20, 32); o = stufe(np.abs(b), 17, 19)
        return ((-1 + 1.35*v)*(1-o), s*(.5 - .1*v)*(1-o), (-.25 - .75*v)*(1-o) - 1.0*o)
    def maske(a, b, c):
        e = np.sqrt((a-aug[0])**2 + (np.abs(b)-aug[1])**2 + (c-aug[2])**2); n = np.sqrt((a-51)**2 + b*b + (c-89.5)**2)
        ruecken = 1 - .45*stufe(a, 34, 40)*stufe(c, 90, 92)
        return stufe(e, 5.4, 7.2)*stufe(n, 5, 8)*stufe(c, Y0 + .2, Y0 + 1.4)*ruecken*(1 - .25*stufe(np.abs(b), 18, 20))
    D = np.array(np.broadcast_to(D, (len(y), len(z), len(x))), np.float32); D = fell(D, x, y, z, richtung, maske, 1.15)
    D = np.minimum(smin(D, ep(X, Y, Z, (50, 0, 89.6), (4.4, 5.4, 4.2)), 1.2), ep(X, A, Z, aug, (r_a, r_a, r_a + .2)))
    D = D + .9*np.exp(-(((A-2.3)/.9)**2 + ((Z-89)/.9)**2))*stufe(X, 52.4, 53.4)
    D = D + .7*np.exp(-((Z - 82.6 - .012*(X-40)**2)/.5)**2)*stufe(X, 35, 39)*(1-stufe(X, 50, 52)); D = smax(D, Y0 - Z, 1.0)
    K, I = netz_voll(D, x, y, z), netz_voll(D, x, y, z, -1.1)
    K = K - (W.halsprofil(3.66, 21, 39.4, 3.76) + W.halsprofil(5.3, 8, 27, 3.9, 0) + summe([huelse().translate(list(v)) for v in ((0,0,0), (.15,0,0), (-.15,0,0), (0,.15,0), (0,-.15,0), (0,0,.15))])).translate([0, 0, TIEF])
    s2 = lambda c, r: kugel(c, r) + kugel((c[0], -c[1], c[2]), r); au = np.array(aug)
    g1 = au + (r_a - .3)*np.array((.72, .42, .55)); g2 = au + (r_a - .2)*np.array((.86, .42, -.28))
    bart = zone(D, x, y, z, lambda a, b, c: np.minimum(np.minimum(ell(a, np.abs(b), c, (36, 5, 79), (18, 9, 9.5)), ell(a, np.abs(b), c, (25, 8.6, 103), (6.5, 6.2, 3.4))), 9), .8)
    dunkel = zone(D, x, y, z, lambda a, b, c: np.minimum(np.maximum(np.maximum(16.2 - np.abs(b), a - 24), c - 104.5), ell(a, b, c, (1, 0, 103), (15, 10, 14))), .9)
    schale = K - I; rest = schale; aus = {}
    for f, zo in (('weiss', s2(g1, 1.5) + s2(g2, .75)), ('schwarz', s2(aug, r_a + .75) + kugel((51.6, 0, 89.8), (4.9, 6.2, 4.9))), ('weiss', bart), ('schwarz', dunkel)):
        q = zo ^ rest; aus[f] = aus[f] + q if f in aus else q; rest = rest - q
    aus['grau'] = K - aus['weiss'] - aus['schwarz']; return {f: m.translate([0, 0, -TIEF]) for f, m in aus.items()}

def huelse():
    p = [(0, 11.4), (8.0, 11.4), (8.5, 12), (8.5, 14.4), (10.2, 16), (13, 17.6), (13.6, 19.2), (12.6, 21.4), (9, 24), (0, 24)]
    m = mf.Manifold.revolve(mf.CrossSection([np.array(p, float)]), 96); T = np.column_stack([[-d[2], 0, d[0]], [0, -1, 0], d, P])
    return m.transform(T) - W.halsprofil(5.15, 8, 30, 3.75, 0)

def hebel():
    e = SW/2/np.tan(np.radians(60)); q = lambda z: Polygon([(SL[0], z), (SL[0]+e, z-SW/2), (SL[1]-e, z-SW/2), (SL[1], z), (SL[1]-e, z+SW/2), (SL[0]+e, z+SW/2)])
    l = q(SZ); k = tuple((P + 23*d)[[0, 2]])
    g = unary_union([l.buffer(2.0), LineString([(P[0], P[2]), (0, SZ + 12)]).buffer(4.6), LineString([(P[0], P[2]), k]).buffer(5.0, cap_style=2), Point(P[0], P[2]).buffer(5.6)]).buffer(2).buffer(-2)
    return pr_y(g, -3.6, 3.6) + W.halsprofil(3.5, 22.8, 38.6, 3.6) - pr_y(l, -9, 9) - zyl((P[0], -9, P[2]), (P[0], 9, P[2]), 1.55)

ML, MB, MH = (-59, 45), 34.5, 5.2
def matte():
    g = rund([(ML[0], -MB), (ML[1], -MB), (ML[1], MB), (ML[0], MB)], 12); m = pr_z(g.buffer(-.8), -MH, -MH+.8) + pr_z(g, -MH+.8, 0)
    bock = Polygon([(-7, -1), (17, -1), (17, 3), (10, 30), (10, PZ+2.2), (-2, PZ+2.2), (-2, 30), (-7, 3)]).difference(Point(P[0], P[2]-1.5+4.6).buffer(4.6, 48))
    m = m + spy(pr_y(bock, 8.3, 11.2)) + spy(pr_y(Polygon([(2.8, -1), (5.2, -1), (5.2, 42), (2.8, 42)]), 11.1, 13.2))
    for sx, sy in SCHR: m = m - zyl((sx, sy, -MH-1), (sx, sy, 2), 1.7) - zyl((sx, sy, -MH-.01), (sx, sy, -MH+2.2), 3.4)
    for px in (-44, 10):
        for py in (-26, 26): m = m - zyl((px, py, -MH-1), (px, py, -MH+.8), 6.3)
    rand = pr_z(g.buffer(-2.2).difference(g.buffer(-3.8)), -.8, 1)
    w = pr_x(schrift('JS50', 0, -MH/2+.1, 3.7, 40, False), ML[1]-.8, ML[1]+1) + pr_x(schrift('JS50', 0, -MH/2+.1, 3.7, 40, True), ML[0]-1, ML[0]+.8)
    we = (rand + w) ^ m; return dict(bordeaux=m - we, weiss=we)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--ziel', default='/tmp/ws'); a.add_argument('--h', type=float, default=.3); a.add_argument('--nur', default=''); a = a.parse_args()
    KO, HD, HE, MA = koerper(max(a.h, .2)), kopf(a.h), hebel(), matte(); HU = huelse(); ges = lambda t: summe(list(t.values())); k, hd, ma = ges(KO), ges(HD), ges(MA)
    teile = [(masse(hd), schwer(hd)), (masse(HE), schwer(HE)), (masse(HU), schwer(HU))]
    M = sum(m for m, _ in teile); S = sum(m*(c - P) for m, c in teile); xm = P[0] - S[0]/MUTTER; G = M + MUTTER + 1.3; zz = (S[2] + MUTTER*(SZ-P[2]))/G
    J = sum(m*((c-P)@(c-P) + 250) for m, c in teile) + MUTTER*((xm-P[0])**2 + (SZ-P[2])**2 + 120)
    print('Massen', [round(float(m), 1) for m, _ in teile], f'Mutter bei x = {xm:.1f} (erlaubt {SL[0]+14:.1f} … {SL[1]-14:.1f}); Schwerpunkt {zz:.1f} mm zur Achse; {np.sqrt(max(-zz, 0)*G*9810/J)/6.283:.2f} Hz')
    achse = zyl((P[0], -12, P[2]), (P[0], 12, P[2]), 1.5); nut = pr_y(Polygon([(xm+13.97*np.cos(i*np.pi/3), SZ+13.97*np.sin(i*np.pi/3)) for i in range(6)]), -6.5, 6.5)
    print('Schnitte:', *[round((p ^ q).volume(), 2) for p, q in ((achse, k), (achse, ma), (HE, hd), (HU, hd + HE), (k, ma))])
    bew = hd + HE + HU + nut + achse; dr = lambda n, g: bew.translate(list(-P)).rotate([0, n, 0]).rotate([0, 0, g]).translate(list(P))
    for g in (0, 5): print(f'Gier {g}:', ' '.join(f'{n:+d}°:{(dr(n, g) ^ k).volume():.1f}/{(dr(n, g) ^ ma).volume():.1f}' for n in range(-15, 16, 3)))
    for nm, q in (('Hebel', HE), ('Mutter', nut), ('Kopf', hd), ('Hals', HU)):
        for n in (-9, 0, 9):
            for w, o in (('K', k), ('M', ma)):
                v = q.translate(list(-P)).rotate([0, n, 0]).translate(list(P)) ^ o
                if v.volume() > .05: print(' stößt an', nm, w, n, round(v.volume(), 1), np.round(v.bounding_box(), 1).tolist())
    v = k ^ ma; print(' K/M', round(v.volume(), 2), np.round(v.bounding_box(), 1).tolist() if v.volume() > .05 else '')
    fl = lambda m: m.rotate([90, 0, 0]); st = lambda m: m.rotate([0, -np.degrees(np.arctan2(d[0], d[2])), 0])
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=HE)), ('huelse', dict(schwarz=HU)), ('matte', MA)): ausgeben(t, a.ziel, nm, mitte=None)
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=fl(HE))), ('huelse', dict(schwarz=st(HU))), ('matte', MA)): ausgeben(t, a.ziel + '/druck', nm, fein=.02 if nm in ('koerper', 'kopf') else .006)
