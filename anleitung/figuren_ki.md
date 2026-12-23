# Figuren, KI-Modelle, fremde Netze nachbearbeiten

> Lesen bei: Figuren, Bild-zu-3D, fremder STL/3MF, Buddha/Drachen.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## Qualität: Figuren und freie Formen über KI (seit 15.11.2026) – Recherche in `wissen/recherche_modellqualitaet.md`
- Kein KI-Generator ist maßhaltig; technische Teile immer per CAD. Für Figuren/Deko liefern Rodin, Tripo, Meshy, Hunyuan, TRELLIS.2 das heutige Maximum.
- **Weg in der App** (`kiweg.js`, Adresse `#kiweg:1…6`, Speicher `druckwerk_kiweg`): 1 Bild-Idee (erzeugt den Text für eine Bild-KI – Claude erzeugt keine Bilder) →
  2 Bild extern → 3 Prüfliste Bild → 4 Umwandeln: `ki.js` „Aus Foto erzeugen (KI)“ über GitHub Action `generieren.yml` + `werkzeug/generieren.py`
  (fal.ai mit Repo-Secret `FAL_KEY`: TRELLIS.2 0,25–0,35 $, Rodin 0,40 $, Hunyuan 0,375 $; gratis-experimentell Hugging Face mit `HF_TOKEN`) ODER extern
  (MakerWorld MakerLab) + STL-Import → 5 Prüfliste Modell in Grau → 6 Werkstatt/Auftrag. Ergebnis der Action: `ki/<id>/` (GLB, STL, info.json), Status `status/<id>.json`.
  **Der echte Dienst-Aufruf ist ungetestet (kein Schlüssel)** – beim ersten Lauf von Tom Status/Log ansehen. Fotos liegen im (öffentlichen) Repo.
- **Gratis hier im Chat (seit 15.11.2026):** `python3 werkzeug/ki_lokal.py bild.png --name n --ziel-mm 120 --aus /tmp/n` – freies Modell TripoSR ohne Grafikkarte
  (Einrichten ~2 Min., dann ~2 Min. je Bild inkl. `ki_rohling.py`), kein Schlüssel, keine Kosten. Qualität grob (Entwurf, einfache kompakte Figuren; dünne Teile fehlen) –
  Tom vorher sagen, Vorschau zeigen. Schickt Tom ein Foto mit „hier umwandeln“/„ki_lokal“, diesen Weg nehmen. TRELLIS.2/Hunyuan/Rodin gehen hier nicht (brauchen GPU).
- **Text zu Bild hier im Chat (seit 15.11.2026):** `python3 werkzeug/bild_ki.py "<Motiv auf Englisch>" --name n --aus /tmp/n [--anzahl 4] [--ansicht einzel|vorne|ansichten] [--farbe grau|vier|frei]`
  – holt Entwürfe von Pollinations (ohne Schlüssel gratis: 768 px, ein Bild alle 45 s, bei Überlast 503 → wartet selbst), hängt die 3D-Regeln an den Text, stellt jedes Bild frei
  (rembg), setzt es mittig auf Weiß (1024 px) und rechnet eine Ampel (ein Objekt? angeschnitten? klein? sperrig?). `uebersicht.png` SELBST ansehen, Tom zeigen, er wählt die Nummer;
  dann `ki_lokal.py bild_<n>_fertig.png …` (gratis, grob) oder fal.ai/MakerLab. Mit `FAL_KEY` bzw. `POLLINATIONS_KEY` in der Umgebung nimmt das Skript bessere Modelle (ungetestet).
  Qualität ohne Schlüssel = Entwurf; das Gratis-Modell hält sich nur teilweise an Farbe und Sockel. **Nur für freie Figuren:** bei technischen oder realen
  Gegenständen (Test 15.11.: Pistole, Karabiner) kommt Unbrauchbares heraus, und die Ampel merkt das nicht → Foto als Vorlage, fertiges Modell oder CAD nehmen. Tom sagt z. B. „druckwerk: Bild-Idee Eule …“. Hintergrund: `wissen/recherche_text_zu_bild.md`.
- Schickt Tom ein KI-Modell (GLB/STL): `werkzeug/ki_rohling.py` (aufrichten, skalieren, schließen, Boden plan, Info) → Bild zeigen → bei Farbe
  `werkzeug/textur_farben.py` (Textur → 4 Köpfe) → slicen. Abschlussbild: `werkzeug/foto.py` (Blender). Details und Grenzen: `werkzeug/KI_MODELLE.md`.
