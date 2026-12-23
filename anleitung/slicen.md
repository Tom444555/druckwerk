# Slicen: alle Schalter, Herstellerwerte, Technik

> Lesen bei: ungewöhnlichen Einstellungen, gemischtem Material, Stützen, Turm, Fäden, neuer Firmware.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## Ablauf
1. `bash werkzeug/setup.sh` (einmal pro Sitzung, ~2 Min.)
2. Modell beschaffen:
   - Technische Teile: OpenSCAD in `modelle/<name>.scad` (Maße als Variablen oben, Kommentare deutsch).
     Mehrfarbig = **eine .scad-Datei pro Farbe**, gleiche Koordinaten (siehe `test_wuerfel`/`test_buchstabe`).
   - Fertige Modelle (Figuren usw.): Tom schickt STL/3MF oder Link (Printables/Thingiverse) → in `modelle/`.
3. Druckbarkeit prüfen: liegt flach auf, Überhänge < 45° oder Stützen, Wandstärke ≥ 1,2 mm, passt in 256 mm.
4. Slicen:
   ```
   python3 werkzeug/druck.py --drucker c5pro --name <name> \
     --teil modelle/a.scad:PLA:1 --teil modelle/b.scad:PLA:2 --farben "schwarz,rot" \
     --zusammen --schicht 0.20 --infill 15 [--waende 3] [--stuetzen auto|baum] [--brim an|aus] [--duese 0.25|0.6|0.8] [--duesen 0.4,0.25,0.4,0.4] [--rau fein|mittel|grob]
   ```
   - `Datei:Material:Slot` – Slot 1–4 = Spule (Kobra) bzw. Kopf (Creator). Materialien: siehe `drucker/*.json`.
   - `--zusammen` = mehrere Dateien bilden EIN mehrfarbiges Teil. Ohne = getrennte Teile, werden verteilt.
   - Schichten: Creator 0.12/0.20/0.24 (0,4-mm-Düse), Kobra 0.08–0.28.
   - `--duese` (nur c5pro, gilt für ALLE Köpfe): 0.25 → Schicht 0.08/0.10/0.12/0.14 · 0.6 → 0.18/0.30/0.42 · 0.8 → 0.32/0.4/0.48
     (Profile in `drucker/c5pro.json → duesen`).
   - `--duesen 0.4,0.25` (seit 15.11.2026) = Düse **je Kopf** gemischt: Schichthöhen und Prozessprofil der kleinsten Düse, Linienbreiten als Prozent der
     jeweiligen Düse, Brückenlinie = kleinste Düse. Bericht nennt die Düse je Kopf. Nur mit Orca-CLI geprüft (Breiten je Kopf in der .gcode), **nicht gedruckt**.
   - `--rau fein|mittel|grob` (seit 15.11.2026) = raue Oberfläche (Fuzzy Skin) an den Seitenwänden: fein 0,1/0,4 mm (Schichtlinien kaschieren), mittel 0,3/0,8
     (Stein, Griff), grob 0,4/1,0 (Stärke/Punktabstand, Tabelle `RAU` in druck.py). Setzt mindestens 3 Wände, Außenwand zuletzt, erste Schicht glatt.
     `--rau-wo kontur|loecher|alle`. **Trägt je Seite bis zur Stärke auf** (gemessen: 0,30 mm bei „mittel“) → nie bei Passteilen, Bohrungen, Gewinden. Nicht gedruckt.
   - Gold = `PLA-SILK` (230 °C, langsamer); mit normalem PLA zusammen meldet der Bericht „gemischt“ – das ist in Ordnung.
5. Ergebnis (auch `auftrag.json`; `auftraege/index.json` wird automatisch neu gebaut → erscheint in der App) liegt in `auftraege/<datum>_<name>_<drucker>/`: `.gcode`, `BERICHT.md`, STL, `slicer.log`.
6. Committen + pushen. An Tom: `.gcode` per SendUserFile + Kurzfassung aus BERICHT.md (Spulen, Zeit, Gramm)
   + **App-Link** `https://tom444555.github.io/druckwerk/#hinzu=<ordner>` (speichert den Auftrag in seiner App; Pages braucht ~1 Min.).

