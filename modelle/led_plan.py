#!/usr/bin/env python3
"""Stückplan für die LED-Leiste als U: ein waagrechter Lauf zwischen zwei Holzflächen (lichtes Maß) und an beiden
Enden ein Arm nach oben. Anlass: Toms Dachzimmer (04.12.2026) – 3450 mm am Balken, je 1000 mm die Schräge hinauf.

Angenommener Einbau (Tom noch nicht bestätigt): Lochschenkel aufs Holz geschraubt (Balken-Oberseite bzw. Innenseite
der Sparren), Knotenschenkel als Blende zum Raum, das Licht fällt nach hinten auf den Putz. Alle Knotenseiten liegen
dann in EINER Ebene und die beiden Ecken sind zwei gleiche gewölbte Innenecken (`led_winkel.py --bogen 68 --a1 a --a2 a`).
Steckrichtung: Arm links von oben nach unten -> Ecke -> Balken nach rechts -> Ecke -> Arm rechts nach oben.

  python3 modelle/led_plan.py [--breite 3450] [--arm 1000] [--luft 4] [--bild /tmp/plan.png] [--summe]

Schreibt `modelle/led_plan.json` (liest `led_serie.py` für Eckmaß und Passstücke). `--summe` zählt Zeit und Gramm
aus den vorhandenen Aufträgen der Gruppe `ledleiste` zusammen (nach `led_serie.py pass ecken`).
"""
import argparse, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
import led_winkel as lw

RC = 68.0                    # Wandradius der gewölbten Ecke -> Streifen biegt sich mit (RC - C/2)*sqrt(2) = 87,5 mm
STK, P = 240.0, 30.0         # Serienstück, Zopf-Periode
KAPPE_A, KAPPE_E = 4.0, 11.0 # Endkappe am Anfang (Zapfen) / am Ende (Tasche)
A_MIN = 30.0                 # kürzester gerader Arm eines Eckstücks


