# Videos auswerten und aneignen

> Lesen bei: Transkript oder YouTube-Link zum 3D-Druck.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## Lehren aus Videos zum Creator 5 Pro (Auswertungen unter `videos/`)
**Ablauf „Video auswerten und aneignen“** (Tom schickt eine Transkript-.txt aus a-Shell, oft nur mit „genau wie beim letzten“; bei einem bloßen Link zuerst den a-Shell-Befehl nennen):
1. Transkript ganz lesen, dann nach Skill `transkript-auswertung` auswerten (A–I, Fundstellen, 📚/❓, neutral, höchstens ein kurzes Zitat, zwei Zeichnungen).
2. Als Seite `videos/<thema>-<kanal>.html` bauen: Kopf/CSS aus einer vorhandenen Seite übernehmen (z. B. `videos/z-naht-bastlwastl.html`), Karte oben in `videos/index.html`,
   Stichwort in `mehr.js` (Zeile „Videos ausgewertet“), `CACHE` in `sw.js` hochzählen, mit Playwright 390×844 prüfen (`scrollWidth` 390, Zeichnungen ansehen).
3. Abgleich: jede prüfbare Aussage gegen Handbuch/Hersteller (OrcaSlicer-Wiki, Bambu-/Flashforge-Wiki) **mit geprüftem Link** und gegen Toms Creator-Profil
   (Werte aus `project_settings` einer vorhandenen .3mf oder dem Kopf einer .gcode lesen). Das Video zeigt meist Bambu Studio auf einem anderen Drucker – Unterschiede nennen.
4. Aneignen, wenn es Sinn hat: als Schalter in `werkzeug/druck.py` (und `eingang.py`/Werkstatt, wenn Tom es selbst wählen soll), an einem kleinen Testteil ohne/mit rechnen,
   in der .gcode nachweisen, Zeit und Gramm vergleichen. Was schon im Profil steckt, nicht doppelt bauen. Unklare Werte (Hörfehler) und Ungeprüftes nicht übernehmen.
5. Festhalten: Abschnitt hier darunter (was eingebaut, was bewusst nicht, Messwerte), Zeile in `UEBERGABE.md`, Abschnitt H der Seite („was das für Druckwerk heißt“).
6. An Tom: Link zur Seite, was das Video sagt, was übernommen, was nicht und warum, und dass nichts gedruckt ist; Vergleichsdruck anbieten.

- **My Engines DE, „Technische Filamente“** (ein Tester, Leihgerät, nichts an Toms Gerät bestätigt): PA12-CF, PC-PBT-CF, ASA-CF mit wenig Verzug bei Bett 120 / Kammer 65 / Düse 320 °C;
  PETG außen + TPU innen hielt von Hand untrennbar (andere Quellen: haften kaum → große Kontaktfläche + Beam Interlocking); Stützen bei Faser-Material kaum lösbar →
  **stützfrei konstruieren** oder Stützmaterial in eigenen Kopf; TPU zieht Fäden; druckdicht erst nach Versiegelung. Steht auch in `wissen/filamente.json` und `wissen/c5pro.json`.

- **Bastlwastl, „PLA PERFEKT drucken … Bambu Studio Einstellungen“** (`videos/pla-einstellungen-bastlwastl.html`, 18.11.2026; X1 Carbon, eigenes Filament des Sprechers): langsame
  Außenwand, drei Wände in Reihenfolge innen-außen-innen (laut OrcaSlicer-Handbuch beste Außenfläche/Maßhaltigkeit; für Überhänge ist innen-außen besser), langsame Überhänge/Brücken.
  Eingebaut als **`druck.py --schoen`** (und Haken „Schön (langsam)“ beim Slicen in der Werkstatt, `schoen` in `eingang.py`): 3 Wände innen-außen-innen, Arachne, ≥ 5 Deck-/Bodenschichten,
  Außenwand ≤ 45, Innenwand ≤ 100, erste Schicht ≤ 30, Überhänge/Brücken ≤ 30 mm/s, `reduce_crossing_wall`, Naht hinten, Schrägnaht. **Für Sichtteile und Deko aus PLA mit 0,4-mm-Düse von selbst
  nehmen** (im Bericht steht es); nicht für Funktionsteile mit Eile, nicht zusammen mit den 0,25-mm-Detailwerten (die sind schon langsamer). Winkel-Testteil: 16:28 statt 12:27 min,
  5,9 statt 5,4 g. Creator-Profil hat schon 210/205 °C und Lüfter aus in Schicht 1 (Außen 200 / Innen 300 / erste Schicht 50 mm/s). **Nicht übernommen:** ohne Füllung als Standard
  (Blitz-Füllung `sparse_infill_pattern=lightning` nur auf Wunsch für hohle Deko), Baumstützen, „nach Objekt“ (Kopfabstand ungeprüft), Lüfter 100 %. Nichts davon gedruckt.

