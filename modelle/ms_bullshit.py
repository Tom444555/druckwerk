# Anhänger „MS Bullshit“ (19.12.2026): liegend, beidseitig gleich (bündige Einlagen 0,6). Aufruf: python3 modelle/ms_bullshit.py <ziel> [druck]
# Schlüsselanhänger „MS Bullshit“: schwarze Ozeandampfer-Silhouette (vier Schornsteine),
# Wasserlinie bordeaux, Aufbauten weiß, Schornsteine grau mit schwarzem Kopf, Schrift als Marmor-Buchstaben.
import sys, numpy as np, trimesh, manifold3d as mf
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__file__), 'namensanhaenger'))
import bau
from bau import text, ext, rund, adern
import os as _os
from matplotlib.font_manager import FontProperties as _FP
# Schrift wählbar (20.12.2026: Knewave mit 0,25 Verdickung lief zu – „M“ las sich wie „H“): MS_FONT=<ttf>, MS_DICK=<mm Verdickung>, MS_H=<Höhe>
if _os.environ.get("MS_FONT"): bau.FP = _FP(fname=_os.environ["MS_FONT"])
DICK = float(_os.environ.get("MS_DICK", "0.25")); H_SCHRIFT = float(_os.environ.get("MS_H", "6.0"))
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely.affinity import translate, rotate
from scipy.interpolate import splprep, splev

L = 100.0          # Länge über alles (ohne Öse)
BASIS = 3.0        # Dicke des Schiffs
SCHRIFT_Z = 5.0    # Oberkante der Buchstaben
KAPPE, RAND = 0.6, 0.55
H_TEXT = 10.0
OESE_A, OESE_I = 8.0, 4.2
EINLAGE = 0.6      # Farbflächen oben auf dem Schiff

def glatt(pts, n=400, s=0):
    p = np.array(pts, float); tck, _ = splprep([p[:, 0], p[:, 1]], s=s, per=1); x, y = splev(np.linspace(0, 1, n), tck)
    return Polygon(np.c_[x, y]).buffer(0)

# Rumpf (Bug rechts, Heck links), leichter Sprung im Deck, Heck rund
rumpf = Polygon([(9, 0), (88, 0), (90.5, 3), (93, 16.4), (80, 15.6), (55, 15.1), (25, 15.3), (8, 15.8),
                 (4.5, 15.5), (3.2, 12.5), (3.6, 8), (5.6, 3.5)]).buffer(0.6, join_style=1).buffer(-0.6, join_style=1)
aufbau = unary_union([box(17, 14.5, 77, 18.2), box(23, 17.5, 70, 20.4)]).buffer(0.5, join_style=1).buffer(-0.5, join_style=1)
schlote = []
for cx in (30, 42, 54, 66):                       # vier Schornsteine, leicht nach hinten geneigt
    s = box(cx - 2.4, 19.5, cx + 2.4, 33.0).buffer(0.6, join_style=1).buffer(-0.3, join_style=1)
    schlote.append(rotate(s, 9, origin=(cx, 19.5)))
schiff = unary_union([rumpf, aufbau] + schlote).buffer(0.01)
schiff = Polygon(schiff.exterior)
S = 0.64  # 19.12.: 60 mm, ohne Marmor
from shapely.affinity import scale as _sk
rumpf, aufbau, schiff = [_sk(p, S, S, origin=(0, 0)) for p in (rumpf, aufbau, schiff)]
schlote = [_sk(p, S, S, origin=(0, 0)) for p in schlote]


# --- beidseitig, stehend auf dem Kiel gedruckt ---
BASIS = 1.5        # halbe Dicke: 3,0 mm, liegend gedruckt (19.12.: stehend kippte er um)
HUB = 0.8          # Buchstaben erhaben je Seite
UEBER = 0.6        # Unterkante im Druck: 0,6 mm Rückzug je mm Höhe (~60° Überhang)
# Öse als Rettungsring auf dem Achterdeck (steht im Druck aufrecht, keine Stütze)
cx, cy = 6.6, 13.5
oese = Point(cx, cy).buffer(OESE_A / 2, 128); loch = Point(cx, cy).buffer(OESE_I / 2, 128)
hals = unary_union([schiff, oese]).buffer(1.5, join_style=1).buffer(-1.5, join_style=1).intersection(box(-20, 8, 10.6, 40))
umriss = unary_union([schiff, oese, hals]).difference(loch)
print("unter dem Loch", round(cy - OESE_I / 2 - 15.8 * S, 1), "mm Rumpf")

