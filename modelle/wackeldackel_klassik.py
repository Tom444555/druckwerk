#!/usr/bin/env python3
"""wackeldackel_klassik.py – sitzender Wackeldackel im klassischen Hutablagen-Stil (für den Ligier JS50), 25.12.2026.
Vorbild: Toms Foto (samtbrauner Wackeldackel im Oldtimer). Eigene Modellierung in diesem Stil, keine Kopie eines Produkts.
Merkmale nach Wirkung: großer Welpenkopf mit hoher Stirn und Falten · kurze, tiefe, vorn stumpfe Schnauze, kleine Nase oben ·
runde dunkle Augen mit Lidrand · große glatte Tropfenohren mit Wulst vorn · loser Halsring, schräg auf den Schultern ·
gespreizte Vorderläufe, Schulter und Keule deutlich abgesetzt, Hautfalten auf dem Rücken, Stummelschwanz · ein Braunton, Samt.
Teile: Körper · Kopf · Halsstück · Halsring · Hebel · Matte. Zukauf: Stahlstift 3 x 24, 1 Mutter M16, 4 Blechschrauben 2,9 x 9,5, Klebepads.
Der Hals taucht nah am Drehpunkt in den Körper, dort bewegt er sich kaum: Spalt nur 2 mm, der Halsring verdeckt ihn."""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wackeldackel_sitz as S
from wackeldackel_sitz import *
from wackeldackel_sitz import _tast
S.SCHR = SCHR = [(-27, 20), (-27, -20), (27, 18), (27, -18)]
S.ML, S.MB, S.MH = (-64, 43), 35, 5.2
Y0 = 72.0; GR = 1.14; KU = 68.0; T_AB = 9.6                                 # Körper endet 9,6 mm über der Achse (entlang des Halses)
def samt(D, x, y, z, richtung, maske):                # kurzer Flor: feine kurze Haare, 0,2 mm
    iy, iz, ix = np.nonzero(np.abs(D) < 1.6); X, Y, Z = x[ix], y[iy], z[iz]; r = richtung(X, Y, Z)
    n = np.clip(straehnen(X, Y, Z, r, .85, 2.6), -1.8, 1.8)*.105 + np.clip(straehnen(X + 30, Y, Z, r, 2.2, 5), -1.6, 1.6)*.03
    D[iy, iz, ix] -= (n*maske(X, Y, Z)).astype(np.float32); return D
def rille(s, w): return np.exp(-(s/w)**2)

