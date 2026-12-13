#!/usr/bin/env python3
"""Druckwerk-Brücke: schickt Druckdateien vom Rechner direkt an den Flashforge Creator 5 Pro.

Läuft auf Toms Mac (nur Python-Standardbibliothek):   python3 bruecke.py
Öffnet http://localhost:8787 – dort Drucker einrichten (IP, Seriennummer, Check Code),
Status ansehen, eine .gcode hochladen und (eigener Knopf) starten.

Warum eine Brücke: die Druckwerk-App ist eine https-Seite und darf im Browser nicht mit
http://<Drucker> im Heimnetz reden. Dieses Programm darf es.

Schnittstelle des Druckers: HTTP auf Port 8898 (Beschreibung: Parallel-7/flashforge-api-docs).
Zugangsdaten liegen NUR auf diesem Rechner in ~/.druckwerk/drucker.json – nie im Lager.
Stand 25.11.2026: nur gegen einen nachgestellten Drucker geprüft, am echten Gerät ungetestet.

Strom je Druck (seit 04.12.2026): eine Shelly-Steckdose mit Messung (Plug S Gen3, auch Plus Plug S und der
alte Plug S) vor dem Drucker. Die Brücke liest den Zähler der Steckdose am Anfang und am Ende eines Drucks und
rechnet kWh und Kosten aus. Mit eingerichtetem Drucker startet und beendet sie die Messung von selbst, sonst
über die Knöpfe „Messung starten / beenden“. Ergebnisse: ~/.druckwerk/strom.json. Nur gegen eine nachgestellte
Steckdose geprüft.
"""
import argparse, base64, http.client, json, os, re, shutil, socket, sys, tempfile, threading, time, urllib.parse, urllib.request, uuid, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kamera   # Kamera mit Neuverbinden + Zeitraffer (werkzeug/kamera.py, liegt neben dieser Datei)

ORDNER = Path(os.environ.get("DRUCKWERK_ORDNER", Path.home() / ".druckwerk"))
DATEI = ORDNER / "drucker.json"
# Von hier darf die Brücke Druckdateien holen (sonst könnte eine fremde Seite beliebige Dateien einschleusen).
QUELLEN_FEST = ("https://tom444555.github.io/druckwerk/", "https://raw.githubusercontent.com/Tom444555/")
PAGES = os.environ.get("DRUCKWERK_PAGES", "https://tom444555.github.io/druckwerk/")   # zum Testen umstellbar
LAGER = {"t": 0, "liste": []}
NETZ = {"an": False, "port": 8787}
LAUF = {}      # id -> {stufe, anteil, text, fertig, fehler, name}
STROM_DATEI = ORDNER / "strom.json"
STROM = {"jetzt": None, "fehler": "", "gen": {}, "ruhe": 0}     # letzter Messwert der Steckdose
VERLAUF_DATEI = ORDNER / "strom_verlauf.json"                  # Watt über die Zeit, letzte 48 Stunden
KURVEN = ORDNER / "kurven"                                     # je fertigem Druck eine Kurve (<id>.json)
VERLAUF = []                                                   # [Zeit, Watt]
SPERRE = threading.RLock()
TAKT = float(os.environ.get("DRUCKWERK_TAKT", 15))             # Sekunden zwischen zwei Abfragen des Druckers
TAKT_STROM = min(TAKT, 5)                                      # die Steckdose wird öfter gefragt (feinerer Verlauf)
PREIS = 35.0                                                   # ct/kWh, solange Tom keinen eigenen Preis einträgt
RUHT = re.compile(r"ready|idle|completed|cancel|error|^$", re.I)


def lade():
    try:
        return json.loads(DATEI.read_text())
    except Exception:
        return {}


def merke(d):
    ORDNER.mkdir(parents=True, exist_ok=True)
    DATEI.write_text(json.dumps(d, indent=1))
    try:
        os.chmod(DATEI, 0o600)
    except OSError:
        pass


def drucker(pfad, daten=None, zeit=8):
    """POST JSON an den Drucker; serialNumber/checkCode kommen aus der Datei."""
    c = lade()
    if not c.get("ip"):
        raise RuntimeError("Drucker ist noch nicht eingerichtet.")
    host, _, port = c["ip"].partition(":")
    koerper = {"serialNumber": c.get("serial", ""), "checkCode": c.get("check", "")}
    koerper.update(daten or {})
    v = http.client.HTTPConnection(host, int(port or 8898), timeout=zeit)
    try:
        v.request("POST", pfad, json.dumps(koerper), {"Content-Type": "application/json"})
        a = v.getresponse()
        roh = a.read()
    finally:
        v.close()
    if not roh.strip():
        return {"code": -1, "message": "Leere Antwort – Seriennummer prüfen."}
    return json.loads(roh)      # Kopfzeile der Firmware ist falsch geschrieben, Inhalt ist JSON


def lager():
    """Auftragsliste aus dem öffentlichen Lager (60 s gemerkt)."""
    if time.time() - LAGER["t"] > 60 or not LAGER["liste"]:
        with urllib.request.urlopen(PAGES + "auftraege/index.json", timeout=20) as q:
            roh = json.loads(q.read())
        aus = []
        for a in roh:
            if a.get("drucker") != "c5pro" or not a.get("gcode"):
                continue
            aus.append({"ordner": a["ordner"], "titel": a.get("titel") or a.get("name") or a["gcode"], "projekt": a.get("gruppe_titel") or "",
                        "nr": a.get("nr") or 0, "gcode": a["gcode"], "zeit": a.get("zeit", ""), "datum": a.get("datum", ""),
                        "bild": PAGES + "auftraege/" + a["ordner"] + "/" + a["vorschau"] if a.get("vorschau") else "",
                        "koepfe": [f"Kopf {k.get('slot')}: {k.get('material', '')} {k.get('farbe', '')}".strip() for k in a.get("slots") or []]})
        aus.sort(key=lambda a: (a["datum"], a["projekt"], -a["nr"]), reverse=True)
        LAGER.update(t=time.time(), liste=aus)
    return LAGER["liste"]


def adressen():
    """Unter welchen Adressen andere Geräte im Heimnetz die Brücke erreichen."""
    if not NETZ["an"]:
        return []
    aus = []
    name = socket.gethostname().split(".")[0]
    if name:
        aus.append(f"http://{name}.local:{NETZ['port']}")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.0.2.1", 9))          # schickt nichts, verrät nur die eigene Netz-Adresse
        aus.append(f"http://{s.getsockname()[0]}:{NETZ['port']}")
        s.close()
    except OSError:
        pass
    return aus


# ---------------------------------------------------------------- Strom (Shelly-Steckdose)
def shelly_hole(ip, pfad):
    with urllib.request.urlopen(f"http://{ip}{pfad}", timeout=4) as a:
        return json.loads(a.read())


def shelly():
    """Aktuelle Leistung (W) und Zählerstand (Wh) der Steckdose. Gen2/Gen3 über RPC, alter Plug S über /meter/0."""
    ip = lade().get("shelly", "")
    if not ip:
        return None
    if ip not in STROM["gen"]:
        STROM["gen"][ip] = int(shelly_hole(ip, "/shelly").get("gen") or 1)
    if STROM["gen"][ip] >= 2:
        d = shelly_hole(ip, "/rpc/Switch.GetStatus?id=0")
        if "aenergy" not in d:
            raise RuntimeError("Diese Steckdose misst keinen Strom.")
        return {"w": float(d.get("apower") or 0), "wh": float(d["aenergy"].get("total") or 0), "an": bool(d.get("output", True)), "t": time.time()}
    d = shelly_hole(ip, "/meter/0")                              # Gen1: total in Watt-Minuten
    return {"w": float(d.get("power") or 0), "wh": float(d.get("total") or 0) / 60, "an": True, "t": time.time()}


def verlauf(von, bis, n=480):
    """Messpunkte zwischen von und bis als [Zeit, Mittel, Tief, Hoch]; über n Punkte wird je Abschnitt zusammengefasst
    (Spitzen bleiben als Tief/Hoch erhalten)."""
    pts = [p for p in list(VERLAUF) if von <= p[0] <= bis]
    if len(pts) <= n:
        return [[p[0], p[1], p[1], p[1]] for p in pts]
    schritt, aus, i = (pts[-1][0] - pts[0][0]) / n or 1, [], 0
    while i < len(pts):
        grenze, t, ws = pts[i][0] + schritt, 0, []
        while i < len(pts) and pts[i][0] < grenze:
            t += pts[i][0]
            ws.append(pts[i][1])
            i += 1
        aus.append([round(t / len(ws), 1), round(sum(ws) / len(ws), 1), min(ws), max(ws)])
    return aus


def verlauf_merke():
    try:
        ORDNER.mkdir(parents=True, exist_ok=True)
        VERLAUF_DATEI.write_text(json.dumps(VERLAUF))
    except OSError:
        pass


def strom_lade():
    try:
        d = json.loads(STROM_DATEI.read_text())
    except Exception:
        d = {}
    d.setdefault("drucke", [])
    d.setdefault("laufend", None)
    return d


