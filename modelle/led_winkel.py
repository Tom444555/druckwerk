#!/usr/bin/env python3
"""LED-Winkelleiste mit Klipp-Diffusor, steckbar (eigener Entwurf, 02.12.2026).

Grundprinzip wie Toms Vorlage: L-Winkel, LED-Streifen (8 mm) liegt auf einer 45°-Fläche in der Ecke.
Neu: flacher Diffusor parallel zur LED (Abstand ~6 mm), auf der Bodenseite in eine Nut gesteckt,
auf der Wandseite über eine kleine Rastlippe geklipst. Stücke 240 mm, an einem Ende Rautenzapfen,
am anderen die passende Tasche -> alle Stücke gleich, beliebig lang zusammensteckbar.

Querschnitt in (x, z): Außenecke im Ursprung, Bodenschenkel entlang x, Wandschenkel entlang z.
Die Leiste ist spiegelgleich zur Diagonale (bis auf Nut/Rastlippe) -> an Decke oder Wand montierbar.

  python3 modelle/led_winkel.py --ziel /tmp/led [--laenge 240] [--bild /tmp/led/v.png]
"""
import argparse, math
from pathlib import Path
import numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, box
from shapely import affinity
from shapely.ops import unary_union

S2 = math.sqrt(2)
# ---- Maße (mm) ----
T = 2.4          # Stärke Boden- und Wandschenkel
C = 12.3         # LED-Fläche liegt bei x+z = C  (Sitzbreite (C-2T)*sqrt2 = 10,6 mm -> 10-mm-RGB-Streifen 5050 passt, 8 mm auch)
SCH = 28.0       # Schenkellänge außen (04.12.2026 auf Toms Wunsch je Seite 5–10 mm länger; vorher 20,2)
D = SCH - 0.7    # Innenseite Diffusor bei x+z = D (Abstand LED–Diffusor (D−C)/√2: 10,6 mm statt 5,1)
DT = 0.4         # Diffusor-Stärke (04.12.2026 „noch dünner“; vorher 0,8) = 2 Schichten à 0,2
SP = 0.15        # Spiel der Nut je Seite
LIPPE_A = 1.6    # Überdeckung Nut Bodenseite
LIPPE_B = 0.8    # Überdeckung Rastlippe Wandseite (0,8 statt 0,6: der dünne, breite Diffusor biegt sich leichter)
ZAPFEN = 2.0     # halbe Diagonale Rautenzapfen
ZL = 8.0         # Zapfenlänge
ZSP = 0.15       # Spiel Zapfen/Tasche
SCHRAUBE = 3.2   # Bohrung für Senkkopf 3 mm
KOPF = 6.0       # Senkung
ZOPF_P = 30.0    # Musterlänge Keltenzopf (240/30 = 8 -> läuft über die Steckstelle weiter)
EINLAGE = 0.28   # Stärke der Bordeaux-Linien (2 Schichten)
VERT = 0.24      # Linien und Grund liegen so tief unter der Sichtfläche (erste Schicht 0,10 + 0,14)
ZOPF = dict(strang=3.4, linie=0.4, luecke=0.45, bogen=2.8, rahmen=0.7)

def setze_duese(d):
    """Zopf an die Düse anpassen: 0,25 fein (Linie 0,4) oder 0,4 (Linie 0,6, Rillen 2 Schichten à 0,2)."""
    global EINLAGE, VERT, ZOPF
    if float(d) >= 0.4:
        EINLAGE, VERT = 0.4, 0.4
        ZOPF = dict(strang=3.6, linie=0.6, luecke=0.6, bogen=3.6, rahmen=0.7)
    else:
        EINLAGE, VERT = 0.28, 0.24
        ZOPF = dict(strang=3.4, linie=0.4, luecke=0.45, bogen=2.8, rahmen=0.7)
FUTTER = 0.5     # Stärke der weißen Innenhaut

tv = np.array([-1, 1]) / S2      # entlang Diffusor (Boden -> Wand)
nv = np.array([1, 1]) / S2       # nach außen

def uv(pts):
    return Polygon([tuple(O + u * tv + v * nv) for u, v in pts])

