#!/usr/bin/env python3
"""wackeldackel.py – Wackeldackel fürs Armaturenbrett (Ligier JS50), eigener Entwurf, 25.12.2026.
Fünf Teile: Körper (hohl, unten offen) · Kopf · Hebel (flach, trägt Kopf und Gegengewicht) · Halsstück · Matte mit Lagerböcken.
Zukauf: Stahlachse 3 mm x 20 (Nagel/Rundstahl), 1 Mutter M12 (DIN 934, 17,3 g), 2 Blechschrauben 2,9 x 9,5.
Prinzip: Hebel hängt mit der Achse in zwei runden Mulden. Die Achse rollt darin (wenig Reibung); schert der Kopf seitlich aus,
rollen die Achsenden die Mulden hoch und stellen ihn zurück. Schwerpunkt knapp unter der Achse = langsames Nicken.
Zusammenbau: Achse durch den Hebel, Halsstück und Kopf lose aufstecken, auf die Lagerböcke der Matte hängen (ohne Körper = Prüfstand).
Mutter schieben, bis der Kopf gerade schaut, mit Kleber sichern. Kopf und Halsstück ab, Hebel mit Achse von unten in den Körper fädeln,
Halsstück und Kopf außen aufstecken (Kopf kleben), Matte von unten aufsetzen und verschrauben.
Achsen: x vorn, y links, z hoch; z = 0 ist die Oberseite der Matte.
Merkmale: langer flacher Rücken, tiefe Brust, lange schmale Schnauze, große Hängeohren, kurze Beine, rotbraune Abzeichen."""
import os, sys, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'werkzeug')); from form import *
P = np.array([20., 0, 38.]); d = np.array([.842, 0, .539]); MUTTER = 17.3; RHO = 1.24e-3
Y0 = 44.0                                            # Kopf unten plan auf dieser Höhe

def gitter(lo, hi, h):
    x, y, z = [np.arange(a, b + h, h, np.float32) for a, b in zip(lo, hi)]
    return x, y, z, x[None, None, :], y[:, None, None], z[None, :, None]
def ell(X, Y, Z, c, r):
    k0 = np.sqrt(((X-c[0])/r[0])**2 + ((Y-c[1])/r[1])**2 + ((Z-c[2])/r[2])**2)
    k1 = np.sqrt(((X-c[0])/r[0]**2)**2 + ((Y-c[1])/r[1]**2)**2 + ((Z-c[2])/r[2]**2)**2) + 1e-6
    return k0 * (k0 - 1) / k1
def kap(X, Y, Z, a, b, ra, rb=None):
    rb = ra if rb is None else rb; a, b = [float(q) for q in a], [float(q) for q in b]; v = [q - p for p, q in zip(a, b)]   # reine Zahlen: numpy-Zahlen machten alles zu float64 (Speicher)
    t = np.clip(((X-a[0])*v[0] + (Y-a[1])*v[1] + (Z-a[2])*v[2]) / sum(q*q for q in v), 0, 1)
    return np.sqrt((X-a[0]-t*v[0])**2 + (Y-a[1]-t*v[1])**2 + (Z-a[2]-t*v[2])**2) - (ra + (rb-ra)*t)
def kette(X, Y, Z, pts, k=2):
    D = None
    for (a, ra), (b, rb) in zip(pts[:-1], pts[1:]):
        q = kap(X, Y, Z, a, b, ra, rb); D = q if D is None else smin(D, q, k)
    return D
