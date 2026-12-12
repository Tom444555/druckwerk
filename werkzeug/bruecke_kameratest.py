#!/usr/bin/env python3
"""Prüft Kamera und Zeitraffer der Brücke gegen eine nachgestellte Druckerkamera (bricht alle 5 s ab) und einen Drucker,
dessen Schicht alle 2 s steigt. Aufruf im Lager: python3 werkzeug/bruecke_kameratest.py"""
import io, json, os, subprocess, sys, tempfile, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image, ImageDraw

LAGER = Path(__file__).resolve().parent.parent
Z = {"schicht": 1, "zustand": "printing", "datei": "Test.gcode", "verb": 0}

def jpeg(n):
    im = Image.new("RGB", (640, 360), (20, 20, 20)); d = ImageDraw.Draw(im)
    d.rectangle((40 + n % 400, 120, 120 + n % 400, 200), fill=(200, 30, 60)); d.text((10, 10), f"Bild {n}", fill=(255, 255, 255))
    b = io.BytesIO(); im.save(b, "JPEG", quality=90); return b.getvalue()

class Kam(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        Z["verb"] += 1
        self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=b"); self.end_headers()
        t0, n = time.time(), 0
        try:
            while time.time() - t0 < 5:       # bricht nach 5 s ab (wie ein abgerissener Strom)
                b = jpeg(n); n += 1
                self.wfile.write(b"--b\r\nContent-Type: image/jpeg\r\n\r\n" + b + b"\r\n"); time.sleep(0.1)
        except Exception: pass

class Dr(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        d = {"code": 0, "detail": {"name": "Creator 5 Pro", "status": Z["zustand"], "printFileName": Z["datei"], "printLayer": Z["schicht"], "targetPrintLayer": 9}}
        r = json.dumps(d).encode(); self.send_response(200); self.send_header("Content-Length", str(len(r))); self.end_headers(); self.wfile.write(r)

def main():
    tmp = Path(tempfile.mkdtemp()); os.environ["DRUCKWERK_ORDNER"] = str(tmp)
    k = ThreadingHTTPServer(("127.0.0.1", 0), Kam); d = ThreadingHTTPServer(("127.0.0.1", 0), Dr)
    for s in (k, d): threading.Thread(target=s.serve_forever, daemon=True).start()
    (tmp).mkdir(exist_ok=True)
    (tmp / "drucker.json").write_text(json.dumps({"ip": f"127.0.0.1:{d.server_port}", "serial": "X", "check": "Y",
                                                  "kamera": f"http://127.0.0.1:{k.server_port}/?action=stream"}))
    port = 18787
    p = subprocess.Popen([sys.executable, str(LAGER / "werkzeug/bruecke.py"), "--still", "--port", str(port)], env=os.environ)
    try:
        time.sleep(1.5)
        o = lambda u, dd=None: json.loads(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}{u}", data=json.dumps(dd).encode() if dd is not None else None,
              headers={"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"} if dd is not None else {}), timeout=20).read())
        assert o("/api/zeitraffer/start", {"modus": "schicht"})["ok"]
        # Zuschauer über 12 s: muss trotz zweier Abbrüche durchgehend Bilder bekommen
        r = urllib.request.urlopen(f"http://127.0.0.1:{port}/kamera/stream", timeout=10); t0, n = time.time(), 0
        while time.time() - t0 < 12:
            Z["schicht"] = 1 + int((time.time() - t0) / 2)
            n += r.read(65536).count(b"\xff\xd8")
        print("Bilder beim Zuschauer in 12 s:", n, "| Verbindungen zur Kamera:", Z["verb"])
        assert n > 40 and Z["verb"] >= 3, "Neuverbinden klappt nicht"
        time.sleep(3.5); o("/api/zeitraffer/stopp", {})
        for _ in range(60):
            l = o("/api/zeitraffer/liste")["liste"]
            if l and l[0].get("video"): break
            time.sleep(1)
        print("Aufnahme:", l[0]["bilder"], "Bilder,", "Video:", l[0].get("video"))
        assert 5 <= l[0]["bilder"] <= 8, "ein Bild je Schicht erwartet"
        v = tmp / "zeitraffer" / l[0]["id"] / l[0]["video"]
        print("Video-Datei:", v.stat().st_size, "Bytes")
        print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,nb_frames", "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout.strip())
        # AVI-Ersatz ohne ffmpeg
        sys.path.insert(0, str(LAGER / "werkzeug")); import kamera
        bilder = sorted((tmp / "zeitraffer" / l[0]["id"]).glob("0*.jpg"))
        kamera.mjpeg_avi(bilder, tmp / "t.avi", 30)
        print("AVI:", subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,nb_frames", "-of", "csv=p=0", str(tmp / "t.avi")], capture_output=True, text=True).stdout.strip())
        print("OK")
    finally:
        p.terminate()

if __name__ == "__main__":
    main()