- **Bastlwastl, „Z-Naht komplett unsichtbar … Quick-Tip #27“** (`videos/z-naht-bastlwastl.html`, 18.11.2026): Schrägnaht (Scarf Joint) – Anfang und Ende jeder Runde laufen als Rampe
  ineinander. In Bambu Studio beim Filament, in OrcaSlicer unter Qualität → Naht. Eingebaut als **`druck.py --schraegnaht`** und **Teil von `--schoen`**: `seam_slope_type=external`,
  `seam_slope_start_height=10%`, `seam_slope_min_length=8` (Werte aus dem Video; Orca-Standard 0 / 20 mm), `seam_slope_conditional=1` (nur runde Konturen, Ecken behalten die normale Naht).
  In der .gcode geprüft (`has_scarf_joint_seam = 1`, Z steigt am Nahtanfang); Zylinder Ø 30: +11 s. Nicht übernommen: „Lücke 2“ (in Orca 2.5 kein eigener Wert), Schrägnaht an Löchern
  (Maßhaltigkeit). Bleibt eine Wulst: Rampe Richtung 20 mm verlängern oder `scarf_joint_speed` senken. Nicht gedruckt.

- **Bastlwastl, „Fuzzy Skin im Bambu Studio“** (`videos/fuzzy-skin-bastlwastl.html`): raue Außenwand überdeckt Schichtlinien/Streifen, gibt Stein-Optik und Griff; wirkt nur an
  Seitenwänden (Sichtflächen so legen oder Teil teilen), unten prägt die Plattenstruktur; trägt um die Stärke auf; ≥ 3 Wände, innen vor außen. Eingebaut als `--rau` und
  in der Werkstatt („Oberfläche“). Nicht eingebaut: Flächen gezielt bemalen (`paint_fuzzy_skin`), neuere Muster (Perlin, Voronoi), Muster/Logo als SVG-Relief, Testraster.

- **Bastlwastl, „Diese neue 3D-KI ist unglaublich! AIMIA von MakerWorld im Test“** (`videos/aimia-makerlab-bastlwastl.html`, 18.11.2026): Aimia = KI-Arbeitsplatz im MakerLab
  (Beta mit Warteliste, 2 Versuche gratis, dann Credits; Generatoren laut Berichten Tripo, Meshy, Hi3D, Rodin, Hunyuan). Text → 4–5 Bilder → 3D (~4 Min.) mit 4–18 Farben → Browser-Slicer
  (Boden plan, „Geometric Split“ = Teile entlang der Form trennen mit Steckverbindern, Spiel 0,20) → STL/3MF. Für Tom: Farbanzahl 4, als 3MF schicken (Farbzuordnung in Druckwerk **ungetestet**).
  **Angeeignet als `werkzeug/teilen.py`** (gerade Schnitte, keine KI-Erkennung): `python3 werkzeug/teilen.py modell.stl --aus /tmp/t` teilt, bis jedes Stück ≤ `--bett 250` mm ist;
  oder `--achse x|y|z --bei <mm>|mitte`. Passstifte `--stift druck` (Ø `--stift-d 4`, Spiel `--spiel 0.2` je Seite, Stift-STL dazu) | `filament` (Loch Ø 1,95 für 1,75-mm-Stückchen) | `keine`;
  Tiefe ≤ `--tiefe 6`, höchstens 40 % der dünneren Hälfte; Stiftorte automatisch im eingezogenen Schnitt (Wand `--wand 1.6`), längliche Inseln zwei Stifte. `--lage auto`: Z-Schnitt → Schnittfläche
  nach unten. Test: Les-Paul-Korpus 437 × 331 mm → 4 Stücke, 6 Stifte, alle dicht, Lochvolumen nachgerechnet. Nicht übernommen: organisches Teilen (bräuchte KI-Segmentierung), Scharniere. Nichts gedruckt.