def rect_uv(u0, u1, v0, v1):
    return uv([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

def setze_masse(schenkel=None, diffusor=None):
    """Schenkellänge und Diffusor-Stärke setzen; rechnet alles Abgeleitete neu (O = Mitte der Diffusor-Ebene,
    U0 = u der Schenkel-Innenfläche, HW = halbe Diffusorbreite, W = Diffusorbreite)."""
    global SCH, D, DT, O, U0, HW, W
    if schenkel: SCH = float(schenkel)
    if diffusor: DT = float(diffusor)
    D = SCH - 0.7; O = np.array([D / 2, D / 2])
    U0 = (2 * T - D) / S2; HW = -U0 - 0.2; W = 2 * HW
setze_masse()

def querschnitt():
    boden = box(0, 0, SCH, T)
    wand = box(0, 0, T, SCH)
    kern = Polygon([(0, 0), (C, 0), (0, C)])
    blockA = rect_uv(-HW - 2.3, -HW + 1.6, -1.4, 2.2)
    blockB = rect_uv(HW - 1.6, HW + 2.3, -1.4, 2.2)
    koerper = unary_union([boden, wand, kern, blockA, blockB])
    # Hohlraum (Lichtkanal)
    hohl = Polygon([(T, C - T), (C - T, T), (D + 3, T), (T, D + 3)]).intersection(
        Polygon([(T, C - T), (C - T, T), (60, T), (T, 60)]))
    hohl = hohl.intersection(Polygon([(0, C), (C, 0), (60, 0), (0, 60)])).difference(unary_union([blockA, blockB]))
    koerper = koerper.difference(hohl)
    # Außenseite über den Halterungen: alles jenseits der Halter weg (offen nach außen)
    aussen = Polygon([(0, D + 4.2), (D + 4.2, 0), (80, 0), (80, 80), (0, 80)])
    koerper = koerper.difference(aussen)
    # Nut A (Boden): von -HW-SP bis offen, Lippe außen bis u=-HW+LIPPE_A
    nutA = rect_uv(-HW - SP - 0.2, -HW + 2.2, -SP, DT + SP)
    lippeA_weg = rect_uv(-HW + LIPPE_A, -HW + 3.2, DT + SP - 0.01, 4)
    # Sitz B (Wand): Rastlippe mit 45°-Anlauf
    nutB = rect_uv(HW - 2.2, HW + SP + 0.2, -SP, DT + SP)
    lb = HW - LIPPE_B
    lippeB_weg = uv([(HW - 3.2, DT + SP - 0.01), (lb, DT + SP - 0.01), (lb + 2.2, DT + SP + 2.2), (HW - 3.2, 4)])
    koerper = koerper.difference(unary_union([nutA, lippeA_weg, nutB, lippeB_weg]))
    # Kanten leicht brechen
    koerper = koerper.buffer(-0.25, join_style=1).buffer(0.25, join_style=1)
    koerper = koerper.buffer(0.2, join_style=1).buffer(-0.2, join_style=1)
    if koerper.geom_type != 'Polygon':
        koerper = max(koerper.geoms, key=lambda g: g.area)
    return koerper.simplify(0.01)

def raute(r):
    c = (C * (2 - S2) / 2,) * 2                      # Inkreis-Mitte des Kerns
    return Polygon([(c[0] + r, c[1]), (c[0], c[1] + r), (c[0] - r, c[1]), (c[0], c[1] - r)])

def cs(poly):
    ring = list(poly.exterior.coords)[:-1]
    if Polygon(ring).exterior.is_ccw is False:
        ring = ring[::-1]
    rings = [ring] + [list(i.coords)[:-1][::-1] if Polygon(i).exterior.is_ccw else list(i.coords)[:-1] for i in poly.interiors]
    return mf.CrossSection(rings, mf.FillRule.Positive)

def prisma(poly, y0, y1):
    """Querschnitt (x,z) zwischen y0 und y1 extrudieren."""
    m = cs(poly).extrude(y1 - y0)                    # entlang z
    m = m.rotate((90, 0, 0))                         # (x,y,z)->(x,-z,y)
    return m.translate((0, y1, 0))

def to_tri(m):
    g = m.simplify(0.002).to_mesh()
    t = trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
    return t

def schraubloch(y, lage):
    """Senkloch im Bodenschenkel (lage 'boden') oder Wandschenkel ('wand')."""
    sch = mf.Manifold.cylinder(T + 2, SCHRAUBE / 2, SCHRAUBE / 2, 48).translate((0, 0, -1))
    senk = mf.Manifold.cylinder(KOPF / 2 + 0.01, 0.01, KOPF / 2 + 0.01, 48).translate((0, 0, T - KOPF / 2))
    senk = senk + mf.Manifold.cylinder(3, KOPF / 2 + 0.01, KOPF / 2 + 0.01, 48).translate((0, 0, T))
    b = sch + senk
    xm = (C - T + (O + (-HW + 1.6) * tv - 1.4 * nv)[0]) / 2   # Mitte zwischen LED-Kante und Halter
    if lage == 'boden':
        return b.translate((xm, y, 0))
    b = b.rotate((0, 90, 0))
    lo, hi = b.bounding_box()[:3], b.bounding_box()[3:]
    if hi[0] - (T + 3) < -1:          # Senkung muss bei x=T (innen) liegen
        b = b.mirror((1, 0, 0))
    return b.translate((0, y, xm))

def futter_q(q):
    """Weiße Innenhaut (Reflektor): Teil des Querschnitts bis FUTTER mm hinter den Flächen des Lichtkanals."""
    kanal = Polygon([(T - 0.3, C - T + 0.3), (C - T + 0.3, T - 0.3), (D - 0.4, T - 0.3), (T - 0.3, D - 0.4)])
    kanal = kanal.intersection(Polygon([(0, C - 0.3), (C - 0.3, 0), (60, 0), (0, 60)]))
    f = q.intersection(kanal.buffer(FUTTER - 0.3, join_style=1)).intersection(Polygon([(0, 0), (D - 1.6, 0), (0, D - 1.6)]))
    f = f.buffer(-0.05).buffer(0.05)
    return max(getattr(f, 'geoms', [f]), key=lambda g: g.area).simplify(0.01)

def bauen(laenge, knoten=False, futter=False, tasche=True, zapfen=True, loecher=(0.2, 0.8)):
    q = querschnitt()
    profil = prisma(q, 0, laenge)
    # Tasche am Anfang (y=0), Zapfen am Ende
    if tasche:
        profil = profil - prisma(raute(ZAPFEN + ZSP), -1, ZL + 0.5)
    if zapfen:
        zap = prisma(raute(ZAPFEN), laenge - 0.5, laenge + ZL - 1.0)
        spitze = prisma(raute(ZAPFEN - 0.5), laenge + ZL - 1.01, laenge + ZL)
        profil = profil + zap + spitze
    for y in [laenge * f for f in loecher]:
        profil = profil - schraubloch(y, 'wand')
        if not knoten:
            profil = profil - schraubloch(y, 'boden')
    einlage = None
    if knoten:
        # Keltischer Zopf als bündige Einlage in der Unterseite des Bodenschenkels (liegt auf dem Bett)
        import sys; sys.path.insert(0, str(Path(__file__).parent))
        from keltenzopf import zopf
        g, _, _, grund = zopf(laenge=laenge, periode=ZOPF_P, mit_grund=True, **ZOPF)
        mitte = SCH / 2
        def platt(geo, min_flaeche):
            ps = [affinity.affine_transform(p, [0, -1, 1, 0, mitte, 0]) for p in getattr(geo, 'geoms', [geo]) if not p.is_empty]
            return [cs(p.simplify(0.005)) for p in ps if p.area > min_flaeche]
        linien = platt(g, 0.3)
        # Linien ab dem Bett (0..VERT+EINLAGE), bündig mit den Strängen. NICHT vertieft: bis 04.12.2026 lagen sie ab VERT in der Luft
        # (Rille darunter leer, Sichtseite liegt auf dem Bett) -> Toms erster Druck: Bordeaux als loses Fadengewirr.
        einlage = mf.Manifold.batch_boolean([c.extrude(VERT + EINLAGE) for c in linien], mf.OpType.Add)
        rille = mf.Manifold.batch_boolean([c.extrude(VERT + EINLAGE) for c in linien], mf.OpType.Add)
        # Grund zwischen den Strängen ebenfalls vertieft (schwarz) -> Stränge stehen erhaben wie geschnitzt
        senke = mf.Manifold.batch_boolean([c.extrude(VERT) for c in platt(grund, 0.4)], mf.OpType.Add)
        profil = profil - rille - senke
        einlage = einlage ^ prisma(querschnitt(), 0, laenge)
    haut = None
    if futter:
        haut = prisma(futter_q(q), 0, laenge) ^ profil
        profil = profil - haut
        sauber = lambda m: mf.Manifold.batch_boolean([k for k in m.decompose() if k.volume() > 1.0], mf.OpType.Add)
        profil, haut = sauber(profil), sauber(haut)
    # Diffusor: flach liegend gedruckt (Breite W, Stärke DT), 0,3 mm kürzer als das Stück
    diff = mf.Manifold.cube((W, laenge - 0.3, DT)).translate((SCH + 5, 0.15, 0))
    return profil, diff, q, einlage, haut

def ecke(arm=60.0, knoten=True, futter=True, spalt=0.3, aussen=False):
    """90°-Innenecke (Raumecke): Arm A kommt aus +y (Tasche am freien Ende), Arm B geht nach +x (Zapfen am Ende).
    Gehrung auf der Diagonale y = arm - x. arm muss ein Vielfaches der Zopf-Periode sein (Muster läuft weiter)."""
    A = bauen(arm + 30, knoten, futter, tasche=True, zapfen=False, loecher=(0.2,))
    B = bauen(arm + 30, knoten, futter, tasche=False, zapfen=True, loecher=(0.8,))
    def drehB(m):            # Stück entlang +y -> entlang +x, Wand bleibt links; Start bei x = -30 (Länge arm+30 = Vielfaches der Periode)
        if aussen:           # Außenecke: Arm B läuft nach -x, Wand bleibt links (bei y = arm)
            return m.rotate((0, 0, 90)).translate((30, arm, 0))
        return m.rotate((0, 0, -90)).translate((-30, arm, 0))
    groß = 400
    def halb(m, unten):
        # Schnitt mit Halbraum über eine große Platte
        box_ = mf.Manifold.cube((groß, groß, groß)).translate((-groß / 2, 0, -groß / 2))   # y >= 0
        if aussen:
            box_ = box_.rotate((0, 0, 45 if not unten else 225))  # Halbraum y-x >= arm bzw. <= arm
        else:
            box_ = box_.rotate((0, 0, -45 if not unten else 135))   # Halbraum x+y >= arm bzw. <= arm
        return m ^ box_.translate((0, arm, 0))
    teile = {}
    namen = ('profil', 'diff', 'q', 'zopf', 'haut')
    for nm, a_, b_ in zip(namen, A, B):
        if nm in ('diff', 'q') or a_ is None:
            continue
        teile[nm] = halb(a_, True) + halb(drehB(b_), False)
    # Gehrungslinie in Bordeaux auf der Sichtseite (wie bei einem Bilderrahmen)
    if knoten:
        lw = ZOPF['linie']
        strich = mf.Manifold.cube((lw, SCH * S2 + 2, EINLAGE + VERT)).translate((-lw / 2, -1, 0)).rotate((0, 0, -45 if aussen else -135)).translate((0, arm, 0))
        strich = strich ^ teile['profil'].hull()
        teile['profil'] = teile['profil'] - strich
        teile['zopf'] = teile['zopf'] + strich          # ab dem Bett, siehe oben
    # Diffusor-Stücke (flach gedruckt): Trapeze, an der Gehrung schräg abgeschnitten
    xa = lambda u: O[0] - u / S2 + DT / S2          # x der Diffusor-Außenkante bei Breite u (Arm-Koordinaten)
    us = np.linspace(-HW, HW, 2)
    if aussen:
        xi = lambda u: O[0] - u / S2                  # Innenseite (kleinstes x) ist maßgebend
        pa = [(u, 0.15) for u in us[::-1]] + [(u, arm + xi(u) - spalt) for u in us]
        pb = [(u, 30 - xi(u) + spalt) for u in us] + [(u, arm + 30 - 0.15) for u in us[::-1]]
    else:
        pa = [(u, 0.15) for u in us[::-1]] + [(u, arm - xa(u) - spalt) for u in us]
        pb = [(u, xa(u) + spalt) for u in us] + [(u, arm + 30 - 0.15) for u in us[::-1]]
    dA = mf.CrossSection([[(u + HW, y) for u, y in pa]], mf.FillRule.NonZero).extrude(DT)
    dB = mf.CrossSection([[(u + HW, y) for u, y in pb]], mf.FillRule.NonZero).extrude(DT).translate((W + 5, 0, 0))
    teile['diffusor'] = dA + dB
    return teile

def clip(breite=14.0, platte=2.0):
    """Wandclip: Platte hinter dem Wandschenkel (Leiste steht platte mm vor der Wand), unten Auflage,
    oben Rastlippe über der Fase der Oberkante. Einsetzen: Unterkante auf die Auflage, oben gegen die Wand klappen.
    Senkloch für 3-mm-Schraube in der Platte (verdeckt hinter der Leiste). Gedruckt stehend (Querschnitt auf dem Bett)."""
    P = platte
    teile = [box(-P, -1.2, 0, SCH + 1.4),                         # Platte
             Polygon([(-P, -1.2), (0.65, -1.2), (0.65, -0.3), (0.35, 0), (-P, 0)]),   # Auflage unten (0,65 unter der Leiste)
             box(-P, SCH + 0.15, 1.4, SCH + 1.4)]                 # Arm oben
    lippe = Polygon([(1.15, SCH + 1.4), (6.6, SCH + 1.4), (3.25, SCH - 0.7)]).intersection(Polygon([(0, D + 3.25), (D + 3.25, 0), (80, 0), (80, 80), (0, 80)]))
    teile.append(lippe)
    q = unary_union(teile).buffer(0.2, join_style=1).buffer(-0.2, join_style=1)
    # Freiraum für die Leiste (+0,15) wieder abziehen
    leiste = Polygon(querschnitt().exterior).buffer(0.15)
    q = q.difference(leiste).buffer(-0.05).buffer(0.05)
    q = max(getattr(q, 'geoms', [q]), key=lambda g: g.area)
    m = cs(q.simplify(0.01)).extrude(breite)                     # Querschnitt in (x,z) -> liegt auf dem Bett
    # Senkloch: Achse entlang x (in Druckrichtung waagrecht), Kopf vorn (x=0)
    loch = mf.Manifold.cylinder(P + 2, 1.7, 1.7, 40).rotate((0, 90, 0)).translate((-P - 1, SCH / 2, breite / 2))
    senk = mf.Manifold.cylinder(1.6, 1.7, 3.2, 40).rotate((0, 90, 0)).translate((-1.55, SCH / 2, breite / 2))
    return m - loch - senk

def kappen():
    """Endkappen-Set: Anfang (mit Rautenzapfen in die Tasche des ersten Stücks) und Ende (mit Tasche für den Zapfen
    des letzten Stücks), je mit und ohne Kabelloch. Unterseite: Rahmenlinien laufen weiter und schließen als U."""
    voll = Polygon(querschnitt().exterior).union(Polygon([(0, 0), (D + DT + 0.3, 0), (0, D + DT + 0.3)])).intersection(
        Polygon(querschnitt().exterior).convex_hull)
    lw = ZOPF['linie']
    rand_a = ZOPF_P / 4 - ZOPF['bogen'] * (S2 - 1) + ZOPF['strang'] / 2 + lw / 2
    r0 = rand_a + ZOPF['rahmen']                   # Rahmenlinie: |a| von r0 bis r0 + lw
    mitte = SCH / 2
    kabel = box(5.0, 6.5, 12.0, 9.5).intersection(Polygon([(0, C + 0.2), (C + 0.2, 0), (40, 0), (0, 40)]))
    kabel = affinity.rotate(box(-3.6, -1.4, 3.6, 1.4), 45, origin=(0, 0)).translate if False else kabel
    def kappe(lang, zapfen, loch):
        m = prisma(voll, 0, lang)
        if loch:
            m = m - prisma(Polygon([(C - 2.6, 2.0), (C + 2.5, 2.0), (C + 2.5, 5.2), (C - 2.6 + 3.2, 5.2)]).buffer(0.3), -1, lang + 1)
        if zapfen:
            m = m + prisma(raute(ZAPFEN), lang - 0.5, lang + ZL - 1.0) + prisma(raute(ZAPFEN - 0.5), lang + ZL - 1.01, lang + ZL)
        else:
            m = m - prisma(raute(ZAPFEN + ZSP), -1, ZL + 0.5)
        # Rahmenlinien als U: Längsstriche + Querstrich am freien Ende
        frei = 0 if zapfen else lang                  # y des freien Endes
        y0, y1 = (1.2, lang) if zapfen else (0, lang - 1.2)
        u = [box(mitte - r0 - lw, min(y0, y1), mitte - r0, max(y0, y1)), box(mitte + r0, min(y0, y1), mitte + r0 + lw, max(y0, y1))]
        yq = 1.2 if zapfen else lang - 1.2 - lw
        u.append(box(mitte - r0 - lw, yq, mitte + r0 + lw, yq + lw))
        u = unary_union(u).buffer(lw * 0.45, join_style=1).buffer(-lw * 0.45, join_style=1)
        lin = cs(u).extrude(EINLAGE + VERT)             # ab dem Bett, siehe oben
        rille = cs(u).extrude(EINLAGE + VERT)
        # Querschnitt-Polygone liegen in (x,y) des Betts: hier x quer, y längs -> passt direkt
        m = m - rille
        return m, lin
    stk = []
    x0 = 0
    for zap, loch, lang in ((True, True, 4.0), (True, False, 4.0), (False, True, 11.0), (False, False, 11.0)):
        m, l = kappe(lang, zap, loch)
        stk.append((m.translate((x0, 0, 0)), l.translate((x0, 0, 0))))
        x0 += SCH + 6
    profil = mf.Manifold.batch_boolean([a for a, _ in stk], mf.OpType.Add)
    linien = mf.Manifold.batch_boolean([b for _, b in stk], mf.OpType.Add)
    return profil, linien

def bogen_ecke(rc=60.0, a1=30.0, a2=None, ziel_periode=None):
    """90°-Innenecke mit gewölbtem Innenteil: gerades Stück A (a1, Tasche) -> Viertelbogen (Wandradius rc)
    -> gerades Stück B (a2, Zapfen). Der LED-Sitz wird zur Kegelfläche, der Streifen biegt sich seitlich mit
    Radius (rc - C/2)*sqrt(2). Gebaut als EIN gerades Stück (Zopf läuft durch) und dann der Mittelteil gebogen.
    Ohne a2: Bogen maßhaltig, a2 ergibt sich (Gesamtlänge = Vielfaches der Zopf-Periode).
    Mit a2 (Passmaß für einen Stückplan, siehe led_plan.py): beide Arme genau wie verlangt, der Zopf wird nur im
    Bogen um wenige Prozent gedehnt oder gestaucht (info['dehnung'])."""
    P = ziel_periode or ZOPF_P
    r_ref = rc - SCH / 2                      # Radius in der Mitte des Zopfs -> dort bleibt der Zopf maßhaltig
    lc = r_ref * math.pi / 2                  # Bogenlänge in Zopfmitte (Einbau)
    if a2 is None:
        gesamt = math.ceil((a1 + lc + 30) / P) * P
        a2 = gesamt - a1 - lc
    else:
        gesamt = max(2, round((a1 + lc + a2) / P)) * P
    lm = gesamt - a1 - a2                     # Länge des Bogenteils im geraden Rohling (wird auf lc abgebildet)
    teile = bauen(gesamt, True, True, tasche=True, zapfen=True, loecher=(a1 / 2 / gesamt, (gesamt - a2 / 2) / gesamt))
    namen = {'profil': teile[0], 'zopf': teile[3], 'haut': teile[4]}
    # Diffusor eingebaut (für den Bogen)
    namen['diff_ein'] = prisma(rect_uv(-HW, HW, 0, DT), 0, gesamt)
    def biege(m):
        # Bereich a1..a1+lc um die Achse (rc, a1) biegen; Stück B danach drehen und anhängen
        A_ = m ^ mf.Manifold.cube((400, a1, 400)).translate((-200, 0, -200))
        M_ = m ^ mf.Manifold.cube((400, lm, 400)).translate((-200, a1, -200))
        B_ = m ^ mf.Manifold.cube((400, 400, 400)).translate((-200, a1 + lm, -200))
        M_ = M_.refine_to_length(1.5)
        def w(v):
            x, y, z = v[:, 0], v[:, 1], v[:, 2]
            phi = (y - a1) / lm * (math.pi / 2)
            r = rc - x
            return np.c_[rc - r * np.cos(phi), a1 + r * np.sin(phi), z]
        M_ = M_.warp_batch(w)
        # B: (x,y) lokal -> um 90° gedreht: läuft nach +x, Wand bei y = a1 + rc
        B_ = B_.translate((0, -(a1 + lm), 0)).rotate((0, 0, -90)).translate((rc, a1 + rc, 0))
        return A_, M_, B_
    out = {}
    for k, m in namen.items():
        if m is None: continue
        A_, M_, B_ = biege(m)
        out[k] = (A_, M_, B_)
    erg = {k: v[0] + v[1] + v[2] for k, v in out.items() if k != 'diff_ein'}
    # Diffusor: zwei flache Geraden + gebogenes Kegelstück (wird in Einbaulage gedruckt)
    spalt = 0.3
    gA = mf.Manifold.cube((W, a1 - spalt - 0.15, DT)).translate((0, 0.15, 0))
    gB = mf.Manifold.cube((W, a2 - spalt - 0.15, DT)).translate((W + 5, 0.15, 0))
    kegel = out['diff_ein'][1]
    erg['diffusor_flach'] = gA + gB
    bb = kegel.bounding_box()
    # untere Kante waagrecht abschneiden -> Standfläche (~1,1 mm breit) für den Druck in Einbaulage
    erg['diffusor_bogen'] = kegel.translate((-bb[0], -bb[1], -bb[2] - 0.4)) ^ mf.Manifold.cube((400, 400, 400)).translate((-200, -200, 0))
    info = dict(gesamt=gesamt, a1=a1, a2=round(a2, 2), lc=round(lc, 2), dehnung=round(lc / lm, 3), biegeradius=round((rc - C / 2) * S2, 1),
                wand_a=round(rc + a1, 2), wand_b=round(rc + a2, 2))
    return erg, info

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ziel', required=True)
    ap.add_argument('--laenge', type=float, default=240)
    ap.add_argument('--bild')
    ap.add_argument('--futter', type=int, default=0, help='1 = weiße Innenhaut als eigenes Teil')
    ap.add_argument('--duese', default='0.25')
    ap.add_argument('--ecke', type=float, default=0, help='Armlänge einer 90°-Innenecke (z. B. 60)')
    ap.add_argument('--bogen', type=float, default=0, help='Wandradius einer gewölbten Innenecke (z. B. 60)')
    ap.add_argument('--a1', type=float, default=30.0, help='gewölbte Ecke: gerade Länge am Anfang (Tasche)')
    ap.add_argument('--a2', type=float, default=0, help='gewölbte Ecke: gerade Länge am Ende (Zapfen); 0 = ergibt sich')
    ap.add_argument('--teil', default='', help='aussenecke | clip | kappen')
    ap.add_argument('--knoten', type=int, default=0, help='1 = Bodenseite ohne Löcher, mit Keltenzopf-Einlage')
    ap.add_argument('--schenkel', type=float, default=0, help=f'Schenkellänge außen (Standard {SCH})')
    ap.add_argument('--diffusor', type=float, default=0, help=f'Diffusor-Stärke (Standard {DT})')
    a = ap.parse_args()
    z = Path(a.ziel); z.mkdir(parents=True, exist_ok=True)
    setze_duese(a.duese); setze_masse(a.schenkel, a.diffusor)
    if a.teil == 'aussenecke':
        t = ecke(60, True, True, aussen=True)
        dat = {'profil': 'led_profil.stl', 'haut': 'led_futter.stl', 'zopf': 'led_zopf.stl', 'diffusor': 'led_diffusor.stl'}
        for k, m in t.items():
            tm = to_tri(m); tm.export(z / dat[k]); print(k, tm.extents.round(1), f'{tm.volume:.0f} mm³', tm.is_watertight)
        return
    if a.teil == 'clip':
        m = clip(); tm = to_tri(m); tm.export(z / 'led_clip.stl'); print('clip', tm.extents.round(1), f'{tm.volume:.0f} mm³', tm.is_watertight)
        e_ = tm.extents; zehn = [tm.copy() for _ in range(10)]
        for n_, c_ in enumerate(zehn): c_.apply_translation(((n_ % 5) * (e_[0] + 5), (n_ // 5) * (e_[1] + 4), 0))
        trimesh.util.concatenate(zehn).export(z / 'led_clips10.stl')
        # Passung: Leiste im Clip
        leiste = prisma(querschnitt(), -5, 20)
        print('Schnitt Clip/Leiste', round((m.rotate((90, 0, 0)).translate((0, 14, 0)) ^ leiste).volume(), 3) if False else 'siehe Bild')
        return
    if a.teil == 'kappen':
        p_, l_ = kappen()
        for nm, m in (('led_kappen.stl', p_), ('led_kappen_linien.stl', l_)):
            tm = to_tri(m); tm.export(z / nm); print(nm, tm.extents.round(1), f'{tm.volume:.0f} mm³', tm.is_watertight)
        print('Schnitt', round((p_ ^ l_).volume(), 3))
        return
    if a.bogen:
        t, info = bogen_ecke(a.bogen, a.a1, a.a2 or None)
        print(info)
        dat = {'profil': 'led_profil.stl', 'haut': 'led_futter.stl', 'zopf': 'led_zopf.stl',
               'diffusor_flach': 'led_diffusor.stl', 'diffusor_bogen': 'led_diffusor_bogen.stl'}
        for k, m in t.items():
            tm = to_tri(m); tm.export(z / dat[k])
            print(k, tm.extents.round(1), f'{tm.volume:.0f} mm³', 'dicht', tm.is_watertight)
        print('Schnitt Zopf/Profil', round((t['zopf'] ^ t['profil']).volume(), 3), ' Haut/Profil', round((t['haut'] ^ t['profil']).volume(), 3))
        return
    if a.ecke:
        t = ecke(a.ecke, bool(a.knoten), bool(a.futter))
        dat = {'profil': 'led_profil.stl', 'haut': 'led_futter.stl', 'zopf': 'led_zopf.stl', 'diffusor': 'led_diffusor.stl'}
        for k, m in t.items():
            tm = to_tri(m); tm.export(z / dat[k])
            print(k, tm.extents.round(1), f'{tm.volume:.0f} mm³', 'dicht', tm.is_watertight)
        print('Schnitt Zopf/Profil', round((t['zopf'] ^ t['profil']).volume(), 3), ' Haut/Profil', round((t['haut'] ^ t['profil']).volume(), 3))
        return
    profil, diff, q, einlage, haut = bauen(a.laenge, bool(a.knoten), bool(a.futter))
    if haut is not None:
        th = to_tri(haut); th.export(z / 'led_futter.stl')
        print(f'Innenhaut {th.extents.round(2)} mm, {th.volume:.0f} mm³, dicht={th.is_watertight}')
    tp, td = to_tri(profil), to_tri(diff)
    tp.export(z / 'led_profil.stl'); td.export(z / 'led_diffusor.stl')
    if einlage is not None:
        te = to_tri(einlage); te.export(z / 'led_zopf.stl')
        print(f'Zopf-Einlage {te.extents.round(2)} mm, {te.volume:.0f} mm³, Schnitt mit Profil {(einlage ^ profil).volume():.3f} mm³')
    print(f'Profil {tp.extents.round(2)} mm, {tp.volume/1000:.2f} cm³, dicht={tp.is_watertight}')
    print(f'Diffusor {td.extents.round(2)} mm, {td.volume/1000:.2f} cm³')
    print(f'LED-Sitz {(C-2*T)*S2:.2f} mm, Abstand LED-Diffusor {(D-C)/S2:.2f} mm, Diffusorbreite {W:.2f} mm')
    # Passung Diffusor im Profil prüfen (eingesetzt)
    lage = np.eye(4)
    dsch = prisma(rect_uv(-HW, HW, 0, DT), 2, a.laenge - 2)
    print('Schnitt Diffusor/Profil (eingesetzt):', round((dsch ^ profil).volume(), 4), 'mm³')
    # Zapfen in nächster Leiste
    nxt = profil.translate((0, a.laenge, 0))
    print('Schnitt Zapfen/Nachbar:', round((profil ^ nxt).volume(), 4), 'mm³')
    if a.bild:
        bild(q, a.bild)

def bild(q, pfad):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as P
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.add_patch(P(np.array(q.exterior.coords), fc='#8a8f96', ec='k'))
    for i in q.interiors:
        ax.add_patch(P(np.array(i.coords), fc='white', ec='k'))
    ax.add_patch(P(np.array(rect_uv(-HW, HW, 0, DT).exterior.coords), fc='#f4f4f0', ec='#999', alpha=.95, label='Diffusor'))
    c0 = np.array([C / 2, C / 2])
    led = Polygon([tuple(c0 + s * tv + w * nv) for s, w in [(-5, 0), (5, 0), (5, 0.5), (-5, 0.5)]])
    ax.add_patch(P(np.array(led.exterior.coords), fc='#ffb000', ec='#a60', label='LED-Streifen 10 mm'))
    ax.add_patch(P(np.array(raute(ZAPFEN + ZSP).exterior.coords), fc='white', ec='k', ls='--'))
    ax.set_xlim(-1, SCH + 3); ax.set_ylim(-1, SCH + 3); ax.set_aspect('equal'); ax.grid(lw=.3)
    ax.set_xticks(range(0, int(SCH) + 4, 2)); ax.set_yticks(range(0, int(SCH) + 4, 2))
    ax.legend(loc='upper right'); ax.set_title('Querschnitt LED-Winkel (mm)')
    plt.savefig(pfad, dpi=110, bbox_inches='tight')

if __name__ == '__main__':
    main()
