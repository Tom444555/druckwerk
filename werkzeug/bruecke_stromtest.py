#!/usr/bin/env python3
"""Prüft die Strom-Messung der Brücke gegen eine nachgestellte Shelly-Steckdose und einen nachgestellten Drucker.
Aufruf im Lager:  python3 werkzeug/bruecke_stromtest.py [--bild /tmp/strom.png]   (Bild braucht Playwright)"""
import functools, json, os, subprocess, sys, tempfile, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LAGER = Path(__file__).resolve().parent.parent
Z = {"gen": 3, "w": 12.0, "wh": 5000.0, "zustand": "ready", "datei": ""}


class Shelly(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path == "/shelly":
            d = {"gen": 3, "app": "PlugSG3"} if Z["gen"] >= 2 else {"type": "SHPLG-S"}
        elif self.path.startswith("/rpc/Switch.GetStatus") and Z["gen"] >= 2:
            d = {"id": 0, "output": True, "apower": Z["w"], "voltage": 231.0, "aenergy": {"total": Z["wh"], "by_minute": [0, 0, 0]}}
        elif self.path == "/meter/0" and Z["gen"] < 2:
            d = {"power": Z["w"], "total": Z["wh"] * 60}
        else:
            self.send_response(404); self.end_headers(); return
        roh = json.dumps(d).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(roh))); self.end_headers(); self.wfile.write(roh)


class Drucker(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        d = {"code": 0, "detail": {"name": "Creator 5 Pro", "firmwareVersion": "2.0.0", "status": Z["zustand"], "printFileName": Z["datei"],
                                   "printProgress": 0.4, "nozzleTemps": [220, 30, 30, 30], "platTemp": 55}, "gcodeList": []}
        roh = json.dumps(d).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(roh))); self.end_headers(); self.wfile.write(roh)


