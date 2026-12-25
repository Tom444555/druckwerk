#!/usr/bin/env python3
"""wackeldackel_langhaar.py – sitzender Langhaardackel mit Wackelkopf (Armaturenbrett Ligier JS50), eigener Entwurf, 25.12.2026.
Toms Wahl nach Bildern („2. Bild“). Vorläufer: wackeldackel_sitz.py sah nach Schnauzer aus (Bart, Grau-Weiß, kurzer Körper, kurze Ohren).
Abgeglichen mit einem Foto eines roten Langhaardackels (Wikimedia Commons, nur angesehen). Merkmale nach Wirkung:
Stirn läuft fast gerade in die lange schlanke Schnauze · sehr lange gewellte Ohren, tief und weit hinten angesetzt, unten dunkler ·
Gesicht glatt, kurzes Haar · langer Körper, tiefe Brust, kurze Beine, große Pfoten · Rotbraun · langes Fell an Brust, Bauch, Rute.
Teile, Zukauf und Mechanik wie wackeldackel_sitz.py: Stahlstift 3 x 24, 1 Mutter M16, 4 Blechschrauben 2,9 x 9,5, Klebepads."""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wackeldackel as W
from wackeldackel import *
from scipy.ndimage import gaussian_filter
W.P = P = np.array([4., 0, 54.]); W.d = d = np.array([.156, 0, .9878])
Y0 = 75.0; MUTTER = 33.0; SZ = 17.6; SW = 24.2; SL = (-26.5, 15.5); SCHR = [(-26, 19.5), (-26, -19.5), (31, 15), (31, -15)]; TIEF = 3.0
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
def fell(D, x, y, z, richtung, maske, staerke=1.0, lang=16, welle=2.4):
    """D um Strähnen verschieben, nur nahe der Oberfläche gerechnet. Feine Haare 1,0 mm breit, Büschel 3,4 mm breit."""
    iy, iz, ix = np.nonzero(np.abs(D) < 3); X, Y, Z = x[ix], y[iy], z[iz]; r = richtung(X, Y, Z)
    wx, wy = X + welle*np.sin(Z/5.4 + Y/9), Y + welle*np.sin(Z/5.0 + X/9)                 # leichte Wellen
    f = 1 - np.minimum(np.abs(straehnen(wx, wy, Z, r, 1.1, lang)), 1.6)*1.25             # scharfe Grate
    g = straehnen(wx + 40, wy, Z + 20, r, 4.0, lang*1.4)
    D[iy, iz, ix] -= ((.30*f + .42*np.clip(g, -1.6, 1.6))*staerke*maske(X, Y, Z)).astype(np.float32); return D
def zone(D, x, y, z, feld, saum=1.3):                 # Farbzone mit ausgefranstem Fellrand
    iy, iz, ix = np.nonzero(np.abs(D) < 2.0); F = np.full(D.shape, 5, np.float32); X, Y, Z = x[ix], y[iy], z[iz]
    F[iy, iz, ix] = np.clip(feld(X, Y, Z) + saum*straehnen(X, Y, Z, (0*X - .3, 0*X, 0*X - 1), 1.5, 9), -5, 5)
    F[[0, -1]] = 5; F[:, [0, -1]] = 5; F[:, :, [0, -1]] = 5
    m = netz_voll(F, x, y, z); return summe([q for q in m.decompose() if q.volume() > 25])   # keine Sprenkel
def ep(X, Y, Z, c, r): return ell(X, Y, Z, c, r)
def spitz(X, Y, Z, a, b, r0, r1): return kap(X, Y, Z, a, b, r0, r1)

