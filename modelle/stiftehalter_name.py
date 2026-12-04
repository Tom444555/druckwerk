#!/usr/bin/env python3
"""Namen in Toms schrägen Stiftehalter mit Lamellen-Hülle einarbeiten (04.12.2026).

Die beiden STL stammen von MakerWorld (Einsatz mit Fächern + Hülle mit Lamellen, Boden 20° schräg) und liegen
NICHT im Lager – Tom hängt sie an. Das Skript
  1. schneidet den Namen 0,6 mm tief als bündige Einlage ins Bogenfeld des Einsatzes (gedreht, liest nach oben),
  2. nimmt die Lamellen vor dem Bogenfenster der Hülle weg (sonst ist die Schrift nicht lesbar) und schrägt die
     Lamellen über dem Bogen unter 45° an (drucken ohne Stützen),
  3. dreht alles so, dass der schräge Boden flach auf dem Bett liegt (Bettmitte 128/128).

Aufruf:  python3 modelle/stiftehalter_name.py --einsatz teil1.stl --huelle teil2.stl --name Hannah --ziel /tmp/x [--bild /tmp/x/v.png]
Ergebnis: einsatz.stl (Kopf 4), schrift.stl (Kopf 1), huelle.stl (Kopf 3). Nur gerechnet, nicht gedruckt.
"""
import argparse, os, numpy as np, trimesh, manifold3d as m3
from shapely.geometry import Polygon, box
from shapely import affinity
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

ap = argparse.ArgumentParser()
ap.add_argument('--einsatz', required=True); ap.add_argument('--huelle', required=True)
ap.add_argument('--name', default='Hannah'); ap.add_argument('--ziel', required=True); ap.add_argument('--bild')
ap.add_argument('--font', default='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
ap.add_argument('--tiefe', type=float, default=0.6)        # Einlage-Tiefe
ap.add_argument('--laenge', type=float, default=55.0)      # Länge des Schriftzugs
ap.add_argument('--rand', type=float, default=0.25)        # Fenster-Aufmaß beim Wegnehmen der Lamellen
A = ap.parse_args(); os.makedirs(A.ziel, exist_ok=True)

def M(t): return m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
def T(m):
    q = m.to_mesh(); t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=True)
    t.update_faces(t.nondegenerate_faces()); return t
def lade(f):
    t = trimesh.load(f, force='mesh'); t.merge_vertices(digits_vertex=3)
    t.update_faces(t.nondegenerate_faces()); t.update_faces(t.unique_faces()); t.remove_unreferenced_vertices(); return t
def prisma(g, y0, y1):
    """Polygon in (x, z) → Körper zwischen y0 und y1."""
    ms = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        t = trimesh.creation.extrude_polygon(p, abs(y1 - y0)); v = t.vertices
        t.vertices = np.c_[v[:, 0], min(y0, y1) + v[:, 2], v[:, 1]]; t.invert(); ms.append(M(t))
    return m3.Manifold.batch_boolean(ms, m3.OpType.Add) if len(ms) > 1 else ms[0]

ein, hue = lade(A.einsatz), trimesh.load(A.huelle, force='mesh')   # Hülle unverändert laden (83 sich berührende Körper)

# --- Bogenfeld: vorderste ebene Fläche des Einsatzes (kleinstes y) ------------------------------------------------
yf = ein.vertices[:, 1].min()
fl = [i for i, f in enumerate(ein.faces) if np.all(ein.vertices[f][:, 1] < yf + 0.02)]
feld = unary_union([Polygon(ein.vertices[ein.faces[i]][:, [0, 2]]) for i in fl]).buffer(0)
fx0, fz0, fx1, fz1 = feld.bounds

# --- Bodenebene (größte nach unten zeigende Fläche) → Druckrichtung „oben“ ----------------------------------------
n = ein.face_normals; ar = ein.area_faces; unten = n[:, 2] < -0.5
keys = np.round(n[unten], 2); uq, inv = np.unique(keys, axis=0, return_inverse=True)
best = np.argmax(np.bincount(inv.ravel(), weights=ar[unten])); w = inv.ravel() == best
nb = (n[unten][w] * ar[unten][w][:, None]).sum(0); nb = nb / np.linalg.norm(nb)    # genaue Normale (nicht die gerundete)
auf = -nb                                                           # in Datei-Koordinaten
assert abs(auf[1]) < 0.02, 'Boden ist auch um X geneigt – Skript rechnet nur mit Neigung um Y'
winkel = np.degrees(np.arctan2(auf[0], auf[2]))

# --- Schrift: gedreht, mittig zwischen Boden und Bogenscheitel -----------------------------------------------------
tp = TextPath((0, 0), A.name, size=10, prop=FontProperties(fname=A.font))
ps = sorted([Polygon(p) for p in tp.to_polygons() if len(p) > 3], key=lambda q: -q.area); aus = []
for q in ps:
    for i, o in enumerate(aus):
        if o.contains(q): aus[i] = o.difference(q); break
    else: aus.append(q)