## Faustregeln Einstellungen
- **Viele kleine flache Teile auf einer Platte (Anhänger): immer Rand** `--brim an --extra brim_type=outer_only --extra brim_width=2.5` + erste Schicht 20 mm/s + **`--bett-start 60 --start-plus 5`** (neu 21.12.: nur erste Schicht Bett 60 °C und Düse +5 °C, danach Profilwerte; in der .gcode geprüft) – `auto_brim` setzt bei 0,25er-Düse keinen, und am 21.12.2026 lösten sich mehrere MS-Bullshit-Anhänger (Abstand ≥ 6 mm, damit Ränder nicht verschmelzen).
- Deko/Figur: 0.16–0.20, Infill 10–15 %, Baumstützen bei Überhängen.
- Funktionsteil/Halter: 0.20, Infill 25–40 %, `--waende 4`.
- Hitze/Draußen/Auto: ASA auf `c5pro`. ABS/ASA auf `kobrax` nur kleine Teile (offen → Verzug).
- TPU: langsam, nur ein Material pro Druck empfohlen.

## Herstellerwerte Creator 5 Pro (Recherche 23.11.2026) – in `druck.py` eingebaut, nichts davon gedruckt
- **Quelle:** Flash-Studio-Profile im Zweig `release_0817` von FlashForge/Orca-Flashforge (neuer als unsere Orca-2.5-Profile), Flashforge-Wiki (FAQ, Filament-Leitfaden, Stützmaterial-PDF), Handbuch, Tests (Notebookcheck, Anton Mansson).
- **0,25-mm-Filamentprofile** (`drucker/fs_025/*.json`, 1:1 vom Hersteller): `druck.py` legt sie automatisch über das Filament, sobald der Kopf eine 0,25er-Düse hat. PLA 220 °C, PLA-Silk 230, HS-PETG 235 / Bett 70, PA 0,1, Fluss 0,98, **höchstens 2,8 mm³/s (PETG 2)** – vorher galten die 0,4er-Werte (210 °C, 18 mm³/s → Innenwände/Füllung konnten zu wenig Material bekommen). Neue Profile nachziehen: Datei aus `resources/profiles/Flashforge/filament/<Name> @FF C5P 0.25 nozzle.json` kopieren.
- **Kopfwechsel immer** (c5pro): wartende Köpfe −100 °C (`standby_temperature_delta`), `retract_length_toolchange` 2 mm (Orca 2.5: 3), Ooze-Schutz und Wischturm an. **Wischturm nie abschalten** (Flashforge-FAQ: Köpfe tropfen leicht nach).
- **`--detail`** = Paket „Maximale Details“ (ersetzt die von Hand angehängten `--extra`): Arachne 70 %/20 %, resolution 0.012 (seit 28.11.2026 Herstellerwert, vorher 0.008), eine Wand oben, Außenwand 30 / Kleinumfang 20 / Oberfläche 40 mm/s, Außenwand-Beschleunigung 3000 (wie Flash-Studio-Feinstufe), 8 Deckschichten, Stützen nur ab Platte. Für jede 0,25er-Arbeit nehmen. Hersteller selbst fährt die Außenwand mit 60 und klassischem Wandgenerator; ein Tester fand Standard insgesamt am besten – unsere langsamere Fassung ist am Gerät noch zu bestätigen.
- **`--figur` (seit 29.11.2026, Lehre Buddha 150):** Stützen auch auf dem Modell statt nur ab Platte – Kinn, Hände, Ohren hingen über der eigenen Figur ohne Stütze und wurden zu Fadenknäueln. **Für jede Figur/freie Form mit `--detail --figur` slicen**; Gitarren und flache Reliefs weiter ohne (Stützen an feinen Oberseiten). Prüfteil: `modelle/figurtest.py` → Auftrag `2026-11-29_figurtest_c5pro` (Pilz mit Kragen über dem Sockel, Faden-Stifte, Bordeaux Kopf 2 bei 205 °C, Rippen 0,3 mm; 58 min).
- **`--stuetz-kopf <n>`** = Kontaktschicht der Stützen aus anderem Material (Flashforge-Wiki Creator 5): Abstand oben/unten 0, 3 Kontaktlagen oben, 0 unten, Muster `rectilinear_interlaced`, Kontakt-Abstand 0, Stützkörper bleibt im Hauptmaterial; PLA-Köpfe werden bei PETG-Kontakt auf ≥ 225 °C gesetzt, Bett 65 (PLA+PETG automatisch). `--stuetz-koerper` = auch der Körper (PVA/BVOH/HIPS); bei PVA/BVOH normale statt Baumstützen. Bericht nennt: Deckel ab, Tür auf, Kammerheizung aus.
- **Was zu was:** PVA → PLA/TPU · BVOH → PLA/TPU/PETG · HIPS → ABS/ASA · PLA → PETG/TPU · PETG → Kontakt unter PLA (Toms schwarzes PETG passt; dunkel unter weiß kann Spuren lassen). Steht in `wissen/filamente.json → mischen`.
- **Am Gerät:** Kopfversatz nach jedem Firmware-Update/Düsentausch neu (sonst leidet feine Schrift), Düsen vorher säubern; einmal Vibration- und VFA-Kompensation; jede Düse möglichst bei einem Material. In `wissen/c5pro.json → probleme`.
- **Wischturm wie der Hersteller (seit 28.11.2026, Toms Wunsch „so klein, dass er noch sauber druckt“):** `druck.py` setzt für c5pro Breite 35 mm (vorher 45), Menge je Kopfwechsel
  `prime_volume` 20 mm³ bei 0,25-mm-Düse bzw. 30 mm³ sonst (vorher 45), Abstand 165 %, `rib`-Wand, Rand automatisch – Werte aus Flash Studio `release_0817`
  („0.10mm Standard @FF AD5X 0.25 nozzle“ bzw. „0.20mm Standard @FF C5“). Wirkt auch bei `--wie`/`neu_rechnen.py`; `--extra prime_volume=<mm³>` überschreibt (kleiner = Versuch, am Gerät unbestätigt).
  Gemessen: Strat-Anhänger 43 → 29 min, 3,6 → 2,1 g · Halter 160 4 h 13 → 3 h 14 · Schecter 190 7 h 17 → 6 h 12 · Verstärker 1 d 6 h 36 → 1 d 0 h 56. Alle Mehrkopf-Aufträge neu gerechnet
  **außer Strat 190/240** (brauchen danach `spulenwechsel.py` und die Farbe „schwarz“ in auftrag.json – beim nächsten Anfassen mitziehen) und den privaten Aufträgen.
