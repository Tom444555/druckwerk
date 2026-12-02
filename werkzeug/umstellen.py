#!/usr/bin/env python3
"""Auftrag auf Toms Köpfe (1 grau, 2 weiß, 3 schwarz, 4 bordeaux, alles PLA) und neue druck.py-Werte umstellen.
python3 werkzeug/umstellen.py <ordner> [--lager <repo>] [--map teil=slot ...] [--neu teil=pfad:slot ...] [--ohne teil ...] [--x <druck.py-arg> ...]
Ohne --map: Kopf aus der Slot-Farbe des Teils (FARBE)."""
import json, shutil, subprocess, sys, tempfile, argparse
from pathlib import Path

W = Path(__file__).resolve().parent.parent
FARBE = {"grau": 1, "holz": 1, "weiß": 2, "weiss": 2, "silber": 2, "creme": 2, "gold": 2, "gelb": 2,
         "schwarz": 3, "rot": 4, "weinrot": 4, "bordeaux": 4}
NAME = {1: "grau", 2: "weiss", 3: "schwarz", 4: "bordeaux"}

ap = argparse.ArgumentParser()
ap.add_argument("ordner"); ap.add_argument("--map", nargs="*", default=[]); ap.add_argument("--neu", nargs="*", default=[])
ap.add_argument("--ohne", nargs="*", default=[]); ap.add_argument("--x", action="append", default=[])
ap.add_argument("--nur-zeigen", action="store_true"); ap.add_argument("--k2", default="weiss", choices=["weiss","silk"])
a = ap.parse_args()
ordner = Path(a.ordner).resolve()
info = json.loads((ordner / "auftrag.json").read_text(encoding="utf-8"))
slots = {int(s["slot"]): s for s in info.get("slots", [])}
mp = dict(x.split("=") for x in a.map)
tmp = Path(tempfile.mkdtemp(prefix="um_")) / ordner.name
shutil.copytree(ordner, tmp)
cmd = [sys.executable, str(W / "werkzeug/druck.py"), "--drucker", "c5pro", "--name", info["name"], "--ausgabe", str(tmp), "--wie", str(tmp)]
benutzt = set()
for t in info["teile"]:
    d = t["datei"]
    if d in a.ohne: continue
    if d in mp: k = int(mp[d])
    else:
        f = (t.get("farbe") or slots.get(int(t["slot"]), {}).get("farbe", "")).lower()
        if f not in FARBE: sys.exit(f"Farbe unbekannt für {d}: {f!r} – --map angeben")
        k = FARBE[f]
    benutzt.add(k); cmd += ["--teil", f"{tmp / d}:{'PLA-SILK' if (k == 2 and a.k2 == 'silk') else 'PLA'}:{k}"]
for x in a.neu:
    n, rest = x.split("=", 1); p, k = rest.rsplit(":", 1); k = int(k); benutzt.add(k)
    shutil.copy(p, tmp / n); cmd += ["--teil", f"{tmp / n}:{'PLA-SILK' if (k == 2 and a.k2 == 'silk') else 'PLA'}:{k}"]
sys.path.insert(0, str(W / "werkzeug")); import druck
if druck.wie_zusammen(tmp, info) or info.get("zusammen"): cmd.append("--zusammen")
if a.k2 == "silk": NAME[2] = "silber"
cmd += ["--farben", ",".join(NAME[i] if i in benutzt else "leer" for i in range(1, max(benutzt) + 1))]
if 2 in benutzt: cmd += ["--temp", "2=215"]
if 4 in benutzt: cmd += ["--temp", "4=215"]
if info.get("quelle"): cmd += ["--quelle", info["quelle"]]
if str(info.get("duese_mm")) == "0.25": cmd += ["--extra", "resolution=0.012"]
cmd += a.x
print(" ".join(cmd[2:]), flush=True)
if a.nur_zeigen: sys.exit()
r = subprocess.run(cmd, capture_output=True, text=True, timeout=7000)
if r.returncode != 0 or "OK  " not in r.stdout:
    print("FEHLER", (r.stdout + r.stderr)[-1500:]); sys.exit(1)
