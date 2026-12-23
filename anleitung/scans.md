# Foto-Scans, Drehteller, Messmatte

> Lesen bei: Scan-ZIP, Meshroom, FlashBuild, Drehteller-Teilen.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## Foto-Scans (Photogrammetrie, Plan vom 16.11.2026 – **ungetestet**)
- Tom fotografiert selbst (Canon 5D Mark IV, Softboxen) und rechnet am Windows-Laptop (RTX 3060 6 GB) mit Meshroom; er schickt OBJ + Textur (+ MTL) als ZIP.
- Ablauf: ZIP in eigenen leeren Ordner entpacken → `werkzeug/ki_rohling.py` (aufrichten, Maßstab – **Zielgröße erfragen, Scans haben keinen Maßstab** –, schließen, Boden plan)
  → Bild an Tom → bei Farbe `werkzeug/textur_farben.py` → slicen. Große Netze vorher auf ≤ ~500.000 Dreiecke verkleinern.
- Scans glänzender/dunkler/dünner Teile (Saiten, Chrom, Lack) haben Löcher und Beulen. Für Maßhaltiges den Scan nur als Vorlage nehmen und das Teil konstruieren.

## Drehteller für Foto-Scans (`modelle/drehteller.py`, 20.11.2026 – nur gerechnet)
- Alles gedruckt (Toms Wunsch): Sockel Ø212 mit flachem Laufring (Ø160–200), Führungslippen innen/außen und Zapfen · Käfig mit 24 Taschen + 48 Walzen Ø8 × 6,8 mm
  (je zwei pro Tasche gegen Schlupf, stehend gedruckt, Fasen 0,5) in einem Druck · Teller Ø226 (größter Ø mit Spülturm; `--teller <Ø>`), Oberseite nach unten gedruckt ·
  Visier „Kimme und Korn“ (Kopf 2 schwarz) steckt mit 8×8-Zapfen in einem Block vorn am Sockel; Visierlinie 0,5 mm über Tellerunterkante, Korn zeigt auf die Zahlenmitte am Rand, flache Kimme (1 mm), damit die Zahl darüber sichtbar bleibt.
- Markierungen als schwarze Einlage 0,6 mm: oben 25 Linien, Zahlen 1–25 (6./9. mit Punkt), Kreise R50/75/100, Mittelkreuz; **auch auf dem Außenrand** Zahlen 1–25 und senkrechte Linien
  an denselben Stellen (Toms Wunsch, für Kameras von der Seite). Schnittvolumen aller Paare 0. Projekt `drehteller` (1 Sockel, 2 Käfig und Walzen, 3 Teller, 4 Kimme und Korn,
  5 Podest und Stifte, 6 Maßwürfel 20 mm).
- Meshroom-Hilfen: Zufallsmuster (Punkte Ø1,2–2,2, Abstand ≥ 4,2, feste Saat 25) zwischen den Linien, vier **CCTag3-Marker** (IDs 0–3, Ø24, Ringe aus `modelle/drehteller_daten/cctag3.txt`
  = AliceVision/CCTag) auf R75 in Feld 1/7/14/20 mit weißem Rand; drei Löcher Ø4,4 × 3 auf R30 für das Podest (Ø70 × 40, oben 19 Löcher Ø3,3 für Stifte Ø3 × 18).
  Spickzettel für Tom mit Marker-Koordinaten für SfMTransform `from_markers`: `modelle/drehteller_daten/MESHROOM.md`. Mit echten Fotos ungetestet.
- **Schwarz als PETG (21.11.):** Tom hat nur schwarzes PETG → Teller und Maßwürfel: Kopf 2 PETG; alle Einlagen mit **Hinterschnitt-Anker** (`ANKER`/`ANKER_T` in drehteller.py: 0,2 je Seite breiter, 0,4 tief unter der 0,6-Einlage), weil PLA und PETG kaum aneinander haften. Neuer Schalter **`druck.py --bett <°C>`** setzt alle Platten-Temperaturen aller Filamente (sonst nimmt Orca das Höchste: 85 °C vom PETG) – hier 65. Teller 7 h 20, Würfel 1 h 03. Nicht gedruckt.
- **Rastung (20.11.):** 25 V-Kerben (2,4 × 1,0) unter dem Tellerrand in den Feldmitten, am Sockel eine beidseitig eingespannte Brücke (46 × 4 × 1,2 mm, gerechnet ~2 N) mit Nocken r 1
  (0,6 mm Eingriff) bei `RAST_WINKEL` = −90 + 5·14,4° → rastet genau, wenn das Visier auf eine Zahlenmitte zeigt. Geprüft: Schnitt 0 in Rast, 2,4 mm³ bei halbem Feld (= Federweg).
