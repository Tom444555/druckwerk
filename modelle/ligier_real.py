"""Ligier JS50 (Bauart ab 2025) als Anhänger/Miniatur – gerundete Karosserie aus Querschnitten (Loft), echte Radhäuser,
Felgen mit 5 gedrehten Doppelspeichen wie an Toms Auto. Eigene Form nach Toms Fotos und Renders, ohne Marken-Logo.
Farben: bordeaux Karosserie · schwarz Dach/Glas, Radläufe, Schweller, Grill, Reifen, Öse · grau Felgen, Chrom · weiß Scheinwerfer.
Gedruckt aufrecht auf den Reifen + schwarzem Unterboden (stützfrei). Für die 0,25er-Düse (Striche ≥ 0,35 mm).
python3 modelle/ligier_real.py --ziel <ordner> [--laenge 50] [--bild x.png]"""
import argparse, json, numpy as np, manifold3d as mf, trimesh
from pathlib import Path
from shapely.geometry import Polygon, LineString

D = json.load(open(Path(__file__).with_name("ligier_daten.json")))
L, B = 50.0, 25.0
RAD = [tuple(r) for r in D["rad"]]; RR = RAD[0][1]          # Reifenradius 4,86
UM = Polygon(D["umriss"]).buffer(0)
G = np.array(D["guertel"])
ZB = 2.1          # Karosserie-Unterkante (Bodenfreiheit)
GZ = 7.4          # Oberkante schwarze Schwellerverkleidung
def ztop(x):
    s = UM.intersection(LineString([(x, -5), (x, 40)])); return s.bounds[3]
def belt(x):      # Fensterunterkante: gerade, leicht steigend (wie an Toms Auto)
    return float(np.interp(x, [12.5, 47.5], [16.9, 17.9]))
def halbbreite(x):   # Grundriss mit runden Ecken (vorn r 6, hinten r 3,5)
    rf, rh = 6.0, 3.5
    if x < rf: return B/2 - rf + np.sqrt(max(rf**2 - (rf - x)**2, 0))
    if x > L - rh: return B/2 - rh + np.sqrt(max(rh**2 - (x - (L - rh))**2, 0))
    return B/2

def querschnitt(x):
    hw = halbbreite(x); zt = ztop(min(max(x, 0.05), L - 0.05)); zb = ZB + (0.8 if x < 1.5 or x > L - 1.5 else 0)
    zs = min(belt(x), zt - 0.8)
    pts = []
    # Seite unten → Schulter (leicht bauchig, oben 0,4 eingezogen)
    for z, dy in ((zb, -0.9), (zb + 0.5, -0.3), (zb + 1.3, 0), ((zb + zs) / 2, 0), (zs - 0.6, -0.2), (zs, -0.45)):
        pts.append((hw + dy, z))
    if zt - zs > 1.5:      # Glashaus: verjüngt sich zum Dach (Tumblehome), Dachkante rund
        hr = hw * 0.80
        for t in np.linspace(0, 1, 6)[1:]:
            pts.append((hw - 0.45 - (hw - 0.45 - hr) * t, zs + (zt - 2.2 - zs) * t))
        for a in np.linspace(0, np.pi / 2, 7)[1:]:
            pts.append((hr - 2.2 + 2.2 * np.cos(a), zt - 2.2 + 2.2 * np.sin(a)))
    else:                  # Motorhaube: runde Schulter
        r = min(2.4, (zt - zb) / 2.2)
        for a in np.linspace(0, np.pi / 2, 7)[1:]:
            pts.append((hw - 0.45 - r + r * np.cos(a), zt - r + r * np.sin(a)))
    rechts = [(max(y, 0.3), z) for y, z in pts]
    poly = [(y, z) for y, z in rechts] + [(-y, z) for y, z in reversed(rechts)]
    return np.array(poly)

def schnitt_mf(x):
    p = querschnitt(x); verts = []
    for y, z in p: verts.append((x, B/2 + y, z))
    return np.array(verts)

