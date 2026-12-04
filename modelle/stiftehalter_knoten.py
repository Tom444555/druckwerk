#!/usr/bin/env python3
"""Stiftehalter „Endlosknoten“ – eigener Entwurf (04.12.2026), gerechnet, nicht gedruckt.

Idee: Ein Stift zieht eine Linie – der Becher IST eine Linie. Ein einziger endloser Strang ist als
Türkischer Bund (ZUEGE × BUCHTEN, teilerfremd → genau ein Strang) um einen leicht taillierten Becher
geflochten: echtes Drüber/Drunter als Relief, die Umkehr-Buchten des Strangs bilden oben den gewellten
Kronenrand (Stifte legen sich in die Täler), innen ein glattes Futter in der zweiten Farbe.
Baustein: das Flechtband aus `keltenzopf.py` (LED-Leiste), hier rundum geschlossen und plastisch.

Aufbau als Radiusfeld r(θ, z) auf einem regelmäßigen Raster (stehend gedruckt, ohne Stützen: Regel unten
füllt nur echte Überhänge). Zwei Körper: Futter (Wand + Boden + Grund) und Strang (alles über dem Grund).

  python3 modelle/stiftehalter_knoten.py --ziel /tmp/sh [--bild /tmp/sh/v.png] [--raster 0.22]
  mit Namen (Fußring schreibt ihn in einem Zug, bisher nur „Hannah“ gesetzt): … --name Hannah --hoehe 102
"""
import argparse, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import minimum_filter1d, gaussian_filter1d
import trimesh, manifold3d as mf

P0 = dict(hoehe=96.0, r0=40.0, rt=36.5, zt=42.0,        # Becher: Höhe, Fußradius, Taillenradius, Taillenhöhe (Grundfläche außen)
          zuege=7, buchten=10, breite=11.0, kordeln=3,   # Türkischer Bund 7 × 10 (aus vier gerechneten Varianten gewählt), Band aus drei Kordeln
          bogen=7.0, relief=2.2, unten=0.25, tauchen=2.5, fuge=0.5,   # Buchten-Radius, Reliefhöhe, Höhe beim Drunter (Anteil), Schärfe des Abtauchens, Fuge neben dem oberen Strang
          fuss=0.3, saum=0.9,                            # Abstand Strang–Sockel, Futter-Saum über den Buchten
          sockel_h=1.2, sockel_r=1.8, sockel_t=1.8,      # Sockelwulst am Fuß (gehört zum Futter): gerade Höhe, Rundung darüber, Ausladung
          wand=2.0, boden=2.4, wurzel=0.5, haut=0.15, kern=0.65,   # Futterwand, Boden, Strangkern greift so tief ins Futter, Grenze Strang/Futter über dem Grund, Mindeststärke des Strangs (druckbar)
          winkel=50.0,                                   # zulässiger Überhang
          name='', s_xh=7.0, s_asc=1.6, s_breite=1.9, s_relief=1.3, s_z=3.2, s_winkel=270.0, s_neigung=0.18)
          # Name (bisher nur „Hannah“ gesetzt): Mittelhöhe der Kleinbuchstaben, Oberlänge (× Mittelhöhe), Kordelbreite, Relief, Grundlinie über dem Bett, Lage (270° = vorn, −Y), Neigung


def radius(z, p):
    c = p['zt'] / math.sqrt((p['r0'] / p['rt']) ** 2 - 1)
    return p['rt'] * np.sqrt(1 + ((np.asarray(z, float) - p['zt']) / c) ** 2)