def strom_merke(d):
    ORDNER.mkdir(parents=True, exist_ok=True)
    STROM_DATEI.write_text(json.dumps(d, indent=1))


def preis():
    try:
        return float(lade().get("preis") or PREIS)
    except (TypeError, ValueError):
        return PREIS


def passend(name):
    """Sucht zur Druckdatei den Auftrag im Lager (für Titel und den Link in die App)."""
    try:
        return next((x for x in lager() if x["gcode"] == name or x["gcode"].rsplit(".", 1)[0] == name.rsplit(".", 1)[0]), None)
    except Exception:
        return None


def strom_start(name, art, ordner=""):
    with SPERRE:
        m = shelly()
        if not m:
            raise RuntimeError("Die Steckdose ist noch nicht eingerichtet.")
        d = strom_lade()
        if d["laufend"]:
            raise RuntimeError("Es läuft schon eine Messung.")
        a = next((x for x in lager_still() if x["ordner"] == ordner), None) if ordner else passend(name)
        d["laufend"] = {"id": uuid.uuid4().hex[:8], "name": name or (a["titel"] if a else "Druck"), "titel": a["titel"] if a else "",
                        "ordner": a["ordner"] if a else "", "start": time.time(), "wh0": m["wh"], "max_w": m["w"], "art": art}
        strom_merke(d)
        return d["laufend"]


def lager_still():
    try:
        return lager()
    except Exception:
        return []


def strom_ende(grund=""):
    with SPERRE:
        d = strom_lade()
        l = d["laufend"]
        if not l:
            raise RuntimeError("Es läuft keine Messung.")
        m = shelly()
        wh = m["wh"] - l["wh0"]
        e = {k: l[k] for k in ("id", "name", "titel", "ordner", "start", "art")}
        e.update(ende=time.time(), wh=round(max(wh, 0), 1), max_w=round(max(l["max_w"], m["w"])), preis=preis(), grund=grund)
        e["ct"] = round(e["wh"] / 1000 * e["preis"], 1)
        if wh < 0:
            e["unsicher"] = "Der Zähler der Steckdose wurde während des Drucks zurückgesetzt."
        d["drucke"].insert(0, e)
        d["drucke"] = d["drucke"][:300]
        d["laufend"] = None
        strom_merke(d)
        try:                                                      # Kurve dieses Drucks aufheben (der Verlauf selbst reicht nur 48 h zurück)
            KURVEN.mkdir(parents=True, exist_ok=True)
            (KURVEN / f"{e['id']}.json").write_text(json.dumps(verlauf(e["start"] - 60, e["ende"] + 60)))
            verlauf_merke()
        except OSError:
            pass
        return e


def strom_stand():
    c = lade()
    if not c.get("shelly"):
        return {"ok": False, "leer": True, "text": "Noch keine Steckdose eingerichtet – unten „Einrichten“ ausfüllen.", "preis": preis()}
    d = strom_lade()
    m, l = STROM["jetzt"], d["laufend"]
    a = {"ok": bool(m) and not STROM["fehler"], "text": STROM["fehler"], "jetzt": m, "preis": preis(), "preis_fest": bool(c.get("preis")),
         "drucker": bool(c.get("ip")), "drucke": d["drucke"][:40], "laufend": None}
    if l:
        wh = max((m["wh"] if m else l["wh0"]) - l["wh0"], 0)
        a["laufend"] = dict(l, wh=round(wh, 1), ct=round(wh / 1000 * preis(), 1))
    return a


def waechter():
    """Fragt Steckdose und Drucker regelmäßig ab; beginnt und beendet die Messung mit dem Druck."""
    try:
        VERLAUF.extend(p for p in json.loads(VERLAUF_DATEI.read_text()) if p[0] > time.time() - 48 * 3600)
    except Exception:
        pass
    runde, dran = 0, 0
    while True:
        try:
            c = lade()
            if c.get("shelly"):
                try:
                    m = shelly()
                    STROM.update(jetzt=m, fehler="")
                    VERLAUF.append([round(m["t"], 1), round(m["w"], 1)])
                    runde += 1
                    if runde % 24 == 0:                           # alle zwei Minuten sichern, Altes abschneiden
                        while VERLAUF and VERLAUF[0][0] < time.time() - 48 * 3600:
                            VERLAUF.pop(0)
                        verlauf_merke()
                except Exception as e:
                    m = None
                    STROM["gen"].pop(c["shelly"], None)
                    STROM["fehler"] = f"Steckdose nicht erreichbar ({e})."
                with SPERRE:
                    d = strom_lade()
                    l = d["laufend"]
                    if l and m and m["w"] > l.get("max_w", 0):
                        l["max_w"] = m["w"]
                        strom_merke(d)
                if m and c.get("ip") and time.time() >= dran:
                    dran = time.time() + TAKT - 0.05
                    try:
                        s = status()
                    except Exception:
                        s = None                                  # Drucker aus oder nicht erreichbar: nichts ändern
                    if s and s.get("ok"):
                        druckt = bool(s["datei"]) and not RUHT.search(s["zustand"] or "")
                        if druckt:
                            STROM["ruhe"] = 0
                            if not l:
                                strom_start(s["datei"], "auto")
                        elif l and l["art"] == "auto":
                            STROM["ruhe"] += 1
                            if STROM["ruhe"] >= 2:                # zweimal hintereinander fertig gemeldet
                                strom_ende(s["zustand"] or "")
                                STROM["ruhe"] = 0
        except Exception:
            pass
        time.sleep(TAKT_STROM)


FEHLER = {-2: "Der Drucker lehnt ab: „Nur LAN“-Modus am Drucker einschalten (Netzwerk-Einstellungen).",
          1: "Seriennummer oder Check Code stimmen nicht.",
          2: "Der Drucker ist beschäftigt.", 3: "Die Datei liegt nicht auf dem Drucker."}


def klartext(a):
    k = a.get("code", -1)
    return FEHLER.get(k, f"{a.get('message', 'Unbekannte Antwort')} (Code {k})")


def status():
    a = drucker("/detail")
    if a.get("code") != 0:
        return {"ok": False, "text": klartext(a)}
    d = a.get("detail", a)
    anteil = d.get("printProgress") or 0
    if anteil > 1.0001:
        anteil /= 100
    return {"ok": True, "name": d.get("name") or d.get("model") or "Drucker", "firmware": d.get("firmwareVersion", ""),
            "zustand": d.get("status", ""), "datei": d.get("printFileName", ""), "anteil": anteil,
            "rest_s": d.get("estimatedTime") or 0, "schicht": d.get("printLayer"), "schichten": d.get("targetPrintLayer"),
            "koepfe": d.get("nozzleTemps") or [], "koepfe_soll": d.get("nozzleTargetTemps") or [],
            "bett": d.get("platTemp"), "bett_soll": d.get("platTargetTemp"), "kammer": d.get("chamberTemp"),
            "fehler": d.get("errorCode", ""), "dauer_s": d.get("printDuration") or 0,
            "tuer": d.get("doorStatus", ""), "licht": d.get("lightStatus", ""), "luft": d.get("tvoc"),
            "luefter": d.get("coolingFanSpeed"), "kammerluefter": d.get("chamberFanSpeed"),
            "filament_m": d.get("cumulativeFilament"), "druckzeit_min": d.get("cumulativePrintTime"),
            "vorschau": bool(d.get("printFileThumbUrl")), "spulen": spulen(d.get("matlStationInfo") or {}),
            "kamera": d.get("cameraStreamUrl") or f"http://{lade()['ip'].partition(':')[0]}:8080/?action=stream"}


def spulen(m):
    """Köpfe so, wie der Drucker sie meldet (matlStationInfo): Material, Farbe, ob Filament drin ist, welcher gerade druckt."""
    akt = m.get("currentSlot")
    return [{"kopf": x.get("slotId"), "material": x.get("materialName", ""), "farbe": x.get("materialColor", ""),
             "voll": bool(x.get("hasFilament")), "aktiv": x.get("slotId") == akt} for x in (m.get("slotInfos") or [])]


def vorschau():
    """Vorschaubild des laufenden Drucks. Zuerst die Adresse aus /detail (printFileThumbUrl, GET),
    sonst /gcodeThumb mit dem Dateinamen (laut API-Doku, Antwort imageData als Base64). Beides am Gerät UNBESTÄTIGT."""
    d = drucker("/detail").get("detail", {})
    url = d.get("printFileThumbUrl") or ""
    if url.startswith("http"):
        try:
            with urllib.request.urlopen(url, timeout=6) as r:
                b = r.read()
            if b[:4] == b"\x89PNG" or b[:2] == b"\xff\xd8":
                return b
        except Exception:
            pass
    name = d.get("printFileName") or ""
    if name:
        a = drucker("/gcodeThumb", {"fileName": name})
        if a.get("imageData"):
            return base64.b64decode(a["imageData"])
    return None


def kamera_url():
    c = lade()
    if c.get("kamera"):
        return c["kamera"]
    ip = (c.get("ip") or "").partition(":")[0]
    return f"http://{ip}:8080/?action=stream" if ip else ""