- **Zubehör** `modelle/scan_zubehoer.py`: Halter-Baukasten (3 Spitzen, 2 Säulen stapelbar, 2 Klemmen, V-Auflage; Zapfen Ø3,1 in Podest-Löcher Ø3,3) und **Prüfkörper**
  (Stufenklotz 60 × 52, Stufen 2–10, Löcher Ø2–6, Stifte Ø1,5–4, Pyramide, Halbkugel, Eck-Loch für die Lage); Bezugsmodell `modelle/drehteller_daten/pruefkoerper_bezug.stl`.
  Projekt-Nr. 7 Halter, 8 Prüfkörper.
- **`werkzeug/scan_aufbereiten.py <zip|obj> --aus d [--podest] [--vergleich bezug.stl] [--ziel-mm n]`:** Meshroom (Y oben, Einheit 100 mm aus den Markern) → Z oben, mm →
  Schnitt über Teller (+0,3) bzw. Podest (40,3) → größte Teile → Löcher schließen, sonst Poisson (Tiefe 10, Normalen aus dem Netz, nicht aus der Punktwolke – sonst Blasen)
  → Boden plan (unterste 0,5 mm fehlen) → STL + `_bericht.json`; `--vergleich` legt per ICP (vier Startlagen) auf das Bezugsmodell und misst mittel/95 %/max.
  Mit nachgestelltem Scan geprüft (Rauschen 0,08 mm): mittel 0,20, 95 % 0,30, max 0,47 mm. Braucht `shapely` (steht jetzt in setup.sh).
- **Lehren:** Mit `--zusammen` (Orca `--assemble`) werden die Teile nicht verschoben → STL in Bett-Koordinaten legen (Mitte 128/128), sonst „No object is fully inside“.
  Spülturm (Standardlage x165/y250) passt bis Teller Ø226; Ø230 und größer nur ohne Turm (`enable_prime_tower=0`, Verschieben in die Ecke gab Code -101). Rand-Zahlen = ~49 Kopfwechsel.
  `ironing_type=top` bügelt auch die ganze Sockelplatte (3 h 20 → 9 h 40) – weggelassen. Einlage-Körper „roh“ abziehen, nicht den mit dem Körper geschnittenen (sonst undichte Netze).

## Messmatte und Makroschlitten (`modelle/foto_helfer.py`, 20.11.2026 – nur gerechnet)
- **Messmatte** 250 × 180 × 3, weiß, schwarze Einlage: 4 ArUco-Marker (DICT_4X4_50, IDs 0–3, 30 mm, 0 oben links im Uhrzeigersinn) + Messstriche 1/5/10 mm; Lage der
  Markerecken in `modelle/messmatte.json` (bei Maßänderung neu schreiben: `foto_helfer.py --ziel …` legt sie mit ab). Projekt `messmatte`.
- **`werkzeug/messmatte.py foto.jpg --aus d [--hell] [--dicke 3] [--hoehe <mm> --kamera-abstand 600]`:** Marker finden → Homographie → 10 px/mm Draufsicht → Otsu im Messfeld →
  Außenumriss + Löcher in mm → `_umriss.json`, `.svg`, `_entzerrt.jpg`, optional STL. Nachgestelltes Foto (schräg, Rauschen): Maße auf ±0,2 mm, Löcher Ø10/6 → 9,88/5,92,
  Lochabstand 40 → 39,84. Dicke Teile: Oberkante wirkt größer → `--hoehe`. Für Passteile: Umriss als Vorlage, Bohrungen/Passungen in CAD sauber setzen.
- **Makroschlitten** (Focus Stacking): Schiene 190 × 70 mit Schwalbenschwanz 30/38 × 6 (45°), Schlitten 70 × 70 (Spiel 0,3), Spindel M6 bei y −27/z 22 mit Mutter im Schlitten,
  Knopf Ø40 mit 10 Strichen (= 0,1 mm), Stativmutter 1/4" unten, Kameraschraube 1/4" von unten (Senkung im Schwalbenschwanz-Kanal). Kaufteile: M6-Gewindestange 220 mm,
  4 Muttern M6, Mutter 1/4"-20, Stativschraube 1/4" mit Ring. Projekt `makroschlitten`. Ungetestet, ob der Schlitten unter 1,5 kg Kamera kippelt.

## Erster echter Scan: Amp-Plektrumhalter (21.11.2026, privat in druckwerk-modelle/amp-plektrumhalter)
- **FlashBuild (Apple Object Capture) am Mac:** OBJ + 8k-Textur + MTL, Einheit **Meter ohne echten Maßstab** (Amp kam ~2,7× zu groß), Y oben, Vorderseite +Z.
  8k-PNG nicht mit trimesh-Material laden (Speicher, Prozess abgeschossen) → `skip_materials=True` + Textur vorher auf 4096 verkleinern.
