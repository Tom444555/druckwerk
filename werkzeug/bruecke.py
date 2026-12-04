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
import argparse, http.client, json, os, re, socket, sys, tempfile, threading, time, urllib.parse, urllib.request, uuid, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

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
TAKT = float(os.environ.get("DRUCKWERK_TAKT", 15))             # Sekunden zwischen zwei Abfragen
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


def verlauf(von, bis, n=360):
    """Messpunkte zwischen von und bis, auf höchstens n Punkte gemittelt."""
    pts = [p for p in list(VERLAUF) if von <= p[0] <= bis]
    if len(pts) <= n:
        return pts
    schritt, aus, i = (pts[-1][0] - pts[0][0]) / n or 1, [], 0
    while i < len(pts):
        grenze, t, w, k = pts[i][0] + schritt, 0, 0, 0
        while i < len(pts) and pts[i][0] < grenze:
            t, w, k, i = t + pts[i][0], w + pts[i][1], k + 1, i + 1
        aus.append([round(t / k), round(w / k, 1)])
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
    runde = 0
    while True:
        try:
            c = lade()
            if c.get("shelly"):
                try:
                    m = shelly()
                    STROM.update(jetzt=m, fehler="")
                    VERLAUF.append([round(m["t"]), round(m["w"], 1)])
                    runde += 1
                    if runde % 8 == 0:                            # alle zwei Minuten sichern, Altes abschneiden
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
                if m and c.get("ip"):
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
        time.sleep(TAKT)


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
            "fehler": d.get("errorCode", ""),
            "kamera": d.get("cameraStreamUrl") or f"http://{lade()['ip'].partition(':')[0]}:8080/?action=stream"}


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
.w{display:flex;gap:6px;margin:12px 0 6px}.w button{margin:0;padding:6px 12px;font-size:14px;background:#e5e5ea;color:#1c1c1e}.w button.an{background:#1c1c1e;color:#fff}
#wBild{display:block;width:100%;height:170px;touch-action:pan-y}#wBild text{font:11px -apple-system,system-ui,sans-serif;fill:#6b6b70}.f{color:#c0271d}.g{color:#1c7c3a}
</style><main><h1>Druckwerk-Brücke</h1>
<div class="k" id="auftrag" hidden><h2>Druckdatei</h2><div id="aName" style="font-weight:600"></div><div id="aKopf" class="h"></div>
<div class="b"><i id="aBalken"></i></div><div id="aText" class="h"></div>
<button id="aHoch">Auf den Drucker laden</button>
<div id="aStart" hidden><label><input type="checkbox" id="aNiv" checked> vorher nivellieren</label>
<label><input type="checkbox" id="aFrei"> Platte ist leer, Köpfe 1–4 sind wie im Bericht bestückt</label>
<button id="aDruck" disabled>Jetzt drucken</button></div></div>
<div class="k"><h2>Drucker</h2><div id="sText">…</div><div class="b"><i id="sBalken"></i></div><div class="t" id="sTemp"></div>
<div id="sKnopf" hidden><button class="z" data-a="pause">Pause</button><button class="z" data-a="continue">Weiter</button><button class="r" data-a="cancel">Abbrechen</button></div></div>
<div class="k"><h2>Strom</h2><div id="wText">…</div><div id="wLauf" class="h"></div>
<div id="wHand"><button class="z" id="wStart">Messung starten</button><button class="z" id="wEnde" hidden>Messung beenden</button></div>
<div class="w" id="wWahl"><button data-r="lauf">Druck</button><button data-r="1">1 h</button><button data-r="6">6 h</button><button data-r="24">24 h</button></div>
<div id="wTitel" style="font-weight:600;font-size:14px"></div><div id="wWerte" class="h" style="margin:2px 0 4px"></div>
<svg id="wBild" role="img" aria-label="Leistung in Watt über die Zeit"></svg><div id="wLeer" class="h" hidden></div>
<div id="wListe"></div><div id="wSumme" class="h"></div></div>
<div class="k"><h2>Kamera</h2><button class="z" id="kAn" style="margin-top:0">Kamera zeigen</button><img id="kBild" hidden style="width:100%;border-radius:10px;margin-top:8px" alt=""></div>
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
$("kAn").onclick=()=>{const b=$("kBild");if(b.hidden){b.src=kam;b.hidden=false;$("kAn").textContent="Kamera aus"}else{b.removeAttribute("src");b.hidden=true;$("kAn").textContent="Kamera zeigen"}};
$("kBild").onerror=()=>{if(!$("kBild").hidden){$("kBild").hidden=true;$("kAn").textContent="Kamera nicht erreichbar – nochmal"}};
if(datei){$("auftrag").hidden=false;$("aName").textContent=P.get("titel")||name||datei}
async function stand(){try{const s=await ruf("/api/status");
 if(!s.ok){$("sText").innerHTML='<span class="f"></span>';$("sText").firstChild.textContent=s.text;$("sKnopf").hidden=true;if(s.leer)$("ein").open=true;return}
 const laeuft=s.zustand&&!/ready|idle|completed|cancel/i.test(s.zustand);
 $("sText").textContent=s.name+" · "+(s.zustand||"?")+(laeuft&&s.datei?" · "+s.datei+" · "+Math.round(s.anteil*100)+" %"+(s.rest_s?" · noch "+zeit(s.rest_s):""):"");
 kam=s.kamera||"";$("sBalken").style.width=(laeuft?s.anteil*100:0)+"%";$("sKnopf").hidden=!laeuft;
 const t=$("sTemp");t.textContent="";(s.koepfe||[]).forEach((w,i)=>{const e=document.createElement("span");e.textContent="Kopf "+(i+1)+": "+Math.round(w)+"° / "+Math.round((s.koepfe_soll||[])[i]||0)+"°";t.append(e)});
 if(s.bett!=null){const e=document.createElement("span");e.textContent="Bett: "+Math.round(s.bett)+"° / "+Math.round(s.bett_soll||0)+"°";t.append(e)}
 if(s.kammer!=null&&s.kammer>-50){const e=document.createElement("span");e.textContent="Kammer: "+Math.round(s.kammer)+"°";t.append(e)}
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
function zeichne(){const s=$("wBild"),B=s.clientWidth||340,H=170,l=48,r=8,o=10,u=22;s.setAttribute("viewBox","0 0 "+B+" "+H);s.textContent="";MASS=null;
 $("wLeer").hidden=PT.length>1;s.style.display=PT.length>1?"block":"none";
 if(PT.length<2){$("wWerte").textContent="";$("wLeer").textContent=wahl&&wahl.id?"Zu diesem Druck gibt es keinen Verlauf (vor dem Einbau gemessen)."
  :"Noch zu wenige Werte – der Verlauf beginnt mit dem Start der Brücke, alle 15 Sekunden kommt ein Punkt dazu.";return}
 const ws=PT.map(p=>p[1]),hoch=Math.max(...ws),tief=Math.min(...ws);let fl=0,dau=0;for(let i=1;i<PT.length;i++){const dt=PT[i][0]-PT[i-1][0];if(dt<=LUECKE()){fl+=(PT[i][1]+PT[i-1][1])/2*dt;dau+=dt}}
 $("wWerte").textContent="Hoch "+Math.round(hoch)+" W · Tief "+Math.round(tief)+" W · Mittel "+Math.round(dau?fl/dau:ws[0])+" W";
 const stufe=[50,100,200,300,400,600,800,1000,1500,2000,3000].find(x=>x>=hoch)||Math.ceil(hoch/1000)*1000,t0=PT[0][0],t1=PT[PT.length-1][0];
 const X=t=>l+(t-t0)/(t1-t0||1)*(B-l-r),Y=w=>o+(1-w/stufe)*(H-o-u);
 [0,.5,1].forEach(a=>{const y=Y(stufe*a);s.append(el("line",{x1:l,x2:B-r,y1:y,y2:y,stroke:"#e5e5ea","stroke-width":1}),el("text",{x:l-6,y:y+4,"text-anchor":"end"},Math.round(stufe*a)+(a==1?" W":"")))});
 [[t0,"start"],[(t0+t1)/2,"middle"],[t1,"end"]].forEach(([t,a])=>s.append(el("text",{x:X(t),y:H-6,"text-anchor":a},uhr(t))));
 let d="",fla="",an=null;PT.forEach((p,i)=>{const neu=i==0||p[0]-PT[i-1][0]>LUECKE();if(neu&&an!=null)fla+="L"+X(PT[i-1][0])+" "+Y(0)+"Z";
  if(neu){d+="M";fla+="M"+X(p[0])+" "+Y(0)+"L";an=i}else{d+="L";fla+="L"}d+=X(p[0])+" "+Y(p[1]);fla+=X(p[0])+" "+Y(p[1])});fla+="L"+X(t1)+" "+Y(0)+"Z";
 s.append(el("path",{d:fla,fill:"#0a84ff","fill-opacity":.12}),el("path",{d,fill:"none",stroke:"#0a84ff","stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"}));
 const g=el("g",{visibility:"hidden"});g.append(el("line",{y1:o,y2:H-u,stroke:"#8e8e93","stroke-width":1}),el("circle",{r:4,fill:"#0a84ff",stroke:"#fff","stroke-width":2}),el("rect",{y:0,height:18,rx:5,fill:"#1c1c1e"}),el("text",{y:13,"text-anchor":"middle",style:"fill:#fff;font-weight:600"}));s.append(g);MASS={X,Y,g,B,l,r}}
function LUECKE(){const a=[];for(let i=1;i<PT.length;i++)a.push(PT[i][0]-PT[i-1][0]);a.sort((x,y)=>x-y);return Math.max(90,(a[a.length>>1]||15)*4)}
function zeig(e){if(!MASS)return;const b=$("wBild").getBoundingClientRect(),x=(e.clientX-b.left)*MASS.B/b.width;let n=PT[0],ab=1e9;PT.forEach(p=>{const a=Math.abs(MASS.X(p[0])-x);if(a<ab){ab=a;n=p}});
 const g=MASS.g,px=MASS.X(n[0]),txt=uhr(n[0])+" · "+Math.round(n[1])+" W",br=txt.length*6.6+12,tx=Math.min(Math.max(px,MASS.l+br/2),MASS.B-MASS.r-br/2);
 g.children[0].setAttribute("x1",px);g.children[0].setAttribute("x2",px);g.children[1].setAttribute("cx",px);g.children[1].setAttribute("cy",MASS.Y(n[1]));
 g.children[2].setAttribute("x",tx-br/2);g.children[2].setAttribute("width",br);g.children[3].setAttribute("x",tx);g.children[3].textContent=txt;g.setAttribute("visibility","visible")}
$("wBild").addEventListener("pointermove",zeig);$("wBild").addEventListener("pointerdown",zeig);$("wBild").addEventListener("pointerleave",()=>MASS&&MASS.g.setAttribute("visibility","hidden"));
async function kurve(){try{if(!wahl)wahl=lief?{r:"lauf"}:{r:"1"};if(wahl.r=="lauf"&&!lief)wahl={r:"1"};
 document.querySelectorAll("#wWahl button").forEach(b=>{b.classList.toggle("an",b.dataset.r==wahl.r);if(b.dataset.r=="lauf")b.hidden=!lief});
 $("wTitel").textContent=wahl.id?wahl.titel:wahl.r=="lauf"?"Laufende Messung":"Letzte "+(wahl.r=="1"?"Stunde":wahl.r+" Stunden");
 const a=await ruf("/api/strom/verlauf?"+(wahl.id?"id="+wahl.id:wahl.r=="lauf"?"lauf=1":"h="+wahl.r));PT=a.punkte||[];zeichne()}catch(e){}}
document.querySelectorAll("#wWahl button").forEach(b=>b.onclick=()=>{wahl={r:b.dataset.r};kurve()});
addEventListener("resize",zeichne);setInterval(()=>{if(wahl&&!wahl.id&&!(MASS&&MASS.g.getAttribute("visibility")=="visible"))kurve()},15000);
$("wStart").onclick=async()=>{const n=prompt("Was wird gedruckt?",$("aName").textContent||"");if(n===null)return;const a=await ruf("/api/strom/start",{name:n.trim(),ordner});if(!a.ok)alert(a.text);strom()};
$("wEnde").onclick=async()=>{const a=await ruf("/api/strom/ende",{});if(!a.ok)alert(a.text);strom()};
$("eShOk").onclick=async()=>{const a=await ruf("/api/strom/einrichten",{shelly:$("eSh").value.trim(),preis:$("ePr").value.trim()});
 $("eShText").textContent=a.text;$("eShText").className="h "+(a.ok?"g":"f");strom()};
ruf("/api/einrichtung").then(e=>{$("eSh").value=e.shelly||"";$("ePr").value=e.preis||""});
stand();liste();strom();setInterval(stand,4000);setInterval(strom,5000);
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
    if not a.still:
        threading.Timer(0.6, lambda: webbrowser.open(f"http://localhost:{a.port}")).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")


if __name__ == "__main__":
    main()
