# Hinweis: braucht /tmp/malte/bau.py (Schrift Knewave, rund, adern) – Chat-Werkzeug vom 13.12.2026; Aufruf: python3 modelle/ms_bullshit.py <ziel> druck
# Schlüsselanhänger „MS Bullshit“: schwarze Ozeandampfer-Silhouette (vier Schornsteine),
# Wasserlinie bordeaux, Aufbauten weiß, Schornsteine grau mit schwarzem Kopf, Schrift als Marmor-Buchstaben.
import sys, numpy as np, trimesh, manifold3d as mf
sys.path.insert(0, '/tmp/malte')
from bau import text, ext, rund, adern
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely.affinity import translate, rotate
from scipy.interpolate import splprep, splev

L = 100.0          # Länge über alles (ohne Öse)
BASIS = 3.0        # Dicke des Schiffs
SCHRIFT_Z = 5.0    # Oberkante der Buchstaben
KAPPE, RAND = 0.6, 0.55
H_TEXT = 10.0
OESE_A, OESE_I = 10.0, 5.0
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
S = 0.8   # 19.12.: ~2 cm kürzer
from shapely.affinity import scale as _sk
rumpf, aufbau, schiff = [_sk(p, S, S, origin=(0, 0)) for p in (rumpf, aufbau, schiff)]
schlote = [_sk(p, S, S, origin=(0, 0)) for p in schlote]


# --- beidseitig, stehend auf dem Kiel gedruckt ---
BASIS = 1.5        # je Seite (Kern 3,0 mm, so flach wie möglich)
HUB = 0.8          # Buchstaben erhaben je Seite
UEBER = 0.6        # Unterkante im Druck: 0,6 mm Rückzug je mm Höhe (~60° Überhang)
# Öse als Rettungsring auf dem Achterdeck (steht im Druck aufrecht, keine Stütze)
cx, cy = 7.6, 16.5
oese = Point(cx, cy).buffer(OESE_A / 2, 128); loch = Point(cx, cy).buffer(OESE_I / 2, 128)
hals = unary_union([schiff, oese]).buffer(1.5, join_style=1).buffer(-1.5, join_style=1).intersection(box(-20, 10, 13.4, 40))
umriss = unary_union([schiff, oese, hals]).difference(loch)
print("unter dem Loch", round(cy - OESE_I / 2 - 15.8 * S, 1), "mm Rumpf")

ms = text("MS", H_TEXT * S, 0.2); bs = text("Bullshit", H_TEXT * S, 0.2)
breite = unary_union(ms).bounds[2] + 3.0 + unary_union(bs).bounds[2]
x0 = 50 * S - breite / 2 + 1.2; y0 = 3.3
gs = [translate(g, x0, y0) for g in ms] + [translate(g, x0 + unary_union(ms).bounds[2] + 3.0, y0) for g in bs]
gs = [g.buffer(0.25, join_style=1) for g in gs]
xc = (unary_union(gs).bounds[0] + unary_union(gs).bounds[2]) / 2
from shapely.affinity import scale
gs_u = [scale(g, -1, 1, origin=(xc, 0)) for g in gs]          # Unterseite: von unten lesbar
print("Schrift im Rumpf oben/unten:", rumpf.buffer(-0.5).contains(unary_union(gs)), rumpf.buffer(-0.5).contains(unary_union(gs_u)))

wl = rumpf.intersection(box(-10, 1.2, 200, 2.6)).difference(unary_union(gs + gs_u).buffer(0.4))   # ab 1,2 mm: darunter schwarz (haftet), 19.12. Fäden am Bett
weiss_auf = aufbau.intersection(box(-10, 15.6 * S, 200, 40))
fenster = unary_union([box(x * S, 16.2 * S, x * S + 1.3, 17.2 * S) for x in np.arange(19.5, 75, 3.2)] +
                      [box(x * S, 18.8 * S, x * S + 1.3, 19.6 * S) for x in np.arange(25, 68, 3.2)]).intersection(weiss_auf.buffer(-0.4))
weiss_auf = weiss_auf.difference(fenster.buffer(0.02))
grau_s = []
for s in schlote:
    sb = s.intersection(box(-10, 20.4 * S, 200, 40)); b = sb.bounds
    grau_s.append(sb.difference(box(b[0] - 2, b[3] - 2.4, b[2] + 2, b[3] + 2)))
grau_schlot = unary_union(grau_s)

