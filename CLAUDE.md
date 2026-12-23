# druckwerk – Arbeitsanleitung für Claude

Tom beschreibt etwas, schickt Foto, STL oder Link → Claude liefert die **fertige .gcode für den USB-Stick**, ein Bild und Zeit/Gramm. Antworten kurz, deutsch, handytauglich.
Diese Datei wird immer mitgelesen: **kurz halten**. Einzelheiten stehen in `anleitung/` – nur die passende Datei lesen, nicht alle.

## Gerade gültig
- **Drucker:** Flashforge Creator 5 Pro = `c5pro` (immer, nicht nachfragen; 256 mm, 4 Köpfe, geschlossen). `kobrax` nur, wenn Tom ihn nennt.
- **Köpfe (seit 20.12.2026):** 1 grau · 2 weiß · 3 schwarz · 4 bordeaux (`--temp 4=215`), alles PLA, alle **0,25-mm-Düse**. Fehlende Farben: gold/creme → 2, rot/weinrot → 4, silber/holz → 1.
  Wechselt oft: liegt der Stand mehr als ein paar Tage zurück, vor dem Slicen einmal fragen und hier nachtragen.
- Offenes, letzte Aufträge, Rückmeldungen: `UEBERGABE.md` (kurz). Älteres nur gezielt mit grep in `UEBERGABE_VERLAUF.md`.

## Wo steht was
| Thema | Datei |
|---|---|
| **3D-Modell bauen oder verbessern** (Pflicht vor jedem Modell) | `anleitung/modellbau.md` |
| Maße, Passungen, Gewinde, technische Teile | `werkzeug/QUALITAET.md` |
| Erfahrungen Relief, Miniatur, 2D-Umrisse, Gridfinity | `anleitung/modelle_erfahrung.md` |
| Schrift, Namen, Anhänger | `anleitung/schrift_namen.md` |
| Figuren, KI, fremde Netze | `anleitung/figuren_ki.md`, `werkzeug/KI_MODELLE.md` |
| Gitarren · LED-Leiste und Serienteile · Scans und Drehteller | `anleitung/gitarren.md` · `ledleiste.md` · `scans.md` |
| Alle Slicer-Schalter, Herstellerwerte, Stützen, Turm | `anleitung/slicen.md` |
| App und Werkstatt · Brücke, Kamera, Strom | `anleitung/app.md` · `bruecke.md` |
| Köpfe-Anpassen in der App, Karteikarten | `anleitung/koepfe_lager.md` |
| Freie Ideen („mach dir Gedanken“) | `wissen/ideengebung.md` |
| Video/Transkript zum 3D-Druck | `anleitung/videos.md` |
| Druckfehler, Fehlercodes | `wissen/c5pro.json → probleme` |
| Welches Projekt, welches Skript gehört wozu | `lager/KATALOG.md` (`python3 werkzeug/katalog.py`) |
| Sonst nirgends zu finden | `anleitung/skill_archiv.md` |

## Ablauf
1. `bash werkzeug/setup.sh` (einmal je Sitzung).
2. Modell nach `anleitung/modellbau.md`; Skript nach `modelle/`, erzeugte STL nach `/tmp`.
3. `python3 -W ignore werkzeug/pruefen.py /tmp/x/*.stl --duese 0.25` → 0 Fehler. Bild mit `werkzeug/blick.py` selbst ansehen. Bei Geschmacksfragen erst Bild an Tom, dann slicen.
4. Slicen (0,25er, volle Details):
   ```
   python3 werkzeug/druck.py --drucker c5pro --name <name> --teil /tmp/x/a_bordeaux.stl:PLA:4 --teil /tmp/x/a_schwarz.stl:PLA:3 \
     --farben "grau,weiss,schwarz,bordeaux" --zusammen --duese 0.25 --schicht 0.08 --detail --infill 15 --temp 4=215 \
     --gruppe <projekt> --gruppe-titel "<Projekt>" --nr 1 --titel "<Teil>" --datei <Name> --bereich <musik|foto|werkstatt|deko|drucker> --schlagworte "a,b"
   ```
   `--farben` gilt je Kopf 1–4, nicht je Teil. Neu slicen mit alten Einstellungen: `--wie <ordner>` (danach `--teil`, `--ausgabe`).
5. `python3 werkzeug/gcode_pruefen.py auftraege/<ordner> --bild /tmp/x/spur.png` → „alles in Ordnung“ und Bahnenbild ansehen.
6. `UEBERGABE.md` (eine Zeile) und bei neuem Projekt `modell` in `lager/karten.json` ergänzen, dann `bash werkzeug/ablegen.sh "Nachricht"`.
7. An Tom: .gcode per SendUserFile + Bild + Köpfe, Zeit, Gramm + `https://tom444555.github.io/druckwerk/#projekt:<gruppe>`.

## Einstellungen in Kurzform
- **Figur/freie Form:** `--detail --figur` (Stützen auch auf dem Modell). **0,4er-Sichtteil PLA:** 0,20 oder 0,12 mit `--schoen`. **Funktionsteil:** 0,20, 25–40 %, `--waende 4`.
- **Viele kleine flache Teile auf einer Platte:** `--brim an --extra brim_type=outer_only --extra brim_width=2.5 --extra initial_layer_speed=20 --bett-start 60 --start-plus 5`, Abstand ≥ 6 mm.
- PLA + PETG: Bett 65 (automatisch). TPU allein. Hitze/draußen: ASA. Schmiert eine Farbe: Düse/Spule dieses Kopfes, `--temp <kopf>=205`.
- .gcode < 100 MB (`--extra resolution=0.05`). Wischturm nie abschalten. Lange Slicer-Läufe im Hintergrund.

## Harte Regeln
- **Am Drucker bestätigt oder nur gerechnet** – immer dazusagen, nichts als bewiesen verkaufen.
- Senkrechte Flächen: Schrift und Schilder bündig. Bettseite: unter jeder Farbe Material oder Bett. Teile dünner als 6 mm nie stehend drucken. Kein Teil beginnt in der Luft.
- **Lager ist öffentlich:** nur eigene Modelle oder CC0/CC-BY/CC-BY-SA (Urheber nennen). Alles andere ins private `Tom444555/druckwerk-modelle` oder nur in den Chat. Nie Seriennummer, Check Code, Schlüssel einchecken.
- Jedes neue Projekt bekommt eine eigene `--gruppe`; nie in eine fremde Gruppe legen. Sprechende Namen („Schecter Korpus“).
- Nur tun, was Tom sagt; keine anderen Aufträge ungefragt neu rechnen. Löschen nur auf sein Ja. Hat ein Auftrag `geaendert` in `auftrag.json`, war Tom selbst dran: seine Notiz übernehmen und es ihm sagen.
- App-Änderung: Playwright 390×844 prüfen und `CACHE` in `sw.js` hochzählen.
- Sparsam: direkt selbst arbeiten, ein Kontaktbogen statt vieler Bilder, lange Ausgaben kürzen.

## Pflege dieser Anleitung
Neue Erkenntnis → in die passende Datei unter `anleitung/` (Modellbau-Lehren nach `modellbau.md`), bestätigte Werte nach `wissen/*.json` (Herkunft „Gerät“). Hier nur ändern, was unter „Gerade gültig“ steht oder für jede Aufgabe gilt. Diese Datei bleibt unter 8 KB, `UEBERGABE.md` unter 6 KB (Älteres nach `UEBERGABE_VERLAUF.md`).
