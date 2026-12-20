# Aufruf: python3 modelle/loopsmiths_fuesse.py <farbe-ordner aus loopsmiths_farben.py>  → plek_*.stl (40 mm hoch + 0,8 mm Füße/Sockel, Faktor f oben anpassen)
# Füße: alles um FH anheben, darunter schwarzer Sockel mit 45°-Fase (stützfrei) und vier volle Eck-Füße
import sys, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
d = sys.argv[1]; f = 40/55.23; FH = 0.8; FS = 6.0
def zu_mf(t): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def zu_tm(m): q = m.to_mesh(); return trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)
def ext(p, h, z0=0): return mf.Manifold.extrude(mf.CrossSection([np.array(p.exterior.coords[:-1])[::1 if p.exterior.is_ccw else -1]]), h).translate((0, 0, z0))
ms = {}
for c in ['schwarz', 'rot', 'weiss', 'gold']:
    m = trimesh.load(f'{d}/loopsmiths_amp_{c}.stl'); m.apply_scale(f)
    t = m.split(only_watertight=False); m = trimesh.util.concatenate([s for s in t if abs(s.volume) >= 0.05])
    m.apply_translation((0, 0, FH)); ms[c] = m
alle = trimesh.util.concatenate(list(ms.values()))
sec = alle.section([0, 0, 1], [0, 0, FH + 0.05]); pl, _ = sec.to_2D(to_2D=np.eye(4))
fp = unary_union([p for p in pl.polygons_full]).buffer(0)
hull = fp.convex_hull
x0, y0, x1, y1 = hull.bounds
unten = ext(hull.buffer(-FH, join_style=1), 0.01, 0); oben = ext(hull, 0.01, FH - 0.01)
sockel = mf.Manifold.batch_hull([unten, oben])
fuesse = [fp.intersection(box(x, y, x + FS * sx, y + FS * sy).envelope) for x, sx in ((x0, 1), (x1, -1)) for y, sy in ((y0, 1), (y1, -1))]
fuss = None
for p in fuesse:
    p = p.buffer(0); p = max(p.geoms, key=lambda g: g.area) if hasattr(p, 'geoms') else p
    m = ext(Polygon(p.exterior), FH + 0.02, 0); fuss = m if fuss is None else fuss + m
neu = zu_mf(ms['schwarz']) + sockel + fuss
for c in ['rot', 'weiss', 'gold']: neu = neu - zu_mf(ms[c])
zu_tm(neu).export(f'{d}/plek_schwarz.stl')
for c in ['rot', 'weiss', 'gold']: ms[c].export(f'{d}/plek_{c}.stl')
print('Füße', [round(p.area, 1) for p in fuesse], 'Höhe gesamt', round(alle.bounds[1][2], 2), 'Sockel unten', [round(v, 1) for v in hull.buffer(-FH).bounds])