- **Der Druckt Schon Wieder, „Meshy AI … 3D Agent“** (Werbe-Video, Snapmaker U1): Agent fragt erst nach (Form, Farben), zeigt ein Konzeptbild, baut dann 3D – so auch selbst vorgehen.
  Meshy „Multi-Color Print“ liefert eine **bemalte 3MF** (Farbanzahl dort auf ≤ 4 stellen) → `druck.py --bemalt`; mit echter Meshy-Datei **ungetestet**: beim ersten Mal prüfen, ob
  `lese_3mf` die Farbcodierung liest (sonst alles auf Kopf 1) und die Größe stimmt (Meshy-Standard 50 mm → `--groesse <mm>` oder `--skala <Faktor>`; der Bericht nennt die Maße vorher/nachher). Baumstützen sind im Video umgerissen
  → bei `--stuetzen auto` bleiben; Stringing kam von fehlender Kalibrierung → erst Kalibrier-Set. KI bleibt Deko, kein CAD-Ersatz.

## Video auswerten und aneignen
Nutzen, wenn Tom eine Transkript-.txt zu einem 3D-Druck-Video schickt („werte aus und bring es in Druckwerk unter“, „genau wie beim letzten“). Schickt er nur einen YouTube-Link, zuerst den a-Shell-Befehl nennen: `cd ~/Documents/Transkripte/T1`, dann `python3 transkript.py "<Link>"`, danach Enter.

Der Auftrag an mich selbst lautet dann:
> Werte das Transkript vollständig aus (Skill `transkript-auswertung`: Steckbrief, Themenbaum, Kernaussagen, Abschnitte mit Fundstellen, Zeitleiste, Verzeichnisse, neutraler Abgleich mit geprüften Quellenlinks, Erkenntnisse, Ein-Seiten-Zusammenfassung, zwei Zeichnungen). Nichts erfinden, Hörfehler mit ❓ markieren, eigene Ergänzungen mit 📚, höchstens ein kurzes Zitat, keine Wertung des Sprechers. Gleiche jede prüfbare Aussage mit Handbuch oder Hersteller und mit Toms Creator-5-Pro-Profil ab. Bau die Auswertung als Seite in Druckwerk ein. Übernimm ins Slicen, was für Toms Drucker Sinn hat, weise es an einem Testteil nach und sag ehrlich, was du nicht übernimmst und warum.

Schritte (ausführlich in CLAUDE.md → „Video auswerten und aneignen“):
1. Seite `videos/<thema>-<kanal>.html` (Kopf und Stil aus einer vorhandenen Seite), Karte oben in `videos/index.html`, Stichwort in `mehr.js`, `CACHE` in `sw.js` hochzählen, mit Playwright 390×844 prüfen.
2. Abgleich gegen OrcaSlicer-/Hersteller-Wiki mit Link und gegen die Profilwerte (aus einer vorhandenen .3mf oder .gcode lesen). Das Video zeigt meist Bambu Studio auf einem anderen Drucker.
3. Aneignen als Schalter in `werkzeug/druck.py` (bei Bedarf auch `eingang.py` und Werkstatt); ohne/mit an einem kleinen Teil rechnen, in der .gcode nachweisen, Zeit und Gramm vergleichen. Was das Profil schon kann, nicht doppelt bauen; unklare Werte nicht übernehmen.
4. Festhalten in CLAUDE.md (Lehren aus Videos), `UEBERGABE.md` und im Abschnitt H der Seite.
5. An Tom: Link, was das Video sagt, was übernommen und was nicht, dass nichts gedruckt ist, Vergleichsdruck anbieten.
