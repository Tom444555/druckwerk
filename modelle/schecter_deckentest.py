#!/usr/bin/env python3
"""Testobjekt für die Deckfläche der Schecter: nur der Korpus, nur die obersten Schichten der Decke.
Nimmt die fertigen Farb-STL einer Schecter (Bett-Koordinaten), schneidet den Korpus (y <= Y_MAX) und die
Scheibe DICKE unter der Deckenoberkante heraus, legt sie aufs Bett. Alles über der Decke (Tonabnehmer, Regler,
Brücke) fällt weg – es geht nur um die Optik der Deckfläche.
  python3 modelle/schecter_deckentest.py <ordner mit <name>_<farbe>.stl> --ziel /tmp/t [--dicke 1.2]
"""
import argparse, glob
from pathlib import Path
import numpy as np, trimesh, manifold3d as mf

ap = argparse.ArgumentParser()
ap.add_argument('quelle'); ap.add_argument('--ziel', required=True)
ap.add_argument('--dicke', type=float, default=1.2); ap.add_argument('--muster', default='b_*.stl'); ap.add_argument('--y-max', type=float, default=107.0)
a = ap.parse_args()
z = Path(a.ziel); z.mkdir(parents=True, exist_ok=True)
teile = {Path(f).stem.split('_')[-1]: trimesh.load(f) for f in glob.glob(a.quelle + '/' + a.muster)
         if '.app.' not in f and 'wirbel' not in f}
alle = trimesh.util.concatenate(list(teile.values()))
# Deckenoberkante: höchster Treffer mitten im Korpus
mx = alle.bounds.mean(0)[0]
loc, _, _ = alle.ray.intersects_location([[mx, 30, 100]], [[0, 0, -1]])
oben = float(loc[:, 2].max()); unten = oben - a.dicke
print(f'Deckenoberkante {oben:.2f} mm, Scheibe {unten:.2f}..{oben:.2f}')
box = mf.Manifold.cube((400, a.y_max + 50, oben + 0.005 - unten)).translate((-100, -50, unten))
for k, t in teile.items():
    m = mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))) ^ box
    m = mf.Manifold.batch_boolean([s for s in m.decompose() if s.volume() > 0.02], mf.OpType.Add) if m.volume() > 0 else m
    if m.volume() < 0.05:
        continue
    g = m.translate((0, 0, -unten)).to_mesh()
    out = trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
    out.export(z / f'decke_{k}.stl'); print(k, out.extents.round(2), f'{out.volume:.0f} mm³')