def karosserie(dx=0.5):
    xs = np.concatenate([[0.15], np.arange(0.5, L - 0.4, dx), [L - 0.15]])
    teile = []
    for a, b in zip(xs[:-1], xs[1:]):
        pa, pb = schnitt_mf(a), schnitt_mf(b)
        teile.append(mf.Manifold.hull_points(np.vstack([pa, pb]).astype(np.float32)))
    return mf.Manifold.batch_boolean(teile, mf.OpType.Add)

def haube():   # erhabenes Hauben-Plateau mit Stufe (Toms Foto)
    teile = []
    xs = np.arange(0.9, 12.6, 0.5)
    def sec(x):
        hp = halbbreite(x) * 0.66; zt = ztop(x); r = 0.45
        pts = [(hp, zt - 1.6), (hp, zt + 0.42 - r)] + [(hp - r + r*np.cos(a), zt + 0.42 - r + r*np.sin(a)) for a in np.linspace(0, np.pi/2, 5)[1:]]
        pts = pts + [(-y, z) for y, z in reversed(pts)]
        return np.array([(x, B/2 + y, z) for y, z in pts])
    for a_, b_ in zip(xs[:-1], xs[1:]):
        teile.append(mf.Manifold.hull_points(np.vstack([sec(a_), sec(b_)]).astype(np.float32)))
    return mf.Manifold.batch_boolean(teile, mf.OpType.Add)

def box(x0, x1, y0, y1, z0, z1): return mf.Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])
def zyl_y(x, z, r, y0, y1, n=96): return mf.Manifold.cylinder(y1-y0, r, r, n).rotate([-90, 0, 0]).translate([x, y0, z])
def seite(pts, b, y0):
    p = np.asarray(pts, float)
    if (np.roll(p[:,0],-1)-p[:,0]) @ (np.roll(p[:,1],-1)+p[:,1]) > 0: p = p[::-1]
    return mf.Manifold.extrude(mf.CrossSection([p]), b).rotate([90,0,0]).translate([0, y0+b, 0])

def rad(x, z, links=True):
    """Reifen (schwarz, runde Flanken) + Felge: schwarze Schüssel, 5 gedrehte graue Doppelspeichen, Felgenhorn + Nabe grau."""
    TB = 3.6; y0 = 0.25 if links else B - 0.25 - TB
    yo = y0 if links else y0 + TB            # Außenseite
    d = 1 if links else -1
    # Reifen mit runder Schulter
    reifen = mf.Manifold.batch_hull([zyl_y(x, z, RR - 0.55, y0, y0 + TB), zyl_y(x, z, RR, y0 + 0.5, y0 + TB - 0.5)])
    RF = 0.66 * RR
    tasche = zyl_y(x, z, RF, min(yo, yo + d*0.55), max(yo, yo + d*0.55))
    reifen = reifen - tasche
    schuessel = zyl_y(x, z, RF, min(yo + d*0.55, yo + d*0.9), max(yo + d*0.55, yo + d*0.9))   # schwarzer Felgengrund
    grau = mf.Manifold()
    horn = zyl_y(x, z, RF, min(yo+d*0.05, yo+d*0.55), max(yo+d*0.05, yo+d*0.55)) - zyl_y(x, z, RF - 0.36, min(yo, yo+d*0.7), max(yo, yo+d*0.7))
    grau = grau + horn
    nabe = zyl_y(x, z, 0.85, min(yo+d*0.1, yo+d*0.55), max(yo+d*0.1, yo+d*0.55))
    grau = grau + nabe
    # Felge wie auf den blauen Fotos: 5 geschwungene silberne Speichen, dazwischen schwarz (0,45 tiefer)
    yy0 = min(yo + d*0.1, yo + d*0.55)
    ri, ro = 0.5, RF - 0.3
    for k_ in range(5):
        c0 = np.radians(k_ * 72 + 90)
        rs = np.linspace(ri, ro, 14); sw = np.radians(48) * d
        mitte = c0 + sw * ((rs - ri) / (ro - ri)) ** 1.3
        brt = np.interp(rs, [ri, 1.2, ro * 0.75, ro], [0.75, 0.6, 0.85, 1.55])
        li_ = [(x + r*np.cos(w + bb/(2*r)), z + r*np.sin(w + bb/(2*r))) for r, w, bb in zip(rs, mitte, brt)]
        re_ = [(x + r*np.cos(w - bb/(2*r)), z + r*np.sin(w - bb/(2*r))) for r, w, bb in zip(rs, mitte, brt)]
        P = Polygon(li_ + re_[::-1]).buffer(0)
        grau = grau + seite(np.array(P.exterior.coords[:-1]), 0.45, yy0)
    loch = zyl_y(x, z, RF - 0.3, min(yo, yo + d*0.55), max(yo, yo + d*0.55))
    reifen = reifen - loch
    grau = grau ^ zyl_y(x, z, RF, -2, B + 2)
    sattel = mf.Manifold()
    sec = Polygon([(x + r*np.cos(np.radians(w)), z + r*np.sin(np.radians(w))) for r, w in [(1.2, 105), (1.2, 165)] + [(RF - 0.45, w_) for w_ in np.linspace(170, 100, 6)]])
    yb0 = min(yo + d*0.6, yo + d*0.8)
    sattel = seite(np.array(sec.exterior.coords[:-1]), 0.2, yb0)
    return reifen + schuessel - sattel, grau, sattel

