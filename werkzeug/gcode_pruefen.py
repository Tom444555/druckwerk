#!/usr/bin/env python3
"""gcode_pruefen.py – fertige Druckdatei in einem Rutsch prüfen und zeigen, was der Drucker WIRKLICH legt.

  python3 werkzeug/gcode_pruefen.py auftraege/<ordner>|datei.gcode [--bild /tmp/spur.png]
Meldet: Bett, Temperatur je Kopf, Düse/Schicht, Größe, Starthöhe je Kopf (beginnt eine Farbe ohne Material darunter?), Kopfwechsel, Abstand zum Wischturm, Dateigröße (< 100 MB).
--bild zeichnet die gelegten Bahnen von der Seite, von vorn und von hinten in den Farben des Auftrags: fehlende Striche, Logos, Stege sieht man hier, im 3D-Bild nicht."""
import argparse, glob, json, os, re
import cv2, numpy as np
from collections import Counter
PAL = dict(grau=(174, 167, 163), silber=(190, 186, 182), weiss=(250, 250, 250), schwarz=(48, 42, 42), bordeaux=(36, 22, 170), rot=(40, 30, 205), gold=(42, 165, 212), creme=(194, 227, 239), holz=(85, 138, 185), transparent=(235, 230, 215))

def lesen(pfad):
    t = 0; x = y = 0.; z = zs = 0.; typ = ''; S = []; info = Counter(); temp = {}; bett = []; kopf = {}; wechsel = 0; lo = 0
    for l in open(pfad, errors='ignore'):
        c = l[:1]
        if c == 'G':
            if l[1:3] not in ('1 ', '2 ', '3 '): continue
            nx, ny, e = x, y, 0.
            for w in l.split(';')[0].split()[1:]:
                k = w[0]
                try:
                    if k == 'X': nx = float(w[1:])
                    elif k == 'Y': ny = float(w[1:])
                    elif k == 'E': e = float(w[1:])
                except ValueError: pass
            if e > 0 and (nx != x or ny != y) and typ != 'Custom': S.append((x, y, nx, ny, z, t, typ == 'Prime tower', typ in ('Brim', 'Skirt')))
            x, y = nx, ny
        elif c == ';':
            if l.startswith(';TYPE:'): typ = l[6:].strip()
            elif l.startswith(';Z:'): z = float(l[3:])
            elif l.startswith(';HEIGHT:'): info['h'] = max(info['h'], float(l[8:]))
            else:
                m = re.match(r'; (nozzle_diameter|layer_height|enable_support|sparse_infill_density) = (.*)', l)
                if m: kopf[m[1]] = m[2].strip()
        elif c == 'T' and re.match(r'T[0-3]\s*$', l): wechsel += int(l[1]) != t; t = int(l[1])
        elif c == 'M':
            if l.startswith('M140 S'): bett.append(int(float(l.split()[1][1:])))
            m = re.match(r'M109 S(\d+)(?: T(\d))?', l)
            if m: temp.setdefault(int(m[2] or t), []).append(int(m[1]))
    return np.array(S, float), bett, temp, kopf, wechsel