- **Lehren aus Toms Videos** (Auswertungen unter `videos/`, Bastlwastl): Eingabebild = ein Objekt, neutraler Hintergrund, einfarbig grau und matt, leicht schräg von
  oben, kompakt, nichts Schwebendes, wenig Hinterschneidungen, Aufstellung klären; **Zielgröße immer nennen** (15–20 cm statt 5–6 cm bringt Details);
  abstehende Teile getrennt erzeugen und kleben; 3D-Ergebnis in Grau auf Fehler prüfen (Finger, krumme Klingen, erfundene Rückseite); Boden plan schneiden;
  Fehler lieber im Bild als im Netz beheben; jede Umwandlung kostet. Hohle Objekte (Vase, Helm, Maske) gelingen der KI kaum → CAD.
- Foto/Farbverlauf auf Modell (Primed3D + Farbmischung im Slicer, 5 Filamente, 0,08 mm, Tage Druckzeit): für den Creator 5 Pro nur mit 4 Farben denkbar,
  **nicht erprobt und nicht eingebaut**; druckwerk nutzt feste 4-Farben-Zerlegung (`textur_farben.py`, `bild_relief.py`).

## Fremde Figur nachbearbeiten: Buddha auf Lotus (23.11.2026, privat in druckwerk-modelle/buddha-lotus – nur gerechnet)
- Toms 3MF (Bambu-Projekt, KI-Modell „tripo_node“, 2 Mio. Dreiecke, nicht mannigfaltig + flacher „Generic-Cylinder“ als Sockel): Netze direkt aus `3D/Objects/object_1.model` lesen (Regex auf vertex/triangle),
  Sockel-Objekt weglassen. Kein Boolean nötig: Figur und neue Teile als zwei STL auf **denselben Kopf mit `--zusammen`** – Orca vereinigt überlappende Teile beim Slicen.
- **Mehr Struktur nur in einem Bereich:** weiche Maske über z/r (hier Blüte unten/außen), dann (1) vorhandene Feinstruktur verstärken = Abstand zur Taubin-geglätteten Fläche entlang der Normalen × 1,6,
  (2) feine Längsadern als Rippen über den Winkel um die Hochachse (104 Stück, 0,24 mm, leicht verwackelt). Figur bleibt unangetastet.
- **Neue Blütenblätter prozedural** (`buddha.py → kranz`): je Blatt lokales Raster (Länge u, Breite q), Umriss `sqrt(u)·(1−u)^0,46`, Mulde, Adern als Linien q = konstant (laufen an Ansatz und Spitze zusammen), Mittelrippe;
  **Unterseite = max(Bett, Oberseite − 0,7 − 1,1·Randabstand)** → dünner Rand, 48°-Schräge bis zum Bett: druckt ohne Stützen und sieht von der Seite wie ein Blatt aus (senkrecht bis zum Bett gezogen wirkte es wie Treppenstufen).
  Blätter einzeln als Manifold, dann `batch_boolean`. 0,12 mm `--schoen`, Stützen auto: 7 h 41, 85 g.

## Fertige Figur schärfer machen: `werkzeug/verfeinern.py` (23.11.2026 – nur gerechnet)
- Für „maximal feine Details“ an fremden Figuren/Deko (Drachen-Räucherset, privat in druckwerk-modelle/drachen): `xvfb-run -a python3 -I -u werkzeug/verfeinern.py figur.stl|npz --aus x.stl --bild v.png [--skala f] [--bett]`.
  Verdichtet das Netz (Kante ≤ 0,22 mm bzw. so grob, dass ≤ ~4,5 Mio. Dreiecke bleiben), verstärkt vorhandene Struktur entlang der Normalen (Band bis 0,4 mm × `--fein 1.2`, Band 0,4–1,5 mm × `--mittel 0.6`,
  höchstens `--grenze 0.45` mm) und legt ein Zellkorn (`--korn 0.06`, Zelle ≥ 2,5 Netzkanten) als Haut darüber; Standfläche bleibt. **Es entsteht keine neue Form** – nur schärfere Schuppen/Fugen und Haut. Bild selbst ansehen.
- Lehren: nicht-mannigfaltige Netze vor dem Unterteilen reparieren; Taubin-Glättung glättet zu wenig für die Bandtrennung → einfache Laplace-Glättung (Schritte = 2·(Reichweite/Kante)²); Vorher/Nachher nacheinander rendern,
  sonst reicht der Speicher (7 GB) nicht; über ~5 Mio. Dreiecke wird der Prozess abgeschossen. Slicen mit den 0,25-Detailwerten dauert je Teil 10–40 Min., .gcode 90–300 MB → im privaten Lager `gross.py`.
- Zeiten 0,25/0,08: Schale 100 mm 14 h 25 / 49 g · Halter 247 mm 29 h 10 / 146 g. Große Figuren mit 0,25 dauern Tage – Tom vorher sagen und 0,4er-Fassung anbieten.
