# Erfahrungen aus fertigen Modellen (Relief, Umrisse, Miniatur, Gridfinity)

> Zum Nachschlagen für ähnliche Teile. Der aktuelle Weg steht in modellbau.md und geht im Zweifel vor.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## Qualität: technische Teile wie konstruiert (seit 15.11.2026) – Regeln in `werkzeug/QUALITAET.md`
- **Pflicht-Schleife vor jedem Slicen eines neuen Teils:** bauen → `python3 werkzeug/pruefen.py <stl…>` (0 Fehler) → `python3 werkzeug/ansichten.py <stl…> --aus bild.png`
  und das Bild SELBST ansehen → korrigieren (höchstens 3 Runden) → Bild an Tom → erst dann slicen. Kurz: `cad.py <skript> --name n --pruefen --bild /tmp/n.png`.
- `werkzeug/profi.py` (build123d): Tabellen (Wand = Vielfache 0,45 mm, Spiel-Klassen, Lochaufmaß) und Helfer – sichere Rundung/Fase, Fase unten gegen Elefantenfuß,
  Senk-/Schraubloch (waagrecht automatisch Tropfenform), Einschmelzmutter, Rippe, Rändelung, Waben, Schrift mit Mindeststrich, Schnapphaken, Schwalbenschwanz,
  Scharnier, Gewinde/Normteile (`bd_warehouse`), Zahnräder (`py_gearworks`), 45°-Druckgewinde, Teilung mit Passstiften. Selbsttest: `python3 werkzeug/profi.py`.
- Vorzeige-Teile als Muster: `modelle/profi/gitarrenhalter.py` (PETG + TPU-Auflage), `zahnradpaar.py`, `dose.py` (Gewindedeckel, Waben, Gold-Einlage).
- `cad.py` neu: `--arg k=v`, `--pruefen`, `--bild`, `--ohne-step`; vernetzt vor dem Export frisch (vorher teils offene STL).
- Wann was: einfache Klötze/Halter → OpenSCAD + Baukasten; alles mit Rundungen, Gewinden, Zahnrädern, STEP → build123d + profi.py.
- Alle Spiele/Passungen sind gerechnet, nicht gedruckt – nach Toms Kalibrier-Teil 4 in `profi.py` und `baukasten.scad` nachstellen.

## Weitere Werkzeuge (seit 14.11.2026)
- **Technik-Baukasten** `modelle/baukasten/baukasten.scad` (`use <baukasten/baukasten.scad>`): Durchgangs-/Senklöcher M3–M8, Einschmelzmuttern M3–M5,
  Mutterntaschen, Langloch, Schnapphaken, Schwalbenschwanz, Gewinde M6–M12, Kantenrundung/Fase, Wandlasche, Schlüsselloch, Kabel-Clip.
  Globales `spiel=0.2` – nach Toms Passungs-Test (Kalibrier-Teil 4) anpassen. Tabelle: `modelle/baukasten/LIESMICH.md`. Für Funktionsteile zuerst hier nachsehen.
- **CAD-Stufe build123d** `werkzeug/cad.py <modell.py> --name <n>` → `modelle/<n>.stl` (je Farbe) + `.step`; Beispiel `modelle/beispiel_winkel.py`.
  Nehmen, wenn Rundungen/Fasen/STEP gefragt sind; einfache Teile weiter in OpenSCAD.
- **Bild-zu-Farbrelief** `werkzeug/bild_relief.py bild.png --name <n> --breite 180 --rahmen 6 [--nur-bild /tmp/v.png]` → bis zu vier überlappungsfreie STL
  (schwarz/gold/rot/weiß oder `--farben auto`); gibt den passenden druck.py-Aufruf aus. Erst `--nur-bild` zeigen, dann Netze.
- **Kalibrier-Set** `modelle/kalibrier/` (haftung, winkel, versatz_k1–k4, passung, bruecke) – als Aufträge `…_kalibrier_1…5_c5pro` gesliced.
  Was Tom je Teil meldet und wie daraus Werte werden: `modelle/kalibrier/LIESMICH.md`. Bestätigte Werte in `wissen/c5pro.json`, `wissen/filamente.json`
  (Herkunft dann „Gerät“) und hier unter Technik-Notizen eintragen.
- **Druck-Tagebuch** (`tagebuch.js`): Tom schickt „druckwerk: Druckergebnis …“ aus der App (Auftrag, Einstellungen, Note, Mängel, Notiz, Foto im Chat).
  Daraus Einstellungen ableiten, neu slicen und die Erkenntnis in `wissen/*.json` festhalten.