- **Nachrecherche 28.11.2026 (`wissen/recherche_c5pro_2026-11-28.md`, Vergleich mit Flash Studio 1.7.15 = Zweig `release_0817`, neuer gibt es öffentlich nicht):** Start-/Wechsel-Befehle, 0,25-Filamentprofil und Turm sind gleich.
  Maschinenprofil des Herstellers weicht ab: Rückzug 1,0 statt 0,8 mm, ab Fahrweg 1 statt 2 mm, Nachschub nach Kopfwechsel 0 statt −0,8. **Seit 29.11.2026 (Toms Ja nach den Fäden am Buddha 150) setzt `druck.py` für c5pro Rückzug 1,0 mm ab 1 mm Fahrweg** (`--extra retraction_length=…` überschreibt); Nachschub bleibt. Ältere Aufträge haben noch 0,8/2 – erst beim Neu-Rechnen.
  **Neu: `druck.py --temp <kopf>=<°C>`** (Düsentemperatur je Kopf, mehrfach; wirkt auch mit `--wie`; in der .gcode geprüft) – für Fremd-Filament, das bei 220 °C schmiert (Toms Professional-Lab-PLA: Etikett 190–220 °C).
  **Rot/Bordeaux am Anhänger (Kopf 2):** Ursache offen – Düse teilweise zu (war am 24./25.11. verstopft), zu heiß, feucht oder Farbstoff. Reihenfolge: von Hand fördern → Anhänger mit `--temp 2=205` → Spule in anderen Kopf. **Kopf-Versatz hat Tom am 27.11.2026 kalibriert (nach dem Firmware-Update, vor dem Anhänger)** – die Farben saßen richtig; war die Düse von Kopf 2 dabei nicht sauber, kann dessen Höhe trotzdem danebenliegen (sähe ähnlich aus) → bei Misserfolg des 205-°C-Tests Düse säubern und Abstimmung wiederholen.
  **Firmware 2.0.0** (22.10.2026): u. a. bessere Qualität bei 0,08–0,12 mm, exFAT; kein Zurück auf ≤ 1.9.8; Tom hat laut eigener Aussage (28.11.) gleich nach der Lieferung Mitte November aktualisiert → sehr wahrscheinlich 2.0.0 (Versionsnummer nicht abgelesen). **Fluss-Kalibrierung am Gerät** wird vom Druckvorschub 0,1 in unserer .gcode überschrieben (OrcaSlicer #14933) – Abschalten für Fremd-Filament wäre ein Versuch, nicht eingebaut.
- **Nicht übernommen:** 0,08-Stufe für 0,4-Düse aus Flash Studio (fehlt in Orca 2.5; weiter Profil 0.12 + `--extra layer_height=0.08`), gemischte Düsen in Flash Studio laut einem Tester nicht unterstützt → `--duesen` bleibt Versuch.
- **Neu rechnen:** `python3 werkzeug/neu_rechnen.py <ordner…> [--detail-025]` rechnet Aufträge mit allen alten Einstellungen (über `--wie`) und den neuen Herstellerwerten neu; Ordner/Dateinamen/Projekt bleiben. Aufträge ohne Projekt-3MF (zu groß, `gross.py`) gehen so nicht.

## Technik-Notizen
- OrcaSlicer v2.5.0 CLI unter `xvfb-run`. Profile werden aus den Hersteller-JSON (inherits-Kette)
  aufgelöst; Werte außerhalb des erlaubten Bereichs korrigiert das Skript selbst (steht in slicer.log).
- Flashforge-Filamente: `filament_is_support` fehlt im Profil → Skript ergänzt es.
- **Druckplatte** (`platte` in drucker/*.json, Standard „Textured PEI Plate“) setzt `curr_bed_type` – sonst nimmt Orca
  „Cool Plate“ und heizt PLA nur auf 35 °C (Fehler vom 10.11.2026, Druck misslungen). Nach dem Slicen prüfen:
  Kobra `G9111 bedTemp=60`, Creator `M140 S55/60`.
- Jeder Auftrag bekommt zusätzlich `<name>_<drucker>.3mf` (Projekt mit Einstellungen, Feld `projekt`) – App-Knopf „3MF-Projekt laden“.
- `druck.py` rendert automatisch `vorschau.png` (OpenSCAD, Farben je Spule) → App zeigt es sofort, 3D lädt dahinter nach.
- Große Netze bekommen eine leichte Kopie `*.app.stl` (~60.000 Dreiecke, Feld `teile_app`) nur für die 3D-Ansicht am Handy.
- Vorschaubild für die Drucker-Anzeige (seit 15.11.2026): `druck.py` schreibt `vorschau.png` als Thumbnail-Block (Größe aus dem Maschinenprofil, 140×110 PNG)
  hinter den Kopfblock der .gcode (`bild_in_gcode`, Feld `bild_im_gcode`). Format wie OrcaSlicer; **am Gerät bestätigt 28.11.2026** (Buddha 150 per USB: Bild zu sehen, Druck läuft – erster USB-Druck einer Druckwerk-.gcode).
  Ältere Aufträge haben es erst nach neuem Slicen.
- `druck.py --bemalt` mit `--groesse`/`--skala`/`--matrix` (`bemalt_umformen`): schreibt nur die Eckpunkte neu, die Bemalung bleibt unverändert; von der Matrix zählt
  nur der 3×3-Teil (Lage bestimmt der Slicer). Spiegeln geht nur bei einfacher Bemalung (ein Farbcode je Dreieck).
- Später (Stufe 2): Senden per LAN über Heim-Brücke (Kobra X: MQTT, grunna/ha-anycubic-kobra-x-lan;
  Flashforge: HTTP 8898, Parallel-7/flashforge-api-docs). Erst nach Kauf am echten Gerät testen.