ms = text("MS", H_SCHRIFT, 0.35); bs = text("Bullshit", H_SCHRIFT, 0.35)
breite = unary_union(ms).bounds[2] + 2.4 + unary_union(bs).bounds[2]
x0 = 50 * S - breite / 2 + 1.2; y0 = 2.9
gs = [translate(g, x0, y0) for g in ms] + [translate(g, x0 + unary_union(ms).bounds[2] + 2.4, y0) for g in bs]
gs = [g.buffer(DICK, join_style=1) for g in gs] if DICK > 0 else gs
xc = (unary_union(gs).bounds[0] + unary_union(gs).bounds[2]) / 2
from shapely.affinity import scale
gs_u = [scale(g, -1, 1, origin=(xc, 0)) for g in gs]          # Unterseite: von unten lesbar
print("Schrift im Rumpf oben/unten:", rumpf.buffer(-0.5).contains(unary_union(gs)), rumpf.buffer(-0.5).contains(unary_union(gs_u)))

wl = rumpf.intersection(box(-10, -1, 200, 2.3)).difference(unary_union(gs + gs_u).buffer(0.4))   # ab 1,2 mm: darunter schwarz (haftet), 19.12. Fäden am Bett
weiss_auf = aufbau.intersection(box(-10, 15.6 * S, 200, 40))
fenster = unary_union([box(x * S, 16.0 * S, x * S + 1.0, 16.0 * S + 0.7) for x in np.arange(19.5, 75, 3.2)] +
                      [box(x * S, 18.6 * S, x * S + 1.0, 18.6 * S + 0.7) for x in np.arange(25, 68, 3.2)]).intersection(weiss_auf.buffer(-0.3))
weiss_auf = weiss_auf.difference(fenster.buffer(0.02))
grau_s = []
for s in schlote:
    sb = s.intersection(box(-10, 20.4 * S, 200, 40)); b = sb.bounds
    grau_s.append(sb.difference(box(b[0] - 2, b[3] - 1.8, b[2] + 2, b[3] + 2)))
grau_schlot = unary_union(grau_s)


ZM = mf.Manifold
basis = rund(umriss, BASIS, 0.5, 0.0)
koerper = ZM.batch_boolean([basis, basis.mirror((0, 0, 1))], mf.OpType.Add)
def oben(p):  return ext(p.buffer(0), KAPPE + 1, BASIS - KAPPE) ^ koerper
def unten(p): return ext(p.buffer(0), KAPPE + 1, -BASIS - 1) ^ koerper
bord = oben(wl) + unten(wl)
grau = oben(grau_schlot) + unten(grau_schlot)
weiss = ZM.batch_boolean([oben(weiss_auf), unten(weiss_auf), oben(unary_union(gs)), unten(unary_union(gs_u))], mf.OpType.Add)
schwarz = koerper - ZM.batch_boolean([bord, grau, weiss], mf.OpType.Add)
print("vol", round(weiss.volume(), 1), round(grau.volume(), 1), round(bord.volume(), 1), round(schwarz.volume(), 1))
ziel = sys.argv[1]; druck = len(sys.argv) > 2
alle = [("schwarz", schwarz), ("weiss", weiss), ("grau", grau), ("bordeaux", bord)]
for n, k in alle:
    k = k.translate((0, 0, BASIS))
    if druck: k = k.translate((128 - 30, 128 - 11, 0))
    q = k.to_mesh(); t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)
    t.export(f"{ziel}_{n}.stl"); print(n, t.bounds.round(1).tolist(), round(t.volume, 1))
for i in range(4):
    for j in range(i + 1, 4):
        v = (alle[i][1] ^ alle[j][1]).volume()
        if abs(v) > 0.001: print("Schnitt", alle[i][0], alle[j][0], round(v, 3))