def kamera_status():
    try:
        return status() if lade().get("serial") else None
    except Exception:
        return None


def hochladen(lid, url, name):
    """Datei von Pages holen und an den Drucker schicken – OHNE zu starten."""
    L = LAUF[lid]
    tmp = None
    try:
        if not url.startswith(QUELLEN_FEST + (PAGES,)):
            raise RuntimeError("Diese Adresse ist keine Druckwerk-Datei.")
        name = re.sub(r"[^A-Za-z0-9._-]", "_", name or url.rsplit("/", 1)[-1].split("?")[0])
        if not name.lower().endswith((".gcode", ".3mf")):
            raise RuntimeError("Nur .gcode oder .3mf.")
        L.update(stufe="laden", text="Hole die Datei aus dem Lager …", name=name)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".teil")
        with urllib.request.urlopen(url, timeout=60) as q:
            ges = int(q.headers.get("Content-Length") or 0)
            n = 0
            while True:
                b = q.read(1 << 18)
                if not b:
                    break
                tmp.write(b)
                n += len(b)
                L["anteil"] = n / ges * 0.5 if ges else 0
        tmp.close()
        gr = os.path.getsize(tmp.name)
        if gr < 200:
            raise RuntimeError("Die Datei ist leer.")
        c = lade()
        host, _, port = c["ip"].partition(":")
        grenze = "----druckwerk" + uuid.uuid4().hex
        kopf = (f"--{grenze}\r\nContent-Disposition: form-data; name=\"gcodeFile\"; filename=\"{name}\"\r\n"
                "Content-Type: application/octet-stream\r\n\r\n").encode()
        fuss = f"\r\n--{grenze}--\r\n".encode()
        L.update(stufe="senden", text="Schicke die Datei an den Drucker …")
        v = http.client.HTTPConnection(host, int(port or 8898), timeout=120)
        try:
            v.putrequest("POST", "/uploadGcode")
            for k, w in (("serialNumber", c.get("serial", "")), ("checkCode", c.get("check", "")), ("fileSize", str(gr)),
                         ("printNow", "false"), ("levelingBeforePrint", "false"), ("flowCalibration", "false"),
                         ("timeLapseVideo", "false"), ("useMatlStation", "false"), ("gcodeToolCnt", "0"),
                         ("Content-Type", f"multipart/form-data; boundary={grenze}"),
                         ("Content-Length", str(len(kopf) + gr + len(fuss)))):
                v.putheader(k, w)
            v.endheaders()
            v.send(kopf)
            n = 0
            with open(tmp.name, "rb") as f:
                while True:
                    b = f.read(1 << 18)
                    if not b:
                        break
                    v.send(b)
                    n += len(b)
                    L["anteil"] = 0.5 + n / gr * 0.5
            v.send(fuss)
            roh = v.getresponse().read()
        finally:
            v.close()
        a = json.loads(roh) if roh.strip() else {"code": -1, "message": "Leere Antwort"}
        if a.get("code") != 0:
            raise RuntimeError(klartext(a))
        L.update(stufe="fertig", anteil=1, fertig=True, text=f"„{name}“ liegt auf dem Drucker ({gr / 1e6:.1f} MB). Noch nicht gestartet.")
    except Exception as e:
        L.update(stufe="fehler", fertig=True, fehler=str(e), text=str(e))
    finally:
        if tmp:
            try:
                os.unlink(tmp.name)
            except OSError:
                pass