def bauen(det=True):
    k = karosserie() + haube()
    # Radhäuser ausschneiden (nur seitlich), Radlauf-Verbreiterungen schwarz
    schwarz = mf.Manifold(); grau = mf.Manifold(); weiss = mf.Manifold()
    for x, z in RAD:
        for y0, y1 in ((-2, 4.6), (B - 4.6, B + 2)):
            k = k - zyl_y(x, z, RR + 0.7, y0, y1)
    # schwarzer Unterboden bis aufs Bett (zwischen den Rädern eingerückt → Räder stehen frei)
    h_ = ZB + 0.6
    boden = mf.Manifold.hull(box(RAD[0][0] - 1.0, RAD[1][0] + 1.0, 4.3, B - 4.3, 0, 0.05) + box(RAD[0][0] - 1.0 - h_, RAD[1][0] + 1.0 + h_, 4.3, B - 4.3, h_ - 0.05, h_))
    k = k + boden
    flare = mf.Manifold()
    for x, z in RAD:
        for y0, y1, sy in ((-0.45, 3.2, 1), (B - 3.2, B + 0.45, -1)):
            ring = zyl_y(x, z, RR + 1.75, y0, y1) - zyl_y(x, z, RR + 0.7, y0 - 1, y1 + 1)
            flare = flare + (ring - box(x - 9, x + 9, -3, B + 3, -5, z - 0.2))
    k = k + flare
    # Gürtellinie → alles darüber schwarz (Dach, Scheiben, Säulen wie an Toms Auto)
    g = G; zl = np.array([belt(x) for x in g[:, 0]]); zl = np.where((g[:, 2] - zl < 0.6) | (g[:, 0] < 12.5), g[:, 2] + 2, zl)
    poly = [(x, zz) for x, zz in zip(g[:, 0], zl)] + [(g[-1,0]+3, zl[-1]), (g[-1,0]+3, 45), (g[0,0]-3, 45), (g[0,0]-3, zl[0])]
    glas = seite(poly, B + 6, -3)
    # schwarze Verkleidung unten: Schweller zwischen den Rädern + Stoßfänger-Unterkante vorn/hinten
    unten = box(-3, L + 3, -3, B + 3, -1, ZB + 0.6) + box(RAD[0][0] + RR, RAD[1][0] - RR, -3, B + 3, -1, GZ)
    unten = unten + box(-3, 2.2, -3, B + 3, -1, 3.4) + box(L - 2.4, L + 3, -3, B + 3, -1, 4.6)
    innen = mf.Manifold()   # Radhaus innen schwarz (sonst sieht man über dem Reifen Rot)
    for x, z in RAD:
        innen = innen + zyl_y(x, z, RR + 1.4, -2, 5.2) + zyl_y(x, z, RR + 1.4, B - 5.2, B + 2)
    schwarz = (k ^ (glas + unten + innen)) + flare
    # Grill vorn (unten mittig, Trapez) + Lufteinlässe
    schwarz = schwarz + (k ^ box(-1, 1.5, 4.6, B - 4.6, 3.0, 8.6))
    # Rückleuchten (schwarz eingefasst, weißer Streifen)
    for y0, y1 in ((-1, 3.4), (B - 3.4, B + 1)):
        schwarz = schwarz + (k ^ box(L - 1.6, L + 1, y0, y1, 11.0, 16.6))
        weiss = weiss + (k ^ box(L - 1.6, L + 1, y0, y1, 13.2, 13.7))
    # Front wie Toms Auto: schwarzer Grillstreifen unter der Haubenkante, gepfeilte Scheinwerfer um die Ecke bis über das Vorderrad
    schwarz = schwarz + (k ^ box(-1, 1.4, 6.0, B - 6.0, 9.9, 11.5))
    sw = [(-1, 9.3), (3.0, 9.6), (7.2, 11.0), (8.6, 11.9), (8.2, 12.4), (5.0, 12.4), (-1, 12.1)]
    for d, y0 in ((1, -3), (-1, B - 7.0)):
        geh = seite(sw, 10.0, y0)
        schwarz = schwarz + (k ^ geh)
        drl = seite([(-1, 9.3), (3.0, 9.6), (7.2, 11.0), (8.6, 11.9), (8.3, 12.05), (7.0, 11.5), (3.0, 10.1), (-1, 9.8)], 10.0, y0)
        weiss = weiss + (k ^ drl)
        # Projektor-Linse (grau) an der Ecke, Achse unter 45°
        yl = 1.9 if d == 1 else B - 1.9
        grau = grau + (k ^ mf.Manifold.cylinder(6, 0.72, 0.72, 48).rotate([0, 90, 0]).rotate([0, 0, 45 if d == 1 else -45]).translate([2.0 - 3, yl - d*3, 11.2]))
    # Nebelscheinwerfer: schwarze Taschen mit grauer Linse links/rechts vom Grill
    for yc in (2.8, B - 2.8):
        schwarz = schwarz + (k ^ box(-1, 1.6, yc - 1.4, yc + 1.4, 3.4, 5.9))
        grau = grau + (k ^ mf.Manifold.cylinder(3, 0.62, 0.62, 48).rotate([0, 90, 0]).translate([-1.5, yc, 4.65]))
    # Grill mit Chromrahmen, Wabenmuster und Kennzeichen oben drauf
    gy0, gy1, gz0, gz1 = 4.9, B - 4.9, 3.0, 8.6
    rahmen = (box(-1, 1.6, gy0 - 0.38, gy0, gz0 - 0.38, gz1) + box(-1, 1.6, gy1, gy1 + 0.38, gz0 - 0.38, gz1)
              + box(-1, 1.6, gy0 - 0.38, gy1 + 0.38, gz0 - 0.38, gz0))
    grau = grau + (k ^ rahmen)
    waben = []
    for j, zz in enumerate(np.arange(gz0 + 0.55, 6.6, 0.8)):
        for yy in np.arange(gy0 + 0.7 + (0.6 if j % 2 else 0), gy1 - 0.5, 1.2):
            waben.append(mf.Manifold.extrude(mf.CrossSection([np.array([[0, -0.42], [0.62, 0], [0, 0.42], [-0.62, 0]])]), 2)
                         .rotate([0, 90, 0]).translate([-1.6, yy, zz]))
    k = k - (mf.Manifold.batch_boolean(waben, mf.OpType.Add) ^ box(-2, 0.75, gy0, gy1, gz0, 6.7))
    weiss = weiss + (k ^ box(-1, 1.6, 8.3, B - 8.3, 6.9, 8.5))
    # Türschutzleiste (silbern, 0,25 erhaben) wie auf den Fotos, fällt nach vorn leicht ab
    for y0, sy in ((-0.25, 1), (B - 0.65, -1)):
        lp = Polygon([(17.6, 8.15), (32.6, 8.0), (33.4, 8.45), (33.0, 9.25), (17.9, 8.75), (17.4, 8.45)]).buffer(0.2, join_style=1)
        leiste = seite(np.array(lp.exterior.coords[:-1]), 0.9, y0)
        grau = grau + (leiste - (k ^ box(-5, L + 5, 0.6, B - 0.6, -5, 40)))
        k = k + leiste
    if det:   # Türfugen, Türgriffe (schwarz), Ladeklappe
        fug = mf.Manifold()
        for xs in (15.4, 33.8):
            fug = fug + box(xs, xs + 0.35, -3, 1.5, GZ, belt(xs) + 0.2) + box(xs, xs + 0.35, B - 1.5, B + 3, GZ, belt(xs) + 0.2)
        griffe = box(30.0, 32.8, -3, 1.2, 14.2, 14.85) + box(30.0, 32.8, B - 1.2, B + 3, 14.2, 14.85)
        grau = grau + (k ^ griffe)
        for y0, y1 in ((-3, 1.2), (B - 1.2, B + 3)):
            fug = fug + (zyl_y(38.4, 13.2, 1.0, y0, y1, 48) - zyl_y(38.4, 13.2, 0.62, y0 - 1, y1 + 1, 48))
        schwarz = schwarz + (k ^ fug)
    if det:
        # Sicke (Charakterlinie) an beiden Flanken: 0,4 breit, 0,25 tief – wirkt über Licht und Schatten
        k = k - box(-1, 0.55, 6.6, B - 6.6, 10.5, 10.9)
        # Heckklappe: Fugen um die Klappe und über dem Stoßfänger (0,3 breit, 0,3 tief)
        for b_ in (box(L - 0.3, L + 1, 3.9, B - 3.9, 6.3, 6.6),
                   box(L - 0.3, L + 1, 3.9, 4.2, 6.3, 16.8), box(L - 0.3, L + 1, B - 4.2, B - 3.9, 6.3, 16.8)):
            k = k - b_
        # Diffusor schwarz mit zwei ovalen Endrohren (grau, innen schwarz)
        for yc in (B/2 + 1.3, B/2 + 3.4):
            o = mf.CrossSection([np.array([[np.cos(t)*0.95, np.sin(t)*0.55] for t in np.linspace(0, 2*np.pi, 40)[:-1]])])
            oi = mf.CrossSection([np.array([[np.cos(t)*0.6, np.sin(t)*0.28] for t in np.linspace(0, 2*np.pi, 40)[:-1]])])
            rohr = mf.Manifold.extrude(o, 1.2).rotate([0, 90, 0]).rotate([0, 0, 0]).translate([L - 0.95, yc, 3.3])
            innen_ = mf.Manifold.extrude(oi, 1.0).rotate([0, 90, 0]).translate([L - 0.6, yc, 3.3])
            grau = grau + (rohr - innen_); k = k + rohr - innen_
        # Dachspoiler hinten (schwarz, Unterseite 45°)
        zr = ztop(L - 3.0)
        spo = mf.Manifold.hull(box(L - 3.0, L - 0.4, 2.6, B - 2.6, zr - 0.6, zr + 0.35) + box(L + 0.05, L + 0.25, 2.8, B - 2.8, zr - 0.1, zr + 0.35))
        k = k + spo; schwarz = schwarz + spo
        # Heck: Kennzeichenfeld weiß (bündig), Chromleiste darüber, dritte Bremsleuchte am Dachende
        weiss = weiss + (k ^ box(L - 0.8, L + 1, 7.6, B - 7.6, 7.4, 10.2))
        grau = grau + (k ^ box(L - 0.8, L + 1, 7.0, B - 7.0, 10.6, 11.1))
        brems = k ^ box(L - 1.0, L + 1, 9.5, B - 9.5, 17.0, 17.45)
        schwarz = schwarz - brems; rot_extra = brems
    # Außenspiegel wie auf den Fotos: runde Chromkappe direkt an der vorderen oberen Türecke, Glas nach hinten schwarz,
    # Unterseite 45° zur Tür hin (stützfrei)
    sp = mf.Manifold(); mx = 16.0; zt_ = belt(mx) + 0.45
    def kappe(yo, d):
        oben = []
        for (cx, cy) in ((mx + 0.5, 0.75), (mx + 2.2, 0.75), (mx + 0.6, 1.25), (mx + 2.1, 1.3)):
            oben.append(mf.Manifold.cylinder(0.6, 0.45, 0.45, 32).translate([cx, yo + d * cy, zt_ - 0.6]))
        fuss = box(mx + 0.3, mx + 2.4, min(yo - d*0.4, yo + d*0.3), max(yo - d*0.4, yo + d*0.3), zt_ - 1.75, zt_ - 1.7)
        return mf.Manifold.batch_hull(oben + [fuss])
    for yo, d in ((0.0, -1), (B, 1)):
        kp = kappe(yo, d); sp = sp + kp
        glas = box(mx + 2.45, mx + 3.2, min(yo + d*0.55, yo + d*1.5), max(yo + d*0.55, yo + d*1.5), zt_ - 0.5, zt_ - 0.1) ^ kp
        sp = sp - glas; schwarz = schwarz + glas; k = k + glas
    # Öse hinten auf dem Dach (schwarz)
    rx = 40.0; dz = ztop(rx)
    ring = mf.Manifold.extrude(mf.CrossSection.circle(3.3, 64), 2.6) + mf.Manifold.extrude(mf.CrossSection.square([6.6, 3.8]).translate([-3.3, -3.8]), 2.6)
    ring = (ring - mf.Manifold.extrude(mf.CrossSection.circle(1.65, 48), 2.6)).rotate([90, 0, 0]).translate([rx, B/2 + 1.3, dz + 3.1])
    schwarz = schwarz + ring; k = k + ring
    # Räder
    saettel = mf.Manifold()
    for x, z in RAD:
        for li in (True, False):
            s, gr, sa = rad(x, z, li)
            schwarz = schwarz + s; grau = grau + gr; saettel = saettel + sa
    grau = grau + sp
    weiss = weiss - grau
    schwarz = schwarz - grau - weiss
    bord = k - schwarz - grau - weiss
    for m in bord.decompose():
        if 0 < m.volume() < 1.0: schwarz = schwarz + m; bord = bord - m
    extra = saettel - grau
    if det: extra = extra + (rot_extra - grau - weiss)
    bord = bord + extra; schwarz = schwarz - extra
    return {"bordeaux": bord, "schwarz": schwarz, "grau": grau, "weiss": weiss}