def plan(breite, arm, luft):
    ziel = breite - luft                                  # Kette etwas kürzer als das lichte Maß, sonst klemmt sie
    n = int((ziel - 2 * (RC + A_MIN)) // STK)             # Serienstücke am Balken
    a = round((ziel - n * STK) / 2 - RC, 1)               # gerader Arm der Eckstücke -> Rest geht in die Ecken
    ecke = RC + a

    def seite(kappe):
        rest = arm - ecke - kappe
        k = int(rest // STK)
        p = int(round((rest - k * STK) / P) * P)          # Passstück: Vielfaches der Zopf-Periode
        if p >= STK:
            k, p = k + 1, 0
        if 0 < p < 60:
            p = 60
        return dict(stuecke=k, pass_mm=p, kappe=kappe, laenge=round(kappe + k * STK + p + ecke, 1))

    li, re_ = seite(KAPPE_A), seite(KAPPE_E)
    r_led = RC - (lw.T + lw.C) / 2                        # Mitte des LED-Sitzes im Grundriss
    streifen = (n + li['stuecke'] + re_['stuecke']) * STK + li['pass_mm'] + re_['pass_mm'] + 4 * a + math.pi * r_led
    passe = {}
    for s in (li, re_):
        if s['pass_mm']:
            passe[s['pass_mm']] = passe.get(s['pass_mm'], 0) + 1
    n240 = n + li['stuecke'] + re_['stuecke']
    rest = n240 % 4 if (n240 % 4 or not passe) else 0      # letzte Profil-Platte: restliche 24er + alle Passstücke
    platten = dict(voll=(n240 - rest) // 4, rest_240=rest, diffusor6=math.ceil(n240 / 6))
    return dict(breite=breite, arm=arm, luft=luft, kette=ziel, rc=RC, a=a, ecke=ecke, balken=n, links=li, rechts=re_,
                stueck_240=n240, passstuecke=passe, ecken=2, platten=platten, streifen_mm=round(streifen))


def sek(t):
    return sum(int(z) * f for z, e in re.findall(r'(\d+)\s*([dhms])', t) for f in [dict(d=86400, h=3600, m=60, s=1)[e]])


def summe(pl):
    """Zeit und Gramm je Kopf aus den Aufträgen im Lager (jeweils jüngster Ordner je Name)."""
    def auftrag(name):
        o = sorted((ROOT / 'auftraege').glob(f'*_{name}_c5pro'))
        return json.loads((o[-1] / 'auftrag.json').read_text()) if o else None
    pp = pl['platten']
    liste = [('ledleiste_profil60_duese04', 1), ('ledleiste_diffusor60_duese04', 1), ('ledleiste_platte_profil4', pp['voll']),
             ('ledleiste_platte_profil_rest', 1 if (pp['rest_240'] or pl['passstuecke']) else 0), ('ledleiste_ecke_bogen', 2),
             ('ledleiste_platte_diffusor6', pp['diffusor6']), ('ledleiste_platte_diffusor_rest', 1), ('ledleiste_platte_diffusor_bogen', 1), ('ledleiste_kappen', 1)]
    liste = [x for x in liste if x[1]]
    t, g, fehlt, starts = 0, [0.0] * 4, [], 0
    for name, anz in liste:
        a = auftrag(name)
        if not a:
            fehlt.append(name); continue
        t += anz * sek(a['zeit']); starts += anz
        for i, x in enumerate(a['gramm'].split(',')):
            g[i] += anz * float(x)
    return dict(stunden=round(t / 3600, 1), gramm=[round(x) for x in g], drucke=starts, fehlt=fehlt, liste=liste)


# ---------------------------------------------------------------- Zeichnung
def bild(pl, pfad):
    import numpy as np, matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly, Rectangle, FancyArrowPatch
    B, n, a, ecke, luft = pl['breite'], pl['balken'], pl['a'], pl['ecke'], pl['luft']
    li, re_ = pl['links'], pl['rechts']
    S = lw.SCH
    fig = plt.figure(figsize=(12, 15.4), dpi=100, facecolor='white')
    ax = fig.add_axes([0.03, 0.585, 0.94, 0.365]); ax.set_aspect('equal'); ax.axis('off')
    oben = max(li['laenge'], re_['laenge']) + 230
    ax.set_xlim(-330, B + 330); ax.set_ylim(-400, oben)
    ax.add_patch(Rectangle((0, 0), B, oben, fc='#f6d2b3', ec='none'))                       # Putzfeld
    ax.add_patch(Rectangle((-150, 0), 150, oben, fc='#4a352b', ec='none')); ax.add_patch(Rectangle((B, 0), 150, oben, fc='#4a352b', ec='none'))
    ax.add_patch(Rectangle((-150, -170), B + 300, 170, fc='#34251e', ec='none'))            # Balken
    ax.text(B / 2, -85, 'Balken', color='#e8d9cf', ha='center', va='center', fontsize=15)
    ax.text(B / 2, oben * 0.62, 'Dachschräge (Putz) – hierhin fällt das Licht', color='#8a5a36', ha='center', va='center', fontsize=15)
    F = dict(std=('#18181a', '#55555c'), pas='#f08c00', eck='#9c1a36', kap='#e03131')
    x0 = luft / 2

    def band(y0, y1, links, farbe):                     # Stück an einem Arm
        x = x0 if links else B - x0 - S
        ax.add_patch(Rectangle((x, y0), S, y1 - y0, fc=farbe, ec='white', lw=0.6))

    def bogen(links):
        t = np.linspace(math.pi, 1.5 * math.pi, 40)
        aus = [(RC + RC * math.cos(u), RC + RC * math.sin(u)) for u in t]
        inn = [(RC + (RC - S) * math.cos(u), RC + (RC - S) * math.sin(u)) for u in t[::-1]]
        pts = [(0, ecke)] + aus + [(ecke, 0), (ecke, S)] + inn + [(S, ecke)]
        pts = [(x0 + x, y) if links else (B - x0 - x, y) for x, y in pts]
        ax.add_patch(MPoly(pts, closed=True, fc=F['eck'], ec='white', lw=0.6))

    for links, s in ((True, li), (False, re_)):
        bogen(links)
        y = ecke
        for i in range(s['stuecke']):
            band(y, y + STK, links, F['std'][i % 2]); y += STK
        if s['pass_mm']:
            band(y, y + s['pass_mm'], links, F['pas']); y += s['pass_mm']
        band(y, y + max(s['kappe'], 22), links, F['kap'])     # Kappe überzeichnet, sonst unsichtbar
        xt = -205 if links else B + 205
        ax.add_patch(FancyArrowPatch((xt + (35 if links else -35), 0), (xt + (35 if links else -35), s['laenge']), arrowstyle='<->', mutation_scale=14, color='#333', lw=1.3))
        ax.text(xt - (25 if links else -25), s['laenge'] / 2, f"{s['laenge']:.0f} mm", rotation=90, ha='center', va='center', fontsize=14, color='#222')
        xi = 95 if links else B - 95
        ax.text(xi, ecke + s['stuecke'] * STK / 2, f"{s['stuecke']} × 240", rotation=90, ha='center', va='center', fontsize=14, color='#111')
        if s['pass_mm']:
            ax.text(xi + (40 if links else -40), ecke + s['stuecke'] * STK + s['pass_mm'] / 2, f"Passstück {s['pass_mm']}", ha='left' if links else 'right', va='center', fontsize=14, color='#b35f00')
        ax.text(xi + (40 if links else -40), s['laenge'] + 45, 'Endkappe', ha='left' if links else 'right', va='center', fontsize=13, color='#c92a2a')
        ax.text(xi + (95 if links else -95), 130, f'Ecke\n{ecke:.0f} × {ecke:.0f}', ha='left' if links else 'right', va='center', fontsize=14, color='#9c1a36')
    x = x0 + ecke
    for i in range(n):
        ax.add_patch(Rectangle((x, 0), STK, S, fc=F['std'][i % 2], ec='white', lw=0.6)); x += STK
    ax.text(B / 2, 120, f'{n} × Stück 240', ha='center', va='center', fontsize=16, color='#111')
    ax.add_patch(FancyArrowPatch((0, -260), (B, -260), arrowstyle='<->', mutation_scale=14, color='#333', lw=1.3))
    ax.text(B / 2, -325, f'{B:.0f} mm lichtes Maß zwischen den Hölzern  (Kette {pl["kette"]:.0f} mm + {luft:.0f} mm Luft)', ha='center', va='center', fontsize=14, color='#222')
    ax.annotate('', xy=(B * 0.36, 300), xytext=(B * 0.2, 300), arrowprops=dict(arrowstyle='->', color='#555', lw=1.6))
    ax.text(B * 0.2 - 20, 300, 'Steckrichtung', ha='right', va='center', fontsize=12.5, color='#555')
    fig.text(0.5, 0.972, 'LED-Leiste Keltenzopf – Stückplan (Blick aus dem Raum auf die Schräge)', ha='center', fontsize=19, weight='bold')

    # ---- Schnitt am Balken: so ist der Einbau angenommen (Neigung und Balkenmaß nur als Beispiel)
    bx = fig.add_axes([0.02, 0.03, 0.56, 0.515]); bx.set_aspect('equal'); bx.axis('off')
    al = math.radians(40)
    s = np.array([math.cos(al), math.sin(al)]); m = np.array([math.sin(al), -math.cos(al)])
    P_ = lambda t, u: t * s + u * m                      # t = die Schräge hinauf, u = von der Schräge weg in den Raum
    d = 62.0                                             # so weit steht der Balken aus der Schräge vor (Beispiel)
    bx.add_patch(MPoly([P_(-130, 0), P_(170, 0), P_(170, -14), P_(-130, -14)], closed=True, fc='#f6d2b3', ec='#d9a57d', lw=1.2))
    bx.add_patch(MPoly([P_(-130, 0), P_(0, 0), P_(0, d), P_(-130, d)], closed=True, fc='#34251e', ec='none'))
    L = lambda xz: [tuple(P_(x, d - z)) for x, z in xz]   # Leisten-Querschnitt (x, z): Außenecke an der vorderen Balkenkante
    q = lw.querschnitt()
    bx.add_patch(MPoly([P_(3, 37), P_(25, 59), P_(120, 0), P_(16, 0)], closed=True, fc='#ffe066', ec='none', alpha=0.6, zorder=2))
    for th in (26, 48, 76, 110):
        bx.annotate('', xy=P_(th, 0.5), xytext=P_(lw.O[0], d - lw.O[1]), arrowprops=dict(arrowstyle='->', color='#f08c00', lw=1.6), zorder=3)
    bx.add_patch(MPoly(L(list(q.exterior.coords)), closed=True, fc='#18181a', ec='none', zorder=4))
    fq = lw.futter_q(q)
    for g in getattr(fq, 'geoms', [fq]):
        bx.add_patch(MPoly(L(list(g.exterior.coords)), closed=True, fc='#f4f1ea', ec='none', zorder=5))
    df = lw.rect_uv(-lw.HW, lw.HW, 0, lw.DT)
    bx.add_patch(MPoly(L(list(df.exterior.coords)), closed=True, fc='#a5d8ff', ec='#1c7ed6', lw=1.2, zorder=6))
    c0 = (lw.T + lw.C) / 2; e = np.array([1, -1]) / lw.S2; nrm = np.array([1, 1]) / lw.S2
    led = [np.array([c0, c0]) + u * e + v * nrm for u, v in ((-5, 0.1), (5, 0.1), (5, 1.7), (-5, 1.7))]
    bx.add_patch(MPoly(L(led), closed=True, fc='#ffa94d', ec='#e8590c', lw=0.8, zorder=6))
    zs = 15.5                                            # Schraube durch den Lochschenkel ins Holz
    bx.plot(*zip(P_(lw.T + 0.8, d - zs), P_(-17, d - zs)), color='#ced4da', lw=4, solid_capstyle='butt', zorder=7)
    txt = dict(fontsize=14.5, color='#222', zorder=9)
    pf = dict(arrowstyle='-', color='#777', lw=1.2)
    bx.annotate('Knotenseite\n(sichtbar)', xy=P_(15, d + 0.6), xytext=P_(34, d + 26), ha='center', va='top', arrowprops=pf, **txt)
    bx.annotate('Schraube\nins Holz', xy=P_(-11, d - zs), xytext=P_(-34, d + 24), ha='center', va='top', arrowprops=pf, **txt)
    bx.annotate('Diffusor', xy=P_(19, d - 9.5), xytext=P_(74, d - 6), ha='left', va='center', arrowprops=pf, **txt)
    bx.annotate('LED', xy=P_(11.5, d - 5.5), xytext=P_(56, d - 4), ha='left', va='center', arrowprops=pf, **txt)
    bx.text(*P_(-42, d / 2), 'Balken', color='#e8d9cf', ha='center', va='center', fontsize=15, rotation=40)
    bx.text(*P_(40, -26), 'Dachschräge (Putz)', color='#8a5a36', ha='center', va='center', fontsize=14.5, rotation=40)
    bx.text(*P_(70, 17), 'Licht', color='#e67700', ha='center', va='center', fontsize=16, weight='bold', zorder=9)
    bx.text(*P_(8, d + 62), 'Raum', color='#666', ha='center', va='center', fontsize=15, style='italic')
    bx.set_xlim(-66, 104); bx.set_ylim(-96, 78)
    fig.text(0.30, 0.552, 'Schnitt am Balken (so ist der Einbau angenommen)', ha='center', fontsize=15.5, weight='bold')

    # ---- Stückliste
    z = [f"{pl['stueck_240']} ×  Profil 240 + Diffusor 240"]
    for Lp, anz in sorted(pl['passstuecke'].items()):
        z.append(f'{anz} ×  Passstück {Lp} + Diffusor {Lp}')
    z += [f'2 ×  Ecke gewölbt {ecke:.0f} × {ecke:.0f}', '      (je 2 gerade + 1 Bogen-Diffusor)', '1 ×  Endkappen-Set',
          '', f'Streifen: {pl["streifen_mm"] / 1000:.2f} m'.replace('.', ','), 'Biegeradius im Eck: 87 mm']
    sm = pl.get('summe')
    if sm and not sm['fehlt']:
        g = sm['gramm']
        z += ['', f'Druck: rund {sm["stunden"]:.0f} h in {sm["drucke"]} Läufen', f'Schwarz {g[2]} g · Weiß {g[0]} g', f'Transparent {g[1]} g · Bordeaux {g[3]} g']
    fig.text(0.60, 0.552, 'Stückliste', fontsize=15.5, weight='bold')
    fig.text(0.60, 0.525, '\n'.join(z), fontsize=14.5, va='top', linespacing=1.55, color='#222')
    fig.text(0.60, 0.06, 'gerechnet, nicht gedruckt ·\nMaße vor dem Druck der Ecken\nauf den Millimeter nachmessen', fontsize=12.5, va='bottom', color='#777', linespacing=1.4)
    fig.savefig(pfad)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--breite', type=float, default=3450, help='lichtes Maß am Balken zwischen den beiden Holzflächen')
    ap.add_argument('--arm', type=float, default=1000, help='Länge der Arme ab der Ecke')
    ap.add_argument('--luft', type=float, default=4, help='so viel kürzer wird die Kette als das lichte Maß')
    ap.add_argument('--bild')
    ap.add_argument('--summe', action='store_true')
    a = ap.parse_args()
    pl = plan(a.breite, a.arm, a.luft)
    if a.summe:
        pl['summe'] = summe(pl)
    (Path(__file__).parent / 'led_plan.json').write_text(json.dumps(pl, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps(pl, ensure_ascii=False))
    if a.bild:
        bild(pl, a.bild)


if __name__ == '__main__':
    main()