ZM = mf.Manifold  # Spiegeln an z=0
def spieg(m): return m.mirror((0, 0, 1))

def buchstabe(g, R=0.5, schritt=0.12):
    """erhaben um HUB über z=BASIS; Unterkante (im Druck) 45° angeschrägt, Oberkante gerundet."""
    teile = [ext(g, BASIS + 0.01, 0)]; n = int(np.ceil(HUB / schritt)); top = None
    for i in range(n):
        h0 = i * HUB / n; h1 = h0 + HUB / n
        e = R - np.sqrt(max(R * R - (h1 - (HUB - R)) ** 2, 0)) if h1 > HUB - R else 0
        q = g.intersection(translate(g, 0, UEBER * h1)).buffer(-e, join_style=1)
        if q.is_empty: break
        teile.append(ext(q, HUB / n + (0.01 if i < n - 1 else 0), BASIS + h0)); top = q
    return ZM.batch_boolean(teile, mf.OpType.Add), g.intersection(translate(g, 0, UEBER * HUB))

def seite(glist, saat):
    koerper, kap, w_t, g_t = [], [], [], []
    oben = [buchstabe(g) for g in glist]
    ad = adern(unary_union(glist).bounds, saat=saat)
    for (k, gtop) in oben:
        koerper.append(k); f = gtop.buffer(-RAND, join_style=1)
        if f.is_empty or f.area < 0.45 * gtop.area: f = gtop.buffer(-0.3, join_style=1)   # schmale Buchstaben (i): schmaler Rand, sonst fehlt das Weiß
        if f.is_empty: continue
        z = BASIS + HUB - KAPPE
        kap.append(ext(f, KAPPE + 0.02, z))
        w = f.difference(ad).buffer(-0.01); a = f.intersection(ad).buffer(-0.01)
        if not w.is_empty: w_t.append(ext(w, KAPPE, z))
        if not a.is_empty and a.area > 0.05: g_t.append(ext(a, KAPPE, z))
    return [ZM.batch_boolean(x, mf.OpType.Add) for x in (koerper, kap, w_t, g_t)]

kO, capO, wO, gO = seite(gs, 11)
kU, capU, wU, gU = seite(gs_u, 11)
kU, capU, wU, gU = [spieg(m) for m in (kU, capU, wU, gU)]
basis = rund(umriss, BASIS, 0.8, 0.0)
fuss = ext(rumpf.intersection(box(-10, -1, 200, 0.6)), 2 * BASIS, -BASIS)     # flacher Kiel zum Stehen
koerper = ZM.batch_boolean([basis, spieg(basis), fuss, kO, kU], mf.OpType.Add)
kern = ext(umriss.buffer(1), 2 * (BASIS - EINLAGE), -(BASIS - EINLAGE))
def einlage(poly, d=EINLAGE):
    k = ext(umriss.buffer(1), 2 * (BASIS - d), -(BASIS - d))
    return (ext(poly.buffer(0), 2 * BASIS + 2, -BASIS - 1) ^ koerper) - k

bord = einlage(wl, 1.0); weiss_a = einlage(weiss_auf); grau_a = einlage(grau_schlot)
weiss = ZM.batch_boolean([wO, wU, weiss_a], mf.OpType.Add)
grau = ZM.batch_boolean([gO, gU, grau_a], mf.OpType.Add)
schwarz = koerper - ZM.batch_boolean([capO, capU, bord, weiss_a, grau_a], mf.OpType.Add)
print("vol", round(weiss.volume(), 1), round(grau.volume(), 1), round(bord.volume(), 1), round(schwarz.volume(), 1))

ziel = sys.argv[1]; druck = len(sys.argv) > 2
alle = [("schwarz", schwarz), ("weiss", weiss), ("grau", grau), ("bordeaux", bord)]
for n, k in alle:
    if druck:   # stehend: Kiel (y=0) aufs Bett, Mitte des Betts
        k = k.rotate((90, 0, 0)).translate((128 - 38, 128, 0))
    q = k.to_mesh(); t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)
    t.export(f"{ziel}_{n}.stl"); print(n, t.bounds.round(1).tolist(), round(t.volume, 1))
for i in range(4):
    for j in range(i + 1, 4):
        v = (alle[i][1] ^ alle[j][1]).volume()
        if abs(v) > 0.001: print("Schnitt", alle[i][0], alle[j][0], round(v, 3))