SEITE = r"""<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Druckwerk-Brücke</title><style>
body{font:16px -apple-system,system-ui,sans-serif;margin:0;background:#f2f2f7;color:#1c1c1e}
main{max-width:520px;margin:0 auto;padding:16px}h1{font-size:22px;margin:8px 0 14px}h2{font-size:15px;margin:0 0 8px;color:#6b6b70;font-weight:600}
.k{background:#fff;border-radius:14px;padding:14px;margin:0 0 14px}
label{display:block;font-size:13px;color:#6b6b70;margin:8px 0 3px}input[type=text]{width:100%;box-sizing:border-box;font:inherit;padding:9px;border:1px solid #d1d1d6;border-radius:9px}
button{font:inherit;font-weight:600;border:0;border-radius:11px;padding:11px 14px;background:#0a84ff;color:#fff;margin:8px 8px 0 0}
button.z{background:#e5e5ea;color:#1c1c1e}button.r{background:#ff3b30}button:disabled{opacity:.4}
.b{height:8px;background:#e5e5ea;border-radius:4px;overflow:hidden;margin:8px 0}.b i{display:block;height:100%;background:#0a84ff;width:0}
.t{display:flex;gap:8px;flex-wrap:wrap;font-size:14px}.t span{background:#f2f2f7;border-radius:8px;padding:5px 8px}
.z2{display:flex;gap:10px;align-items:center;padding:8px 0;border-top:1px solid #e5e5ea;cursor:pointer}.z2 img{width:54px;height:42px;object-fit:contain;background:#f2f2f7;border-radius:8px}.z2 b{display:block;color:#1c1c1e;font-size:15px}
.h{font-size:13px;color:#6b6b70;margin:6px 0 0}
.gz{display:flex;align-items:baseline;gap:10px;margin:2px 0 8px}.gz b{font-size:30px;letter-spacing:-.5px;font-variant-numeric:tabular-nums}.gz span{font-size:14px;font-weight:600}
.ka{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:0 0 8px}.ka div{background:#f2f2f7;border-radius:10px;padding:7px 8px;font-size:11px;color:#6b6b70}.ka b{display:block;font-size:14px;color:#1c1c1e;font-variant-numeric:tabular-nums;white-space:nowrap}
.w{display:flex;gap:6px;margin:12px 0 6px}.w button{margin:0;padding:6px 12px;font-size:14px;background:#e5e5ea;color:#1c1c1e}.w button.an{background:#1c1c1e;color:#fff}
.dk{display:flex;gap:12px;align-items:center}.dk img{width:76px;height:76px;object-fit:contain;background:#f2f2f7;border-radius:10px;flex:none}
.dk .n{font-weight:600;word-break:break-word}.pz{font-size:30px;font-weight:700;letter-spacing:-.5px;font-variant-numeric:tabular-nums}
#kRahmen{position:relative;overflow:hidden;background:#000;border-radius:10px;aspect-ratio:4/3}#kRahmen img{position:absolute;left:0;top:0;width:100%;display:block}
.kz{display:flex;align-items:center;gap:10px;padding:9px 0;border-top:1px solid #e5e5ea;font-size:15px}.kz:first-of-type{border-top:0}
.pk{width:22px;height:22px;border-radius:50%;flex:none;box-shadow:inset 0 0 0 1px rgba(0,0,0,.15)}.pk.leer{background:repeating-linear-gradient(45deg,#e5e5ea 0 4px,#fff 4px 8px)!important}
.kz .m{flex:1}.kz .m small{display:block;color:#6b6b70;font-size:12px}.kz .tp{font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap}
.ak{font-size:11px;font-weight:700;color:#fff;background:#0a84ff;border-radius:6px;padding:2px 6px;margin-left:6px}
.ka.k3{grid-template-columns:repeat(3,1fr)}.rot{color:#c0271d}
#wBild{display:block;width:100%;height:220px;touch-action:pan-y}#wBild text{font:11px -apple-system,system-ui,sans-serif;fill:#6b6b70}.f{color:#c0271d}.g{color:#1c7c3a}
</style><main><h1>Druckwerk-Brücke</h1>
<div class="k" id="auftrag" hidden><h2>Druckdatei</h2><div id="aName" style="font-weight:600"></div><div id="aKopf" class="h"></div>
<div class="b"><i id="aBalken"></i></div><div id="aText" class="h"></div>
<button id="aHoch">Auf den Drucker laden</button>
<div id="aStart" hidden><label><input type="checkbox" id="aNiv" checked> vorher nivellieren</label>
<label><input type="checkbox" id="aFrei"> Platte ist leer, Köpfe 1–4 sind wie im Bericht bestückt</label>
<button id="aDruck" disabled>Jetzt drucken</button></div></div>
<div class="k"><h2>Druck</h2><div class="dk"><img id="sBild" hidden alt=""><div style="flex:1;min-width:0"><div id="sText">…</div><div class="pz" id="sPz"></div></div></div>
<div class="b"><i id="sBalken"></i></div><div class="ka" id="sWerte"></div><div id="sFehler" class="h f"></div>
<div id="sKnopf" hidden><button class="z" data-a="pause">Pause</button><button class="z" data-a="continue">Weiter</button><button class="r" data-a="cancel">Abbrechen</button></div></div>
<div class="k"><h2>Kamera</h2><div id="kRahmen"><img id="kBild" alt="Kamera"></div><div id="kText" class="h"></div>
<button class="z" id="kAn">Kamera aus</button><button class="z" id="kVoll">Vollbild</button><a href="/kamera" class="h" style="margin-left:4px;white-space:nowrap">Ausschnitt ›</a>
<h2 style="margin-top:14px">Zeitraffer</h2><div id="zText" class="h" style="margin-top:0"></div>
<button id="zLos">Aufnahme starten</button><button class="z" id="zHalt" hidden>Beenden und Video bauen</button>
<label style="color:#1c1c1e;font-size:14px;margin-top:10px"><input type="checkbox" id="zAuto"> automatisch mit jedem Druck (je Schicht ein Bild)</label>
<div id="zListe"></div></div>
<div class="k"><h2>Köpfe</h2><div id="kpListe" class="h">…</div></div>
<div class="k"><h2>Kammer</h2><div class="ka k3" id="kaWerte"></div><div id="kaZaehler" class="h"></div></div>
<div class="k"><h2>Strom</h2><div id="wText">…</div><div id="wLauf" class="h"></div>
<div id="wHand"><button class="z" id="wStart">Messung starten</button><button class="z" id="wEnde" hidden>Messung beenden</button></div>
<div class="w" id="wWahl"><button data-r="lauf">Druck</button><button data-r="1">1 h</button><button data-r="6">6 h</button><button data-r="24">24 h</button></div>
<div id="wTitel" class="h" style="font-weight:600"></div><div class="gz"><b id="wGross"></b><span id="wPfeil"></span></div><div class="ka" id="wWerte"></div>
<svg id="wBild" role="img" aria-label="Leistung in Watt über die Zeit"></svg><div id="wLeer" class="h" hidden></div>
<div id="wListe"></div><div id="wSumme" class="h"></div></div>
<div class="k"><h2>Aus dem Lager</h2><input type="text" id="lSuch" placeholder="Suchen …"><div id="lager" class="h">…</div></div>
<div class="k"><h2>Auf dem Drucker</h2><div id="liste" class="h">…</div></div>
<div class="k" id="andere" hidden><h2>Auf iPad und iPhone öffnen</h2><div id="aAdr"></div><p class="h">Im selben WLAN in Safari öffnen und „Zum Home-Bildschirm“ wählen. Der Mac muss an sein.</p><a id="aApp" class="h" target="_blank" rel="noopener">Diese Brücke in der Druckwerk-App merken</a></div>
<details class="k" id="ein"><summary><b>Einrichten</b></summary>
<label>Adresse des Druckers (IP)</label><input type="text" id="eIp" placeholder="192.168.178.50">
<label>Seriennummer</label><input type="text" id="eSn"><label>Check Code</label><input type="text" id="eCc">
<button id="eOk">Speichern und prüfen</button><div id="eText" class="h"></div>
<p class="h">Alle drei stehen am Drucker in den Netzwerk-Einstellungen. Sie bleiben nur auf diesem Rechner.</p>
<label>Adresse der Shelly-Steckdose (IP)</label><input type="text" id="eSh" placeholder="192.168.178.60">
<label>Strompreis in Cent je kWh</label><input type="text" id="ePr" inputmode="decimal" placeholder="35">
<button id="eShOk">Steckdose speichern und prüfen</button><div id="eShText" class="h"></div>
<p class="h">Die Adresse steht in der Shelly-App beim Gerät unter Einstellungen → Geräteinformationen. Am Router eine feste Adresse vergeben, sonst ändert sie sich.</p></details>
</main><script>
const $=i=>document.getElementById(i),P=new URLSearchParams(location.search);
const ruf=(p,d)=>fetch(p,{method:d?"POST":"GET",headers:{"Content-Type":"application/json"},body:d?JSON.stringify(d):undefined}).then(r=>r.json());
const zeit=s=>{s=Math.round(s/60);return s>=60?Math.floor(s/60)+" h "+(s%60)+" min":s+" min"};
let datei=P.get("datei"),name=P.get("name")||"",oben="",ordner="",LG=[],kam="";
function waehle(a){ordner=a.ordner;datei="";name=a.gcode;oben="";$("auftrag").hidden=false;$("aName").textContent=a.titel+(a.zeit?" · "+a.zeit:"");$("aKopf").textContent=a.koepfe.join(" · ");
 $("aBalken").style.width="0";$("aText").textContent="";$("aText").className="h";$("aHoch").disabled=false;$("aStart").hidden=true;$("aFrei").checked=false;$("aDruck").disabled=true;scrollTo({top:0,behavior:"smooth"})}
function zeige(){const q=$("lSuch").value.toLowerCase(),z=$("lager");z.textContent="";
 LG.filter(a=>(a.titel+" "+a.projekt+" "+a.ordner).toLowerCase().includes(q)).slice(0,40).forEach(a=>{const d=document.createElement("div");d.className="z2";
  const i=document.createElement("img");i.loading="lazy";i.src=a.bild;i.alt="";const t=document.createElement("div"),b=document.createElement("b");b.textContent=a.titel;
  t.append(b,document.createTextNode([a.projekt,a.zeit,a.datum].filter(Boolean).join(" · ")));d.append(i,t);d.onclick=()=>waehle(a);z.append(d)})}
$("lSuch").oninput=zeige;
ruf("/api/lager").then(l=>{if(l.adressen&&l.adressen.length){$("andere").hidden=false;l.adressen.forEach(x=>{const d=document.createElement("div");d.style.fontWeight="600";d.textContent=x;$("aAdr").append(d)});
  $("aApp").href="https://tom444555.github.io/druckwerk/#bruecke="+encodeURIComponent(l.adressen[0])}
 if(!l.ok){$("lager").textContent=l.text;return}LG=l.liste;zeige()});
// Kamera: läuft von selbst, Ausschnitt wie auf /kamera gewählt
let kAn=true,AUS=null;
function kZeig(){const b=$("kBild"),r=$("kRahmen"),nw=b.naturalWidth||4,nh=b.naturalHeight||3;
 if(AUS){r.style.aspectRatio=(AUS[2]*nw)+"/"+(AUS[3]*nh);b.style.width=(100/AUS[2])+"%";b.style.left=(-AUS[0]/AUS[2]*100)+"%";b.style.top=(-AUS[1]/AUS[3]*100)+"%"}
 else{r.style.aspectRatio=nw+"/"+nh;b.style.width="100%";b.style.left="0";b.style.top="0"}}
function kStart(){$("kBild").src="/kamera/stream?"+Date.now()}
$("kBild").onload=kZeig;$("kBild").onerror=()=>{if(kAn)setTimeout(kStart,2000)};
$("kAn").onclick=()=>{kAn=!kAn;$("kRahmen").hidden=!kAn;$("kAn").textContent=kAn?"Kamera aus":"Kamera an";if(kAn)kStart();else $("kBild").removeAttribute("src")};
$("kVoll").onclick=()=>{const r=$("kRahmen");(r.requestFullscreen||r.webkitRequestFullscreen||(()=>{location.href="/kamera"})).call(r)};
async function kamZ(){try{const s=await ruf("/api/kamera"),k=s.kamera,z=s.zeitraffer;
 if(JSON.stringify(z.aus||null)!=JSON.stringify(AUS)){AUS=z.aus||null;kZeig()}
 $("kText").textContent=k.laeuft?"Kamera läuft"+(AUS?" · Ausschnitt "+Math.round(AUS[2]*100)+" %":""):(k.fehler||"Kamera verbindet …");
 $("zText").textContent=z.an?"● Aufnahme läuft"+(z.text?" · "+z.text:"")+" · "+z.bilder+" Bilder":(z.text||"Bereit.")+(s.ffmpeg?"":" Ohne ffmpeg gibt es AVI statt MP4.");
 $("zLos").hidden=z.an;$("zHalt").hidden=!z.an;$("zAuto").checked=z.auto;
 const l=await ruf("/api/zeitraffer/liste"),L=$("zListe");L.textContent="";l.liste.slice(0,3).forEach(x=>{const d=document.createElement("div");d.className="z2";d.style.cursor="default";
  const t=document.createElement("div");t.style.flex="1";const b=document.createElement("b");b.textContent=x.id.replace("_"," · ").replace(/(\d\d)(\d\d)\d\d$/,"$1:$2")+(x.name?" · "+x.name:"");t.append(b,document.createTextNode(x.bilder+" Bilder"));d.append(t);
  if(x.video){const a=document.createElement("a");a.href="/zeitraffer/"+x.id+"/"+x.video;a.setAttribute("download","");a.textContent="Video laden";a.className="h";d.append(a)}
  else{const c=document.createElement("button");c.className="z";c.style.margin="0";c.textContent="Video bauen";c.onclick=()=>ruf("/api/zeitraffer/bauen",{id:x.id}).then(kamZ);d.append(c)}L.append(d)});
 if(l.liste.length>3){const a=document.createElement("a");a.href="/kamera";a.className="h";a.textContent="Alle "+l.liste.length+" Aufnahmen ›";L.append(a)}}catch(e){}}
$("zLos").onclick=()=>ruf("/api/zeitraffer/start",{modus:"schicht",alle:10}).then(kamZ);
$("zHalt").onclick=()=>ruf("/api/zeitraffer/stopp",{}).then(kamZ);
$("zAuto").onchange=()=>ruf("/api/zeitraffer/auto",{an:$("zAuto").checked,modus:"schicht",alle:10}).then(kamZ);
if(datei){$("auftrag").hidden=false;$("aName").textContent=P.get("titel")||name||datei}
let bildDatei="";
const kachel=(Z,w)=>{const K=$(Z);K.textContent="";w.forEach(([a,b,c])=>{const d=document.createElement("div"),e=document.createElement("b");e.textContent=b;if(c)e.className=c;d.append(a,e);K.append(d)})};
const uhrzeit=s=>new Date(Date.now()+s*1000).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
const grad=(i,s)=>Math.round(i)+"°"+(s?" / "+Math.round(s)+"°":"");
const NAMEN={printing:"druckt",pausing:"pausiert",paused:"pausiert",ready:"bereit",idle:"bereit",completed:"fertig",cancel:"abgebrochen",busy:"beschäftigt",heating:"heizt auf",error:"Fehler"};
async function stand(){try{const s=await ruf("/api/status");
 if(!s.ok){$("sText").innerHTML='<span class="f"></span>';$("sText").firstChild.textContent=s.text;$("sKnopf").hidden=true;if(s.leer)$("ein").open=true;return}
 const laeuft=s.zustand&&!/ready|idle|completed|cancel/i.test(s.zustand),zu=NAMEN[(s.zustand||"").toLowerCase()]||s.zustand||"?";
 $("sText").innerHTML="";const n=document.createElement("div");n.className="n";n.textContent=laeuft&&s.datei?s.datei.replace(/\.gcode$/,""):s.name;
 $("sText").append(n,document.createTextNode(s.name+" · "+zu));$("sPz").textContent=laeuft?Math.floor(s.anteil*1000)/10+" %":"";
 $("sBalken").style.width=(laeuft?s.anteil*100:0)+"%";$("sKnopf").hidden=!laeuft;const pa=/paus/i.test(s.zustand||"");document.querySelector('[data-a="pause"]').hidden=pa;document.querySelector('[data-a="continue"]').hidden=!pa;
 const B=$("sBild");if(laeuft&&s.vorschau&&s.datei!=bildDatei){bildDatei=s.datei;B.onerror=()=>{B.hidden=true};B.onload=()=>{B.hidden=false};B.src="/api/vorschau?"+Date.now()}if(!laeuft){B.hidden=true;bildDatei=""}
 kachel("sWerte",laeuft?[["Schicht",(s.schicht||0)+" / "+(s.schichten||"?")],["Noch",s.rest_s?zeit(s.rest_s):"–"],["Fertig um",s.rest_s?uhrzeit(s.rest_s):"–"],["Läuft seit",s.dauer_s?zeit(s.dauer_s):"–"]]:[]);
 $("sWerte").style.display=laeuft?"grid":"none";$("sFehler").textContent=s.fehler?"Fehlercode am Drucker: "+s.fehler:"";
 // Köpfe: Farbe und Material, wie der Drucker sie meldet
 const K=$("kpListe");K.textContent="";K.className="";const sp=s.spulen||[];
 (sp.length?sp:(s.koepfe||[]).map((_,i)=>({kopf:i+1}))).forEach(x=>{const i=(x.kopf||1)-1,d=document.createElement("div");d.className="kz";
  const p=document.createElement("span");p.className="pk"+(x.voll===false?" leer":"");p.style.background=x.farbe||"#c7c7cc";
  const m=document.createElement("div");m.className="m";m.textContent="Kopf "+(i+1);if(x.aktiv&&laeuft){const a=document.createElement("span");a.className="ak";a.textContent="druckt";m.append(a)}
  const sm=document.createElement("small");sm.textContent=x.voll===false?"leer":(x.material||"");m.append(sm);
  const t=document.createElement("span");t.className="tp";const ist=(s.koepfe||[])[i],soll=(s.koepfe_soll||[])[i];t.textContent=ist!=null?grad(ist,soll):"";d.append(p,m,t);K.append(d)});
 // Kammer
 const auf=v=>v=="open"?"offen":v=="close"?"zu":v||"–",lf=v=>v==null?"–":Math.round(v)+" %";
 kachel("kaWerte",[["Bett",s.bett!=null?grad(s.bett,s.bett_soll):"–"],["Kammer",s.kammer!=null&&s.kammer>-50?Math.round(s.kammer)+"°":"–"],["Tür",auf(s.tuer),s.tuer=="open"&&laeuft?"rot":""],
  ["Licht",s.licht=="open"?"an":s.licht=="close"?"aus":"–"],["Lüfter Teil",lf(s.luefter)],["Lüfter Kammer",lf(s.kammerluefter)]]);
 $("kaZaehler").textContent=(s.luft!=null?"Luftwert (TVOC): "+s.luft+" · ":"")+(s.filament_m!=null?"Bisher "+Math.round(s.filament_m).toLocaleString("de-DE")+" m Filament":"")+
  (s.druckzeit_min?" · "+Math.round(s.druckzeit_min/60).toLocaleString("de-DE")+" h gedruckt (vermutlich Minuten-Zähler)":"");
}catch(e){$("sText").textContent="Brücke antwortet nicht."}}
async function liste(){try{const l=await ruf("/api/liste");const z=$("liste");z.textContent="";
 if(!l.ok){z.textContent=l.text;return}if(!l.dateien.length){z.textContent="Keine Dateien.";return}
 l.dateien.slice(0,12).forEach(n=>{const d=document.createElement("div");d.textContent=n;z.append(d)})}catch(e){}}
$("aHoch").onclick=async()=>{$("aHoch").disabled=true;const a=await ruf("/api/hochladen",ordner?{ordner}:{url:datei,name});
 if(!a.ok){$("aText").textContent=a.text;$("aText").className="h f";$("aHoch").disabled=false;return}
 const t=setInterval(async()=>{const l=await ruf("/api/lauf?id="+a.id);$("aBalken").style.width=(l.anteil*100)+"%";$("aText").textContent=l.text;
  if(l.fertig){clearInterval(t);if(l.fehler){$("aText").className="h f";$("aHoch").disabled=false}else{$("aText").className="h g";oben=l.name;$("aStart").hidden=false;liste()}}},500)};
$("aFrei").onchange=()=>$("aDruck").disabled=!$("aFrei").checked;
$("aDruck").onclick=async()=>{$("aDruck").disabled=true;const a=await ruf("/api/drucken",{name:oben,nivellieren:$("aNiv").checked});
 $("aText").textContent=a.text;$("aText").className="h "+(a.ok?"g":"f");if(!a.ok)$("aDruck").disabled=false;stand()};
document.querySelectorAll("#sKnopf button").forEach(b=>b.onclick=async()=>{if(b.dataset.a=="cancel"&&!confirm("Druck wirklich abbrechen?"))return;await ruf("/api/steuern",{aktion:b.dataset.a});stand()});
$("eOk").onclick=async()=>{const a=await ruf("/api/einrichten",{ip:$("eIp").value.trim(),serial:$("eSn").value.trim(),check:$("eCc").value.trim()});
 $("eText").textContent=a.text;$("eText").className="h "+(a.ok?"g":"f");stand();liste()};
ruf("/api/einrichtung").then(e=>{$("eIp").value=e.ip||"";$("eSn").value=e.serial||"";if(!e.ip)$("ein").open=true});
const kwh=w=>(w/1000).toLocaleString("de-DE",{minimumFractionDigits:w<1000?3:2,maximumFractionDigits:w<1000?3:2})+" kWh";
const eur=c=>(c/100).toLocaleString("de-DE",{minimumFractionDigits:2,maximumFractionDigits:2})+" €";
const tag=t=>new Date(t*1000).toLocaleString("de-DE",{day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"});
async function strom(){try{const s=await ruf("/api/strom");const w=$("wText"),z=$("wListe");
 if(s.leer){w.textContent=s.text;$("wHand").hidden=true;return}
 $("wHand").hidden=false;
 if(!s.ok||!s.jetzt){w.innerHTML='<span class="f"></span>';w.firstChild.textContent=s.text||"Steckdose antwortet noch nicht."}
 else w.textContent="Jetzt "+Math.round(s.jetzt.w)+" W"+(s.jetzt.an?"":" · Steckdose ist aus")+" · "+String(s.preis).replace(".",",")+" ct/kWh"+(s.preis_fest?"":" (angenommen – unter „Einrichten“ ändern)");
 const l=s.laufend;$("wStart").hidden=!!l;$("wEnde").hidden=!l;if(!!l!=lief||!wahl){const neu=!!l&&!lief;lief=!!l;if(neu||!wahl||wahl.r=="lauf")wahl=null;kurve()}
 $("wLauf").textContent=l?"Messung läuft: "+(l.titel||l.name)+" · seit "+zeit(Date.now()/1000-l.start)+" · "+kwh(l.wh)+" · "+eur(l.ct)+(l.art=="auto"?" · endet von selbst mit dem Druck":"")
  :(s.drucker?"Beginnt von selbst, sobald der Drucker druckt.":"Ohne eingerichteten Drucker: Messung von Hand starten und beenden.");
 z.textContent="";let sw=0,sc=0;s.drucke.forEach(d=>{sw+=d.wh;sc+=d.ct;const e=document.createElement("div");e.className="z2";e.style.cursor="default";
  const t=document.createElement("div");t.style.flex="1";t.style.cursor="pointer";t.title="Verlauf dieses Drucks zeigen";t.onclick=()=>{wahl={id:d.id,titel:(d.titel||d.name)+" · "+tag(d.start)};kurve();$("wWahl").scrollIntoView({behavior:"smooth",block:"nearest"})};const b=document.createElement("b");b.textContent=(d.titel||d.name)+" · "+eur(d.ct);
  t.append(b,document.createTextNode(tag(d.start)+" · "+zeit(d.ende-d.start)+" · "+kwh(d.wh)+" · höchstens "+d.max_w+" W"+(d.unsicher?" · unsicher: "+d.unsicher:"")));e.append(t);
  if(d.ordner){const a=document.createElement("a");a.textContent="In die App";a.className="h";a.target="_blank";a.rel="noopener";
   a.href="https://tom444555.github.io/druckwerk/#strom="+encodeURIComponent([d.ordner,d.wh,d.ct,Math.round(d.ende),Math.round(d.ende-d.start)].join("|"));e.append(a)}
  const x=document.createElement("button");x.className="z";x.textContent="✕";x.style.cssText="margin:0;padding:4px 9px";x.onclick=async()=>{if(confirm("Diese Messung löschen?")){await ruf("/api/strom/loeschen",{id:d.id});strom()}};e.append(x);z.append(e)});
 $("wSumme").textContent=s.drucke.length?s.drucke.length+" Drucke zusammen: "+kwh(sw)+" · "+eur(sc):"";
}catch(e){$("wText").textContent="Brücke antwortet nicht."}}
// Verlauf: Watt über die Zeit (eine Linie, Fadenkreuz beim Darüberfahren)
let wahl=null,PT=[],MASS=null,lief=false;const uhr=t=>new Date(t*1000).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
const NS="http://www.w3.org/2000/svg",el=(n,a,txt)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(txt!=null)e.textContent=txt;return e};
const z1=w=>w.toLocaleString("de-DE",{minimumFractionDigits:1,maximumFractionDigits:1});
function zeichne(){const s=$("wBild"),B=s.clientWidth||340,H=220,l=44,r=10,o=22,u=24;s.setAttribute("viewBox","0 0 "+B+" "+H);s.textContent="";MASS=null;
 PT=PT.map(p=>p.length<4?[p[0],p[1],p[1],p[1]]:p);const da=PT.length>1;$("wLeer").hidden=da;s.style.display=da?"block":"none";$("wWerte").style.display=da?"grid":"none";
 if(!da){$("wGross").textContent="";$("wPfeil").textContent="";$("wLeer").textContent=wahl&&wahl.id?"Zu diesem Druck gibt es keinen Verlauf (vor dem Einbau gemessen)."
  :"Noch zu wenige Werte – der Verlauf beginnt mit dem Start der Brücke, alle 5 Sekunden kommt ein Punkt dazu.";return}
 const LU=LUECKE(),hoch=Math.max(...PT.map(p=>p[3])),tief=Math.min(...PT.map(p=>p[2])),ih=PT.findIndex(p=>p[3]==hoch);let fl=0,dau=0;
 for(let i=1;i<PT.length;i++){const dt=PT[i][0]-PT[i-1][0];if(dt<=LU){fl+=(PT[i][1]+PT[i-1][1])/2*dt;dau+=dt}}
 const mittel=dau?fl/dau:PT[0][1],wh=fl/3600,letzt=PT[PT.length-1][1],live=!(wahl&&wahl.id),ab=letzt-mittel;
 $("wGross").textContent=z1(live?letzt:mittel)+" W";const pf=$("wPfeil");
 if(live){pf.textContent=(Math.abs(ab)<0.5?"● im Mittel":(ab>0?"▲ ":"▼ ")+z1(Math.abs(ab))+" W "+(ab>0?"über":"unter")+" Mittel");pf.style.color=Math.abs(ab)<0.5?"#6b6b70":ab>0?"#c0271d":"#1c7c3a"}
 else{pf.textContent="im Mittel";pf.style.color="#6b6b70"}
 const K=$("wWerte");K.textContent="";[["Hoch",z1(hoch)+" W"],["Tief",z1(tief)+" W"],["Mittel",z1(mittel)+" W"],["Verbrauch",kwh(wh)]].forEach(([a,b])=>{const d=document.createElement("div"),e=document.createElement("b");e.textContent=b;d.append(a,e);K.append(d)});
 const stufe=[20,40,80,100,200,400,600,800,1000,1200,1600,2000,2400,3200].find(x=>x>=hoch*1.06)||Math.ceil(hoch/1000)*1000,t0=PT[0][0],t1=PT[PT.length-1][0],sp=t1-t0||1;
 const X=t=>l+(t-t0)/sp*(B-l-r),Y=w=>o+(1-w/stufe)*(H-o-u),f=n=>n.toFixed(1);
 const df=el("defs",{}),lg=el("linearGradient",{id:"wVerl",x1:0,y1:0,x2:0,y2:1});lg.append(el("stop",{offset:"0","stop-color":"#0a84ff","stop-opacity":.30}),el("stop",{offset:"1","stop-color":"#0a84ff","stop-opacity":.02}));df.append(lg);s.append(df);
 for(let i=0;i<=4;i++){const y=Y(stufe*i/4);s.append(el("line",{x1:l,x2:B-r,y1:y,y2:y,stroke:i?"#ececf0":"#c7c7cc","stroke-width":1}),el("text",{x:l-7,y:y+4,"text-anchor":"end"},stufe*i/4+(i==4?" W":"")))}
 const schritt=[30,60,120,300,600,900,1800,3600,7200,14400,21600,43200].find(x=>sp/x<=Math.max(2,Math.floor((B-l-r)/74)))||86400,vers=new Date().getTimezoneOffset()*60;
 for(let t=Math.ceil((t0-vers)/schritt)*schritt+vers;t<=t1;t+=schritt){const x=X(t);s.append(el("line",{x1:x,x2:x,y1:H-u,y2:H-u+4,stroke:"#c7c7cc","stroke-width":1}),
  el("text",{x:Math.min(Math.max(x,l+16),B-r-16),y:H-6,"text-anchor":"middle"},new Date(t*1000).toLocaleTimeString("de-DE",schritt<60?{hour:"2-digit",minute:"2-digit",second:"2-digit"}:{hour:"2-digit",minute:"2-digit"})))}
 const teile=[];let akt=[];PT.forEach((p,i)=>{if(i&&p[0]-PT[i-1][0]>LU){teile.push(akt);akt=[]}akt.push(p)});teile.push(akt);
 let lin="",fla="",band="",spanne=false;teile.forEach(T=>{if(T.length<2)return;lin+="M"+T.map(p=>f(X(p[0]))+" "+f(Y(p[1]))).join("L");
  fla+="M"+f(X(T[0][0]))+" "+f(Y(0))+"L"+T.map(p=>f(X(p[0]))+" "+f(Y(p[1]))).join("L")+"L"+f(X(T[T.length-1][0]))+" "+f(Y(0))+"Z";
  if(T.some(p=>p[3]-p[2]>0.5)){spanne=true;band+="M"+T.map(p=>f(X(p[0]))+" "+f(Y(p[3]))).join("L")+"L"+T.slice().reverse().map(p=>f(X(p[0]))+" "+f(Y(p[2]))).join("L")+"Z"}});
 s.append(el("path",{d:fla,fill:"url(#wVerl)"}));if(spanne)s.append(el("path",{d:band,fill:"#0a84ff","fill-opacity":.22}));
 s.append(el("path",{d:lin,fill:"none",stroke:"#0a84ff","stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"}));
 const ym=Y(mittel);s.append(el("line",{x1:l,x2:B-r,y1:ym,y2:ym,stroke:"#6b6b70","stroke-width":1,"stroke-dasharray":"4 4"}),el("text",{x:B-r,y:ym-5,"text-anchor":"end",style:"font-weight:600"},"Ø "+Math.round(mittel)+" W"));
 const xh=X(PT[ih][0]),yh=Y(hoch);s.append(el("circle",{cx:xh,cy:yh,r:4,fill:"#fff",stroke:"#0a84ff","stroke-width":2}),el("text",{x:Math.min(Math.max(xh,l+24),B-r-24),y:yh-8,"text-anchor":"middle",style:"font-weight:600;fill:#1c1c1e"},"Hoch "+Math.round(hoch)+" W"));
 const g=el("g",{visibility:"hidden"});g.append(el("line",{y1:o,y2:H-u,stroke:"#8e8e93","stroke-width":1}),el("circle",{r:4.5,fill:"#0a84ff",stroke:"#fff","stroke-width":2}),el("rect",{y:0,height:20,rx:6,fill:"#1c1c1e"}),el("text",{y:14,"text-anchor":"middle",style:"fill:#fff;font-weight:600"}));s.append(g);MASS={X,Y,g,B,l,r,sek:sp<=7200}}
function LUECKE(){const a=[];for(let i=1;i<PT.length;i++)a.push(PT[i][0]-PT[i-1][0]);a.sort((x,y)=>x-y);return Math.max(60,(a[a.length>>1]||5)*5)}
function zeig(e){if(!MASS)return;const b=$("wBild").getBoundingClientRect(),x=(e.clientX-b.left)*MASS.B/b.width;let n=PT[0],ab=1e9;PT.forEach(p=>{const a=Math.abs(MASS.X(p[0])-x);if(a<ab){ab=a;n=p}});
 const g=MASS.g,px=MASS.X(n[0]),txt=new Date(n[0]*1000).toLocaleTimeString("de-DE",MASS.sek?{hour:"2-digit",minute:"2-digit",second:"2-digit"}:{hour:"2-digit",minute:"2-digit"})+" · "+z1(n[1])+" W"+(n[3]-n[2]>0.5?" ("+Math.round(n[2])+"–"+Math.round(n[3])+")":""),
  br=txt.length*6.4+14,tx=Math.min(Math.max(px,br/2+2),MASS.B-br/2-2);
 g.children[0].setAttribute("x1",px);g.children[0].setAttribute("x2",px);g.children[1].setAttribute("cx",px);g.children[1].setAttribute("cy",MASS.Y(n[1]));
 g.children[2].setAttribute("x",tx-br/2);g.children[2].setAttribute("width",br);g.children[3].setAttribute("x",tx);g.children[3].textContent=txt;g.setAttribute("visibility","visible")}
$("wBild").addEventListener("pointermove",zeig);$("wBild").addEventListener("pointerdown",zeig);$("wBild").addEventListener("pointerleave",()=>MASS&&MASS.g.setAttribute("visibility","hidden"));
async function kurve(){try{if(!wahl)wahl=lief?{r:"lauf"}:{r:"1"};if(wahl.r=="lauf"&&!lief)wahl={r:"1"};
 document.querySelectorAll("#wWahl button").forEach(b=>{b.classList.toggle("an",b.dataset.r==wahl.r);if(b.dataset.r=="lauf")b.hidden=!lief});
 $("wTitel").textContent=wahl.id?wahl.titel:wahl.r=="lauf"?"Laufende Messung":"Letzte "+(wahl.r=="1"?"Stunde":wahl.r+" Stunden");
 const a=await ruf("/api/strom/verlauf?"+(wahl.id?"id="+wahl.id:wahl.r=="lauf"?"lauf=1":"h="+wahl.r));PT=a.punkte||[];zeichne()}catch(e){}}
document.querySelectorAll("#wWahl button").forEach(b=>b.onclick=()=>{wahl={r:b.dataset.r};kurve()});
addEventListener("resize",zeichne);setInterval(()=>{if(wahl&&!wahl.id&&!(MASS&&MASS.g.getAttribute("visibility")=="visible"))kurve()},5000);
$("wStart").onclick=async()=>{const n=prompt("Was wird gedruckt?",$("aName").textContent||"");if(n===null)return;const a=await ruf("/api/strom/start",{name:n.trim(),ordner});if(!a.ok)alert(a.text);strom()};
$("wEnde").onclick=async()=>{const a=await ruf("/api/strom/ende",{});if(!a.ok)alert(a.text);strom()};
$("eShOk").onclick=async()=>{const a=await ruf("/api/strom/einrichten",{shelly:$("eSh").value.trim(),preis:$("ePr").value.trim()});
 $("eShText").textContent=a.text;$("eShText").className="h "+(a.ok?"g":"f");strom()};
ruf("/api/einrichtung").then(e=>{$("eSh").value=e.shelly||"";$("ePr").value=e.preis||""});
stand();liste();strom();kStart();kamZ();setInterval(stand,4000);setInterval(strom,5000);setInterval(kamZ,4000);
</script></html>"""