- **Geführter Auftrag**: Fragen je Weg stehen in `wissen/workflow.json → wege[].fragen` (Tab Neu, Umschalter „Geführt“).
- `setup.sh` installiert zusätzlich trimesh/manifold3d/scikit-image, build123d und pymeshlab (ohne pymeshlab entstehen keine `*.app.stl`).

## Organische/feine Modelle (Erfahrung Gitarren-Reihe, 11.–12.11.2026)
- **Erst Bild, dann Druckdatei:** bei Deko/Entwürfen zuerst eine schnelle Vorschau schicken (Sekunden), Tom entscheidet, dann slicen (bis 10 Min.).
  Bei Geschmacksfragen 3–4 Varianten nebeneinander rechnen und die beste nehmen. Toms Fotos = Stilvorlage, kein 1:1-Nachbau fremder Motive.
- **Relief statt OpenSCAD** für Bäume, Blätter, Borke, Leder usw.: Höhenfeld in numpy → wasserdichtes Netz (manifold3d, bei y=0 abschneiden),
  eine Höhenkarte je Farbe, Farben überlappen nie. Vorlage: `werkzeug/baum_relief.py` (`--saat N`, `--nur-bild x.png`). Liegt flach auf dem Bett → keine Überhänge.
- **Fremde Ein-Körper-STL mehrfarbig machen:** `werkzeug/gitarre_farben.py` (Schnitte per Boolean, Splitter mit decompose filtern); lose Teile: `werkzeug/lose_teile.py`.
- **Passung zweier Teile** (z. B. Gitarre im Ständer) immer per Schnittvolumen prüfen (manifold `a ^ b`, soll 0 mm³ sein) – Maße der Gabel stehen in `baum_relief.py` oben.
- **Feine Stege < 0,45 mm:** `--extra wall_generator=arachne --extra min_bead_width=70% --extra min_feature_size=20%`, sonst lässt der Slicer sie weg.
  Stützen: `auto` (Baumstützen gaben Slicer-Fehler). Schicht 0.12 für feine Reliefs.
- **Dateigröße:** GitHub lehnt Dateien > 100 MB ab. Sehr feine Modelle: `--extra resolution=0.06` (G-Code wird ~20 % kleiner), Netze ≤ ~500.000 Dreiecke je Farbe.
  Große erzeugte STL in `modelle/` nicht einchecken (.gitignore), wenn ein Skript sie neu bauen kann. Alte Stände eines Auftrags ersetzen, nicht sammeln.
- **Farben:** Tom mag die Verstärker-Farben schwarz / gold / rot / weiß; Farben nur tauschen = gleiche STL, andere Slots, neu slicen (kein Neubau).
- **Git:** ein zweiter Chat schreibt ins selbe Repo. Reihenfolge: `git add -A && git commit` → `git fetch` → `git rebase origin/main` → **Status prüfen** (Konfliktmarker in
  UEBERGABE.md entfernen, beide Teile behalten) → `druck.index_neu(Path('auftraege'))` → commit → `git push origin HEAD:main`. Nie mitten im Rebase `git add -A`.

## Stehendes Relief / Lichtbild für die 0,4-mm-Düse (Erfahrung `modelle/lebensbaum_licht.py`, 19.11.2026 – nur gerechnet)
- **Feinste Details mit der Serien-Düse: Relief STEHEND drucken** (Prinzip Lithophanie): jede 0,12-mm-Schicht zeichnet die Tiefe als Kontur, statt Stufen auf der Deckfläche.
  Platte im Grundriss biegen (Radius 130 mm) → dünne Wand wird steif und steht von selbst; Bild beim Bauen spiegeln und 180° drehen, damit es seitenrichtig nach vorn (−Y) zeigt.
