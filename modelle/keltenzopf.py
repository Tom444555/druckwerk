#!/usr/bin/env python3
"""Endloser keltischer Zopf (Flechtband) als 2D-Linienmuster (shapely), periodisch.

Vier Stränge laufen als abgerundete Dreieckswellen zwischen zwei Rändern, kreuzen unter 45°
und gehen abwechselnd über/unter. Gezeichnet werden nur die Konturlinien der Stränge
(wie gemalt: Linien in Farbe, Strang und Grund dunkel); unter einer Kreuzung ist die Kontur
des unteren Strangs unterbrochen.

zopf(laenge, periode, breite_mitte, strang, linie, luecke) -> shapely-Geometrie in (s, a):
s = entlang der Leiste (0..laenge), a = quer (0 = Mitte).
"""
import math
import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

def _welle(s, P, R):
    """Dreieckswelle mit Steigung ±1 (P = 4·A), Spitzen als Kreisbogen mit Radius R."""
    A = P / 4
    u = np.mod(s, P)
    a = np.where(u < P / 2, A - np.abs(u - P / 4), -A + np.abs(u - 3 * P / 4))
    sp = np.where(u < P / 2, P / 4, 3 * P / 4)
    d = np.abs(u - sp)
    bogen = A - R * math.sqrt(2) + np.sqrt(np.clip(R * R - d * d, 0, None))
    a = np.where(d < R / math.sqrt(2), np.where(u < P / 2, bogen, -bogen), a)
    return a

def zopf(laenge=240.0, periode=30.0, strang=4.2, linie=0.5, luecke=0.4, n=4, bogen=3.0, rund=True, rahmen=0.0, mit_grund=False):
    s0, s1 = -2 * periode, laenge + 2 * periode
    ss = np.arange(s0, s1 + 0.01, 0.05)
    mitten = []
    for k in range(n):
        a = _welle(ss + k * periode / n, periode, bogen)
        mitten.append(LineString(np.c_[ss, a]))
    hw = strang / 2
    aussen, innen = hw + linie / 2, hw - linie / 2
    konturen = [m.buffer(aussen, cap_style=2).difference(m.buffer(innen, cap_style=2)) for m in mitten]
    # Kreuzungen finden
    kreuz = []   # (s, a, k, m)
    for i in range(n):
        for j in range(i + 1, n):
            x = mitten[i].intersection(mitten[j])
            pts = [x] if x.geom_type == 'Point' else list(getattr(x, 'geoms', []))
            for p in pts:
                kreuz.append([p.x, p.y, i, j])
    kreuz.sort()
    # Über/unter: entlang jedes Strangs abwechselnd (2-Färbung der Bedingungen)
    nk = len(kreuz)
    nach_strang = {k: sorted([c for c in range(nk) if k in kreuz[c][2:]], key=lambda c: kreuz[c][0]) for k in range(n)}
    oben = [None] * nk          # oben[c] = Strang, der bei c oben liegt
    def setze(c, strang_oben):
        stack = [(c, strang_oben)]
        while stack:
            c, so = stack.pop()
            if oben[c] is not None:
                if oben[c] != so:
                    raise RuntimeError('Über/Unter nicht widerspruchsfrei')
                continue
            oben[c] = so
            for k in kreuz[c][2:]:
                liste = nach_strang[k]; i = liste.index(c)
                for nb in (i - 1, i + 1):
                    if 0 <= nb < len(liste):
                        d = liste[nb]
                        # k war bei c oben -> bei d unten (und umgekehrt)
                        k_oben_c = (so == k)
                        andere = [q for q in kreuz[d][2:] if q != k][0]
                        stack.append((d, andere if k_oben_c else k))
    for c in range(nk):
        if oben[c] is None:
            setze(c, kreuz[c][2])
    # Konturen des unteren Strangs an Kreuzungen unterbrechen
    schnitt = {k: [] for k in range(n)}
    for c, (s, a, i, j) in enumerate(kreuz):
        o = oben[c]; u = j if o == i else i
        loch = mitten[o].buffer(aussen + luecke, cap_style=2).intersection(Point(s, a).buffer(strang * 1.6))
        schnitt[u].append(loch)
    teile = [konturen[k].difference(unary_union(schnitt[k])) if schnitt[k] else konturen[k] for k in range(n)]
    if rund:   # Linienenden an den Kreuzungen abrunden (wirkt gezeichnet statt gestanzt)
        r = linie * 0.45
        teile = [t.buffer(-r, join_style=1).buffer(r, join_style=1) for t in teile]
    rand_a = periode / 4 - bogen * (math.sqrt(2) - 1) + aussen        # äußerste Kante des Zopfs
    if rahmen:
        for sgn in (1, -1):
            y0 = sgn * (rand_a + rahmen)
            teile.append(box(s0, min(y0, y0 + sgn * linie), s1, max(y0, y0 + sgn * linie)))
    g = unary_union(teile).intersection(box(0, -50, laenge, 50))
    if mit_grund:
        baender = unary_union([m.buffer(aussen, cap_style=2) for m in mitten])
        grund = box(s0, -rand_a, s1, rand_a).difference(baender).intersection(box(0, -50, laenge, 50))
        return g, kreuz, oben, grund
    return g, kreuz, oben

def pruefe_periodisch(laenge, periode, kreuz, oben):
    """Muster an s und s+laenge gleich? (Über/Unter an den Kreuzungen)"""
    d = {}
    for (s, a, i, j), o in zip(kreuz, oben):
        d[(round(s, 2), round(a, 2))] = (i, j, o)
    fehler = 0
    for (s, a), v in d.items():
        if 0 <= s < periode * 2:
            w = d.get((round(s + laenge, 2), round(a, 2)))
            if w is not None and w != v:
                fehler += 1
    return fehler

if __name__ == '__main__':
    import sys
    g, kr, ob = zopf()
    print('Fläche Linien', round(g.area, 1), 'mm², Kreuzungen', len(kr), 'Periodenfehler', pruefe_periodisch(240, 24, kr, ob))