- Ablauf: Höhenprofil je Schicht → Standfläche/Hocker abtrennen (Flächenmitte über Schnitthöhe) → je Achse auf Toms echte Maße skalieren → GLB mit UV →
  `ki_rohling.py --voxel 0.1 --boden schnitt:1.5 --aufrichten aus --oben z` (ragged Unterkante weg).
- **Farben aus dunklen Scan-Texturen taugen nicht** (`textur_farben.py` gab 99,8 % schwarz bzw. fleckige Auto-Farben) → Farbbereiche **geometrisch** festlegen
  (Bespannung als Rechteck-Einlage vorn, Knöpfe über Höhenkarte, Keder als 0,4-mm-Rahmen), Muster `amp-plektrumhalter/modell/halter.py`. Bespannungsrelief kam aus dem Scan mit.
- Keder über die ganze Höhe = viele Kopfwechsel (544 bei 0,08 mm, 8 h 12 min); ohne Keder deutlich weniger.
- **Detailfotos (21.11.):** Farben danach statt nach Gefühl – Bespannung = schwarzer Grund + creme Noppen (versetztes Raster, als Druckmaß 1,0 × 0,8 mm bei 0,25er, 1,4 × 1,1 bei 0,4er; echt 0,65 × 0,53), Keder gold, Knöpfe schwarz mit goldener Kappe, rotes Schild ohne Schrift, LED rot. Flächen auf schräger Scan-Front über eine Scherungs-Matrix aus der gefitteten Ebene bauen (`front()` in halter.py). Manifold-Ausgabe vor dem Export entarten-frei machen (`nondegenerate_faces`), sonst meldet pruefen.py hunderte Null-Splitter. 0,25er: 7 h 33, 496 Wechsel.
- **Ledernarbung, die druckbar ist (21.11.):** keine Fuzzy Skin (wirkt auf alle Köpfe, Noppen würden rau), sondern Worley-Zellen direkt in die Scan-Punkte gerechnet (Rille = Zellgrenze, F2−F1 klein; nur nach innen entlang der Normalen; Bespannung, Bedienfeld und Standfläche per Abstand ausgeblendet) – Scan-Netz ist mit Voxel 0,1 fein genug. Zelle 0,6/Tiefe 0,12 (0,25er), 0,8/0,15 (0,4er). **0,4er feinste Stufe:** Profil 0.12 + `--extra layer_height=0.08` + Detail-Zusätze + `--schoen` (in der .gcode geprüft: 0.08, Arachne, innen-außen-innen); Bericht-Schichthöhe danach von Hand korrigieren. Nicht gedruckt.

- **Fassung 3 (23.11.): konstruiert statt Scan** – Tom wollte den Tragegurt weg und alles detaillierter: der Scan war dafür zu weich. `halter.py <ordner> 0.25|0.4` baut jetzt alles aus Maßen
  (Kasten mit runden Kanten per `batch_hull` aus Scheiben, Mulden, Knöpfe mit Riffelung/Kappe/Zeiger, Buchsen, Kippschalter, Zierstreifen über die Oberseite), Ledernarbung über `refine_to_length(0.14)` + Worley.
  Schlitze von vorn nach hinten nebeneinander: außen 2,0 mm (Toms Wunsch, erst 3,2), innen 1,5 mm, nach unten schmaler, oben Fase. **Lehren:** (1) Bündige Einlage 0,02 über die Fläche
  ziehen – float32 legt sonst eine hauchdünne Haut darüber und die Einlage wird ein eingeschlossener Hohlraum. (2) `decompose()` liefert Hohlräume als Stücke mit **negativem Volumen**; beim Splitter-Filtern
  nur kleine positive Stücke abziehen, nie „Summe der großen“ bilden (füllt die Hohlräume → Farben überlappen). (3) `decompose()` auf Netzen mit ~1000 Stücken zweimal = Speicher weg (Prozess abgeschossen).
  Für reale Geräte künftig gleich so: Scan/Fotos nur zum Vermessen, Modell konstruieren.

- **Fassung 4 (23.11.):** Bedienfeld nach Toms Foto der Oberseite neu vermessen (Foto-Breite = 50 mm → Lage aller Regler/Tasten in mm); Linien, Ringe, Balken jetzt gold (wie am Gerät), Schrift als Balken, Zeiger als Kerbe in der Kappe. Neues Teil mit alten Einstellungen slicen: `--wie <alter ordner>` + neue `--teil` + `--ausgabe <neuer ordner>` klappt. Nur noch 0,25er-Fassung im Lager.