- **Stützfrei rechnen:** Dickenfeld von oben nach unten durchgehen, `t[j] = max(t[j], t[j+1] − tan(55°)·RES)` → unter jedem Vorsprung entsteht eine Fase.
- Weiß: Himmel 1,5 mm, dünnste Stellen (Mond, Sterne) 0,85 mm = zwei Bahnen → leuchten mit Licht dahinter; Füllung 100 %, damit dicke Stellen gleichmäßig dunkel bleiben.
- Slicen: `--schicht 0.12 --schoen --infill 100 --stuetzen aus --brim an --extra resolution=0.05` (hält die .gcode unter 100 MB; Netz ~800.000 Dreiecke, STL nicht ins Lager).
- `pruefen.py` meldet bei Reliefs „Details < 0,45“ / „Wand < 0,8“ wegen der Oberflächen-Riefen – bei Reliefs kein Fehler.
- **Flash Studio am Mac (Befund 19.11.):** unsere .3mf bringt die Prozess-Einstellungen dort nicht mit (Stützen waren aus) → Tom die **.gcode** geben, bis das behoben ist.
  **Ursache (20.11., Quelltext FlashForge/Orca-Flashforge `Plater.cpp`):** Liegt schon etwas auf der Platte, fragt Flash Studio „Als Projekt öffnen / Nur Geometrie importieren“ und hat **Geometrie vorausgewählt**; „Importieren“ (⌘I) und jede weitere 3MF beim Öffnen mehrerer Dateien laden ebenfalls nur die Form. Unsere 3MF selbst wird als Bambu/Orca-Projekt erkannt (Application `BambuStudio-…`), Version 02.08 > 01.10 gibt höchstens einen Hinweis, Einstellungen werden trotzdem geladen. Lösung: „Als Projekt öffnen“ bzw. ⌘O auf leerer Platte, einmalig Einstellungen → Ladeverhalten → „Alles laden“. Hinweis steht in der App (Projektseite, Anleitungen). **Bestätigt an Toms Mac 24.11.2026 (Schecter 190):** als Geometrie geladen → Warnung „floating regions“, keine Stützen, 5 h 43 / 26,0 g; als Projekt geladen → Stützen da, 33,69 g (aufs Hundertstel wie unsere .gcode), 236 Kopfwechsel (wir 238), 7 h 25 (wir 7 h 17). Erkennungszeichen für Tom: Spalte „Support“ in der Filament-Tabelle und gleiche Gramm wie im Bericht. **„Print plate“ bleibt mit unserem Projekt grau** (Drucker verbunden, idle): das Druckerprofil aus unserer 3MF nimmt Flash Studio nicht zum Senden. Mit Flash-Studio-eigenem Profil (Geometrie + Stützen von Hand an) wurde der Knopf blau: 28,18 g, 6 h 10, 233 Wechsel – Modell-Gramm fast gleich (17,93 statt 18,04), aber kleinerer Wischturm (8,1 statt 13,6 g) und Hersteller-Geschwindigkeiten statt `--detail`. Offen: 3MF so schreiben, dass Flash Studio sie direkt senden lässt (Drucker-/Prozessnamen wie in Flash Studio). Namen in Toms Flash Studio (Foto 24.11.): Drucker „Flashforge Creator 5 Pro“ + Düse 0.25 (Hardened), Prozess „0.08mm Standard @FF C5 0.25 nozzle“ (Schicht 0,08 / erste 0,10, Naht Aligned, Precise wall an, eine Wand oben an), Filamente „Flashforge PLA …“; „Wall generator“ sieht man dort nur mit eingeschaltetem Experten-Schalter neben Global/Objects.
  **Eigentliche Ursache gefunden und behoben (24.11.2026 abends, `werkzeug/fs_3mf.py`, von `druck.py` nach jedem Slicen aufgerufen):** Heißt ein Profil in der 3MF wie ein System-Profil
  („0.08mm Standard @FF C5 0.25 nozzle“), setzt Flash Studio beim Öffnen ALLE Werte auf das System-Profil zurück, außer denen in `different_settings_to_system`
  (`PresetCollection::load_external_preset` → `update_non_diff_values_to_base_config`). Die Orca-CLI schreibt das Feld leer → Stützen und Detailwerte gingen verloren, auch bei „Als Projekt öffnen“.
  `fs_3mf.herrichten()` trägt dort alle Prozess- und Filament-Schlüssel ein (Listen in `drucker/fs_schluessel.json`, aus Flash Studios `Preset.cpp`), lässt das Druckerprofil bei Flash Studio
  und nimmt die eingebettete .gcode samt Verweisen heraus (öffnet als normales Projekt in „Prepare“, 3MF wird kleiner). Geprüft: hergerichtete Halter-3MF schneidet in der Orca-CLI wieder auf
  16,85 / 7,55 g; `--wie` liest sie weiter. **In Flash Studio selbst noch unbestätigt** (Toms Test offen). Umgestellt: Schecter 190, Strat 190/240, Halter 190, beide Anhänger; übrige Aufträge mit
  `python3 werkzeug/fs_3mf.py auftraege/<ordner>` nachziehen, sobald Tom es bestätigt hat. **Achtung Strat:** die Pause für den Spulenwechsel (Creme → Schwarz) steckt nur in unserer .gcode –
  beim Neu-Schneiden in Flash Studio fehlt sie → Strat per .gcode drucken oder die Pause dort am Schichtregler bei 8,26 mm (240er: 10,34 mm) von Hand setzen.