def ansicht(S, achse, hin, farbe, s=24, h=0.08):
    """Schicht für Schicht: je Bildspalte gewinnt die Bahn, die dem Betrachter am nächsten liegt."""
    u0, u1 = (S[:, 0], S[:, 2]) if achse == 'x' else (S[:, 1], S[:, 3]); t0, t1 = (S[:, 1], S[:, 3]) if achse == 'x' else (S[:, 0], S[:, 2])
    lo = min(u0.min(), u1.min()) - 0.5; W = int((max(u0.max(), u1.max()) - lo + 0.5) * s); zs = np.unique(S[:, 4]); H = int((zs[-1] + 0.6) * s)
    tief = np.full((H, W), np.nan, np.float32); im = np.full((H, W, 3), (238, 230, 223), np.uint8); vor = 0.
    for z in zs:
        q = S[:, 4] == z; n = np.maximum(1, (np.abs(u1[q] - u0[q]) * s * 1.5).astype(int)) + 1; i = np.repeat(np.arange(q.sum()), n); w = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / np.repeat(np.maximum(n - 1, 1), n)
        u = u0[q][i] + w * (u1[q] - u0[q])[i]; t = (t0[q][i] + w * (t1[q] - t0[q])[i]) * hin; k = S[q, 5].astype(int)[i]; o = np.argsort(t, kind='stable'); p = ((u - lo) * s).astype(int)[o]; d = np.full(W, -1e9, np.float32); c = np.zeros(W, int)
        for v in (-3, 3, -2, 2, -1, 1, 0):
            g = np.clip(p + v, 0, W - 1); a = np.full(W, -1e9, np.float32); b = np.zeros(W, int); a[g] = t[o]; b[g] = k[o]; m = a > d + (0 if v else -0.05); d[m] = a[m]; c[m] = b[m]
        y1, y0 = H - 1 - int(vor * s), H - 1 - int(z * s); m = d > -1e8; tief[y0:y1 + 1, m] = d[m]; im[y0:y1 + 1, m] = farbe[c[m]]; vor = z
    f = np.where(np.isnan(tief), np.nanmin(tief), tief); f = cv2.GaussianBlur(f, (0, 0), 1.6); l = 1 + 0.9 * cv2.Sobel(f, cv2.CV_32F, 0, 1, ksize=3) / 8 * s / 10 - 0.6 * cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=3) / 8 * s / 10
    l = np.where(np.isnan(tief), 1, np.clip(l, 0.55, 1.35))[..., None]; im = np.clip(im * l + (l - 1) * 40, 0, 255).astype(np.uint8)
    return im if (hin < 0) == (achse == 'x') else im[:, ::-1]

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('datei'); a.add_argument('--bild'); a = a.parse_args()
    g = a.datei if a.datei.endswith('.gcode') else glob.glob(a.datei + '/*.gcode')[0]; S, bett, temp, kopf, wechsel = lesen(g); name = {}
    try: name = {s['slot'] - 1: s['farbe'] for s in json.load(open(os.path.dirname(g) + '/auftrag.json'))['slots']}
    except Exception: pass
    M = S[(S[:, 6] == 0) & (S[:, 7] == 0)]; mb = os.path.getsize(g) / 1e6; warn = []
    print(f'{os.path.basename(g)}: {mb:.0f} MB, Düse {kopf.get("nozzle_diameter")}, Schicht {kopf.get("layer_height")}, Stützen {"an" if kopf.get("enable_support") == "1" else "aus"}, Füllung {kopf.get("sparse_infill_density")}')
    print('  Bett', '→'.join(str(b) for b in dict.fromkeys(b for b in bett if b)), '°C · Kopfwechsel', wechsel, '· Größe %.1f × %.1f × %.1f mm' % (np.ptp(M[:, [0, 2]]), np.ptp(M[:, [1, 3]]), M[:, 4].max()))
    if mb > 99: warn.append('Datei über 99 MB – GitHub lehnt sie ab (--extra resolution=0.05)')
    zs = np.unique(M[:, 4]); px = 5; ras = lambda q: cv2.dilate(_linien(q, px), np.ones((3, 3), np.uint8))
    for k in sorted(set(M[:, 5].astype(int))):
        q = M[M[:, 5] == k]; z = q[:, 4].min(); i = np.searchsorted(zs, z); txt = ''
        if i > 0:
            da = _linien(q[q[:, 4] == z], px) > 0; unter = ras(M[M[:, 4] == zs[i - 1]]) > 0; fr = (da & ~cv2.dilate(unter.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).sum() / max(da.sum(), 1)
            if fr > 0.25: txt = f'  ← {fr:.0%} der ersten Bahnen ohne Material darunter' + (' (meist innere Bahn, unkritisch)' if fr <= 0.5 else '')
            if fr > 0.5: warn.append(f'Kopf {k + 1} beginnt bei {z:.2f} mm teilweise in der Luft')
        print(f'  Kopf {k + 1} {name.get(k, "")}: ab {z:.2f} mm, {q[:, 4].max():.2f} mm hoch, {"/".join(str(t) for t in dict.fromkeys(temp.get(k, []))) or "?"} °C{txt}')
    T = S[S[:, 6] == 1]
    if len(T):
        e = S[(S[:, 6] == 0) & (S[:, 4] <= zs[min(9, len(zs) - 1)])]; d = cv2.distanceTransform(255 - _linien(T, 2) * 255, cv2.DIST_L2, 5)[_linien(e, 2) > 0].min() / 2
        print(f'  Abstand zum Wischturm {d:.1f} mm'); warn += ['Teil oder Rand berührt den Wischturm'] if d < 1 else []
    print('  WARNUNG: ' + ' · '.join(warn) if warn else '  alles in Ordnung')
    if a.bild:
        f = np.array([PAL.get(name.get(k, '').replace('ß', 'ss'), (200, 160, 90)) for k in range(4)], np.uint8); s = float(np.clip(1500 / np.ptp(M[:, [0, 2]]), 3, 26)); B = [ansicht(M, 'x', -1, f, s), ansicht(M, 'y', -1, f, s), ansicht(M, 'y', 1, f, s)]
        u = np.hstack([cv2.copyMakeBorder(b, 0, 0, 0, 20, cv2.BORDER_CONSTANT, value=(238, 230, 223)) for b in B[1:]]); W = max(B[0].shape[1], u.shape[1]); cv2.imwrite(a.bild, np.vstack([cv2.copyMakeBorder(b, 6, 6, 0, W - b.shape[1], cv2.BORDER_CONSTANT, value=(238, 230, 223)) for b in (B[0], u)])); print('Bild:', a.bild)
    raise SystemExit(1 if warn else 0)

def _linien(S, px):                                    # Bahnen als Rasterbild (256 mm, px Bildpunkte je mm)
    m = np.zeros((270 * px, 270 * px), np.uint8); p = np.round(S[:, :4] * px * 16).astype(np.int32)
    cv2.polylines(m, list(p.reshape(-1, 2, 2)), False, 1, 1, cv2.LINE_8, 4); return m
if __name__ == '__main__': main()