class Anfrage(BaseHTTPRequestHandler):
    server_version = "DruckwerkBruecke/1"

    def log_message(self, *a):
        pass

    def antwort(self, d, code=200, art="application/json"):
        roh = d.encode() if isinstance(d, str) else json.dumps(d).encode()
        self.send_response(code)
        self.send_header("Content-Type", art + "; charset=utf-8")
        self.send_header("Content-Length", str(len(roh)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(roh)

    def kamera_strom(self):
        """Verteilt das Kamerabild als MJPEG an diesen Zuschauer; die Brücke hält nur eine Verbindung zum Drucker."""
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=bild")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        kamera.K["zuschauer"] += 1
        nr = 0
        try:
            while True:
                b, nr2 = kamera.warte_bild(nr, 15)
                if not b or nr2 == nr:
                    continue
                nr = nr2
                self.wfile.write(b"--bild\r\nContent-Type: image/jpeg\r\nContent-Length: " + str(len(b)).encode() + b"\r\n\r\n" + b + b"\r\n")
                self.wfile.flush()
        except Exception:
            pass
        finally:
            kamera.K["zuschauer"] -= 1
            kamera.K["zuletzt"] = time.time()

    def eigen(self):
        """Nur Aufrufe von der eigenen Seite annehmen (keine fremde Webseite darf den Drucker steuern)."""
        o = self.headers.get("Origin")
        return bool(o) and urllib.parse.urlsplit(o).netloc == self.headers.get("Host")

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path == "/":
                return self.antwort(SEITE, art="text/html")
            if u.path == "/kamera":
                return self.antwort(kamera.SEITE, art="text/html")
            if u.path == "/kamera/stream":
                return self.kamera_strom()
            if u.path == "/kamera/bild":
                b = kamera.K["bild"]
                kamera.K["zuletzt"] = time.time()
                if not b:
                    b, _ = kamera.warte_bild(0, 8)
                if not b:
                    return self.antwort({"ok": False, "text": kamera.K["fehler"] or "Noch kein Bild."}, 503)
                self.send_response(200); self.send_header("Content-Type", "image/jpeg"); self.send_header("Content-Length", str(len(b)))
                self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b); return
            if u.path == "/api/roh":      # Rohdaten des Druckers (z. B. ob der VDS-Trockner gemeldet wird); Seriennummer wird ausgeblendet
                r = drucker("/detail")
                def weg(o):
                    if isinstance(o, dict): return {k: ("…" if k.lower() in ("serialnumber", "sn", "checkcode", "macaddr", "mac") else weg(v)) for k, v in o.items()}
                    if isinstance(o, list): return [weg(v) for v in o]
                    return o
                b = json.dumps(weg(r), ensure_ascii=False, indent=1).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            if u.path == "/api/vorschau":
                try:
                    b = vorschau()
                except Exception:
                    b = None
                if not b:
                    return self.antwort({"ok": False}, 404)
                self.send_response(200); self.send_header("Content-Type", "image/png" if b[:4] == b"\x89PNG" else "image/jpeg")
                self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b); return
            if u.path == "/api/kamera":
                return self.antwort(kamera.stand())
            if u.path == "/api/zeitraffer/liste":
                return self.antwort({"ok": True, "liste": kamera.liste()})
            m = re.fullmatch(r"/zeitraffer/(\d{4}-\d\d-\d\d_\d{6})/(zeitraffer\.(mp4|avi))", u.path)
            if m:
                f = kamera.ORDNER / m.group(1) / m.group(2)
                if not f.exists():
                    return self.antwort({"ok": False, "text": "Gibt es nicht."}, 404)
                self.send_response(200); self.send_header("Content-Type", "video/mp4" if m.group(3) == "mp4" else "video/x-msvideo")
                self.send_header("Content-Length", str(f.stat().st_size))
                self.send_header("Content-Disposition", f'attachment; filename="Zeitraffer_{m.group(1)}.{m.group(3)}"'); self.end_headers()
                with open(f, "rb") as q:
                    shutil.copyfileobj(q, self.wfile)
                return
            if u.path == "/api/einrichtung":
                c = lade()
                return self.antwort({"ip": c.get("ip", ""), "serial": c.get("serial", ""), "check": bool(c.get("check")),
                                     "shelly": c.get("shelly", ""), "preis": str(c.get("preis") or "").replace(".", ",")})
            if u.path == "/api/strom":
                return self.antwort(strom_stand())
            if u.path == "/api/strom/verlauf":
                kid, jetzt = q.get("id", [""])[0], time.time()
                if kid:
                    if not re.fullmatch(r"[0-9a-f]{8}", kid):
                        return self.antwort({"ok": False, "punkte": []})
                    try:
                        return self.antwort({"ok": True, "punkte": json.loads((KURVEN / f"{kid}.json").read_text())})
                    except Exception:
                        return self.antwort({"ok": True, "punkte": []})
                if q.get("lauf"):
                    l = strom_lade()["laufend"]
                    return self.antwort({"ok": True, "punkte": verlauf(l["start"] - 60, jetzt) if l else []})
                try:
                    h = min(max(float(q.get("h", ["1"])[0]), 0.1), 48)
                except ValueError:
                    h = 1
                return self.antwort({"ok": True, "punkte": verlauf(jetzt - h * 3600, jetzt)})
            if u.path == "/api/status":
                if not lade().get("ip"):
                    return self.antwort({"ok": False, "leer": True, "text": "Noch nicht eingerichtet – unten „Einrichten“ ausfüllen."})
                return self.antwort(status())
            if u.path == "/api/liste":
                a = drucker("/gcodeList")
                if a.get("code") != 0:
                    return self.antwort({"ok": False, "text": klartext(a)})
                return self.antwort({"ok": True, "dateien": a.get("gcodeList") or []})
            if u.path == "/api/lager":
                try:
                    return self.antwort({"ok": True, "liste": lager(), "adressen": adressen()})
                except Exception as e:
                    return self.antwort({"ok": False, "text": f"Lager nicht erreichbar ({e}).", "adressen": adressen()})
            if u.path == "/api/lauf":
                return self.antwort(LAUF.get(q.get("id", [""])[0], {"fertig": True, "fehler": "unbekannt", "text": "Unbekannter Lauf", "anteil": 0}))
            self.antwort({"ok": False, "text": "Gibt es nicht."}, 404)
        except Exception as e:
            self.antwort({"ok": False, "text": f"Drucker nicht erreichbar ({e}). Ist er an und im selben Netz?"})

    def do_POST(self):
        if not self.eigen() or "json" not in (self.headers.get("Content-Type") or ""):
            return self.antwort({"ok": False, "text": "Abgelehnt."}, 403)
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            p = self.path
            if p == "/api/zeitraffer/start":
                return self.antwort({"ok": True, "id": kamera.start(d.get("modus", "schicht"), d.get("alle", 10), str(d.get("name", "")))})
            if p == "/api/zeitraffer/stopp":
                kamera.stopp()
                return self.antwort({"ok": True})
            if p == "/api/zeitraffer/auto":
                kamera.Z.update(auto=bool(d.get("an")), modus=d.get("modus", "schicht") if d.get("modus") in ("schicht", "zeit") else "schicht",
                                alle=max(1.0, float(d.get("alle") or 10)))
                c = lade(); c["zeitraffer_auto"] = kamera.Z["auto"]; c["zeitraffer_modus"] = kamera.Z["modus"]; c["zeitraffer_alle"] = kamera.Z["alle"]; merke(c)
                return self.antwort({"ok": True})
            if p == "/api/kamera/ausschnitt":
                kamera.Z["aus"] = kamera.ausschnitt_ok(d.get("aus")) if d.get("aus") else None
                c = lade(); c["kamera_ausschnitt"] = kamera.Z["aus"]; merke(c)
                return self.antwort({"ok": True, "aus": kamera.Z["aus"]})
            if p == "/api/zeitraffer/bauen":
                i = str(d.get("id", ""))
                if not re.fullmatch(r"\d{4}-\d\d-\d\d_\d{6}", i):
                    return self.antwort({"ok": False, "text": "Unbekannt."})
                threading.Thread(target=kamera.baue, args=(i,), daemon=True).start()
                return self.antwort({"ok": True})
            if p == "/api/einrichten":
                c = lade()
                c.update(ip=d.get("ip", ""), serial=d.get("serial", ""))
                if d.get("check"):
                    c["check"] = d["check"]
                merke(c)
                s = status()
                return self.antwort({"ok": s["ok"], "text": f"Verbunden mit {s['name']} (Firmware {s['firmware']})." if s["ok"] else s["text"]})
            if p == "/api/strom/einrichten":
                ip = re.sub(r"^https?://|/.*$", "", d.get("shelly", "").strip())
                if ip and not re.fullmatch(r"[\w.\-]+(:\d+)?", ip):
                    return self.antwort({"ok": False, "text": "Das ist keine Adresse (Beispiel: 192.168.178.60)."})
                try:
                    pr = float(str(d.get("preis") or "0").replace(",", "."))
                except ValueError:
                    return self.antwort({"ok": False, "text": "Strompreis bitte als Zahl in Cent, z. B. 34,5."})
                if pr and not 1 <= pr <= 200:
                    return self.antwort({"ok": False, "text": "Strompreis in Cent je kWh angeben (z. B. 34,5)."})
                c = lade()
                c.update(shelly=ip, preis=pr or None)
                merke(c)
                STROM.update(jetzt=None, fehler="")
                if not ip:
                    return self.antwort({"ok": True, "text": "Steckdose entfernt."})
                try:
                    m = shelly()
                    STROM["jetzt"] = m
                    return self.antwort({"ok": True, "text": f"Steckdose gefunden: gerade {m['w']:.0f} W, Zähler {m['wh'] / 1000:.2f} kWh."})
                except Exception as e:
                    STROM["gen"].pop(ip, None)
                    return self.antwort({"ok": False, "text": f"Steckdose nicht erreichbar ({e}). Adresse und WLAN prüfen."})
            if p in ("/api/strom/start", "/api/strom/ende", "/api/strom/loeschen"):
                try:
                    if p.endswith("start"):
                        strom_start(str(d.get("name", ""))[:80], "hand", str(d.get("ordner", "")))
                    elif p.endswith("ende"):
                        strom_ende("von Hand")
                    else:
                        with SPERRE:
                            s = strom_lade()
                            s["drucke"] = [x for x in s["drucke"] if x.get("id") != d.get("id")]
                            strom_merke(s)
                            if re.fullmatch(r"[0-9a-f]{8}", str(d.get("id", ""))):
                                (KURVEN / f"{d['id']}.json").unlink(missing_ok=True)
                    return self.antwort({"ok": True})
                except Exception as e:
                    return self.antwort({"ok": False, "text": str(e)})
            if p == "/api/hochladen":
                if not lade().get("ip"):
                    return self.antwort({"ok": False, "text": "Erst den Drucker einrichten."})
                lid = uuid.uuid4().hex[:10]
                LAUF[lid] = {"stufe": "start", "anteil": 0, "text": "…", "fertig": False, "fehler": "", "name": ""}
                url, name = d.get("url", ""), d.get("name", "")
                if d.get("ordner"):
                    a = next((x for x in lager() if x["ordner"] == d["ordner"]), None)
                    if not a:
                        return self.antwort({"ok": False, "text": "Diesen Auftrag gibt es im Lager nicht."})
                    url, name = PAGES + "auftraege/" + a["ordner"] + "/" + urllib.parse.quote(a["gcode"]), a["gcode"]
                threading.Thread(target=hochladen, args=(lid, url, name), daemon=True).start()
                return self.antwort({"ok": True, "id": lid})
            if p == "/api/drucken":
                a = drucker("/printGcode", {"fileName": d.get("name", ""), "levelingBeforePrint": bool(d.get("nivellieren", True)),
                                            "flowCalibration": False, "timeLapseVideo": False})
                return self.antwort({"ok": a.get("code") == 0, "text": "Druck gestartet." if a.get("code") == 0 else klartext(a)})
            if p == "/api/steuern":
                akt = d.get("aktion")
                if akt not in ("pause", "continue", "cancel"):
                    return self.antwort({"ok": False, "text": "Unbekannt."})
                a = drucker("/control", {"payload": {"cmd": "jobCtl_cmd", "args": {"jobID": "", "action": akt}}})
                return self.antwort({"ok": a.get("code") == 0, "text": klartext(a) if a.get("code") else "Gesendet."})
            self.antwort({"ok": False, "text": "Gibt es nicht."}, 404)
        except Exception as e:
            self.antwort({"ok": False, "text": f"Drucker nicht erreichbar ({e})."})