nj = json.loads((tmp / "auftrag.json").read_text(encoding="utf-8"))
nj["ordner"] = ordner.name; nj["datum"] = info.get("datum", nj.get("datum"))
for k in ("gruppe", "gruppe_titel", "nr", "titel", "datei", "quelle"):
    if info.get(k) and not nj.get(k): nj[k] = info[k]
alt_ber = (ordner / "BERICHT.md").read_text(encoding="utf-8") if (ordner / "BERICHT.md").exists() else ""
mit = [l for l in alt_ber.splitlines() if l.startswith("- Neu gebaut 02.12.2026")]
nj["umgestellt"] = info["umgestellt"] if info.get("umgestellt") else {"datum": "2026-12-02", "koepfe": "1 grau · 2 weiß · 3 schwarz · 4 bordeaux", "vorher": [{"slot": s, "farbe": v.get("farbe"), "material": v.get("material")} for s, v in slots.items()],
                    "zeit_vorher": info.get("zeit"), "gramm_vorher": info.get("gramm")}
if info.get("geaendert"): nj["geaendert_vorher"] = info["geaendert"]
nj["umgestellt"]["k2"] = "PLA-Silk silber, 215 °C" if a.k2 == "silk" else "was drin ist (silber Silk oder weiß), 215 °C"
zv, gv = nj["umgestellt"].get("zeit_vorher", info.get("zeit")), nj["umgestellt"].get("gramm_vorher", info.get("gramm"))
(tmp / "auftrag.json").write_text(json.dumps(nj, ensure_ascii=False, indent=1), encoding="utf-8")
with open(tmp / "BERICHT.md", "a", encoding="utf-8") as f:
    f.write(f"\n## Umgestellt am 02.12.2026\n- Auf Toms Köpfe 1 grau · 2 weiß · 3 schwarz · 4 bordeaux (alles PLA, Bordeaux 215 °C) und die neuen Werte (Rückzug 1,0 mm ab 1 mm, kleiner Wischturm, Auflösung 0,012).\n"
            f"- **Kopf 2 = was gerade drin ist (silber Silk oder weiß)**, deshalb Kopf 2 immer mit 215 °C" + (" (hier als PLA-Silk silber gerechnet)" if a.k2 == "silk" else "") + ".\n"
            f"- Vorher (vor dem 02.12.2026): {zv} / {gv} g · Köpfe vorher: " + ", ".join(f"{x['slot']} {x.get('material')} {x.get('farbe')}" for x in nj['umgestellt'].get('vorher', [])) + "\n" + "".join(l + "\n" for l in mit))
# alte, nicht mehr benutzte Ausgabedateien (andere gcode-Namen) entfernen
gc = nj.get("gcode")
for p in tmp.glob("*.gcode"):
    if p.name != gc: p.unlink()
shutil.rmtree(ordner); shutil.move(str(tmp), str(ordner)); shutil.rmtree(tmp.parent, ignore_errors=True)
g = ordner / gc; s = g.read_text(errors="ignore"); s = s[:3000000] + s[-3000000:]
import re
def w(k):
    m = re.search(rf"^; {k} = (.*)$", s, re.M); return m.group(1) if m else "?"
bett = re.search(r"^M140 S(\d+)", s, re.M)
print(f"OK {ordner.name}: {info.get('zeit')} / {info.get('gramm')} → {nj.get('zeit')} / {nj.get('gramm')} | Bett {bett.group(1) if bett else '?'} | Rückzug {w('retraction_length')} | Düse {w('nozzle_temperature')} | Ø {w('nozzle_diameter')} | Wechsel {nj.get('kopfwechsel')} | slots {[(x['slot'], x['farbe']) for x in nj['slots']]}")