def strang(p, ds=0.06):
    """Mittellinie des einen Strangs in der Abwicklung (u = rref·θ, z): gerundete Dreieckswelle, ZUEGE Umläufe."""
    L, B = p['zuege'], p['buchten']
    assert math.gcd(L, B) == 1, 'Züge und Buchten müssen teilerfremd sein (sonst mehrere Stränge)'
    rref = float(radius(p['hoehe'] / 2, p)); U = 2 * math.pi * rref; P = U * L / B; hp = P / 2
    w, rho = p['breite'], p['bogen']
    zmin = p['sockel_h'] + p['sockel_r'] + w / 2 + p['fuss']
    if p['name']:                                         # Schriftband am Fuß: der Knoten beginnt über den Oberlängen
        zmin = p['s_z'] + p['s_asc'] * p['s_xh'] + p['s_breite'] / 2 + 0.9 + w / 2
    zmax = p['hoehe'] - p['saum'] - w / 2
    Ar, zm = (zmax - zmin) / 2, (zmax + zmin) / 2
    A = Ar
    for _ in range(40):                                   # Spitze der ungerundeten Welle so, dass die gerundete genau zmax erreicht
        al = math.atan(4 * A / P); A = Ar + rho * (1 / math.cos(al) - 1)
    m = 4 * A / P; al = math.atan(m)
    s = np.arange(0, L * U, ds)
    k = np.floor(s / hp).astype(int); f = s - k * hp
    steigt = k % 2 == 0
    z = np.where(steigt, zm - A + m * f, zm + A - m * f); dz = np.where(steigt, m, -m)
    n = np.round(s / hp).astype(int); e = s - n * hp      # nächste Ecke n (gerade = unten, ungerade = oben)
    rund = np.abs(e) < rho * math.sin(al)
    wz = np.sqrt(np.clip(rho * rho - e * e, 1e-9, None))
    oben = n % 2 == 1
    z = np.where(rund, np.where(oben, zm + A - rho / math.cos(al) + wz, zm - A + rho / math.cos(al) - wz), z)
    dz = np.where(rund, np.where(oben, -e / wz, e / wz), dz)
    t = np.c_[np.ones_like(dz), dz]; t /= np.linalg.norm(t, axis=1)[:, None]
    # Höhenlage entlang des Strangs: +1 = oben drüber, −1 = unten durch; Kreuzungen bei xi = 1 … L−1 je Halbwelle
    xi = f / hp * L
    sig = np.where(steigt, 1.0, (-1.0) ** (L + 1)); sig_v = np.where(steigt, (-1.0) ** (L + 1), 1.0)
    lev = sig * np.cos(np.pi * (xi - 1))
    lev = np.where(xi > L - 1, sig * (-1.0) ** L * np.cos(np.pi * (xi - (L - 1)) / 2), lev)
    lev = np.where(xi < 1, sig_v * (-1.0) ** L * np.cos(np.pi * (xi + 1) / 2), lev)
    return dict(u=s % U, z=z, t=t, lev=lev, typ=(~steigt).astype(int), s=s, U=U, P=P, rref=rref, ds=ds, alpha=math.degrees(al))