def main():
    ap = argparse.ArgumentParser(description="Druckwerk-Brücke zum Creator 5 Pro")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--netz", action="store_true", help="auch für andere Geräte im Heimnetz (iPad) erreichbar machen")
    ap.add_argument("--still", action="store_true", help="keinen Browser öffnen")
    a = ap.parse_args()
    NETZ.update(an=a.netz, port=a.port)
    srv = ThreadingHTTPServer(("0.0.0.0" if a.netz else "127.0.0.1", a.port), Anfrage)
    print(f"Druckwerk-Brücke läuft: http://localhost:{a.port}   (beenden mit Ctrl+C)")
    for x in adressen():
        print(f"  iPad / iPhone im selben WLAN: {x}")
    if not a.netz:
        print("  Nur an diesem Rechner. Für iPad und iPhone mit --netz starten.")
    threading.Thread(target=waechter, daemon=True).start()
    c = lade()
    kamera.Z.update(auto=bool(c.get("zeitraffer_auto")), modus=c.get("zeitraffer_modus", "schicht"), alle=float(c.get("zeitraffer_alle", 10)),
                    aus=kamera.ausschnitt_ok(c["kamera_ausschnitt"]) if c.get("kamera_ausschnitt") else None)
    kamera.los(kamera_status, kamera_url)
    if not a.still:
        threading.Timer(0.6, lambda: webbrowser.open(f"http://localhost:{a.port}")).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")


if __name__ == "__main__":
    main()