def tm(m):
    o = m.to_mesh(); return trimesh.Trimesh(o.vert_properties[:, :3], o.tri_verts)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--ziel", required=True); a.add_argument("--bild"); a.add_argument("--laenge", type=float, default=60)
    a = a.parse_args(); Z = Path(a.ziel); Z.mkdir(parents=True, exist_ok=True)
    T = bauen(); f = a.laenge / L
    for n, m in T.items():
        t = tm(m.scale([f, f, f])); t.export(Z / f"ligier_{n}.stl"); print(n, round(t.volume, 1), "mm³ dicht", t.is_watertight, np.round(t.bounds, 1).tolist())
    ks = list(T); print("Schnitte:", [(p, q, round((T[p] ^ T[q]).volume(), 3)) for i, p in enumerate(ks) for q in ks[i+1:]])
    if a.bild:
        import pyvista as pv
        C = {"bordeaux": "#7a1426", "schwarz": "#1c1c1c", "grau": "#b8b8bc", "weiss": "#f2f2f2"}
        pl = pv.Plotter(off_screen=True, window_size=(1800, 1200), shape=(2, 2)); pl.background_color = "white"
        cams = [[(-55, -75, 40), (25, 12, 11), (0, 0, 1)], [(105, 85, 38), (25, 12, 11), (0, 0, 1)],
                [(25, -110, 12), (25, 12, 11), (0, 0, 1)], [(-110, 12, 14), (25, 12, 11), (0, 0, 1)]]
        for i, cam in enumerate(cams):
            pl.subplot(i // 2, i % 2)
            for n, m in T.items(): pl.add_mesh(pv.wrap(tm(m)), color=C[n])
            pl.camera_position = cam
        pl.screenshot(a.bild)