def koerper(h):
    x, y, z, X, Y, Z = gitter((-76, -35, -1.4), (46, 35, 73), h); A = np.abs(Y)
    D = ep(X, Y, Z, (-32, 0, 12), (25, 20.5, 21))                                      # Po, weit hinten: langer Dackelrücken
    D = smin(D, kap(X, Y, Z, (-31, 0, 17), (-1, 0, 45), 18.5, 18), 10)                 # Rücken
    D = smin(D, ep(X, Y, Z, (11, 0, 27), (21, 18.5, 33)), 8)                           # tiefe Brust mit Vorbrust
    D = smin(D, ep(X, Y, Z, (4, 0, 6), (23, 20, 24)), 6)                               # Bauch, Platz für die Lagerböcke
    D = smin(D, kap(X, Y, Z, (PX, 0, 50), (PX + 15*DX, 0, 50 + 18*DZ), 17.4, 14.6), 6) # Hals
    D = smin(D, ep(X, A, Z, (-27, 17, 11), (18, 10.5, 15)), 2.6)                       # Keulen
    vb = kap(X, A, Z, (17, 13, 24), (25, 14.5, 5), 8.6, 7.0); vb = smin(vb, ep(X, A, Z, (31, 15, 3.4), (10, 8, 7)), 2.5)   # kurze kräftige Läufe
    hb = smin(kap(X, A, Z, (-25, 23.5, 3), (-9, 24.5, 3), 5.6), ep(X, A, Z, (-5, 24.6, 3), (9, 6.8, 6.4)), 2.5)
    for c, zx, f in ((15, 35, vb), (24.6, -1, hb)):
        for o in (-2.5, 2.5): f += .9*np.exp(-((A-c-o)/.5)**2)*stufe(X, zx-2, zx+1)
    D = smin(D, smin(vb, hb, 1), 1.8)
    for px, py, pz, l in ((29.5, 0, 38, 13), (28.5, 5.5, 36, 13), (28, 9, 31, 11), (30.5, 2.8, 28, 13), (22, 12.5, 40, 12)):    # lange Brustfransen
        D = smin(D, kap(X, A, Z, (px - 2, py, pz), (px + 2.6, py*1.05, pz - l), 3.4, .9), 2.4)
    D = smin(D, kette(X, Y, Z, [((-50, 0, 7), 6), ((-61, 5, 5), 5.2), ((-66, 14, 4), 5.4), ((-61, 24, 3.6), 5), ((-49, 30, 3), 3.4), ((-41, 31, 2.4), 1.6)]), 3)     # buschige Rute
    t = (X-PX)*DX + (Z-PZ)*DZ; r = np.sqrt(np.maximum((X-PX)**2 + Y**2 + (Z-PZ)**2 - t*t, 0))
    def richtung(a, b, c): return (-.75 + 1.0*stufe(a, 8, 24), .35*np.sign(b)*np.minimum(np.abs(b)/9, 1), 0*a - .8)
    def maske(a, b, c):
        pf = (1 - .85*stufe(a, 28, 33)*(1 - stufe(c, 7, 11)))*(1 - .85*stufe(a, -7, -3)*(1 - stufe(c, 7, 11))*stufe(np.abs(b), 17, 20))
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
    T = farben(K - ring, I - ring, {}, 'braun'); T['bordeaux'] = ring; return T