def koerper(h):
    x, y, z, X, Y, Z = gitter((-64, -34, -1.4), (42, 34, 68), h); A = np.abs(Y)
    D = kap(X, Y, Z, (-3, 0, 41), (-30, 0, 21), 17.6, 18.2)                            # Rumpf, Rücken fällt ab
    D = smin(D, ep(X, Y, Z, (8, 0, 35), (20, 17.8, 29)), 7)                          # Brust
    D = smin(D, ep(X, Y, Z, (-3, 0, 10), (29.5, 21, 25)), 6)                             # Bauch, Platz für Lager und Gewicht
    D = smin(D, kap(X, Y, Z, (PX - 1, 0, 48), (PX + 3, 0, 62), 18, 17.6), 6)           # Halsansatz
    s = (-(X + 3)*.80 + -(Z - 41)*.60)                                                 # Hautfalten quer über den Rücken
    ob = stufe((Z - 41) - .74*(X + 3), 2, 13)
    for p, w, t in ((2, 1.5, .8), (10.5, 1.7, 1.05), (19.5, 1.7, .8)): D = D + t*rille(s - p - 2.2*np.sin(A/7.5), w)*ob - .5*t*rille(s - p - 3.4 - 2.2*np.sin(A/7.5), 2.2)*ob
    D = smin(D, ep(X, A, Z, (-27, 15.5, 18), (15.5, 10.5, 18)), 1.7)                   # Keule, Knie hoch
    D = smin(D, ep(X, A, Z, (9, 14.5, 34), (11.5, 9, 16)), 2.2)                        # Schulter
    vb = kap(X, A, Z, (11, 18, 28), (21, 19.5, 9), 9.2, 7.2); vb = smin(vb, kap(X, A, Z, (21, 19, 9), (24, 19.5, 4), 7.2, 6.8), 2)
    vb = smin(vb, ep(X, A, Z, (28, 19.2, 3.6), (9.6, 7.8, 6.2)), 2.4)
    hb = smin(kap(X, A, Z, (-34, 23, 3.4), (-14, 25, 3.2), 5.6), ep(X, A, Z, (-9, 25.2, 3.2), (9, 6.8, 5.8)), 2.4)
    for c, zx, f in ((19.2, 31, vb), (25.2, -6, hb)):
        for o in (-2.5, 2.5): f += 1.0*rille(A-c-o, .6)*stufe(X, zx-1, zx+3)
    D = smin(D, vb, 2.6); D = smin(D, hb, 1.4)
    D = smin(D, kap(X, Y, Z, (-46, 0, 9), (-57, 3, 6.4), 6, 4.4), 3)                   # Stummelschwanz
    D = np.array(np.broadcast_to(D, (len(y), len(z), len(x))), np.float32); glatt_ = D.copy()
    D = samt(D, x, y, z, lambda a, b, c: (0*a - .6, .3*np.sign(b), 0*a - .75), lambda a, b, c: stufe(c, .2, 1.2))
    t = (X-PX)*DX + (Z-PZ)*DZ; r = np.sqrt(np.maximum((X-PX)**2 + Y**2 + (Z-PZ)**2 - t*t, 0))
    tv = t + .30*np.maximum(X - PX - 3, 0)                                             # Halsrand vorn tiefer, liegt hinter dem Ring
    D = smax(D, tv - T_AB, 1.6); D = smax(D, -Z, .3)
    u = np.maximum(A - 14, np.maximum(X - 20.5 - .5*np.clip(Z - 8, 0, 9), -35 - X)); dach = np.maximum((Z + A - 70)*.707, (r + t - 17.2)*.707)
    H = np.maximum(glatt_ + 2.6, np.maximum(dach, u)); H = np.where(Z < 1, np.maximum(u, glatt_ + 2.6), H)
    H = np.minimum(H, np.maximum(r - 11.2 - .707*0 - np.maximum(t + .10*np.maximum(X - PX - 3, 0) - 5.5, 0), -t + 2)); del glatt_, dach, u
    K = netz_voll(np.maximum(D, -H), x, y, z)
    for sx, sy in SCHR: K = K - zyl((sx, sy, -1), (sx, sy, 7.5), 1.15)
    return dict(braun=K)

