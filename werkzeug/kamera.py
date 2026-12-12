#!/usr/bin/env python3
"""Kamera und Zeitraffer für die Druckwerk-Brücke (12.12.2026, Toms Wunsch: Flash Studio bricht das Kamerabild nach
4 Minuten ab – im Browser direkt läuft es weiter; dazu Zeitraffer „mit besserer Qualität“).

Nur Python-Standardbibliothek (läuft auf Toms Mac). Wird von bruecke.py geladen.

- EINE Verbindung zum Drucker (MJPEG, http://<drucker>:8080/?action=stream), die Brücke verteilt die Bilder an alle,
  die zuschauen (Mac, iPad, iPhone). Reißt der Strom ab, verbindet sie sich von selbst neu (1 s, 2 s, 4 s … höchstens 10 s).
  Schaut niemand zu und läuft keine Aufnahme, wird die Verbindung nach 30 s geschlossen.
- Zeitraffer: die JPEG-Bilder der Kamera werden UNVERÄNDERT gespeichert (keine zweite Kompression).
  Modus „schicht“: ein Bild je Schicht (Schichtnummer aus /detail des Druckers – braucht den eingerichteten Drucker).
  Aus den Bildern der ersten 3 s nach dem Schichtwechsel wird das schärfste genommen (größte JPEG-Datei = am meisten
  Detail, wenig Bewegungsunschärfe). Modus „zeit“: alle N Sekunden ein Bild (geht ohne Seriennummer).
  Automatisch: startet mit dem Druck, endet, wenn der Drucker fertig meldet.
- Video: mit ffmpeg (falls auf dem Mac installiert: brew install ffmpeg) als MP4 H.264, CRF 16, langsame Voreinstellung,
  Entflimmern, 30 Bilder/s, letztes Bild 2 s stehen. Ohne ffmpeg: Motion-JPEG-AVI aus den Originalbildern (VLC, IINA).
Ablage: ~/.druckwerk/zeitraffer/<id>/ (Bilder, info.json, video). Nichts davon kommt ins Lager.
"""
import json, os, re, shutil, struct, subprocess, threading, time, urllib.request
from pathlib import Path

ORDNER = Path(os.environ.get("DRUCKWERK_ORDNER", Path.home() / ".druckwerk")) / "zeitraffer"
K = {"bild": None, "t": 0.0, "nr": 0, "fehler": "", "zuschauer": 0, "zuletzt": 0.0, "url": "", "laeuft": False}
Z = {"an": False, "id": "", "modus": "schicht", "alle": 10.0, "auto": False, "bilder": 0, "schicht": None,
     "text": "", "video": "", "baut": False, "start": 0.0, "name": "",
     "aus": None}   # Ausschnitt [x, y, b, h] als Anteil des Bildes (b = h, gleiches Seitenverhältnis) oder None
_sperre = threading.Condition()
_status = None          # wird von bruecke.py gesetzt: Funktion -> dict mit ok, schicht, datei, zustand
_url = None             # wird von bruecke.py gesetzt: Funktion -> Stream-Adresse oder ""
RUHT = re.compile(r"ready|idle|completed|cancel|error|^$", re.I)


def _lies_strom(url):
    """Liest einen MJPEG-Strom und legt jedes vollständige JPEG in K['bild'] ab."""
    r = urllib.request.urlopen(url, timeout=10)
    puffer = b""
    lies = getattr(r, "read1", r.read)          # read1 liefert sofort, was da ist (read(n) wartet auf n Bytes = Bilder kämen gebündelt)
    while True:
        teil = lies(65536)
        if not teil:
            raise IOError("Strom beendet")
        puffer += teil
        while True:
            a = puffer.find(b"\xff\xd8")
            if a < 0:
                puffer = puffer[-1:]
                break
            e = puffer.find(b"\xff\xd9", a + 2)
            if e < 0:
                puffer = puffer[a:]
                break
            bild = puffer[a:e + 2]
            puffer = puffer[e + 2:]
            with _sperre:
                K.update(bild=bild, t=time.time(), nr=K["nr"] + 1, fehler="")
                _sperre.notify_all()
        if not _gebraucht():
            return
        if len(puffer) > 8_000_000:
            puffer = b""