OHR = 59.5                                            # Ohrspitzen (vor dem Absenken um TIEF)
def kopf(h):
    x, y, z, X, Y, Z = gitter((-14, -30, OHR - 3), (66, 30, 112), h); A = np.abs(Y)
    D = ep(X, Y, Z, (11, 0, 91.5), (18.5, 16.2, 16))                                    # flacher, schmaler Schädel
    D = smin(D, kap(X, Y, Z, (17, 0, 91), (51, 0, 86.6), 13.4, 7.5), 6)                 # Stirn läuft gerade in die lange Schnauze
    D = smin(D, ep(X, A, Z, (24, 7.5, 84.5), (13, 6.5, 8)), 5)                          # Kiefer
    D = smin(D, ep(X, A, Z, (45, 3.4, 83.4), (10, 5, 5.6)), 3)                           # Lefzen
    D = smin(D, ep(X, A, Z, (25.5, 7.2, 99.2), (5, 3.6, 2.6)), 3)                       # Brauenbogen, nur angedeutet
    aug, r_a = (28.6, 8.3, 95.2), 4.3
    # Ohren: weit hinten auf Augenhöhe angesetzt, lang, unten breit, gewellt mit Fransen
    s = np.clip((99 - Z)/(99 - OHR), 0, 1.1); w = 1.5*np.sin(Z/4.6)
    vx = 5.5 - 3.0*s + w*.6*s; br = 6.0 + 6.8*stufe(s, .05, .62) - 2.2*stufe(s, .8, 1.05); my = 13.6 + 7.2*np.sin(np.clip(s*2.6, 0, 1.57)) + 1.4*s + .5*w*s
    saum = OHR + 1.0 + 2.6*np.abs(np.sin((X + 3)/2.5)) + .035*(X - 2.5)**2
    ohr = smax(np.hypot(np.maximum(np.abs(X - vx) - br + 4, 0), np.maximum(Z - 95, 0)) - 4, np.abs(A - my) - 2.15, 2.2); ohr = smax(ohr, saum - Z, 1.6)
    for q in range(5):                                                                 # Wellensträhnen auf dem Ohr
        ohr = ohr - .55*np.exp(-((X - vx - (q - 2)*4.6 - 1.4*np.sin(Z/4.2 + q))/1.2)**2)*stufe(s, .25, .5)
    D = smax(D, Y0 - Z, 1.0); D = smin(D, ohr, 1.8)
    def richtung(a, b, c):
        s = np.sign(b)*np.minimum(np.abs(b)/6, 1); o = stufe(np.abs(b), 15.5, 17.5)
        return (-1*(1-o), s*.45*(1-o), -.3*(1-o) - 1.0*o)
    def maske(a, b, c):                                                                # Gesicht fast glatt, Ohren und Hinterkopf lang
        e = np.sqrt((a-aug[0])**2 + (np.abs(b)-aug[1])**2 + (c-aug[2])**2); n = np.sqrt((a-57)**2 + b*b + (c-89)**2); o = stufe(np.abs(b), 15.5, 17.5)
        k = (.8 - .5*stufe(a, 8, 26))*stufe(c, Y0 + .2, Y0 + 1.4)
        return stufe(e, 4.6, 6.4)*stufe(n, 5, 8)*(k*(1-o) + 1.15*o)
    D = np.array(np.broadcast_to(D, (len(y), len(z), len(x))), np.float32); D = fell(D, x, y, z, richtung, maske, 1.0)
    D = np.minimum(smin(D, ep(X, Y, Z, (57, 0, 89.4), (4.0, 4.7, 3.9)), 1.4), ep(X, A, Z, aug, (r_a, r_a, r_a)))
    D = D + .8*np.exp(-(((A-2.1)/.8)**2 + ((Z-89)/.8)**2))*stufe(X, 59, 60)
    mund = lambda u: 82.4 + .0085*(u - 50)**2
    D = D + .6*np.exp(-((Z - mund(X))/.45)**2)*stufe(X, 37, 41)*(1-stufe(X, 57, 58)); D = smax(D, OHR - Z, .4)
    K, I = netz_voll(D, x, y, z), netz_voll(D, x, y, z, -1.1)
    K = K - (W.halsprofil(3.66, 21, 39.4, 3.76) + W.halsprofil(5.3, 8, 27, 3.9, 0) + summe([huelse().translate(list(v)) for v in ((0,0,0), (.15,0,0), (-.15,0,0), (0,.15,0), (0,-.15,0), (0,0,.15))])).translate([0, 0, TIEF])
    s2 = lambda c, r: kugel(c, r) + kugel((c[0], -c[1], c[2]), r); au = np.array(aug)
    g1 = au + (r_a - .25)*np.array((.66, .52, .54)); g2 = au + (r_a - .15)*np.array((.80, .52, -.30))
    lippe = pr_y(LineString([(u, mund(u)) for u in np.linspace(39, 57.5, 40)]).buffer(.42), -15, 15)
    spitzen = zone(D, x, y, z, lambda a, b, c: np.maximum(15.8 - np.abs(b), (c - 76)*.8), 3.0)
    schale = K - I; rest = schale; aus = {}
    for f, zo in (('weiss', s2(g1, 1.25) + s2(g2, .6)), ('schwarz', s2(aug, r_a + .7) + kugel((58.4, 0, 89.6), (4.6, 5.5, 4.6)) + lippe), ('schwarz', spitzen)):
        q = zo ^ rest; aus[f] = aus[f] + q if f in aus else q; rest = rest - q
    aus['braun'] = K - aus['weiss'] - aus['schwarz']; return {f: m.translate([0, 0, -TIEF]) for f, m in aus.items()}