## Mehrfarbige Teile aus 2D-Umrissen (Erfahrung `modelle/gitarre_rotschwarz.py`, 15.11.2026)
- Eigener Entwurf statt Nachbau: Umrisse als Splines → manifold3d `CrossSection` → Prismen je Farbe; `python3 modelle/gitarre_rotschwarz.py --ziel /tmp/x --bild /tmp/x/v.png`.
- **Farben in 2D aufteilen, nie 3D-Körper voneinander abziehen** (gab tausende Splitter). Zwischen Farben 0,02 mm Fuge; Polygone mit `FillRule.NonZero`.
- Vor dem Extrudieren `simplify(0.004)` (fast gerade Spline-Punkte machen das Netz undicht); Inseln entfernen; spitze Keile an Ring-Enden abschneiden.
- Gleiche Farbe übereinander: obere Lage 0,012 mm einziehen und 0,03 mm überlappen, sonst deckungsgleiche Wände. Ringe 0,04 mm einziehen.
- Markennamen/Logos weglassen. Feine Stege < 0,45 mm → Arachne-Zusätze (siehe unten). Nur gerechnet, nicht gedruckt.

## Fünfte Farbe und zweiteilige Modelle (Erfahrung `modelle/gitarre_rundum.py`, 16.11.2026 – nur gerechnet)
- **Fünfte Farbe:** zwei Farben, die in getrennten Höhen liegen, beim Slicen auf denselben Kopf legen (`--teil a.stl:PLA:4 --teil b.stl:PLA:4`), danach
  `python3 werkzeug/spulenwechsel.py <gcode> --kopf 4` → setzt `M25` in die Höhen-Lücke; im BERICHT.md Höhe und Farben nennen. Am Gerät unerprobt.
- **Maximale Details mit 0,25-mm-Düse:** `--duese 0.25 --schicht 0.08` + `--extra` `wall_generator=arachne`, `min_bead_width=70%`, `min_feature_size=20%`,
  `resolution=0.008`, `only_one_wall_top=1`, `outer_wall_speed=30`, `small_perimeter_speed=20`, `top_surface_speed=40`, `top_shell_layers=8`,
  `support_on_build_plate_only=1` (sonst Stützen an feinen Teilen auf der Oberseite). Dünnster Strich im Modell 0,28 mm.
- **Teilen über 250 mm:** nicht quer durchsägen, sondern eine Fuge nehmen, die es am Original gibt (hier Hals mit durchgehendem Zapfen); Zapfen so legen, dass er auf dem Bett steht,
  Spiel 0,12 mm je Seite, Schnittfläche nie deckungsgleich mit vorhandenen Flächen (0,06 mm versetzen). Mit dem Maßstab wachsen die Details nur, wenn Feinheiten als
  Druckmaß `p(mm)` und echte Maße als `max(echt, p(...))` angegeben sind.
- **Gewölbte/abgeschrägte Flächen bei mehrfarbigen Einlagen:** alle Farbkörper gemeinsam verformen (`refine_to_length` + `warp_batch`), nicht einzeln schneiden.

## Detailgetreue Miniatur eines realen Gegenstands (Erfahrung Gitarren-Miniatur 16.–17.11.2026 – nur gerechnet)
So kam `modelle/gitarre_rundum.py` zustande; für ähnliche Vorhaben (Instrument, Gerät, Fahrzeug als Modell) genauso vorgehen:
1. **Vorlagen sammeln:** gerade Vorderansicht, Rückseite, Seite, Nahaufnahmen aller Anbauteile, dazu ein Maßblatt. Fremde CAD-Dateien nur zum Abgleich, nicht ins Lager.
2. **Aus dem Foto vermessen:** Maßstab und Perspektive über bekannte Abstände herausrechnen (hier 24 Bundabstände, Mensur 648), Umriss und Lage aller Teile als Daten in eine
   JSON neben dem Skript. Muster (Wolkung) per Bandpass + Schwelle aus der Nahaufnahme.
3. **Ein parametrisches Skript in echten mm**, am Ende auf `--laenge` skaliert. Feinheiten als Druckmaß `p(mm)`, echte Maße als `max(echt, p(...))` → dasselbe Modell geht in 160 und 370 mm.
   Je Farbe eine Liste von Körpern; Farben nur an Flächen berühren lassen (2D aufteilen, Fuge 0,03), Schnittvolumen aller Farbpaare ausgeben (soll 0 sein).