def _gebraucht():
    return K["zuschauer"] > 0 or Z["an"] or Z["auto"] or time.time() - K["zuletzt"] < 30


def _verbinder():
    pause = 1.0
    while True:
        if not _gebraucht():
            K["laeuft"] = False
            time.sleep(0.5)
            continue
        url = (_url() if _url else "") or ""
        K["url"] = url
        if not url:
            K["fehler"] = "Drucker-Adresse fehlt – in der Brücke unter „Einrichten“ die IP eintragen."
            time.sleep(2)
            continue
        try:
            K["laeuft"] = True
            _lies_strom(url)
            pause = 1.0
        except Exception as ex:
            K["fehler"] = f"Kamera getrennt ({ex}) – verbinde neu …"
            K["laeuft"] = False
            time.sleep(pause)
            pause = min(pause * 2, 10)


def warte_bild(nach_nr, zeit=5.0):
    with _sperre:
        _sperre.wait_for(lambda: K["nr"] > nach_nr, timeout=zeit)
        return K["bild"], K["nr"]


# ---------------------------------------------------------------- Zeitraffer

def _ordner(i):
    return ORDNER / i


def start(modus="schicht", alle=10.0, name=""):
    if Z["an"]:
        return Z["id"]
    i = time.strftime("%Y-%m-%d_%H%M%S")
    _ordner(i).mkdir(parents=True, exist_ok=True)
    Z.update(an=True, id=i, modus=modus if modus in ("schicht", "zeit") else "schicht", alle=max(1.0, float(alle)),
             bilder=0, schicht=None, text="Aufnahme läuft", video="", start=time.time(), name=name[:80])
    _info()
    return i


def _info(**extra):
    d = {"id": Z["id"], "name": Z["name"], "modus": Z["modus"], "alle": Z["alle"], "start": Z["start"], "bilder": Z["bilder"]}
    d.update(extra)
    p = _ordner(Z["id"]) / "info.json"
    alt = {}
    try:
        alt = json.loads(p.read_text())
    except Exception:
        pass
    alt.update(d)
    p.write_text(json.dumps(alt, indent=1))


def _speichere(bild):
    Z["bilder"] += 1
    (_ordner(Z["id"]) / f"{Z['bilder']:06d}.jpg").write_bytes(bild)


def stopp(bauen=True):
    if not Z["an"]:
        return
    Z["an"] = False
    i = Z["id"]
    _info(ende=time.time())
    if bauen and Z["bilder"] >= 2:
        threading.Thread(target=baue, args=(i,), daemon=True).start()
    else:
        Z["text"] = "Zu wenige Bilder für ein Video."


def _schaerfstes(sekunden=3.0):
    """Sammelt Bilder für ein paar Sekunden und gibt das mit der größten Datei zurück (= meiste Bildschärfe)."""
    best, nr, ende = None, K["nr"], time.time() + sekunden
    while time.time() < ende:
        b, nr = warte_bild(nr, ende - time.time())
        if b and (best is None or len(b) > len(best)):
            best = b
    return best or K["bild"]