def kopf(h):
    x, y, z, X, Y, Z = gitter((-14, -31, 60), (62, 31, 114), h); A = np.abs(Y)
    D = ep(X, Y, Z, (9, 0, 91), (19.5, 18.8, 18.6))                                    # hoher runder Schädel
    D = smin(D, ep(X, Y, Z, (18.5, 0, 95), (12.5, 15.5, 12.5)), 5)                     # Stirn
    D = smin(D, ep(X, A, Z, (19, 9, 82.5), (14, 9.5, 10.5)), 5)                        # Backen
    D = smin(D, kap(X, Y, Z, (25, 0, 85), (44, 0, 82.6), 12, 9.6), 5)                # Schnauze, kurz und tief
    D = smin(D, ep(X, Y, Z, (46.5, 0, 82.2), (7.4, 9, 9.2)), 3)                        # stumpfes Ende
    D = smin(D, ep(X, A, Z, (40, 4.6, 78), (11, 5.4, 5.4)), 3)                         # Lefzen
    aug, r_a = np.array((26.4, 11.0, 94.0)), 4.3; g = np.array((.70, .70, .10)); g /= np.linalg.norm(g)
    ax, ay, az = [float(q) for q in aug]; gx, gy, gz = [float(q) for q in g]
    e = np.sqrt((X-ax)**2 + (A-ay)**2 + (Z-az)**2); nach = (X-ax)*gx + (A-ay)*gy + (Z-az)*gz
    seit = (X-ax)*(-gy) + (A-ay)*gx; hoch = Z - az                                     # Augenebene: seitlich, hoch
    D = smin(D, e - (r_a + 1.15), 2.6)                                                 # Lidwulst
    D = np.maximum(D, -np.maximum(np.hypot(seit/3.75, (hoch + .1)/3.2)*3.4 - 3.4, 1.2 - nach))
    fl = stufe(hoch + .25*(-(X-ax)), -1, 5)*stufe(X, 4, 12)                            # Falten: Bögen über und hinter dem Auge
    for p, w, tf in ((8.8, .85, .75), (12.8, .95, .85), (17, .95, .6)): D = D + tf*rille(e - p, w)*fl*stufe(A, .8, 3.5) - .3*tf*rille(e - p - 1.8, 1.2)*fl
    for p, tf in ((7.8, .55),): D = D + tf*rille(e - p, .8)*stufe(-hoch, 1, 4)*stufe(ax + 3 - X, -3, 2)       # Tränenfalte
    # Ohren: glatte Tropfen, oben schmal, unten breit, nach vorn schwingend
    Ohr = kette(X, 0*Y, Z, [((5, 0, 96), 5.6), ((6.5, 0, 88), 9.4), ((11, 0, 78), 12.8)], 4)
    q = np.clip((100 - Z)/34, 0, 1); vm = 6 + 7*q; my = 17.2 + 6.3*np.sin(np.clip(q*2.1, 0, 1.57)) - .012*(X - vm)**2
    ohr = smax(Ohr, np.abs(A - my) - 2.3, 2.6)
    wulst = np.hypot(Ohr + 2.3, A - my - .8) - 2.6; vorn = stufe(X - vm + .25*(Z - 80), -1, 5)                  # Wulst an der Vorderkante
    ohr = smin(ohr, np.maximum(wulst, (0.5 - vorn)*6), 1.6)
    D = smax(D, Y0 - Z, .8); D = smin(D, ohr, 2.4)
    mz = 75.4 + .012*(X - 46)**2
    D = D + .75*rille(Z - mz, .6)*stufe(X, 27, 33)*(1 - stufe(X, 45, 49)); D = D + .6*rille(Y, .5)*stufe(X, 50, 52)*stufe(Z, 76.5, 77.5)*(1 - stufe(Z, 85, 86.5))
    D = np.array(np.broadcast_to(D, (len(y), len(z), len(x))), np.float32)
    def richtung(a, b, c): v = stufe(a, 14, 30); return (-1 + 0*a, .35*np.sign(b), -.35 - .8*(1 - v))
    def maske(a, b, c): return stufe(np.sqrt((a-ax)**2 + (np.abs(b)-ay)**2 + (c-az)**2), 5.4, 6.4)*stufe(np.sqrt((a-52)**2 + b*b + (c-88.6)**2), 4.2, 6)
    D = samt(D, x, y, z, richtung, maske)
    D = np.minimum(smin(D, ep(X, Y, Z, (51.4, 0, 88.6), (3.7, 4.5, 3.3)), 1.0), e - r_a)
    D = D + .8*np.exp(-(((A-2.2)/.8)**2 + ((Z-88)/.75)**2))*stufe(X, 53, 54)
    K, I = netz_voll(D, x, y, z), netz_voll(D, x, y, z, -1.1)
    loch = (W.halsprofil(3.66, 21, 39.4, 3.76) + W.halsprofil(5.3, 8, 27, 3.9, 0) + summe([huelse().translate(list(v)) for v in ((0,0,0), (.15,0,0), (-.15,0,0), (0,.15,0), (0,-.15,0), (0,0,.15))]))
    s2 = lambda c, r: kugel(c, r) + kugel((c[0], -c[1], c[2]), r)
    gl = aug + (r_a - .1)*np.array((.80, .42, .43))
    schale = K - I; aus = {}; rest = schale
    for f, zo in (('weiss', s2(gl, .8)), ('schwarz', s2(aug, r_a + .12) + kugel((52.6, 0, 88.7), (4.1, 5.1, 3.6)))):
        q = zo ^ rest; aus[f] = q; rest = rest - q
    aus['braun'] = K - aus['weiss'] - aus['schwarz']
    gr = lambda m: m.translate([-9, 0, -72]).scale([GR]*3).translate([8, 0, KU])                  # Kopf größer und tiefer als im Aufbau
    aus = {f: gr(m) for f, m in aus.items()}; aus['braun'] = aus['braun'] - loch; return aus