def _cr(P, n=16):
    """Glatte Kurve durch die Punkte (zentripetaler Catmull-Rom-Spline)."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        t0 = 0.0; t1 = t0 + np.linalg.norm(p1 - p0) ** 0.5; t2 = t1 + np.linalg.norm(p2 - p1) ** 0.5; t3 = t2 + np.linalg.norm(p3 - p2) ** 0.5
        t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    return np.vstack(out + [P[-1:]])


def zuege_hannah(asc):
    """„Hannah“ als EIN durchgehender Zug (eigene Schreibschrift, Mittelhöhe = 1, Grundlinie y = 0): die Linie kommt links vom
    Fußring, schreibt den Namen und läuft rechts wieder in den Ring. Liste von Linienzügen; Rücken und Wiederholungen decken sich."""
    def bogen(x):                                          # n-Bogen ab Stamm x, Breite 0,68, bis zum rechten Stammfuß
        return [(x, 0.42), (x + 0.05, 0.76), (x + 0.23, 0.985), (x + 0.45, 0.95), (x + 0.64, 0.72), (x + 0.68, 0.45), (x + 0.68, 0.28)]
    def hoch(x, xn, y=1.0):                                # vom Stammfuß x unten herum und schräg hinauf zum nächsten Stamm xn
        return [(x + 0.04, 0.10), (x + 0.17, 0.0), (x + 0.37, 0.07), (x + 0.57, 0.40), (xn - 0.05, y - 0.15), (xn, y)]
    def flach(x, xn):                                      # vom Stammfuß x auf die Grundlinie und flach bis xn
        return [(x + 0.035, 0.11), (x + 0.14, 0.015), (x + 0.35, 0.0), (xn, 0.0)]
    def oval(cx):
        t = np.linspace(0, 2 * np.pi, 49); return np.c_[cx + 0.39 * np.cos(t), 0.5 + 0.5 * np.sin(t)]
    z = [_cr([(-2.2, 0), (-0.40, 0.0), (-0.15, 0.035), (-0.03, 0.16), (0.0, 0.40), (0.0, 0.7)]), np.array([(0.0, 0.7), (0.0, asc)]),      # Ring → linker H-Stamm
         _cr([(0.0, 0.96), (0.28, 1.02), (0.57, 0.92), (0.85, 0.98)]),                                                                      # H-Querstrich
         np.array([(0.85, asc), (0.85, 0.6)]), _cr([(0.85, 0.6), (0.85, 0.28)] + flach(0.85, 1.78)),                                        # rechter H-Stamm → a
         oval(1.78), _cr([(2.17, 1.0), (2.17, 0.6), (2.17, 0.28)] + hoch(2.17, 2.97)),                                                      # a → n
         np.array([(2.97, 1.0), (2.97, 0.0)]), _cr(bogen(2.97) + hoch(3.65, 4.45)),                                                         # n → n
         np.array([(4.45, 1.0), (4.45, 0.0)]), _cr(bogen(4.45) + flach(5.13, 6.06)),                                                        # n → a
         oval(6.06), _cr([(6.45, 1.0), (6.45, 0.6), (6.45, 0.28)] + hoch(6.45, 7.23)),                                                      # a → h
         np.array([(7.23, asc), (7.23, 0.0)]), _cr(bogen(7.23) + flach(7.91, 9.4))]                                                         # h → Ring
    return z, (-2.2, 9.4), 4.17


def schrift(p, U, k):
    """Abtastpunkte (u, z) der Namenskordel samt Fußring; k staucht u so, dass die Buchstaben am Fuß in echter Größe stehen."""
    assert p['name'] == 'Hannah', 'bisher ist nur „Hannah“ als Schriftzug gesetzt'
    zg, (xa, xe), xm = zuege_hannah(p['s_asc']); xh, sn = p['s_xh'], p['s_neigung']; uc = U * p['s_winkel'] / 360
    def ab(P_):
        P_ = np.asarray(P_, float); return np.c_[uc + (P_[:, 0] + sn * P_[:, 1] - xm - sn * 0.5) * xh * k, p['s_z'] + P_[:, 1] * xh]
    teile = [ab(z_) for z_ in zg]
    ua, ue = ab([(xa, 0)])[0, 0], ab([(xe, 0)])[0, 0]
    teile.append(np.c_[np.linspace(ue, ua + U, 400), np.full(400, p['s_z'])])            # Fußring außen herum
    out = []
    for t_ in teile:                                                                     # dicht nachtasten (0,05 mm)
        d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t_, axis=0), axis=1))]; n_ = max(2, int(d_[-1] / 0.05))
        s_ = np.linspace(0, d_[-1], n_); out.append(np.c_[np.interp(s_, d_, t_[:, 0]), np.interp(s_, d_, t_[:, 1])])
    q = np.vstack(out); q[:, 0] %= U
    return q, teile


def profil(q, w, n):
    """Querschnitt des Bandes (q = Abstand quer zur Mittellinie, mit Vorzeichen): n Kordeln nebeneinander."""
    pc = w / (n + 0.25); rc = pc / 2 * 1.25
    val = np.zeros_like(q)
    for ci in (np.arange(n) - (n - 1) / 2) * pc:
        x = (q - ci) / rc
        val = np.maximum(val, np.sqrt(np.clip(1 - x * x, 0, None)))
    return val


def feld(p, raster):
    S = strang(p); U, w = S['U'], p['breite']
    nth = int(round(U / raster)); th = np.arange(nth) * 2 * math.pi / nth; u = th * S['rref']
    z = np.arange(0, p['hoehe'] + 1.0 + 1e-6, raster); nz = len(z)
    UU, ZZ = np.meshgrid(u, z, indexing='ij'); pts = np.c_[UU.ravel(), ZZ.ravel()]
    erg = []
    for typ in (0, 1):
        sel = np.where(S['typ'] == typ)[0]
        q = np.c_[S['u'][sel], S['z'][sel]]
        q3 = np.vstack([q + [kk * U, 0] for kk in (-1, 0, 1)])
        d, idx = cKDTree(q3).query(pts, distance_upper_bound=w / 2 + p['fuge'] + 1.5)
        ok = np.isfinite(d); ii = sel[np.where(ok, idx, 0) % len(sel)]
        v = pts - q3[np.where(ok, idx, 0)]
        tt = S['t'][ii]
        laengs = v[:, 0] * tt[:, 0] + v[:, 1] * tt[:, 1]; quer = tt[:, 0] * v[:, 1] - tt[:, 1] * v[:, 0]
        ok &= np.abs(laengs) < 0.25
        erg.append(dict(ok=ok, q=np.where(ok, quer, 1e3), lev=S['lev'][ii], s=S['s'][ii]))
    a, b = erg
    LU = p['zuege'] * U; dsz = np.abs(a['s'] - b['s']); dsz = np.minimum(dsz, LU - dsz)
    echt = a['ok'] & b['ok'] & (dsz > S['P'] / 4)          # echte Kreuzung (nicht derselbe Strang an der Bucht)
    hs = []
    for me, an in ((a, b), (b, a)):
        lv = np.tanh(p['tauchen'] * me['lev']) / math.tanh(p['tauchen'])                 # oben lange oben, vor der Kreuzung zügig abtauchen
        h = p['relief'] * (p['unten'] + (1 - p['unten']) * (lv + 1) / 2) * profil(me['q'], w, p['kordeln'])
        weg = echt & (np.abs(an['q']) < w / 2 + p['fuge']) & (an['lev'] > me['lev'])
        hs.append(np.where(me['ok'] & ~weg, h, 0.0))
    h = np.maximum(*hs).reshape(nth, nz)
    if p['name']:                                          # Namenskordel + Fußring (gleiche Farbe wie der Strang)
        qs, _ = schrift(p, U, S['rref'] / float(radius(p['s_z'] + p['s_xh'], p)))
        d_, _ = cKDTree(np.vstack([qs + [kk * U, 0] for kk in (-1, 0, 1)])).query(pts, distance_upper_bound=p['s_breite'])
        h = np.maximum(h, (p['s_relief'] * np.sqrt(np.clip(1 - (np.where(np.isfinite(d_), d_, 1e3) / (p['s_breite'] / 2)) ** 2, 0, None))).reshape(nth, nz))
    dmin = np.minimum(np.abs(a['q']), np.abs(b['q'])).reshape(nth, nz)
    # Kronenrand: obere Hüllkurve des Strangs + Saum, Täler leicht gerundet
    band = dmin <= w / 2 + p['saum']
    roh = np.array([z[np.where(band[i])[0].max()] if band[i].any() else 0 for i in range(nth)])
    ztop = np.maximum(roh, gaussian_filter1d(roh, 1.0 / raster, mode='wrap'))
    x_ = np.clip((z - p['sockel_h']) / p['sockel_r'], 0, 1)
    Rz = radius(z, p) + (0 if p['name'] else p['sockel_t']) * np.sqrt(1 - x_ * x_); r = Rz[None, :] + h   # Grund = Becher + Sockelwulst (mit Namen: Fußring statt Wulst)
    sch = math.tan(math.radians(p['winkel'])) * raster; kk = max(1, int(round(sch / (U / nth))))
    for j in range(nz - 2, -1, -1):                        # stützfrei: jede Schicht trägt die nächste (seitlich und radial um sch versetzt)
        r[:, j] = np.maximum(r[:, j], minimum_filter1d(r[:, j + 1], 2 * kk + 1, mode='wrap') - sch)
    r -= np.clip(0.6 - z, 0, None)[None, :]               # kleine Fase am Fuß
    return dict(th=th, z=z, r=r, h=r - Rz[None, :], Rz=Rz, ztop=ztop, S=S)


def _mani(v, f):
    m = mf.Manifold(mf.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
    assert m.status() == mf.Error.NoError and m.volume() > 0, m.status()
    return m


def _waende(nth, nz, o=0):
    i = np.arange(nth)[:, None]; j = np.arange(nz - 1)[None, :]; i2 = (i + 1) % nth
    A, B_, C, D = o + i * nz + j, o + i2 * nz + j, o + i2 * nz + j + 1, o + i * nz + j + 1
    return np.vstack([np.c_[A.ravel(), B_.ravel(), C.ravel()], np.c_[A.ravel(), C.ravel(), D.ravel()]])


def koerper(F, p):
    th, z, r = F['th'], F['z'], F['r']; nth, nz = r.shape
    c, s = np.cos(th)[:, None], np.sin(th)[:, None]; i = np.arange(nth); i2 = (i + 1) % nth
    def gitter(rr, zz):
        return np.c_[(rr * c).ravel(), (rr * s).ravel(), np.broadcast_to(zz[None, :], rr.shape).ravel()]
    # --- ganzer Becher (bis über den Rand, Rand schneidet der Kronen-Schneider) ---
    nzi = 48; zi = np.linspace(p['boden'], z[-1], nzi); ri = np.broadcast_to((radius(zi, p) - p['wand'])[None, :], (nth, nzi))
    va, vi = gitter(r, z), gitter(ri, zi); oi = len(va); cb, ci = oi + len(vi), oi + len(vi) + 1
    v = np.vstack([va, vi, [[0, 0, 0], [0, 0, p['boden']]]])
    f = [_waende(nth, nz), _waende(nth, nzi, oi)[:, ::-1],
         np.c_[np.full(nth, cb), i2 * nz, i * nz],                                              # Boden außen
         np.c_[np.full(nth, ci), oi + i * nzi, oi + i2 * nzi],                                  # Boden innen
         np.c_[i * nz + nz - 1, i2 * nz + nz - 1, oi + i2 * nzi + nzi - 1],                     # Deckring
         np.c_[i * nz + nz - 1, oi + i2 * nzi + nzi - 1, oi + i * nzi + nzi - 1]]
    voll = _mani(v, np.vstack(f))
    # --- Futter-Hülle: Grund + Haut, unter dem Strangkern um die Wurzel tiefer; oben und unten 1 mm länger ---
    # (Raster um eine halbe Zelle gegen den Becher versetzt: liegen beide Netze auf denselben Linien, entstehen beim Schneiden tausende Null-Dreiecke)
    hh = F['h']; t_ = np.clip((hh - 0.9) / 0.5, 0, 1); rl = F['Rz'][None, :] + p['haut'] - p['wurzel'] * t_ * t_ * (3 - 2 * t_)
    rl = np.where(hh > p['haut'], np.minimum(rl, r - p['kern']), rl)                       # flache Strangstellen als Einlage: nie dünner als 'kern'
    rl = 0.5 * (rl + np.roll(rl, -1, axis=0)); rl = 0.59 * rl + 0.41 * np.concatenate([rl[:, 1:], rl[:, -1:]], axis=1)
    dz_ = z[1] - z[0]; zh = z + 0.41 * dz_; ch, sh = np.cos(th + 0.5 * (th[1] - th[0]))[:, None], np.sin(th + 0.5 * (th[1] - th[0]))[:, None]
    rl2 = np.concatenate([rl[:, :1], rl, rl[:, -1:]], axis=1); z2 = np.concatenate([[-1.0], zh, [zh[-1] + 1.0]]); n2 = nz + 2
    vl = np.vstack([np.c_[(rl2 * ch).ravel(), (rl2 * sh).ravel(), np.broadcast_to(z2[None, :], rl2.shape).ravel()], [[0, 0, -1.0], [0, 0, z2[-1]]]]); cu, co = nth * n2, nth * n2 + 1
    fl = [_waende(nth, n2), np.c_[np.full(nth, cu), i2 * n2, i * n2], np.c_[np.full(nth, co), i * n2 + n2 - 1, i2 * n2 + n2 - 1]]
    huelle = _mani(vl, np.vstack(fl))
    # --- Kronen-Schneider: alles über ztop(θ) ---
    ra, rb, zo = 3.0, 90.0, z[-1] + 5; zt = 0.69 * F['ztop'] + 0.31 * np.roll(F['ztop'], -1); cs_, sn = np.cos(th + 0.31 * (th[1] - th[0])), np.sin(th + 0.31 * (th[1] - th[0]))
    vc = np.vstack([np.c_[ra * cs_, ra * sn, zt], np.c_[rb * cs_, rb * sn, zt], np.c_[ra * cs_, ra * sn, np.full(nth, zo)], np.c_[rb * cs_, rb * sn, np.full(nth, zo)]])
    a_, b_, c_, d_ = i, nth + i, 2 * nth + i, 3 * nth + i; a2, b2, c2, d2 = i2, nth + i2, 2 * nth + i2, 3 * nth + i2
    fc = [np.c_[a_, a2, b2], np.c_[a_, b2, b_], np.c_[c_, d_, d2], np.c_[c_, d2, c2], np.c_[b_, b2, d2], np.c_[b_, d2, d_], np.c_[a_, c2, a2], np.c_[a_, c_, c2]]
    schneider = _mani(vc, np.vstack(fc))
    futter = (voll ^ huelle) - schneider
    strang_k = (voll - huelle) - schneider
    strang_k = mf.Manifold.batch_boolean([k for k in strang_k.decompose() if k.volume() > 0.3], mf.OpType.Add)
    return futter, strang_k


def tri(m, tol=0.02):
    g = m.simplify(tol).to_mesh()                                                          # Nadel-Dreiecke bleiben drin: das Netz ist so geschlossen
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)   # (pruefen.py meldet sie nach dem STL-Export als „nicht wasserdicht (0 offene Kanten)“)


def bild(tafeln, pfad, groesse=(1700, 1000)):
    """tafeln: Liste aus dict(fu, st, text, kamera=(ort, ziel), stifte=bool)"""
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=groesse, shape=(1, len(tafeln)), border=False, lighting='none')
    for n_, t in enumerate(tafeln):
        pl.subplot(0, n_); pl.set_background('#dddbd6', top='#f7f7f4')
        for pos, staerke in (((300, -350, 420), 0.85), ((-380, -120, 160), 0.3), ((120, 380, 260), 0.25)):
            pl.add_light(pv.Light(position=pos, focal_point=(0, 0, 45), intensity=staerke, light_type='scene light'))
        pl.add_mesh(pv.wrap(t['fu']), color='#7a1626', smooth_shading=False, ambient=0.2, diffuse=0.8, specular=0.2, specular_power=18)
        pl.add_mesh(pv.wrap(t['st']), color='#262629', smooth_shading=False, ambient=0.2, diffuse=0.9, specular=0.6, specular_power=20)
        if t.get('stifte'):
            for (x, y, nx, ny, farbe) in ((8, 6, 0.22, 0.13, '#b8922a'), (-10, 8, -0.25, 0.12, '#2d5fa8')):
                d = np.array([nx, ny, 1.0]); d /= np.linalg.norm(d)
                pl.add_mesh(pv.Cylinder(center=np.array([x, y, 3.0]) + d * 70, direction=d, radius=3.4, height=140, resolution=6), color=farbe, smooth_shading=False, ambient=0.3)
        pl.camera.position, pl.camera.focal_point = t['kamera']; pl.camera.up = (0, 0, 1); pl.camera.view_angle = 24
        if t.get('text'): pl.add_text(t['text'], font_size=11, color='#333333')
    pl.screenshot(pfad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ziel', required=True); ap.add_argument('--bild'); ap.add_argument('--raster', type=float, default=0.22)
    for k_, v_ in P0.items():
        ap.add_argument('--' + k_, type=type(v_), default=v_)
    a = ap.parse_args(); p = {k_: getattr(a, k_) for k_ in P0}
    ziel = Path(a.ziel); ziel.mkdir(parents=True, exist_ok=True)
    F = feld(p, a.raster); S = F['S']
    print(f"Türkischer Bund {p['zuege']} × {p['buchten']}: ein Strang, {p['buchten'] * (p['zuege'] - 1)} Kreuzungen, Strangwinkel {S['alpha']:.1f}°, "
          f"Stranglänge {p['zuege'] * S['U'] / math.cos(math.radians(S['alpha'])) / 1000:.2f} m")
    futter, st = koerper(F, p)
    tf, ts = tri(futter), tri(st)
    if a.bild and p['name']:                                                            # Name steht vorn (−Y)
        bild([dict(fu=tf, st=ts, text='Stiftehalter „Endlosknoten“ mit Namen', kamera=((120, -300, 232), (0, 0, 55)), stifte=True),
              dict(fu=tf, st=ts, text='Fuß von vorn: die Kordel schreibt den Namen', kamera=((0, -232, 34), (0, -39, 17)))], a.bild)
    elif a.bild:
        bild([dict(fu=tf, st=ts, text='Stiftehalter „Endlosknoten“', kamera=((200, -232, 240), (0, 0, 52)), stifte=True),
              dict(fu=tf, st=ts, text='von der Seite', kamera=((330, -70, 62), (0, 0, 47)))], a.bild)
    for t_ in (tf, ts): t_.apply_translation((128, 128, 0))                               # Bett-Koordinaten (für druck.py --zusammen)
    tf.export(ziel / 'stiftehalter_futter.stl'); ts.export(ziel / 'stiftehalter_strang.stl')
    alle = trimesh.util.concatenate([tf, ts])
    print(f"Maße {alle.extents.round(1)} mm · Futter {futter.volume() / 1000:.1f} cm³ ({len(tf.faces)} Dreiecke) · Strang {st.volume() / 1000:.1f} cm³ "
          f"({len(ts.faces)} Dreiecke, {len(st.decompose())} Stücke) · Schnitt {(futter ^ st).volume():.3f} mm³ · Rand {F['ztop'].min():.1f}–{F['ztop'].max():.1f} mm")


if __name__ == '__main__':
    main()