class Still(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def diene(klasse, port):
    s = ThreadingHTTPServer(("127.0.0.1", port), klasse)
    threading.Thread(target=s.serve_forever, daemon=True).start()


def ruf(pfad, daten=None):
    r = urllib.request.Request("http://127.0.0.1:8791" + pfad, json.dumps(daten).encode() if daten is not None else None,
                               {"Content-Type": "application/json", "Origin": "http://127.0.0.1:8791"})
    return json.loads(urllib.request.urlopen(r, timeout=5).read())


def warte(bedingung, text, s=6):
    ende = time.time() + s
    while time.time() < ende:
        a = ruf("/api/strom")
        if bedingung(a):
            return a
        time.sleep(0.15)
    raise SystemExit("FEHLER: " + text + "\n" + json.dumps(a, indent=1))


def main():
    diene(Shelly, 8792); diene(Drucker, 8793)
    diene(functools.partial(Still, directory=str(LAGER)), 8794)
    ordner = tempfile.mkdtemp()
    umg = dict(os.environ, DRUCKWERK_ORDNER=ordner, DRUCKWERK_TAKT="0.2", DRUCKWERK_PAGES="http://127.0.0.1:8794/")
    b = subprocess.Popen([sys.executable, str(LAGER / "werkzeug/bruecke.py"), "--port", "8791", "--still"], env=umg,
                         stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    try:
        time.sleep(0.8)
        assert ruf("/api/strom")["leer"]
        assert not ruf("/api/strom/einrichten", {"shelly": "127.0.0.1:1", "preis": "34,5"})["ok"]          # falsche Adresse
        a = ruf("/api/strom/einrichten", {"shelly": "http://127.0.0.1:8792/", "preis": "34,5"})
        assert a["ok"] and "12 W" in a["text"], a
        # 1) von Hand, ohne Drucker
        assert ruf("/api/strom/start", {"name": "Testwürfel"})["ok"]
        assert not ruf("/api/strom/start", {"name": "doppelt"})["ok"]
        Z.update(w=240.0, wh=5100.0)
        a = warte(lambda a: a["laufend"] and a["laufend"]["wh"] == 100.0, "laufende Messung zeigt 100 Wh")
        assert a["laufend"]["ct"] == 3.5 and a["jetzt"]["w"] == 240.0, a        # 0,1 kWh × 34,5 ct = 3,45 → 3,5
        Z.update(w=15.0, wh=5420.0)
        assert ruf("/api/strom/ende", {})["ok"]
        d = ruf("/api/strom")["drucke"][0]
        assert d["wh"] == 420.0 and d["ct"] == 14.5 and d["max_w"] == 240 and d["name"] == "Testwürfel" and d["art"] == "hand", d
        # 2) von selbst mit dem Drucker; Dateiname aus dem Lager → Auftrag wird erkannt
        erster = next(x for x in json.loads((LAGER / "auftraege/index.json").read_text()) if x.get("drucker") == "c5pro" and x.get("gcode"))
        cfg = Path(ordner) / "drucker.json"
        c = json.loads(cfg.read_text()); c.update(ip="127.0.0.1:8793", serial="SN", check="CC"); cfg.write_text(json.dumps(c))
        time.sleep(0.6)
        assert not ruf("/api/strom")["laufend"], "darf im Leerlauf nicht starten"
        Z.update(zustand="printing", datei=erster["gcode"], w=310.0)
        a = warte(lambda a: a["laufend"], "Messung beginnt mit dem Druck")
        assert a["laufend"]["art"] == "auto" and a["laufend"]["ordner"] == erster["ordner"], a["laufend"]
        Z.update(wh=6170.0, zustand="paused"); time.sleep(0.8)
        assert ruf("/api/strom")["laufend"], "Pause darf die Messung nicht beenden"
        Z.update(zustand="completed", w=14.0)
        a = warte(lambda a: not a["laufend"] and len(a["drucke"]) == 2, "Messung endet mit dem Druck")
        d = a["drucke"][0]
        assert d["wh"] == 750.0 and d["ct"] == 25.9 and d["ordner"] == erster["ordner"] and d["max_w"] == 310, d
        time.sleep(0.8)
        assert len(ruf("/api/strom")["drucke"]) == 2, "fertiger Druck darf nicht noch einmal starten"
        # 3) alter Plug S (Gen1: Watt-Minuten), Zähler-Rücksetzer, Neustart der Brücke mitten in der Messung
        c = json.loads(cfg.read_text()); c.update(ip="", shelly="127.0.0.1:8792"); cfg.write_text(json.dumps(c))
        Z.update(gen=1, w=100.0, wh=200.0, zustand="ready", datei="")
        ruf("/api/strom/einrichten", {"shelly": "127.0.0.1:8792", "preis": ""})                 # liest die Bauart neu, Preis = Annahme 35
        assert ruf("/api/strom/start", {"name": "Gen1"})["ok"]
        b.terminate(); b.wait()
        b = subprocess.Popen([sys.executable, str(LAGER / "werkzeug/bruecke.py"), "--port", "8791", "--still"], env=umg,
                             stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        time.sleep(0.8)
        Z.update(wh=260.0)
        warte(lambda a: a["laufend"] and a["laufend"]["wh"] == 60.0, "Messung überlebt den Neustart")
        assert ruf("/api/strom/ende", {})["ok"]
        d = ruf("/api/strom")["drucke"][0]
        assert d["wh"] == 60.0 and d["ct"] == 2.1 and d["preis"] == 35.0, d
        ruf("/api/strom/start", {"name": "Rücksetzer"}); Z.update(wh=3.0); ruf("/api/strom/ende", {})
        assert "unsicher" in ruf("/api/strom")["drucke"][0]
        assert ruf("/api/strom/loeschen", {"id": ruf("/api/strom")["drucke"][0]["id"]})["ok"] and len(ruf("/api/strom")["drucke"]) == 3
        # 4) Verlauf: Punkte kommen im Takt, die Kurve eines fertigen Drucks bleibt erhalten und verschwindet beim Löschen
        a = ruf("/api/strom/verlauf?h=1")["punkte"]
        assert len(a) > 5 and all(len(p) == 4 and p[2] <= p[1] <= p[3] for p in a), a[:3]
        ruf("/api/strom/start", {"name": "Kurve"}); Z.update(w=200.0); time.sleep(0.7); Z.update(w=50.0, wh=40.0); time.sleep(0.7)
        assert len(ruf("/api/strom/verlauf?lauf=1")["punkte"]) >= 4
        ruf("/api/strom/ende", {}); kid = ruf("/api/strom")["drucke"][0]["id"]
        k = ruf("/api/strom/verlauf?id=" + kid)["punkte"]
        assert {200.0, 50.0} <= {p[1] for p in k}, k
        assert ruf("/api/strom/verlauf?id=../../x")["punkte"] == [] and ruf("/api/strom/verlauf")["ok"]
        ruf("/api/strom/loeschen", {"id": kid}); assert ruf("/api/strom/verlauf?id=" + kid)["punkte"] == []
        print("Strom-Messung: alle Prüfungen bestanden")
        if "--bild" in sys.argv:
            from playwright.sync_api import sync_playwright
            ruf("/api/strom/start", {"name": "Schecter 240"})
            import math, random
            random.seed(3)
            for i in range(90):
                w = (300 if i < 14 else 118 + 55 * (i % 9 < 3)) + random.uniform(-9, 9) + 12 * math.sin(i / 6)
                Z.update(w=round(w, 1), wh=Z["wh"] + 6); time.sleep(0.21)
            Z.update(wh=1400.0 if Z["wh"] < 1400 else Z["wh"])
            with sync_playwright() as p:
                br = p.chromium.launch(); s = br.new_page(viewport={"width": 390, "height": 844})
                fehler = []; s.on("pageerror", lambda e: fehler.append(str(e)))
                s.goto("http://127.0.0.1:8791/"); s.wait_for_timeout(1500)
                assert s.evaluate("document.documentElement.scrollWidth") == 390 and not fehler, fehler
                assert "Messung läuft: Schecter 240" in s.inner_text("#wLauf") and "In die App" in s.inner_text("#wListe")
                assert s.locator("#wBild path").count() >= 2 and "Hoch" in s.inner_text("#wWerte") and "kWh" in s.inner_text("#wWerte") and " W" in s.inner_text("#wGross") and s.inner_text("#wTitel") == "Laufende Messung", s.inner_text("#wWerte")
                kasten = s.locator("#wBild").bounding_box(); s.mouse.move(kasten["x"] + kasten["width"] * 0.7, kasten["y"] + 60)
                assert " W" in s.locator("#wBild g text").text_content()
                s.locator("#wWahl button[data-r='24']").click(); s.wait_for_timeout(400); assert s.inner_text("#wTitel") == "Letzte 24 Stunden"
                s.locator("#wListe .z2 div").first.click(); s.wait_for_timeout(400); assert "·" in s.inner_text("#wTitel")
                s.locator("#wWahl button[data-r='lauf']").click(); s.wait_for_timeout(400); s.mouse.move(kasten["x"] + kasten["width"] * 0.7, kasten["y"] + 60)
                s.locator("#wText").scroll_into_view_if_needed()
                s.screenshot(path=sys.argv[sys.argv.index("--bild") + 1], full_page=True); br.close()
            print("Seite geprüft (390 breit, keine Fehler)")
    finally:
        b.terminate()


if __name__ == "__main__":
    main()