def zyl(a, b, r, r2=None, n=64):                     # Zylinder a → b
    a, b = np.array(a, float), np.array(b, float); v = b - a; l = np.linalg.norm(v); v = v / l
    u = np.cross(v, [0, 1, 0] if abs(v[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(v, u)
    return mf.Manifold.cylinder(l, r, r if r2 is None else r2, n).transform(np.column_stack([u, w, v, a]))
def kugel(c, r): return mf.Manifold.sphere(1, 48).scale(r if np.ndim(r) else [r]*3).translate(list(c))

def koerper(h):
    x, y, z, X, Y, Z = gitter((-68, -34, -2), (62, 34, 58), h); A = np.abs(Y)
    D = ell(X, Y, Z, (-33, 0, 12), (24, 20.5, 27))                                    # Kruppe
    D = smin(D, ell(X, Y, Z, (-8, 0, 14), (36, 19.5, 29)), 8)                         # Rumpf
    D = smin(D, ell(X, Y, Z, (15, 0, 14), (21, 21, 35.5)), 8)                         # Brust
    D = smin(D, kap(X, Y, Z, P - 6*d, P + 11*d, 16, 14.2), 7)                         # Halsansatz
    D = smin(D, ell(X, A, Z, (-31, 15, 10), (17, 11, 19)), 2.5)                       # Oberschenkel
    D = smin(D, ell(X, A, Z, (14, 15, 11), (12, 8.5, 20)), 3)                         # Schulter
    vb = kap(X, A, Z, (16, 17, 4), (49, 15.5, 3.5), 7.2, 6.2)                         # Vorderbeine
    vb = smin(vb, ell(X, A, Z, (51, 15.5, 3), (8, 7.6, 6.6)), 2)
    hb = smin(kap(X, A, Z, (-34, 24, 3), (-14, 23.5, 3), 5.2), ell(X, A, Z, (-11, 23.5, 2.6), (7, 6, 5.6)), 2)
    for c, zx, f in ((15.5, 54, vb), (23.5, -8.5, hb)):                                # Zehen
        for o in (-2.3, 2.3): f += .75*np.exp(-((A-c-o)/.5)**2)*stufe(X, zx-2, zx+1)
    D = smin(D, smin(vb, hb, 1), 1.6)
    D = smin(D, kette(X, Y, Z, [((-50, 0, 12), 6), ((-58, 5, 6), 4.6), ((-60, 14, 3), 3.9), ((-55, 23, 2.4), 3.3), ((-44, 29.5, 2), 2.2)]), 2.5)
    px, pz, dx, dz = float(P[0]), float(P[2]), float(d[0]), float(d[2])
    t = (X-px)*dx + (Z-pz)*dz; r = np.sqrt(np.maximum((X-px)**2 + Y**2 + (Z-pz)**2 - t*t, 0))
    D = smax(D, t - 13.5, 1.2)                                                        # Halsansatz gerade abgeschnitten
    kr = np.hypot(np.maximum(np.abs(t-9.5) - 1.4, 0), r - 14.4) - 1.5                 # Halsband
    D = smin(D, kr, .3)
    aussen = D
    D = smax(D, -Z, .3)
    # Hohlraum: Dach mit 45° (ohne Stützen druckbar), oben 15 mm Brücke
    dach = np.maximum.reduce(np.broadcast_arrays(Z - 44.6, (Z + A - 52.5)*.707, (Z - (X + 46) - 21)*.707))
    H = np.maximum(aussen + 2.4, dach); H = np.maximum(H, np.maximum(A - 14.5, np.maximum(X - 27, -43 - X)))
    H = np.where(Z < 1, np.maximum(np.maximum(A - 14.5, np.maximum(X - 27, -43 - X)), aussen + 2.4), H)
    H = np.minimum(H, np.maximum(r - 11.2, -t))                                       # Halsöffnung
    K = netz_voll(np.maximum(D, -H), x, y, z)
    for sx in SCHR: K = K - zyl((sx, 0, -1), (sx, 0, 9), 1.15)
    I = netz_voll(np.maximum(D + 1.0, -H), x, y, z)
    band = zyl(P + 6.6*d, P + 12.4*d, 30) ^ (zyl(P + 5*d, P + 14*d, 17) - zyl(P + 4*d, P + 15*d, 13.7))
    pf = summe([kugel((52, s*15.5, 2), (17, 9.5, 9)) + kugel((-9, s*23.5, 2), (14, 8, 8.5)) for s in (1, -1)])
    brust = kugel((38, 7.5, 24), (9, 5.6, 8)) + kugel((38, -7.5, 24), (9, 5.6, 8))
    ring = band ^ K; T = farben(K - ring, I - ring, dict(bordeaux=pf + brust), 'schwarz'); T['grau'] = ring   # Halsband als voller Ring, keine Federkanten
    return T
SCHR = (-49.5, 31.5)

def kopf(h):
    x, y, z, X, Y, Z = gitter((26, -26, Y0-1), (96, 26, 80), h); A = np.abs(Y)
    D = ell(X, Y, Z, (48, 0, 58), (17, 14.8, 14.8))                                    # Schädel
    D = smin(D, ell(X, Y, Z, (60, 0, 53.5), (15, 11.5, 11.5)), 6)
    D = smin(D, kap(X, Y, Z, (58, 0, 54.5), (82, 0, 52.2), 10.4, 7.6), 6)                # Schnauze
    D = smin(D, ell(X, A, Z, (79, 3.6, 49.5), (9, 5, 5.6)), 3)                          # Lefzen
    D = smin(D, ell(X, A, Z, (60, 6.6, 67), (5, 3.6, 2.6)), 3)                      # Augenbrauen
    D = smin(D, ell(X, Y, Z, (88.6, 0, 56.2), (3.2, 4.3, 3.3)), 1.0)                     # Nase
    D = np.minimum(D, ell(X, A, Z, (63, 8.0, 62.4), (3.9, 3.5, 3.9)))               # Augen
    m = np.abs(Z - (48.0 + .010*(X-74)**2)) ; D = D + .55*np.exp(-(m/.45)**2)*stufe(X, 63, 67)*(1-stufe(X, 87, 89))  # Maul
    D = D + .6*np.exp(-(Y/.4)**2)*stufe(X, 87, 88.5)*(1-stufe(Z, 53, 54.5))
    for s in (1,): D = D + .8*np.exp(-(((A-2)/.8)**2 + ((Z-55.8)/.8)**2))*stufe(X, 90, 91)                 # Nasenlöcher
    # Ohren: hängende Lappen, an der Seite des Schädels
    u = (Z - 66)/22; mitte = 13.6 + 4.6*stufe(-u, 0, .55) + 0.6*np.sin(np.clip(-u, 0, 1)*3)
    vx = 45 - 1.5*u*0 + 3*np.clip(-u, 0, 1)
    br = 5.2 + 5.0*stufe(-u, 0, .75)
    ohr = smax(np.hypot((X - vx)/br, np.clip(Z-60, 0, 99)/9.5)*br - br, np.abs(A - mitte) - 1.7, 2.2)
    ohr = smax(ohr, np.hypot(np.maximum(np.abs(X-vx) - 3, 0), np.maximum(53 - Z, 0)) - 7.4, 1.5)
    D = smin(D, ohr, 1.4)
    D = smax(D, Y0 - Z, 1.0)
    K, I = netz_voll(D, x, y, z), netz_voll(D, x, y, z, -1.0)
    loch = halsprofil(PEG + .16, 21, 36.4, 3.6 + .16) ; K = K - loch - summe([huelse().translate(list(v)) for v in ((0,0,0), (.15,0,0), (-.15,0,0), (0,.15,0), (0,-.15,0), (0,0,.15), (0,0,-.15))]) - halsprofil(5.3, 8, 25, 3.9, 0)
    s2 = lambda c, r: kugel(c, r) + kugel((c[0], -c[1], c[2]), r)
    aug = np.array((63, 8.0, 62.4)); pu = aug + np.array((3.0, 1.6, 0))
    glanz = aug + 3.65*np.array((.72, .52, .46))
    zonen = dict(weiss=s2(glanz, .85))
    mx = np.linspace(66.5, 88, 60); lippe = LineString([(u, 48.0 + .010*(u-74)**2) for u in mx]).buffer(.36)
    schwarz = pr_y(lippe, -15, 15) + s2(pu, 2.3) + kugel((90, 0, 56.4), (4.6, 5.4, 3.9))
    weiss2 = s2(aug, 4.35) - quader(50, 60.2, -20, 20, 50, 80)
    braun = s2((60, 6.8, 69.6), (3.6, 2.8, 2.6)) + s2((77, 10.8, 50.5), (17, 8, 9.4)) + s2((63, 13, 47.5), (9, 7, 6.5)) + quader(66, 95, -9, 9, 40, 50.5)
    schale = K - I; aus = {}; rest = schale
    for f, zo in (('weiss', zonen['weiss']), ('schwarz', schwarz), ('weiss', weiss2), ('bordeaux', braun)):
        q = zo ^ rest; aus[f] = aus[f] + q if f in aus else q; rest = rest - q
    g = K - aus['weiss'] - aus['bordeaux']; aus['schwarz'] = g
    return aus

PEG = 3.5
def halsprofil(r, a, b, ty, f=1):                         # Vierkant mit gebrochenen Kanten entlang d
    q = sbox(-r, -ty, r, ty) if not f else Polygon([(-r, -ty+1), (-r+1, -ty), (r-1, -ty), (r, -ty+1), (r, ty-1), (r-1, ty), (-r+1, ty), (-r, ty-1)])
    n = np.array([-d[2], 0, d[0]]); m = np.column_stack([n, [0, 1, 0], d, P + a*d])
    if np.linalg.det(m[:, :3]) < 0: m[:, 1] *= -1
    return cs(q).extrude(b - a).transform(m)

def huelse():                                       # Halsstück: steckt auf dem Hebel, füllt die Lücke zwischen Halsband und Kopf
    p = [(0, 11.6), (7.9, 11.6), (8.4, 12.2), (8.4, 15.5), (9.4, 17.4), (10.7, 19.6), (11, 21.5), (10, 23.6), (7.5, 25), (0, 25)]
    m = mf.Manifold.revolve(mf.CrossSection([np.array(p, float)]), 96); n = np.array([-d[2], 0, d[0]]); T = np.column_stack([n, [0, 1, 0], d, P])
    if np.linalg.det(T[:, :3]) < 0: T[:, 1] *= -1
    return m.transform(T) - halsprofil(5.15, 8, 30, 3.75, 0)
SL = (-25.5, 11.8); SZ = 19.5; SW = 19.3              # Schlitz für eine Mutter M12 (SW 19, 10 dick). Weit nach hinten schiebbar: anderes Filament, Düse oder Füllung macht den Kopf schwerer
def hebel():
    T = 7.2                                           # bündig mit dem Zapfen, liegt beim Druck ganz auf
    e = SW/2/np.tan(np.radians(60))                                                    # Schlitzenden wie die Mutter (Sechskant)
    loch = Polygon([(SL[0], SZ), (SL[0]+e, SZ-SW/2), (SL[1]-e, SZ-SW/2), (SL[1], SZ), (SL[1]-e, SZ+SW/2), (SL[0]+e, SZ+SW/2)])
    s = loch.buffer(2.0)
    arm = LineString([(P[0], P[2]), (10.5, SZ+7)]).buffer(4.2)
    hals = LineString([(P[0], P[2]), tuple((P + 21*d)[[0, 2]])]).buffer(5.0, cap_style=2)
    g = unary_union([s, arm, hals, Point(P[0], P[2]).buffer(5.6)]).buffer(1.5).buffer(-1.5)
    m = pr_y(g, -T/2, T/2) + halsprofil(PEG, 20.8, 35.6, 3.6)
    m = m - pr_y(loch, -T/2 + .8, 9)                 # Boden 0,8 mm hält die Muttern
    m = m - zyl((P[0], -9, P[2]), (P[0], 9, P[2]), 1.55)
    return m

M_L, M_B, M_H = (-65, 63), 33.5, 5.2
def matte():
    g = rund([(M_L[0], -M_B), (M_L[1], -M_B), (M_L[1], M_B), (M_L[0], M_B)], 9)
    m = pr_z(g.buffer(-.8), -M_H, -M_H+.8) + pr_z(g, -M_H+.8, 0)
    ring = sbox(-40, -13.9, 25.8, 13.9).buffer(-5).buffer(5)
    m = m + pr_z(ring.difference(ring.buffer(-1.8)), -.5, 2.2)
    bock = Polygon([(12, -1), (26.6, -1), (26.6, 3), (25.4, 12), (25.4, 40.2), (14.6, 40.2), (14.6, 12), (12, 3)])
    bock = bock.difference(Point(P[0], P[2]-1.5+4.6).buffer(4.6, 48))                  # Mulde R 4,6; Achse (r 1,5) liegt bei z = P.z
    m = m + pr_y(bock, 5.4, 8.6) + pr_y(bock, -8.6, -5.4) + quader(14.6, 25.4, -6, 6, -1, 5)
    for sx in SCHR: m = m - zyl((sx, 0, -M_H-1), (sx, 0, 2), 1.7) - zyl((sx, 0, -M_H-.01), (sx, 0, -M_H+2.2), 3.4)
    for px, py in ((-44, 22), (-44, -22), (44, 22), (44, -22)):                        # Mulden für Antirutsch-/Klebepads 12 mm
        m = m - zyl((px, py, -M_H-1), (px, py, -M_H+.8), 6.3)
    rand = pr_z(g.buffer(-2.2).difference(g.buffer(-4)), -.8, 1) - pr_z(sbox(-43, -15, 27, 15), -2, 3)
    t = schrift('JS50', 0, -M_H/2+.1, 3.7, 40, False); th = schrift('JS50', 0, -M_H/2+.1, 3.7, 40, True)
    w = pr_x(t, M_L[1]-.8, M_L[1]+1) + pr_x(th, M_L[0]-1, M_L[0]+.8)
    rot = rand ^ m; we = w ^ m
    return dict(grau=m - rot - we, bordeaux=rot, weiss=we)

def masse(m, voll=.15, wand=.95):                    # Schätzung; geslict (0,25er, 3 Wände, 15 %): Kopf 10,9 g · Hebel 3,8 g · Halsstück 1,9 g
    V, A = m.volume(), m.surface_area(); return RHO*(min(V, A*wand) + voll*max(V - A*wand, 0))
def schwer(m):
    g = m.to_mesh(); q = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts, process=False); return q.center_mass
def dreh(m, nick, gier=0):                           # um die Achse
    return m.translate(list(-P)).rotate([0, nick, 0]).rotate([0, 0, gier]).translate(list(P))

# Körper nie feiner als 0,2 rechnen: 0,15 sprengt den Arbeitsspeicher
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--ziel', default='/tmp/wd'); a.add_argument('--h', type=float, default=.4); a = a.parse_args()
    KO, HD, HE, MA = koerper(max(a.h, .2)), kopf(a.h), hebel(), matte(); HU = huelse(); ges = lambda t: summe(list(t.values()))
    k, hd, ma = ges(KO), ges(HD), ges(MA)
    # Gleichgewicht: Kopf + Hebel + Mutter gegen die Achse
    teile = [(masse(hd), schwer(hd)), (masse(HE, .15), schwer(HE)), (masse(HU), schwer(HU))]
    M = sum(m for m, _ in teile); S = sum(m*(c - P) for m, c in teile)
    xm = P[0] - S[0]/(MUTTER); ges_m = M + MUTTER + 1.1; zz = (S[2] + MUTTER*(SZ - P[2]))/ges_m
    J = sum(m*((c-P)@(c-P) + 250) for m, c in teile) + MUTTER*((xm-P[0])**2 + (SZ-P[2])**2 + 120)
    print(f'Kopf {teile[0][0]:.1f} g, Hebel {teile[1][0]:.1f} g; Mutter-Mitte bei x = {xm:.1f} (Schlitz erlaubt {SL[0]+11:.1f} … {SL[1]-11:.1f}); Schwerpunkt {zz:.2f} mm zur Achse;',
          f'Nickfrequenz {np.sqrt(max(-zz,0)*ges_m*9810/J)/6.283:.2f} Hz')
    achse = zyl((P[0], -10, P[2]), (P[0], 10, P[2]), 1.5); bew = hd + HE + HU
    print('Achse frei im Körper/Matte:', round((achse ^ k).volume(), 3), round((achse ^ ma).volume(), 3), '| Hebel/Kopf', round((HE ^ hd).volume(), 3), '| Hülse', round((HU ^ (hd + HE)).volume(), 3), '| Körper/Matte', round((k ^ ma).volume(), 3))
    for g in (0, 6, -6):
        print(f'Gier {g:+d}°:', ' '.join(f'{n:+d}°:{(dreh(bew, n, g) ^ (k + ma)).volume():.2f}' for n in range(-16, 17, 4)))
    for w, n in (('koerper', 0), ('koerper', 4), ('matte', 0)):
        q = dreh(bew, n) ^ (k if w == 'koerper' else ma)
        if q.volume() > .05: print(w, n, np.round(q.bounding_box(), 1))
    q = k ^ ma; print('K/M', np.round(q.bounding_box(), 1) if q.volume() > .01 else 'frei')
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=HE)), ('huelse', dict(schwarz=HU)), ('matte', MA)):
        print(nm); ausgeben(t, a.ziel, nm, mitte=None if True else 0)
    # Drucklage: Hebel flach (Tasche oben), Halsstück aufrecht (Halsband-Seite unten), Kopf auf der flachen Kehle
    fl = lambda m: m.rotate([90, 0, 0]); w = np.degrees(np.arctan2(d[0], d[2])); st = lambda m: m.rotate([0, -w, 0])
    print('Drucklage')
    for nm, t in (('koerper', KO), ('kopf', HD), ('hebel', dict(schwarz=fl(HE))), ('huelse', dict(schwarz=st(HU))), ('matte', MA)): ausgeben(t, a.ziel + '/druck', nm)
