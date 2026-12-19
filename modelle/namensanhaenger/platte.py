import sys, time, json, numpy as np, trimesh
sys.path.insert(0, __import__('os').path.dirname(__file__)); from bau import *
NAMEN = ["SANDRA"]*3 + ["JULIA"]*2 + ["TANJA"]*2 + "SUSANNE MELINA SABINA JACQUELINE JULIE HEIDI ILONA ALEXANDRA DIANA DANA SYLVIA ULRIKE IVONNE JENNY DANIELA LARISSA LAURA JESSY JESSICA NICOLE SIMONE VERA KERSTIN LIV".split()
print(len(NAMEN))
teile = []
import contextlib, io
for i, n in enumerate(NAMEN):
    t0 = time.time(); 
    with contextlib.redirect_stdout(io.StringIO()): a = bauen_marmor(n, None, saat=7 + 11 * i)
    teile.append((n, a)); print(i, n, a["schwarz"].extents.round(1).tolist(), round(time.time() - t0, 1), "s", flush=True)
# zwei Platten: nach Breite abwechselnd verteilen (gleich viel Arbeit je Platte)
RAND_, ABST = 4.0, 6.0
sortiert = sorted(range(len(teile)), key=lambda k: -teile[k][1]["schwarz"].extents[0])
gruppen = [[], []]; summe = [0.0, 0.0]
for k in sortiert:
    j = 0 if summe[0] <= summe[1] else 1; gruppen[j].append(k); summe[j] += teile[k][1]["schwarz"].extents[0]
for nr, gr in enumerate(gruppen, 1):
    frei = list(gr); platz = []; y = RAND_
    while frei:
        H = max(teile[k][1]["schwarz"].extents[1] for k in frei)
        if y + H > 256 - RAND_: break
        bereiche = [(RAND_, 136.0), (199.0, 256 - RAND_)] if y + H > 211 else [(RAND_, 256 - RAND_)]
        hmax = 0
        for x0, x1 in bereiche:
            x = x0
            for k in list(frei):
                e = teile[k][1]["schwarz"].extents
                if x + e[0] <= x1: platz.append((k, x, y)); x += e[0] + ABST; frei.remove(k); hmax = max(hmax, e[1])
        y += hmax + ABST
    print("Platte", nr, len(platz), "Stück, übrig", [teile[k][0] for k in frei])
    gesamt = {c: [] for c in ("schwarz", "weiss", "grau")}
    for k, x, y in platz:
        a = teile[k][1]; b = a["schwarz"].bounds
        for c in gesamt:
            m = a[c].copy(); m.apply_translation([x - b[0][0], y - b[0][1], 0]); gesamt[c].append(m)
    for c, ms in gesamt.items():
        t = trimesh.util.concatenate(ms); t.export(f"/tmp/malte/platte{nr}_{c}.stl"); print(" ", c, t.bounds.round(1).tolist(), len(t.faces))
    json.dump([teile[k][0] for k, x, y in platz], open(f"/tmp/malte/platte{nr}.json", "w"))