def huelse():
    p = [(0, 11.4), (8.0, 11.4), (8.5, 12), (8.5, 14.4), (10.2, 16), (13, 17.6), (13.6, 19.2), (12.6, 21.4), (9, 24), (0, 24)]
    m = mf.Manifold.revolve(mf.CrossSection([np.array(p, float)]), 96); T = np.column_stack([[-d[2], 0, d[0]], [0, -1, 0], d, P])
    return m.transform(T) - W.halsprofil(5.15, 8, 30, 3.75, 0)

def hebel():
    e = SW/2/np.tan(np.radians(60)); q = lambda z: Polygon([(SL[0], z), (SL[0]+e, z-SW/2), (SL[1]-e, z-SW/2), (SL[1], z), (SL[1]-e, z+SW/2), (SL[0]+e, z+SW/2)])
    l = q(SZ); k = tuple((P + 23*d)[[0, 2]])
    g = unary_union([l.buffer(2.0), LineString([(P[0], P[2]), (0, SZ + 12)]).buffer(4.6), LineString([(P[0], P[2]), k]).buffer(5.0, cap_style=2), Point(P[0], P[2]).buffer(5.6)]).buffer(2).buffer(-2)
    return pr_y(g, -3.6, 3.6) + W.halsprofil(3.5, 22.8, 38.6, 3.6) - pr_y(l, -9, 9) - zyl((P[0], -9, P[2]), (P[0], 9, P[2]), 1.55)

ML, MB, MH = (-75, 47), 36, 5.2
def matte():
    g = rund([(ML[0], -MB), (ML[1], -MB), (ML[1], MB), (ML[0], MB)], 12); m = pr_z(g.buffer(-.8), -MH, -MH+.8) + pr_z(g, -MH+.8, 0)
    bock = Polygon([(-7, -1), (17, -1), (17, 3), (10, 30), (10, PZ+2.2), (-2, PZ+2.2), (-2, 30), (-7, 3)]).difference(Point(P[0], P[2]-1.5+4.6).buffer(4.6, 48))
    m = m + spy(pr_y(bock, 8.3, 11.2)) + spy(pr_y(Polygon([(2.8, -1), (5.2, -1), (5.2, 42), (2.8, 42)]), 11.1, 13.2))
    for sx, sy in SCHR: m = m - zyl((sx, sy, -MH-1), (sx, sy, 2), 1.7) - zyl((sx, sy, -MH-.01), (sx, sy, -MH+2.2), 3.4)
    for px in (-60, 10):
        for py in (-26, 26): m = m - zyl((px, py, -MH-1), (px, py, -MH+.8), 6.3)
    rand = pr_z(g.buffer(-2.2).difference(g.buffer(-3.8)), -.8, 1)
    w = pr_x(schrift('JS50', 0, -MH/2+.1, 3.7, 40, False), ML[1]-.8, ML[1]+1) + pr_x(schrift('JS50', 0, -MH/2+.1, 3.7, 40, True), ML[0]-1, ML[0]+.8)
    we = (rand + w) ^ m; return dict(schwarz=m - we, weiss=we)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--ziel', default='/tmp/wl'); a.add_argument('--h', type=float, default=.3); a.add_argument('--nur', default=''); a = a.parse_args()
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
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=HE)), ('huelse', dict(braun=HU)), ('matte', MA)): ausgeben(t, a.ziel, nm, mitte=None)
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=fl(HE))), ('huelse', dict(braun=st(HU))), ('matte', MA)): ausgeben(t, a.ziel + '/druck', nm, fein=.02 if nm in ('koerper', 'kopf') else .006)