def _aufnehmer():
    letzte_abfrage, letztes_bild = 0.0, 0.0
    while True:
        try:
            if Z["auto"] and _status and time.time() - letzte_abfrage > 5:
                letzte_abfrage = time.time()
                s = _status()
                if s and s.get("ok"):
                    druckt = bool(s.get("datei")) and not RUHT.search(s.get("zustand") or "")
                    if druckt and not Z["an"]:
                        start(Z["modus"], Z["alle"], s.get("datei") or "")
                    elif not druckt and Z["an"] and Z.get("_auto_lauf"):
                        stopp()
                    Z["_auto_lauf"] = Z["an"]
            if not Z["an"]:
                time.sleep(0.5)
                continue
            if Z["modus"] == "zeit":
                if time.time() - letztes_bild >= Z["alle"]:
                    letztes_bild = time.time()
                    b = _schaerfstes(min(1.5, Z["alle"] / 2))
                    if b:
                        _speichere(b)
                time.sleep(0.2)
                continue
            # Schicht-Modus
            s = _status() if _status else None
            sch = s.get("schicht") if s and s.get("ok") else None
            if sch is None:
                Z["text"] = "Schichtnummer nicht lesbar – nehme alle 10 s ein Bild."
                if time.time() - letztes_bild >= 10:
                    letztes_bild = time.time()
                    b = _schaerfstes(1.5)
                    if b:
                        _speichere(b)
                time.sleep(1)
                continue
            if sch != Z["schicht"]:
                jetzt = time.time()
                dauer = jetzt - Z.get("_t_schicht", jetzt - 10)       # wie lange die letzte Schicht dauerte
                Z["schicht"], Z["_t_schicht"] = sch, jetzt
                Z["text"] = f"Aufnahme läuft – Schicht {sch}"
                b = _schaerfstes(min(3.0, max(0.3, 0.35 * dauer)))   # kurze Schichten: kürzer suchen, sonst fehlt die nächste
                if b:
                    _speichere(b)
            time.sleep(0.5)
        except Exception as ex:
            Z["text"] = f"Aufnahme-Fehler: {ex}"
            time.sleep(2)