def huelse():                                         # Halsstück: sitzt im Trichter des Körpers, trägt oben den Kopf
    p = [(0, 5.2), (8.4, 5.2), (9.0, 6.2), (11.0, 9.0), (12.8, 11.5), (14.0, 13.6), (14.8, 16), (14.6, 18.5), (9, 20.5), (0, 20.5)]
    m = mf.Manifold.revolve(mf.CrossSection([np.array(p, float)]), 128); T = np.column_stack([[-d[2], 0, d[0]], [0, -1, 0], d, P])
    return m.transform(T) - W.halsprofil(5.15, 0, 30, 3.75, 0)
def halsring():                                       # loser Ring, vorn tief, hinten hoch
    q = rund([(18.6, -3.1), (21.8, -3.1), (21.8, 3.1), (18.6, 3.1)], 1.2)
    return cs(q).revolve(160).rotate([0, 24, 0]).translate([5.6, 0, 57.4])

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--ziel', default='/tmp/wk'); a.add_argument('--h', type=float, default=.3); a.add_argument('--nur', default=''); a = a.parse_args()
    KO, HD, HE, MA = koerper(max(a.h, .2)), kopf(a.h), hebel(), matte(); HU = huelse(); ges = lambda t: summe(list(t.values())); k, hd, ma = ges(KO), ges(HD), ges(MA); RI = halsring() - k
    teile = [(masse(hd), schwer(hd)), (masse(HE), schwer(HE)), (masse(HU), schwer(HU))]
    M = sum(m for m, _ in teile); S = sum(m*(c - P) for m, c in teile); xm = P[0] - S[0]/MUTTER; G = M + MUTTER + 1.3; zz = (S[2] + MUTTER*(SZ-P[2]))/G
    J = sum(m*((c-P)@(c-P) + 250) for m, c in teile) + MUTTER*((xm-P[0])**2 + (SZ-P[2])**2 + 120)
    print('Massen', [round(float(m), 1) for m, _ in teile], f'Mutter bei x = {xm:.1f} (erlaubt {SL[0]+14:.1f} … {SL[1]-14:.1f}); Schwerpunkt {zz:.1f} mm zur Achse; {np.sqrt(max(-zz, 0)*G*9810/J)/6.283:.2f} Hz')
    achse = zyl((P[0], -12, P[2]), (P[0], 12, P[2]), 1.5); nut = pr_y(Polygon([(xm+13.97*np.cos(i*np.pi/3), SZ+13.97*np.sin(i*np.pi/3)) for i in range(6)]), -6.5, 6.5)
    print('Schnitte:', *[round((p ^ q).volume(), 2) for p, q in ((achse, k), (achse, ma), (HE, hd), (HU, hd + HE), (k, ma), (RI, hd + HU))])
    bew = hd + HE + HU + nut + achse; dr = lambda n, g: bew.translate(list(-P)).rotate([0, n, 0]).rotate([0, 0, g]).translate(list(P))
    for g in (0, 5): print(f'Gier {g}:', ' '.join(f'{n:+d}°:{(dr(n, g) ^ k).volume():.1f}/{(dr(n, g) ^ (ma + RI)).volume():.1f}' for n in range(-15, 16, 3)))
    for nm, q in (('Hebel', HE), ('Mutter', nut), ('Kopf', hd), ('Hals', HU)):
        for n in (-9, 0, 9):
            for w, o in (('K', k), ('M', ma), ('R', RI)):
                v = q.translate(list(-P)).rotate([0, n, 0]).translate(list(P)) ^ o
                if v.volume() > .05: print(' stößt an', nm, w, n, round(v.volume(), 1), np.round(v.bounding_box(), 1).tolist())
    v = k ^ ma; print(' K/M', round(v.volume(), 2), np.round(v.bounding_box(), 1).tolist() if v.volume() > .05 else '')
    fl = lambda m: m.rotate([90, 0, 0]); st = lambda m: m.rotate([0, -np.degrees(np.arctan2(d[0], d[2])), 0])
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=HE)), ('huelse', dict(braun=HU)), ('halsring', dict(gold=RI)), ('matte', MA)): ausgeben(t, a.ziel, nm, mitte=None)
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=fl(HE))), ('huelse', dict(braun=st(HU))), ('halsring', dict(gold=halsring().rotate([0, -24, 0]))), ('matte', MA)): ausgeben(t, a.ziel + '/druck', nm, fein=.02 if nm in ('koerper', 'kopf') else .006)