g = unary_union(aus); b = g.bounds; f = A.laenge / (b[2] - b[0])
g = affinity.rotate(affinity.scale(g, f, f, origin=(0, 0)), 90, origin=(0, 0))
xm = (fx0 + fx1) / 2
unterkante = feld.intersection(box(xm - 0.2, fz0 - 1, xm + 0.2, fz1 + 1)).bounds[1]
zm = (unterkante + fz1) / 2
b = g.bounds; schrift2 = affinity.translate(g, xm - (b[0] + b[2]) / 2, zm - (b[1] + b[3]) / 2)
assert feld.buffer(-2.0).contains(schrift2), 'Schrift passt nicht ins Feld – --laenge kleiner wählen'
sb = schrift2.bounds
print(f'Feld {fx1-fx0:.1f} × {fz1-fz0:.1f} mm · Schrift {sb[2]-sb[0]:.1f} breit × {sb[3]-sb[1]:.1f} lang · Boden {winkel:.1f}°')

tasche = prisma(schrift2.buffer(0.02), yf - 0.5, yf + A.tiefe)
schrift = prisma(schrift2, yf, yf + A.tiefe)
einsatz = M(ein) - tasche

# --- Hülle: Lamellen im Fenster weg, darüber 45°-Schräge ----------------------------------------------------------
hy = hue.section(plane_origin=[0, 0, (fz1 + hue.bounds[1][2]) / 2], plane_normal=[0, 0, 1]).vertices
mitte = hy[(np.abs(hy[:, 0] - xm) < 6) & (hy[:, 1] < 0)][:, 1]
ys = np.sort(np.unique(mitte.round(2)))
yw = ys[np.argmax(np.diff(ys)) + 1]                                      # Außenfläche der Wand (vor der großen Lücke zu den Lamellen-Spitzen)
print('Hülle über dem Bogen: y =', ys, '→ Wand außen', yw)
W = feld.buffer(A.rand)
gerade = prisma(W, yf - 0.11, hue.bounds[0][1] - 2)
tief = yw - (hue.bounds[0][1] - 2)
k = 1.0 / np.linalg.norm([auf[0], auf[2]])                           # je mm nach außen 1 mm nach oben (Druckrichtung)
ax, az = float(auf[0] * k), float(auf[2] * k)
schraeg = prisma(W, yw, yw - tief).transform(np.array([[1, -ax, 0, ax * yw], [0, 1, 0, 0], [0, -az, 1, az * yw]], np.float64))
wb = W.bounds; kasten = prisma(box(wb[0], wb[1] - 5, wb[2], wb[3] + 60), yw + 1, hue.bounds[0][1] - 3)
huelle = M(hue) - (gerade + (schraeg ^ kasten))

# --- in Drucklage drehen, aufs Bett, Bettmitte ----------------------------------------------------------------------
th = np.radians(winkel); R = np.eye(4); c, s = np.cos(th), np.sin(th)
R[:3, :3] = [[c, 0, -s], [0, 1, 0], [s, 0, c]]
teile = {'einsatz': T(einsatz), 'schrift': T(schrift), 'huelle': T(huelle)}
for t in teile.values(): t.apply_transform(R)
lo = np.min([t.bounds[0] for t in teile.values()], axis=0); hi = np.max([t.bounds[1] for t in teile.values()], axis=0)
for t in teile.values(): t.apply_translation([128 - (lo[0] + hi[0]) / 2, 128 - (lo[1] + hi[1]) / 2, -lo[2]])
for nme, t in teile.items():
    t.export(f'{A.ziel}/{nme}.stl')
    print(f'{nme:8s} dicht {t.is_watertight}  Körper {t.body_count:3d}  Vol {t.volume/1000:6.1f} cm³  Maß {np.round(t.extents,1)}  z ab {t.bounds[0][2]:.2f}')
print('Schnitt Einsatz/Schrift mm³:', round((M(teile['einsatz']) ^ M(teile['schrift'])).volume(), 3),
      '· Einsatz/Hülle:', round((M(teile['einsatz']) ^ M(teile['huelle'])).volume(), 3))

if A.bild:
    import pyvista as pv
    pv.OFF_SCREEN = True
    p = pv.Plotter(off_screen=True, window_size=(1800, 1100), shape=(1, 3)); m = [128, 128, 55]
    for i, pos in enumerate([(-130, -330, 200), (128, -420, 60), (60, -200, 5)]):
        p.subplot(0, i)
        p.add_mesh(pv.wrap(teile['einsatz']), color='#7d1a2b'); p.add_mesh(pv.wrap(teile['huelle']), color='#1c1c1c'); p.add_mesh(pv.wrap(teile['schrift']), color='#f2f2f2')
        p.camera.position = pos; p.camera.focal_point = m if i < 2 else [128, 80, 75]; p.camera.up = (0, 0, 1)
        if i < 2: p.reset_camera(); p.camera.zoom(1.25)
        p.set_background('white')
    p.screenshot(A.bild)