def ffmpeg():
    for p in (shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"):
        if p and Path(p).exists():
            return p
    return None


def ausschnitt_ok(a):
    """Prüft einen Ausschnitt [x, y, b, h] (Anteile 0–1); liefert ihn gerundet oder None (= ganzes Bild)."""
    try:
        x, y, b, h = (min(1.0, max(0.0, float(v))) for v in a)
    except Exception:
        return None
    if b < 0.15 or h < 0.15 or b > 0.999 and h > 0.999:
        return None
    return [round(min(x, 1 - b), 4), round(min(y, 1 - h), 4), round(b, 4), round(h, 4)]


def baue(i, fps=30):
    """Video aus den Bildern bauen (mit Ausschnitt, falls gesetzt; Originalbilder bleiben unverändert)."""
    o = _ordner(i)
    bilder = sorted(o.glob("[0-9]" * 6 + ".jpg"))
    if len(bilder) < 2:
        return ""
    Z.update(baut=True, text="Video wird gebaut …")
    try:
        f = ffmpeg()
        if f:
            ziel = o / "zeitraffer.mp4"
            vf = "deflicker=size=5,tpad=stop_mode=clone:stop_duration=2,scale=trunc(iw/2)*2:trunc(ih/2)*2"
            a = Z.get("aus")
            if a:   # Ausschnitt, dann sanft auf doppelte Größe (höchstens 1080 Zeilen) – Schärfe kommt nicht dazu, Player zeigen es aber ruhiger
                x, y, b, h = a
                vf = (f"crop=trunc(iw*{b}/2)*2:trunc(ih*{h}/2)*2:iw*{x}:ih*{y},deflicker=size=5,"
                      "tpad=stop_mode=clone:stop_duration=2,scale=-2:'min(1080,trunc(ih*2/2)*2)':flags=lanczos")
            cmd = [f, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(o / "%06d.jpg"),
                   "-vf", vf,
                   "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(ziel)]
            subprocess.run(cmd, check=True, timeout=3600)
        else:
            ziel = o / "zeitraffer.avi"
            mjpeg_avi(bilder + [bilder[-1]] * (2 * fps), ziel, fps)
        Z.update(video=ziel.name, text=f"Fertig: {len(bilder)} Bilder → {ziel.name}" + (" (Ausschnitt)" if f and Z.get("aus") else ""))
        if Z["id"] == i:
            _info(video=ziel.name, aus=Z.get("aus") if f else None)
        else:
            p = o / "info.json"
            d = json.loads(p.read_text()) if p.exists() else {}
            d["video"] = ziel.name
            d["aus"] = Z.get("aus") if f else None
            p.write_text(json.dumps(d, indent=1))
        return ziel.name
    except Exception as ex:
        Z["text"] = f"Video ging nicht: {ex}"
        return ""
    finally:
        Z["baut"] = False


def mjpeg_avi(bilder, ziel, fps):
    """Schreibt ein Motion-JPEG-AVI aus JPEG-Dateien (ohne neue Kompression)."""
    daten = [Path(b).read_bytes() for b in bilder]
    w, h = jpeg_groesse(daten[0])
    n = len(daten)
    def chunk(k, d):
        return k + struct.pack("<I", len(d)) + d + (b"\0" if len(d) % 2 else b"")
    def liste(art, inhalt):
        return b"LIST" + struct.pack("<I", len(inhalt) + 4) + art + inhalt
    avih = struct.pack("<IIIIIIIIII4I", int(1e6 / fps), max(map(len, daten)) * fps, 0, 0x10, n, 0, 1, 0, w, h, 0, 0, 0, 0)
    strh = b"vids" + b"MJPG" + struct.pack("<IHHIIIIIIIIhhhh", 0, 0, 0, 0, 1, fps, 0, n, 0, 0xFFFFFFFF, 0, 0, 0, w, h)
    strf = struct.pack("<IiiHHIIiiII", 40, w, h, 1, 24, struct.unpack("<I", b"MJPG")[0], w * h * 3, 0, 0, 0, 0)
    hdrl = liste(b"hdrl", chunk(b"avih", avih) + liste(b"strl", chunk(b"strh", strh) + chunk(b"strf", strf)))
    movi_teile, index, pos = [], [], 4
    for d in daten:
        c = chunk(b"00dc", d)
        index.append(struct.pack("<4sIII", b"00dc", 0x10, pos, len(d)))
        movi_teile.append(c)
        pos += len(c)
    movi = liste(b"movi", b"".join(movi_teile))
    idx1 = chunk(b"idx1", b"".join(index))
    inhalt = b"AVI " + hdrl + movi + idx1
    Path(ziel).write_bytes(b"RIFF" + struct.pack("<I", len(inhalt)) + inhalt)


def jpeg_groesse(d):
    i = 2
    while i < len(d):
        if d[i] != 0xFF:
            i += 1
            continue
        m = d[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", d[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    return 640, 480


def liste():
    out = []
    for p in sorted(ORDNER.glob("*/info.json"), reverse=True)[:30]:
        try:
            d = json.loads(p.read_text())
            d["bilder"] = len(list(p.parent.glob("[0-9]" * 6 + ".jpg")))
            out.append(d)
        except Exception:
            pass
    return out


def stand():
    return {"kamera": {"laeuft": K["laeuft"], "fehler": K["fehler"], "alter_s": round(time.time() - K["t"], 1) if K["t"] else None,
                       "url": K["url"]},
            "zeitraffer": {k: Z[k] for k in ("an", "id", "modus", "alle", "auto", "bilder", "schicht", "text", "video", "baut", "name", "aus")},
            "ffmpeg": bool(ffmpeg())}


def los(status_fn, url_fn):
    global _status, _url
    _status, _url = status_fn, url_fn
    threading.Thread(target=_verbinder, daemon=True).start()
    threading.Thread(target=_aufnehmer, daemon=True).start()


SEITE = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kamera – Druckwerk</title><style>
body{margin:0;background:#0d0d0f;color:#eee;font:15px -apple-system,system-ui,sans-serif}
#rahmen{position:relative;overflow:hidden;user-select:none;-webkit-user-select:none;background:#000;max-width:100%;margin:0 auto;touch-action:none}
#bild{width:100%;display:block}#rahmen.zu #bild{position:absolute;max-width:none}
#wahl{position:absolute;border:2px solid #ffcf4a;box-shadow:0 0 0 9999px rgba(0,0,0,.45);pointer-events:none}
.k{max-width:760px;margin:12px auto;padding:12px 14px;background:#1b1b1f;border-radius:14px}
button,select,input{font:inherit;border-radius:10px;border:0;padding:9px 12px;margin:4px 4px 0 0;background:#2c2c32;color:#eee}
button.an{background:#7a1028}.k small{color:#9a9aa2}a{color:#e7a0b0}.zeile{margin:6px 0}
</style></head><body>
<div id="rahmen"><img id="bild" src="/kamera/stream" alt="Kamera" draggable="false"><div id="wahl" hidden></div></div>
<div class="k"><div id="kst" class="zeile"><small>verbinde …</small></div>
<button onclick="document.getElementById('bild').requestFullscreen&&document.getElementById('bild').requestFullscreen()">Vollbild</button>
<button id="awahl">Ausschnitt wählen</button><button id="aganz">Ganzes Bild</button>
<a href="/" style="margin-left:8px">‹ Brücke</a><div id="ahin" class="zeile"><small></small></div></div>
<div class="k"><b>Zeitraffer</b>
<div class="zeile">Bild <select id="modus"><option value="schicht">je Schicht (beste Qualität)</option><option value="zeit">alle … Sekunden</option></select>
<input id="alle" type="number" min="1" value="10" style="width:70px"> s</div>
<div class="zeile"><label><input type="checkbox" id="auto"> automatisch mit jedem Druck starten und beenden</label></div>
<button id="los">Aufnahme starten</button><button id="halt">Beenden und Video bauen</button>
<div id="zst" class="zeile"><small></small></div><div id="ff" class="zeile"></div></div>
<div class="k"><b>Aufnahmen</b><div id="liste"><small>keine</small></div></div>
<script>
const $=i=>document.getElementById(i);
async function j(u,d){const r=await fetch(u,d?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)}:{});return r.json()}
let AUS=null,WAEHLT=false,ZUG=null,NEU=null;
function zeig(){const r=$("rahmen"),b=$("bild");const nw=b.naturalWidth||16,nh=b.naturalHeight||9;
 const a=WAEHLT?null:AUS;r.classList.toggle("zu",!!a);
 if(a){r.style.aspectRatio=(a[2]*nw)+"/"+(a[3]*nh);r.style.maxWidth="calc(78vh*"+(a[2]*nw)/(a[3]*nh)+")";
  b.style.width=(100/a[2])+"%";b.style.left=(-a[0]/a[2]*100)+"%";b.style.top=(-a[1]/a[3]*100)+"%"}
 else{r.style.aspectRatio="";r.style.maxWidth="calc(78vh*"+nw/nh+")";b.style.width="";b.style.left="";b.style.top=""}
 $("ahin").innerHTML="<small>"+(WAEHLT?"Rahmen um die Druckstelle ziehen, dann „Übernehmen“. Kleiner als halbe Breite wird unscharf.":
  (AUS?"Ausschnitt "+Math.round(AUS[2]*100)+" % der Breite – gilt für Live-Bild und neue Videos.":""))+"</small>";
 $("awahl").textContent=WAEHLT?"Übernehmen":"Ausschnitt wählen";$("aganz").textContent=WAEHLT?"Abbrechen":"Ganzes Bild"}
function punkt(e){const q=$("rahmen").getBoundingClientRect();return[Math.min(1,Math.max(0,(e.clientX-q.left)/q.width)),Math.min(1,Math.max(0,(e.clientY-q.top)/q.height))]}
function rahmen(a){const w=$("wahl");if(!a){w.hidden=true;return}w.hidden=false;
 w.style.left=a[0]*100+"%";w.style.top=a[1]*100+"%";w.style.width=a[2]*100+"%";w.style.height=a[3]*100+"%"}
$("rahmen").ondragstart=e=>e.preventDefault();
$("rahmen").onpointerdown=e=>{if(!WAEHLT)return;e.preventDefault();ZUG=punkt(e);$("rahmen").setPointerCapture(e.pointerId)};
$("rahmen").onpointermove=e=>{if(!WAEHLT||!ZUG)return;const p=punkt(e);
 let s=Math.max(Math.abs(p[0]-ZUG[0]),Math.abs(p[1]-ZUG[1]));s=Math.min(1,Math.max(.15,s));   // gleiches Seitenverhältnis wie die Kamera
 let x=p[0]<ZUG[0]?ZUG[0]-s:ZUG[0],y=p[1]<ZUG[1]?ZUG[1]-s:ZUG[1];x=Math.min(Math.max(0,x),1-s);y=Math.min(Math.max(0,y),1-s);
 NEU=[x,y,s,s];rahmen(NEU)};
$("rahmen").onpointerup=()=>{ZUG=null};
$("awahl").onclick=async()=>{if(!WAEHLT){WAEHLT=true;NEU=AUS;rahmen(NEU);zeig();return}
 WAEHLT=false;rahmen(null);if(NEU){await j("/api/kamera/ausschnitt",{aus:NEU});AUS=NEU}zeig()};
$("aganz").onclick=async()=>{if(WAEHLT){WAEHLT=false;rahmen(null);zeig();return}await j("/api/kamera/ausschnitt",{aus:null});AUS=null;zeig()};
$("bild").onload=zeig;
$("bild").onerror=()=>setTimeout(()=>{$("bild").src="/kamera/stream?"+Date.now()},1500);
$("los").onclick=()=>j("/api/zeitraffer/start",{modus:$("modus").value,alle:+$("alle").value}).then(neu);
$("halt").onclick=()=>j("/api/zeitraffer/stopp",{}).then(neu);
$("auto").onchange=()=>j("/api/zeitraffer/auto",{an:$("auto").checked,modus:$("modus").value,alle:+$("alle").value}).then(neu);
async function neu(){const s=await j("/api/kamera");const k=s.kamera,z=s.zeitraffer;
 $("kst").innerHTML="<small>"+(k.laeuft?("Kamera läuft"+(k.alter_s!=null?" · letztes Bild vor "+k.alter_s+" s":"")):(k.fehler||"wartet"))+"</small>";
 $("auto").checked=z.auto;if(!WAEHLT&&JSON.stringify(z.aus)!=JSON.stringify(AUS)){AUS=z.aus;zeig()}$("los").classList.toggle("an",z.an);
 $("zst").innerHTML="<small>"+(z.an?("● "+(z.text||"läuft")+" · "+z.bilder+" Bilder"):(z.text||"bereit"))+"</small>";
 $("ff").innerHTML=s.ffmpeg?"<small>Video: MP4 in hoher Qualität (ffmpeg gefunden)</small>":"<small>Ohne ffmpeg gibt es ein AVI (VLC). Für MP4: im Terminal <code>brew install ffmpeg</code></small>";
 const l=await j("/api/zeitraffer/liste");$("liste").innerHTML=l.liste.length?l.liste.map(x=>"<div class='zeile'>"+x.id.replace("_"," ")+" · "+(x.name||"")+" · "+x.bilder+" Bilder "+
  (x.video?"· <a href='/zeitraffer/"+x.id+"/"+x.video+"' download>Video laden</a> <button onclick=\\"j('/api/zeitraffer/bauen',{id:'"+x.id+"'}).then(neu)\\">neu bauen</button>":"· <button onclick=\\"j('/api/zeitraffer/bauen',{id:'"+x.id+"'}).then(neu)\\">Video bauen</button>")+"</div>").join(""):"<small>keine</small>"}
neu();setInterval(neu,3000);
</script></body></html>"""