4. **Runde um Runde mit Tom:** nach jeder Änderung ein gerendertes Bild der betroffenen Stelle selbst ansehen und schicken (pyvista unter `xvfb-run -a`), Toms Foto daneben denken.
   Toms Aussage zur Lage/Form geht vor der eigenen Foto-Deutung (Armschräge: eigene Deutung war falsch; Buchsenplatte: „Kante“ war nur Schatten). Geschätzte Werte (Tiefen, Winkel)
   als ein Parameter anlegen und Tom nennen.
5. **Anbauteile an gekrümmten Flächen** (Buchsenplatte an der Zarge): Platte aus dem versetzten Umriss schneiden (`K.offset(+t) − K.offset(−e)` ∩ Form entlang der Normalen),
   nicht als ebene Scheibe aufsetzen. **Kantige Ausfräsungen:** Quader mit `trim_by_plane` je Fläche beschneiden (Ebene durch Kante am Rücken und Tiefpunkt).
6. **Funktion nur, wo der Maßstab es trägt:** Steckzapfen, Steckwirbel mit Kegel, Saitenfach erst ab 370 mm; im kleinen Stück dieselben Stellen als Farbdetail.
7. **Farbe über Schichtung:** dünne Haut (0,16 mm) der hellen Farbe über dunklem Muster wirkt echter als zwei Farben nebeneinander – Durchscheinen am Gerät unbestätigt.
8. **Slicen** mit den Werten aus „Maximale Details mit 0,25-mm-Düse“; nur das betroffene Teil neu slicen, Ordnernamen behalten, Zeiten/Gramm melden. Markennamen und Schriftzüge weglassen.

## Gridfinity (`modelle/gridfinity/`, 21.11.2026)
- Bibliothek gridfinity-rebuilt-openscad (kennetek, **MIT**, `LICENSE` liegt dabei) als Kopie in `modelle/gridfinity/src` + `gridfinity-rebuilt-baseplate.scad`.
- **OpenSCAD hier ist 2021.01:** `cgs()`/`bin_subdivide` scheitern („No grid element available“, $-Variablen) → Fachgröße selbst rechnen (`bin_get_infill_size_mm` / Zellen,
  `- d_div/2`), Lage weiter mit `bin_translate`, dann `compartment_cutter(…, center_top=false)`; Muster `drehteller_kiste.scad`. Grundplatte: Datei per `include` und Werte danach überschreiben.
- OpenSCAD-STL hat Splitter/Nan-Volumen → vor dem Slicen mit pymeshlab säubern (Duplikate, Komponenten < 2 % Diagonale weg, Nicht-Mannigfaltiges, kleine Löcher). `pruefen.py` meldet an der
  Stapellippe „Wand < 0,8“ – bei Gridfinity normal.
- Drehteller-Kiste 4 × 2 × 5 (Fächer: Walzen | Stifte | Spitzen+Säulen / Klemmen+V-Auflage | Visier+Würfel, mit Beschriftungslaschen) + Grundplatte 4 × 2 dünn ohne Magnete; Projekt `drehteller` Nr. 9/10.

## Fahrzeug oder Gerät als Mini-Modell (Erfahrung Ligier-Anhänger, 13.12.2026 – nur gerechnet)
1. Foto von Tom + Maßblatt/Seitenansicht (er findet sie selbst). Modellgeneration prüfen: Vorlagen zeigen oft ein älteres Modell – Proportionen aus der Zeichnung, Front und Details nach Toms Foto.
2. Seitenlinie aus dem Bild auslesen (Maske ohne Bodenschatten, Kontur → mm, x auf Länge, z auf echte Höhe skalieren) und als JSON neben das Skript (`modelle/ligier_daten.json`); Frontprofil (Dach schmaler) und Grundriss mit runden Ecken dazu, alles schneiden.
3. Farben als Volumen in Höhenbändern (wenige Kopfwechsel): unten schwarz + Radläufe, Mitte Karosserie, Fensterlinie aus der Zeichnung geglättet (gerade, wenn das echte Auto es ist), darüber schwarz; Felgen/Chrom/Scheinwerfer als 0,8-mm-Einlagen. Unterboden bis aufs Bett füllen, Spiegel mit 45°-Unterseite, Öse auf dem Dach → keine Stützen.
4. Bei 50 mm keine Türfugen/Griffe/Logo (unter 0,5 mm); mehr Details erst ab ~70 mm.
