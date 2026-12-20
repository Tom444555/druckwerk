# Übergabe druckwerk

## STAND 19.12.2026, 18:00 Uhr – hier einsteigen (Schrift-Anhänger · App-Notbremse · Brücke läuft auf dem Mac)

**Toms Drucker:** alle Köpfe 0,4-mm-Düse; Kopf 1 grau · 2 weiß · 3 schwarz PLA · 4 bordeaux 215 °C. Für Fäden jetzt **PLA 205 °C** (`--temp 1=205 --temp 2=205 --temp 3=205 --temp 4=215`) – am Gerät noch unbestätigt.

**Gedruckt / Rückmeldungen 19.12.:**
- **MS Bullshit** (Ozeandampfer, beidseitig gleich): 1. Fassung stehend 99 mm gedruckt → gut, nur bordeaux Wasserlinie (0,6 mm, direkt auf dem Bett) = Fadengewirr. 60-mm-Fassung stehend (Kiel 3 mm) **kippte um**.
  Jetzt: **liegend**, 60 × 22 × 3 mm, alle Farben beidseitig 0,6 bündig, Schrift 6 mm ganz weiß (ohne Marmor), 0,12 `--schoen`, 30 min, 4,3 g – Projekt `ms_bullshit` (eigene Gruppe!), Modell `modelle/ms_bullshit.py`. Nicht gedruckt.
  Tom hatte zwischendurch selbst in der App die alte Fassung geslict (`ms_bullshit_2`) → auf sein Ja gelöscht.
- **Lehren:** dünne Teile (< ~6 mm) nie stehend; dünne Farbstreifen nie in den ersten Schichten; Marmor (Rand 0,3–0,55 + Adern) braucht Striche ≥ 1,2 mm → Schrift ≥ 8 mm mit 0,4er; ohne Marmor ab 6 mm.
  **Neue Teile nie in eine fremde Gruppe** legen (`--gruppe anhaenger` überschrieb Schlagworte der Ligier-Karte → zurückgeholt). Brücke: „Aus dem Lager“ lädt die Liste nur beim Öffnen → nach neuem Auftrag ⌘R.
- Werkzeuge der Namensanhänger jetzt im Lager: `modelle/namensanhaenger/` (`bau.py`, `platte.py`, Schrift Knewave OFL, LIESMICH).

**App/Brücke 18.12.:** leere App bei Tom = VPN/alter Zwischenspeicher (nicht die App) → **Notbremse** in index.html (nach 8 s Kasten + „Neu starten ohne Zwischenspeicher“), `sw.js` v37. Brücke läuft auf Toms Mac (`cd ~/Downloads; caffeinate -i python3 bruecke.py --netz`, Safari `http://127.0.0.1:8787`, iPad `http://192.168.178.120:8787`), eine Seite mit Druck/Kamera/Köpfen/Kammer/Strom bestätigt. iPad mit VPN aus: Rückmeldung offen.

**19.12. 18:50 – Loopsmiths-Verstärker doppelt (Toms Wunsch):** STL des 0,25er-Auftrags ×2 skaliert (176 × 114 × 110 mm, Splitter entfernt), Auftrag `2026-12-19_loopsmiths_amp2_c5pro` (Projekt `loopsmiths_amp` Nr. 2): 0,4er-Düse, 0,12 `--schoen`, 15 %, ohne Stützen, Kopf 2 weiß (weiß + gold) · 3 schwarz · 4 bordeaux, PLA 205/215 °C, `resolution=0.1` (sonst .gcode 137 MB > GitHub-Grenze): 1 d 12 h 53, 85 + 524 + 23 g, 1091 Kopfwechsel. Nur gerechnet. **Auf Toms Wunsch um 19:07 wieder gelöscht** – stattdessen 88 mm für 0,4er-Düse: `2026-12-19_loopsmiths_amp88_c5pro` (Nr. 3; Kopf 1 grau statt gold, 2 weiß, 3 schwarz, 4 bordeaux; 0,12 `--schoen`, 11 h 26, 131 g) + farbige 3D-Ansicht (GLB/HTML nur im Chat). Nur gerechnet.

**19.12. 19:30 – Verstärker 40 mm hoch für schmale Plektren (Toms Wunsch, Nr. 4 im Projekt `loopsmiths_amp`):** `loopsmiths_farben.py` liest jetzt Überschreibungen aus `LS_D` (gleiche `-D` wie beim Export der Teile). Teile mit `T=58.5 f_b=2.209 f_y1=22.6 f_y2=54.36` exportiert, dann ×0,7242 → 64 × 44 × 40 mm, 8 Fächer 1,60 × 23,0 mm (Schnitt gemessen); 19:50 auf Toms Wunsch 6 Fächer (`f_anz=6 f_teil=11.76`, gleiche Spannweite); 20:55 auf Toms Wunsch feinste 0,4er-Stufe: Profil 0.12 + `layer_height=0.08` + `--detail` + `--schoen` (Arachne 70/20 %, Außenwand 30, Kleinumfang 20, 8 Deckschichten): 11 h 46, 81 g, 915 Kopfwechsel; **20.12. Toms Druck: Schriftzug wurde Fadengewirr** (stand 1,1 erhaben an der stehenden Front) → Logo in `loopsmiths_amp.scad` jetzt bündig 1,2 tief eingelegt, Unterstrich kräftiger; neu gerechnet als `2026-12-20_loopsmiths_amp40_c5pro` (11 h 51, 81 g), Lehre in CLAUDE.md „Schrift an senkrechten Flächen“. Toms Fotos vom fertigen Druck (20.12. 10 Uhr): Oberseite, Fächer, Bedienfeld, Knöpfe, Narbung gut; Schrift vorn und Typenschild-Schrift hinten verklumpt, Ecken/Griffkappen etwas klumpig, leichte Fäden → Typenschild-Schrift ebenfalls bündig (1,0 tief), kleine Zeile über `schild_klein=false` weg (unter ~70 mm nicht druckbar). Nur gerechnet, ~15 mm tief, für Plektren 0,7–1,2 mm. Köpfe 1 grau · 2 weiß · 3 schwarz · 4 bordeaux, 0,12 `--schoen`: 6 h 49, 71 g. Nur gerechnet.

**20.12. 10:30 – zwei Fassungen für die 0,25er-Düse (Toms Wunsch):** (1) MS Bullshit: Schrift auf Toms Foto schwer lesbar (Knewave + 0,25 Verdickung lief zu) → `ms_bullshit.py` mit `MS_FONT`/`MS_DICK`/`MS_H`, zuerst Poppins Bold (C), auf Toms Wahl dann Variante B = Knewave ohne Verdickung (`MS_DICK=0`); Auftrag `2026-12-20_ms_bullshit025_c5pro` (Projekt `ms_bullshit` Nr. 2), 0,25/0,08 `--detail`, 55 min, 3,3 g. `bau.py → ext` an manifold3d 4.x angepasst (kein `FillRule` mehr). (2) Verstärker 40 mm (6 Fächer, Schrift bündig) als `2026-12-20_loopsmiths_amp40_025_c5pro` (Nr. 5; 10:20 auf Toms Wunsch die ersten drei Fächer von vorn links 2,4 mm breit für ein dickeres Plektrum, `f_n2=3 f_b2=3.314`; 11 Uhr: diese drei nur 19 mm lang, vorn bündig, `f_y2b=48.836`): 0,25/0,08 `--detail`, 2 Wände, Blitz-Füllung 5 %, keine Stützen (keine Überhänge mehr): 11 h 14, 43 g, 918 Kopfwechsel. Beides nur gerechnet. **10:15 auf Toms Wunsch („nur noch die 0,25“) gelöscht:** `2026-12-19_loopsmiths_amp88_c5pro`, `2026-12-19_ms_bullshit_c5pro`, `2026-12-20_loopsmiths_amp40_c5pro` (alle 0,4er); übrig im Projekt Verstärker: 88 mm 0,25 (`2026-11-14_…`) und 40 mm 0,25, im Projekt MS Bullshit nur die 0,25er.

**Wartet auf Toms Druck:** MS Bullshit liegend · Sandra Marmor · Namensanhänger Platte 1+2 (je ~7 h) · Lichtschalter Lego-Umbau (privat) / Probe-Rahmen · Drachen-Halter 0,4. Angebot offen: „Datei vom Gerät senden“ in der Brücke.

## STAND 13.12.2026, 16:00 Uhr (abgelöst) (Brücke mit echtem Drucker verbunden · Kamera/Zeitraffer laufen · Ligier-Anhänger · Drachen-Halter 0,4)
- 19.12.2026: Anhänger „MS Bullshit“ (Ozeandampfer-Silhouette, beidseitig gleich, Marmor-Schrift, Rettungsring-Öse) – stehend auf dem Kiel, 0,20, Brim, 1 h 23, nur gerechnet (`modelle/ms_bullshit.py`, Projekt `ms_bullshit`). Gedruckt 19.12.: gut, nur die Wasserlinie (0,6 mm dünn, direkt auf dem Bett) wurde Fadengewirr → neu ab 1,2 mm über dem Bett und 1,0 mm tief. Lehre: dünne Farbstreifen nie in den ersten Schichten eines stehenden Drucks. Danach (Toms Wunsch) 80 %: 75 × 27 × 4,6 mm, Kern 3,0, Schrift 0,8 erhaben, schmale Buchstaben (i) mit Rand 0,3 statt 0,55 (sonst fehlte Weiß); 1 h 01, 11,4 g. Dann fein: 0,12 + `--schoen`, PLA 205 °C (Fäden), bordeaux 215: 2 h 00, 14,5 g. Danach ohne Marmor auf 60 mm (S 0,64, Schrift 6 mm ganz weiß, Öse 8/4,2 – Grenze mit 0,4er laut Strichmessung). Stehend 3 mm dick am Kiel kippte um (Toms Druck 19.12.) → liegend, 3,0 mm, alle Farben beidseitig bündig 0,6 tief.

**Toms Drucker:** alle vier Köpfe 0,4-mm-Düse; Kopf 1 grau/silber (vermutlich), 2 weiß, 3 **schwarz PLA** (PETG ist raus, alles auf PLA umgerechnet), 4 bordeaux 215 °C. Vor neuen Mehrfarb-Aufträgen kurz fragen.

**Druckwerk-Brücke – am Gerät bestätigt (12./13.12.):**
- Läuft auf Toms Mac (`caffeinate -i python3 bruecke.py --netz` im Downloads-Ordner, neben `kamera.py`). Mac-IP wechselt (.117/.120) → in der App neu merken; feste IP in der FRITZ!Box empfohlen.
- **Kamera über die Brücke läuft ohne 4-Minuten-Abbruch** (Drucker-IP 192.168.178.127, Pfad `:8080/?action=stream`). ffmpeg ist per Homebrew installiert → MP4.
- **LAN-Modus am Drucker an** → „Verbunden mit Creator 5 Pro (Firmware 2.0.0)“; Seriennummer/Check Code nur auf dem Mac. Ohne LAN-Modus antwortet die API mit -2.
- Neu: **Ausschnitt** (digitaler Zoom) für Live-Bild und Zeitraffer, **`/api/roh`** (Rohdaten von `/detail`, Seriennummer ausgeblendet) – Toms neue `bruecke.py` + `kamera.py` liegen bei ihm, ob er sie eingespielt hat, ist offen.
- **16:45 erledigt: alles auf EINER Brücken-Seite** (Druck mit Vorschaubild · Kamera groß + Zeitraffer · Köpfe live aus `matlStationInfo` · Kammer · Strom). VDS-Trockner steht NICHT in `/detail` (Toms Rohdaten) → keine Karte. Neue `bruecke.py` an Tom geschickt; bei ihm noch nicht gestartet. Vorschaubild-Abruf am Gerät unbestätigt. Erster Druck über die Brücke senden (Vorschlag: Lichtschalter-Probe-Rahmen) steht noch aus.
- Zeitraffer-Grenze: Kopf steht abwechselnd im Bild (je Schicht ein Bild) → wirkt zappelig; Kopf-Parken nicht eingebaut (Toolchanger, ungeprüft). OpenCreator (Klipper-Firmware) könnte das, Tom und ich: bringt für die Druckqualität kaum etwas → **nicht aufspielen**, erst kalibrieren.

**Zeitraffer nachbearbeitet (13.12., nur im Chat, nicht im Lager):** Toms Aufnahme `2026-12-12_200040` (Drachen-Halter, 3134 Bilder; danach lief die Aufnahme beim LED-Druck weiter) → `Zeitraffer_Drachen_Halter_28s.mp4`: Schnitt 0–40 s + 81 s–Ende (Überblendung 15 Bilder), Farbkorrektur (Blaustich: Faktoren B 0,84 / G 1,08 / R 1,20, Lichter neutral), Entrauschen hqdn3d 6:5:10:8 + deflicker, langsamer Zoom Richtung Drachenkopf (1→1,35 bis 78 %, dann →1,9), 28 s, unten rechts Druckzeit „h:mm h“ (DejaVu Mono Bold 64). `tmix` gab Geisterbild vom springenden Kopf → weggelassen. Wenn Tom das öfter will: als Knopf „Video verbessern“ in die Brücke (Farbe/Entrauschen/Zoom/Zeitstempel).

**Neu im Lager:**
- **Ligier JS50 Schlüsselanhänger** (`modelle/ligier_anhaenger.py` + `ligier_daten.json` = Seitenlinie aus Toms Render vermessen, 50 × 25 × 24,5 mm, Proportion 3000 × 1500 × 1467): Auftrag `2026-12-13_ligier_anhaenger_c5pro` (Projekt `anhaenger`), Kopf 1 grau (Felgen, Chrom, Spiegel), 2 weiß (Scheinwerfer), 3 schwarz (Dach/Glas, Radläufe, Schweller, Grill, Öse), 4 bordeaux 215 °C; 0,12 `--schoen`, ohne Stützen, 1 h 52, 22 g, ~210 Wechsel. Front nach Toms Foto (neuer JS50 ab 2025, Chromspangen), nicht nach den Vorlagen (älteres Modell). Nur gerechnet.
- **Drachen-Räucherstäbchenhalter für 0,4** (privat `druckwerk-modelle/drachen/auftraege/2026-12-12_drache_halter04_c5pro`): 88 % (246 mm), Kopf 3 schwarz, 0,12 `--schoen --figur`, 11 h 05 / 177 g, **neues Loch für Toms Stäbchen** (Ø 1,5 / 210 mm): Endblock, 50° zum Drachen, 12 mm tief, Ø 2,2→1,8 + Senkung. Wurde gedruckt (Zeitraffer), Ergebnis/Passung des Stäbchens noch nicht gemeldet.
- **17:30–18:45 Lichtschalter neu (Toms Wunsch: nichts kaufen, alles drucken, kein Bordeaux):** Tom hat eine ALTE Merten-Wippe + Rahmen (weiß, außen ~80) und schickte zwei fremde 3MF (Lego-Wippe 56 × 56 mit Beinen/Zapfen, Lego-Blende 88 × 88 × 12 mit Rastplatte 70 × 70 bei z 1,5–2,5; Herkunft/Lizenz unbekannt → NICHT ins öffentliche Lager). Umgebaut (Skript nur im Chat `/tmp/ls3/umbau.py`): Noppen weg, Zopf aus `lichtschalter.py` drauf, alles schwarz Kopf 3. Rahmen 1 h 39 / 32 g ohne Stützen, Wippe 1 h 09 / 22 g mit Stützen unter der Platte, beide 0,12 `--schoen`. Nur gerechnet; Passung der Lego-Rückseiten an Toms Merten-Einsatz unbestätigt.
- **Lichtschalter Probe-Rahmen** (`2026-12-12_lichtschalter_probe_c5pro`, Merten System M): wartet auf Toms Ergebnis (Kerbe 1/2/3 = Weite 70,6/71,2/71,8), dann echten Rahmen mit Zopf bauen, `lichtschalter.py` von Gira auf Merten umstellen.

**Weiter offen von vorher:** LED-Leiste (Wärme-Test, Einbau-Annahme), Mikrohalter-Passung (Kappen/Zierring), Stiftehalter „Hannah“, Schecter 240 (braucht 0,25er-Düsen), Strompreis/erster gemessener Druck, Kalibrier-Set noch nie gedruckt.

**Arbeitsweise:** wie unten (sparsam, kurz, „nur gerechnet“ sagen, genau tun was Tom sagt; Dateien einzeln mit Nummer; Testteil zuerst; unter jeder Farbe Material oder Bett).

## STAND 06.12.2026, 15:45 Uhr (abgelöst) (LED-Leiste: Sichtseite bestätigt, Platten/Ecken bei Tom · Stiftehalter mit Namen)

**Toms Drucker:** alle vier Köpfe mit **0,4-mm-Düse**. Belegung laut Tom (04.12. abends): **Kopf 2 weiß · Kopf 3 schwarz · Kopf 4 bordeaux (215 °C)**; was in Kopf 1 steckt, ist unklar (vermutlich Grau/Silber). **Wo sein Transparent sitzt, hat er trotz dreier Nachfragen nicht gesagt** – die Diffusor-Dateien drucken transparent aus Kopf 2 (220 °C), er muss dafür die Spule in Kopf 2 tauschen oder wir legen sie um. Vor jedem neuen Auftrag kurz nach Düse und Spulen fragen. Die 0,25er-Aufträge (Gitarren, Anhänger, Buddha) passen bis zum Rücktausch nicht.

**LED-Leiste Keltenzopf (Projekt `ledleiste`) – Stand:**
- 04.12.: erster Druck (4er-Platte, ohne Test) misslang durch **meinen Modellfehler** (Bordeaux-Linien 0,4 mm über dem Bett über leerer Rille → Fadengewirr). Behoben: alle Linien ab dem Bett, ganzes Projekt neu gerechnet. **Am Gerät bestätigt:** 6-cm-Test, Unterseite sauber (Linien scharf, vertiefter Grund ohne Fäden), Tom: „so passt das“.
- Gültige Dateien liegen im Lager (`auftraege/2026-12-04_ledleiste_*`); Tom hat sie **einzeln** bekommen (nicht als ZIP/Ordner – am Stick sah er sonst „nur Ordner“): 1 Test Profil · 3 Platte 4 Profile (4×, 5 h 06) · 4 Platte Rest 3 Profile + 2 Passstücke (5 h 11) · 5 Ecke gewölbt (2×, 1 h 48) · 8 Bogen-Diffusor (16 min) · 9 Endkappen. Die geraden Diffusor-Platten (2, 6, 7) hat er nur aus der ersten ZIP – unverändert gültig, bei Bedarf einzeln nachschicken.
- 06.12.: Tom fragte nach den Eckstücken und ob sie für beide Seiten gehen → ja, **dieselbe Ecke zweimal** (U in einer Ebene, beide Ecken biegen gleich herum, Schenkel je 95 mm; Steckrichtung: Arm links von oben nach unten → Ecke → Balken nach rechts → Ecke → Arm rechts nach oben, Zapfen zeigt in Laufrichtung). Nur aus dem Modell abgeleitet, nicht zusammengesteckt. **Was Tom seit dem Test gedruckt hat, weiß ich nicht** – nachfragen.
- 06.12. 16:18: **Tom hat die Leiste mit einer Ecke montiert**; vom letzten Profil bis zur Außenkante bleiben **885 mm**. Gerechnet (Annahme: am Balken gemessen, bis zur Fläche, an der der zweite Arm hochgeht): 3 × 240 + Ecke 163 = 883 mm, 2 mm Luft → die vorhandene Ecken-Datei passt unverändert, nichts neu gerechnet. Toms Bestätigung der Annahme und die Trockenprobe stehen aus.
- 06.12. 22:45: Toms zweiter Druck der Ecke wurde Fadengewirr – **vorne an der Tür hat die erste Schicht nicht gehaftet** (Ursache offen; er hat „wieder PLA schwarz drin“, was dazwischen im Kopf 3 war, ist ungeklärt). Ecke auf sein Ja neu gerechnet, gleicher Ordner: **Rand 6 mm (`brim_type=outer_only` – `--brim an` allein wirkt mit `--wie` nicht), Bett 60 °C ab der ersten Schicht, erste Schicht 25 mm/s**; 1 h 57, 42,7 g Schwarz. Nur gerechnet. `led_serie.py ecken` baut weiter OHNE Rand – bei neuem Lauf die Zusätze wieder anhängen, falls der Rand geholfen hat. Tipps an Tom: Platte waschen, neu leveln, Tür zu, erste Schicht beobachten.
- 06.12. 23:06: **Ursache laut Tom: in Kopf 3 war schwarzes PETG geladen** (Datei war für PLA: 210 °C, Bett 55). Auf seinen Wunsch die Ecke zusätzlich für **PETG schwarz auf Kopf 3** gerechnet (235 °C, Bett 65, Rand 6 mm, erste Schicht 25 mm/s; 1 h 56, 42,9 g) und **nur im Chat** geschickt (`5_LED_Ecke_gewoelbt_PETG_schwarz.gcode`); im Lager bleibt die PLA-Fassung mit Rand. Risiko genannt: weiße Innenhaut und Bordeaux-Linien (PLA) haften kaum auf PETG, das Modell hat keine Anker; PETG-Ecke neben PLA-Profilen kann im Glanz abweichen. Nur gerechnet. Offen: welches Schwarz jetzt wirklich im Kopf 3 sitzt.
- 07.12.: Tom lässt die **Diffusoren weg**; an den Stößen (Spalt ≤ 1 mm) leuchtet es durch → **Stoßkappe** `modelle/led_stosskappe.py` (30 mm = eine Zopf-Periode, Zopf läuft weiter; Platte 1,4 unter der Sichtseite, Steg um die freie Kante, Haken rastet 1,3 mm hinter den Diffusor-Halter; Schnitt mit der Leiste 0). Tom: „Kappen mit Zopf, 10 Stück“ → Aufträge `2026-12-07_ledleiste_stosskappe1_c5pro` (Nr. 15 Probe, 11 min) und `…stosskappe10_c5pro` (Nr. 16, 1 h 09, 21 g Schwarz); Kopf 3 schwarz PLA, Kopf 4 bordeaux 215 °C, 0,2 mm, 100 %, Stützen auto auch auf dem Modell (unter dem Haken). **Nur gerechnet** – offen: rastet der Haken, löst sich die Stütze, liegt die Platte zur Holzseite an (sonst Tropfen Kleber). Tom muss erst schwarzes PLA besorgen (in Kopf 3 war PETG).
- 11.12.: Auf Toms Wunsch **4er-Platte (Nr. 3) mit schwarzem PETG auf Kopf 3** gerechnet (235 °C, Bett 65, Rand 5 mm, erste Schicht 25 mm/s; 5 h 25, 137 g Schwarz), **nur im Chat** als `3_LED_Platte_4_Profile_PETG_schwarz.gcode`; im Lager bleibt die PLA-Fassung. Risiko genannt: weiße Innenhaut und Bordeaux (PLA) haften kaum auf PETG. Nur gerechnet.
- 11.12.: Auch **Ecke (PETG-Fassung vom 06.12. erneut geschickt) und Stoßkappen** für schwarzes PETG auf Kopf 3 gerechnet, nur im Chat: `15_LED_Stosskappe_Probe_PETG_schwarz.gcode` (12 min) und `16_LED_Stosskappen_10x_PETG_schwarz.gcode` (1 h 17, 22 g); 235 °C, Bett 65, Rand 4 mm, Bordeaux PLA Kopf 4. Nur gerechnet; im Lager bleiben die PLA-Fassungen.
- 11.12. 16:40: Toms PETG-Ecke druckte gut, aber **der Rand war mit dem Wischturm verwachsen** (Orca ordnet mit `--arrange 1` ohne Rand an: Turm 4,8 mm neben dem Teil, Rand 6 mm). Behoben für Ecke (PETG + PLA im Lager) und 4er-Platte PETG: Teile selbst in Bettkoordinaten gelegt und mit **`DRUCK_ARRANGE=0`** gesliced (neu in druck.py); Turmlage dann über `--extra wipe_tower_x=…/wipe_tower_y=…` (wirkt nur ohne Anordnen, jetzt als Liste übergeben). Ecke: Turm x13–40/y218, Abstand 50 mm; Platte: Turm bei x190/y110, Abstand 36 mm, Rand 4 mm (5 mm passt nicht aufs Bett). Prüfen mit `werkzeug/turmabstand.py <gcode>` (soll 2 Inseln zeigen). Stoßkappen hatten 57 mm Abstand, unverändert. Nur gerechnet.
- 11.12. 18:41: **PETG + PLA funktioniert laut Tom „wunderbar“** (Platte/Kappen), aber die Ecke hat sich wieder **vorne (Türseite)** gelöst. Neu nur im Chat: `5_LED_Ecke_gewoelbt_PETG_hinten.gcode` – Teil nach hinten gelegt (y 72–235 statt 26–189), Rand 8 mm, Turm links bei x6/y190 (18 mm Abstand); 1 h 58, 43 g. Vermutung: vorne Bett kälter/Abstand größer → Tom: Platte vorn reinigen, ggf. Klebestift. Nur gerechnet.
- 11.12. 18:46: Toms PETG-Profile sind **an der Unterseite (Bettseite) etwas kürzer** – an den Stößen unten breiterer Spalt (Datei geprüft: Länge je Schicht gleich 239,6 mm → Schwund/Anheben beim Abkühlen, Vermutung). Auf Toms Wunsch nur **Bett 70 °C** statt 65 (kein Längenausgleich): `3_LED_Platte_4_Profile_PETG_Bett70.gcode` nur im Chat, sonst gleich (Turm x190/y110, 36 mm frei, Rand 4 mm). Ecken braucht Tom vorerst keine mehr. Nur gerechnet.
- 11.12. 19:43: **Stoßkappen am Gerät bestätigt – laut Tom „perfekt“** (PETG schwarz Kopf 3 + Bordeaux-PLA Kopf 4, Fassung vom 11.12.: Rand 4 mm, Bett 65, erste Schicht 25 mm/s): Haken rastet, Zopf und Abdeckung passen. Im Lager liegen weiter die PLA-Fassungen.
- 11.12. abends: **Mikrofon-Wandhalter** für Toms Prodipe TT1 Lanen (Griff Ø 42 unter dem Korb, Ø 25 unten) – Projekt `mikrohalter` (Bereich musik): `modelle/mikrohalter.py` (offener Kegelring vorn 27 mm offen, schlanke Tropfenplatte mit durchbrochenem Keltenzopf, Doppellinien-Rillen, Schrauben als „Augen“ mit Senke für Kappen, Stränge fest in die Augen – Toms Hinweis auf fehlenden Halt) + `modelle/mikrohalter_zier.py` (Bordeaux-Zierring zum Aufstecken + 2 Augenkappen mit Triskele, Quetschrippen). Aufträge `2026-12-11_mikrohalter_c5pro` (PETG schwarz Kopf 3, Bett 70, Rand, ohne Stützen, 1 h 13, 13,5 g) und `2026-12-11_mikrohalter_zier_c5pro` (PLA bordeaux Kopf 4, 0,12, 7 min, 1,5 g). Nur gerechnet; offen: Passung Kappen/Zierring, ob die Durchbrüche ohne Stützen sauber kommen.
- 12.12. 12:33: Auf Toms Wunsch („alles auf fein, bügeln, hol alles raus“) beide Mikrohalter-Aufträge neu: Schicht 0,08 (Profil 0.12 + `layer_height=0.08`), `--schoen`, Arachne, Bügeln oben; Halter um 180° gedreht, damit die Naht (hinten) auf der Wandseite liegt. Halter 3 h 19 / 13,8 g, Zierteile 18 min / 1,5 g. Nur gerechnet.
- 12.12. 14:24: **Schwarzes PLA ist da** – auf Toms Wunsch alles auf PLA: Mikrohalter (fein, Kopf 3 PLA, Bett 55, 3 h 19, 13,8 g) und 4er-Platte im Lager jetzt mit freiem Turm (x190/y110, 36 mm), Rand 4 mm, erste Schicht 25 mm/s, Bett 60, alles PLA (5 h 25, 137 g Schwarz). Stoßkappen im Lager waren schon PLA. PETG-Fassungen gelten nicht mehr. Nur gerechnet.
- 12.12. 17:00: **Lichtschalter in Mikrohalter-Optik** – Toms Einsatz ist **Merten System M** (nicht Gira; Gira-Set passt nicht). Plan: Original-Wippe von Merten kaufen (55,5 mm, Federn), nur Rahmen drucken (außen 80,5, Öffnung 56,1), Zopf ohne Eck-Augen (Tom: „rote Punkte passen nicht“), Entwurf `modelle/lichtschalter.py` (noch Gira-Maße/Wippe drin – auf Merten umstellen). Klemmung am Tragring unbekannt → **Probe** `modelle/lichtschalter_probe.py`, Auftrag `2026-12-12_lichtschalter_probe_c5pro` (3 Weiten 70,6/71,2/71,8 mit 1/2/3 Kerben, 4 federnde Zungen, 38 min, 22 g). Warten auf Toms Ergebnis. Tragring laut Foto ≈ 71 mm. Hinweis an Tom: Einsatz liegt offen → Sicherung aus.
- 12.12. 17:38: **Kamera + Zeitraffer in der Brücke** (`werkzeug/kamera.py`, Routen in `bruecke.py`, Test `bruecke_kameratest.py` grün). Tom: Flash Studio bricht nach 4 min ab, Browser direkt nicht. Tom muss `bruecke.py` UND `kamera.py` in denselben Ordner auf dem Mac legen und neu starten; für „je Schicht“ Drucker mit Seriennummer/Check Code einrichten; für MP4 `brew install ffmpeg`. Am Gerät ungetestet.
- 6 Profile je Platte gehen nicht (Orca-Code -101, Wischturm fest bei x 165), 5 sparen keinen Druck → bleibt bei 4 (`LED_NP`/`LED_RAST` zum Probieren).
- **Offen:** Diffusor-Klipp und Durchhängen (Datei 2 noch nicht gedruckt) · Wärme-Test (30 min volle Helligkeit; PLA ab ~55 °C weich, Dachzimmer) · Maß 3450 auf den Millimeter (davon hängen nur die Ecken ab) · Einbau-Annahme (Lochschenkel aufs Holz, Knotenseite zum Raum, Licht auf den Putz) weiter unbestätigt · Streifen 5,37 m nötig · Kopf fürs Transparent.

**Stiftehalter mit Lamellen-Hülle + Name „Hannah“** (Toms zwei MakerWorld-STL, Lizenz unbekannt → **nichts davon im Lager**, Dateien nur im Chat; die STL liegen bei Tom, in einer neuen Sitzung muss er sie wieder anhängen): `modelle/stiftehalter_name.py --einsatz … --huelle … --name Hannah --seite lang --lage quer --weite 0.2 --tiefe 0.9 --ziel …`. Tom hat die gültigen Dateien als `1_Stiftehalter_Hannah_Einsatz.gcode` (Kopf 4 bordeaux + **Kopf 2 weiß**, 8 h 37, 158 g) und `2_Stiftehalter_Hannah_Huelle.gcode` (Kopf 3 schwarz, 10 h 10, 254 g). Nur gerechnet. Offen: Passung (Hülle 0,2 mm je Seite geweitet), 38-mm-Brücke über dem Fenster, ob die 6 mm hohe Schrift sauber kommt, Ablegen im privaten Lager erst auf Toms Ja. Angenommen: Halter steht auf dem schrägen Boden (lehnt 20°), „lange Seite“ = die hohe Seite. Einzelheiten und überholte Fassungen im Block darunter.

**Sonst unverändert offen:** Stiftehalter „Hannah“ (eigener Entwurf, Schrift im Fußring – Toms Urteil fehlt) · Schecter 240 dünner + Decken-Tests (brauchen 0,25er-Düsen) · Strom-Messung mit der Brücke (Strompreis, erster gemessener Druck).

**Arbeitsweise (Tom, Plan Pro):** sparsam, direkt selbst arbeiten, kurz und handytauglich antworten, immer sagen, was nur gerechnet ist, genau das tun, was er sagt. **Neue Regeln aus dieser Sitzung:** (1) Druckdateien einzeln mit Nummer vorn schicken, direkt auf die oberste Ebene des Sticks. (2) Bei Einlagen auf der Bettseite muss unter jeder Farbe Material oder das Bett sein; nach jedem Slicen prüfen, ab welcher Höhe jeder Kopf druckt. (3) Erst das kleine Testteil, dann die langen Platten – Tom freundlich daran erinnern. Nach einer Chat-Zusammenfassung liegen Toms Fotos und Anhänge weiter unter `/mnt/user-data/uploads/`.

## STAND 04.12.2026, 17:30 Uhr (Verlauf dieser Sitzung, Einzelheiten weiter gültig; oben steht der aktuelle Stand)

**Toms Drucker jetzt:** alle vier Köpfe mit **0,4-mm-Düse** (seit 04.12., von ihm genannt). Für die LED-Leiste: Kopf 1 weiß · 2 transparent (Smart Print PLA, 220 °C) · 3 schwarz · 4 bordeaux (215 °C). Die 0,25er-Aufträge (Gitarren, Anhänger, Buddha) passen bis zum Rücktausch nicht – vor jedem neuen Auftrag kurz nach Düse und Spulen fragen.

**Nachtrag 04.12., 19 Uhr (Tom: „das Innere der LED-Leiste ist silber oder grau, mach das auf Kopf 2 weiß, der Rest passt“):** weiße Innenhaut der Profile liegt jetzt auf **Kopf 2** (`led_serie.py → drei()`, Farben `leer,weiss,schwarz,bordeaux`), ganzes Projekt neu gerechnet, Zeiten gleich; Tom hat die vier geänderten Profil-Dateien (1, 3, 4, 5) einzeln bekommen. **Offen/Widerspruch:** die Diffusor-Dateien (2, 6, 7, 8, 11, 14) drucken weiter transparent aus Kopf 2 – Tom gefragt, in welchem Kopf das Transparente sitzt (Spule in Kopf 2 tauschen oder Diffusoren auf Kopf 1 umlegen). Was in Kopf 1 steckt, ist unklar (vermutlich noch Grau/Silber). Der Stiftehalter (Fassung 3) hat die weiße Schrift noch auf Kopf 1 – bei Bedarf auf Kopf 2 umlegen.

**Nachtrag 04.12., 20:45 – ERSTER DRUCK DER LED-LEISTE MISSLUNGEN, FEHLER IM MODELL (behoben):** Tom druckte die Platte mit 4 Profilen (ohne den 6-cm-Test); Schwarz kam sauber, **Bordeaux lag als loses Fadengewirr obenauf** (vier Fotos). Ursache: die Zopf-Linien lagen im Modell auf z 0,4–0,8, die Rille darunter (0–0,4) war leer – die Sichtseite liegt aber auf dem Bett, die Linien wurden also in die Luft gedruckt. Kein Drucker-Fehler. Behoben in `led_winkel.py`: Linien (Zopf, Gehrungsstrich, Endkappen) laufen jetzt **ab dem Bett** (0–0,8, bündig mit den Strängen); der Grund zwischen den Strängen bleibt 0,4 vertieft (schwarz, kurze Brücken – am Gerät unbestätigt). Ganzes Projekt neu gerechnet (Zeiten praktisch gleich, Bordeaux je Platte 4,4 statt 2,1 g), in der .gcode geprüft: Kopf 4 druckt ab der ersten Schicht. Tom hat 1, 3, 4, 5, 9 neu bekommen und soll diesmal zuerst den 6-cm-Test drucken. **Lehre: nichts „vertieft“ auf der Bettseite ohne Material darunter; nach dem Slicen prüfen, ab welcher Höhe jede Farbe druckt.**

**Nachtrag 04.12., 21 Uhr (Tom: „mehr Profile auf die Platte, da ist noch Platz“):** probiert, bleibt bei 4 je Platte. Orca legt die Teile an den linken Rand und lässt den Wischturm bei x 165: 5 Profile gehen (6 h 16), sparen aber keine Platte (21 Bahnen = fünf Drucke bei 4 wie bei 5); 6 Profile scheitern mit Code -101, auch mit `wipe_tower_x=222`. Mehr ginge nur, wenn `druck.py` ohne `--arrange` mit festen Koordinaten slict (nicht eingebaut). `led_serie.py`: `LED_NP`/`LED_RAST` als Umgebungswerte zum Probieren. Dateien bei Tom unverändert gültig.

**Nachtrag 04.12., 21:05 – AM GERÄT BESTÄTIGT:** Tom hat den korrigierten 6-cm-Test (Profil) gedruckt und die Unterseite fotografiert: Bordeaux-Linien durchgehend und scharf auf der strukturierten Platte, Stränge sauber, vertiefter Grund ohne hängende Fäden (nur an den Rändern des Zopfs kleine dunkle Lücken). Tom: „so passt das“. Damit sind Linien ab dem Bett (0,6 mm, 0,4er-Düse, 215 °C Kopf 4) und die kurzen Brücken im Grund bestätigt. Offen bleiben: Diffusor-Klipp, Durchhängen, Wärme, Maß 3450, Einbau-Annahme, Kopf fürs Transparente.

**Was gerade läuft (alles gerechnet, nichts davon gedruckt):**
- **LED-Leiste Keltenzopf** (Projekt `ledleiste`, Nr. = Druck-Reihenfolge, 0,4/0,20): Test 6 cm (1/2) → Platte 4 × Profil 24 cm (3, 4× drucken) → Platte 3 × Profil + 2 × Passstück 12 cm (4) → Ecke gewölbt 163 × 163 (5, 2×) → Platte 6 × Diffusor (6, 4×) → Rest-Diffusoren (7) → 2 × Bogen-Diffusor (8) → Endkappen (9); 10–14 Ersatz/Clips/Außenecke. Rund 34 h in 16 Drucken, Schwarz ~790 g. Tom hat die ZIP `LED-Leiste_Druckdateien.zip` (9 Dateien + LIESMICH). Einbau im Dachzimmer: U aus 3450 mm am Balken + je 1000 mm die Schräge hinauf; angenommen ist Lochschenkel aufs Holz, Knotenseite als Blende zum Raum, Licht nach hinten auf den Putz (**von Tom nicht ausdrücklich bestätigt**, er sagte nur „mach alles so fertig“). Werkzeuge und Regeln: CLAUDE.md → „LED-Leiste Keltenzopf“. Kommt eine Maßänderung: `led_plan.py --breite … --arm … --summe --bild …` → `led_serie.py platten ecken` → alte Ordner entfernen → neue ZIP.
- **Stiftehalter „Hannah“** (`2026-12-04_stiftehalter_hannah_c5pro`, 0,4/0,20 `--schoen`, schwarz Kopf 3 + bordeaux Kopf 4, 9 h 39): geliefert, Toms Urteil zur Schrift im Fußring steht aus.
- **Stiftehalter mit Lamellen-Hülle + Name „Hannah“** (04.12. abends, Toms zwei MakerWorld-STL – Lizenz unbekannt, deshalb **nichts davon im Lager**, Druckdateien nur im Chat geschickt): `modelle/stiftehalter_name.py --einsatz … --huelle … --name Hannah --ziel …`. **Gültige Fassung 3 (Toms „setzt alle Punkte um“, 18:15): `--seite lang --lage quer --weite 0.2 --tiefe 0.9`** – Name waagerecht (32,7 × 6,1 mm) als bündige weiße Einlage in der hohen, zurückgelehnten Seite des Einsatzes; in der Hülle ein rundum geschlossenes Fenster 38,2 × 13,7 mm (rastet auf die Lamellen-Lücken, 9 Lamellen unterbrochen, oben/unten 45°-Trichter); Hülle gleichmäßig um 0,2 mm je Seite geweitet (Original-Spiel nur ~0,12 mm); Bogenfelder wie im Original. Gesliced 0,4/0,20, ohne Stützen, schräger Boden flach aufs Bett: Einsatz `--schoen --extra wall_loops=2 --infill 10`, bordeaux Kopf 4 (215 °C) + Schrift weiß Kopf 1 → 8 h 37, 158 g + 0,6 g, 32 Kopfwechsel · Hülle ohne `--schoen`, schwarz Kopf 3 → 10 h 10, 254 g (vorher zusammen 26 h 37 / 484 g). Nur gerechnet. Überholt: `--seite bogen` (Name im Bogenfeld) und `--lage hoch` (gedreht, 236 Wechsel). Angenommen: Halter steht auf dem schrägen Boden (lehnt 20°), „lange Seite“ = die hohe Seite. **Seit 04.12., 21:10: Einsatz als Fassung 4 mit der weißen Schrift auf Kopf 2** (Toms Weiß sitzt dort; sonst gleich, 8 h 37, 158 g + 0,6 g; geprüft: Weiß druckt nur von z 50,05 bis 55,65 in der vollen Wand, nichts in der Luft) – `--teil schrift.stl:PLA:2 --farben leer,weiß,schwarz,bordeaux`; Hülle bleibt v3. Offen: Passung nach dem Druck, Fenster-Oberkante ist eine 38-mm-Brücke in der Wand, Filzpunkte unter den Boden (Tipp an Tom), Ablegen im privaten Lager `druckwerk-modelle` erst auf Toms Ja.
- **Schecter 240** (`2026-12-03_schecter240_c5pro`, 0,25er-Auftrag): nach erstem Druck dünner (`--dicke 38`), Saitenstifte niedriger, Kopf-Umrandung und Wahlschalter schwarz, Decke mit `monotonicline`; dazu zwei Decken-Tests (normal / gebügelt). Braucht die 0,25-mm-Düsen.

- **Strom je Druck mit Shelly Plug S (04.12., 18 Uhr – Tom hat die Steckdose jetzt):** in `werkzeug/bruecke.py` eingebaut (Karte „Strom“, von selbst mit dem Druck oder von Hand; Ergebnis je Druck in kWh und €, Link „In die App“ → Auftrag zeigt „Strom gemessen“; App v35). Einzelheiten in CLAUDE.md → „Strom je Druck“. Geprüft mit `werkzeug/bruecke_stromtest.py` (nachgestellt), **bei Tom noch nichts gelaufen**. **Nachtrag 21 Uhr:** läuft auf Toms Mac, Steckdose gefunden (Leerlauf 13 W), Messung von Hand; dazu Verlaufsdiagramm (Watt über die Zeit) in der Karte „Strom“. Offen: sein Strompreis (rechnet mit 35 ct), Ergebnis des ersten gemessenen Drucks, Drucker in der Brücke einrichten (dann startet die Messung von selbst).

**Offen bei Tom:** LED-Test drucken (klipst der 0,4-mm-Diffusor, hängt er durch, wird die Leiste auf voller Helligkeit warm – PLA ab ~55 °C weich, Dachzimmer) · Platte 3 beim ersten Mal beobachten (2,2 mm zwischen viertem Profil und Wischturm) · vor den Ecken das Maß 3450 auf den Millimeter nachmessen · sein Streifen: 5,37 m nötig, eine 5-m-Rolle reicht nicht ganz · Fotos der Decken-Tests · Schrift am Stiftehalter.

**Ideen, die bereitliegen:** Zopf-Abschluss am Leistenende (Stränge kehren um), Einspeisung/Kabelauslass mitten im Lauf, Diffusor 0,6 mm als Ausweichmaß (`led_winkel.py --diffusor 0.6` + `led_serie.py alles`).

**Arbeitsweise (Tom, Plan Pro seit Dezember):** sparsam – direkt selbst arbeiten, keine Helfer für Einzelaufträge; kurz und handytauglich antworten; immer sagen, was nur gerechnet ist; genau das tun, was er sagt. Nach einer Chat-Zusammenfassung sind Toms Fotos noch unter `/mnt/user-data/uploads/` zu finden – dort nachsehen statt raten.

## STAND 02.12.–04.12.2026 (Einzelheiten zu den Punkten oben, weiter gültig)

**Toms Köpfe jetzt:** 1 grau · **2 silber (Silk-PLA Professional Lab, 190–220 °C → `--temp 2=215`)** · 3 schwarz · 4 bordeaux (`--temp 4=215`); alle 0,25-mm-Düse, alles PLA. Kopf 2 wurde am 29.11. gereinigt (war teilweise zu) – mit neuer Spule noch ungeprüft.

**Am Gerät bestätigt seit 28.11.:** USB-Druck mit unserer .gcode + Vorschaubild · Buddha 150 zweifarbig sehr gut (Mängel: Fadenknäuel unter Kinn/Händen → `--figur`; graue Flecken an den Knien = Farbgrenze aus `trennen_*.py`) · Figur-Test: Stützen auf dem Modell tragen, Rückzug 1,0 sauber · Gegenprobe: Bordeaux aus Kopf 4 sauber → Kopf 2 war schuld · Bordeaux-Stift Ø 2,4 klumpig → Spule trocknen.

**Neu in `druck.py` (seit 29.11.):** c5pro Rückzug 1,0 mm ab 1 mm Fahrweg · `--figur` (Stützen auch auf dem Modell; für jede Figur zusammen mit `--detail`) · `--farben` gilt **je Kopf 1–4 in Reihenfolge**, nicht je Teil (z. B. `leer,silber,schwarz`) – nach dem Slicen `slots` in auftrag.json prüfen. `gitarrenhalter190.py --fuer <länge> --fuer-dir <ordner>` prüft die Passung mit einer anderen Schecter-Größe.

**Alle 0,25er-Aufträge umgestellt (02.12. nachmittags, `werkzeug/umstellen.py`):** neue Werte (Rückzug 1,0, kleiner Turm, Auflösung 0,012) + Köpfe; Kopf 2 = was drin ist (silber Silk oder weiß), immer 215 °C; Bordeaux Kopf 4 215 °C. Öffentlich: Anhänger Schecter (2 silber Silk) + 3× Anhänger Strat (Korpus weiß K2, Schlagbrett schwarz K3, Hals/Metall grau K1), Halter 160 (Blende K2), Schecter 190 / 160 / 370 (160 und 370 **neu gebaut mit `--kante 3`**; 2 = PLA-Silk silber), **Strat 190/240 = „weiße Strat“** (Korpus+Schlagbrett K2, Hals/Metall/Wirbel grau K1, Schwarz-Details K3 – **keine Spulenwechsel-Pause mehr**), Verstärker (Gold+Weiß → K2 Silk). Privat: Amp-Plektrumhalter (Creme+Gold → K2 Silk), Buddha Mini 0,25 (`--figur`), Les Paul 6 cm, Telecaster 6 cm, Drachen-Schale (`--figur`, Netz auf 1,5 Mio. Dreiecke, .gcode als ZIP). **Nicht gegangen:** Buddha 150 mit `--figur` (Orca braucht > 6 GB, dreimal abgeschossen, auch mit verkleinertem Netz) – alter Stand bleibt (ohne Stützen auf dem Modell, Rückzug 0,8); Buddha Lotus 0,25 (alter Einfarb-Stand) und Drachen Halter/Büste: kein Projekt/Modell im Lager, nur aus Original neu baubar. 0,4er-Aufträge bewusst unverändert. Offen an Tom: 27.11. `anhaenger_strat` und `anhaenger_strat_2` sind dasselbe (nur Dateiname) – einen löschen? Nichts gedruckt.

**Größen-Grenzen Gitarren (an Tom, 02.12.):** große drehbare Wirbel Schecter ab 205 / Strat 240 mm, Steckregler ab 215, stabile Lochkugeln (Ø 2,4) Strat ~265 / Schecter ~300 (dann zweiteilig), ein Stück auf der Platte max. ~245 mm. Toms Wahl: **240 mm**.

**Neu im Lager (nicht gedruckt):**
- `2026-12-02_schecter240_c5pro` (Projekt schecter240, Nr. 1) – Gitarre + 8 große Wirbel in einem Druck, `--kante 3`, Köpfe grau/silber/schwarz/bordeaux, **9 h 30, 43 g, 295 Wechsel**. Bau: `gitarre_rundum.py --laenge 240 --wolken 4 --wirbel 1 --armschraege 0.25 --kante 3 --name schecter240`, Teile +62/+8 aufs Bett, Wirbel +128/+24. Heikelste Stelle: Buchse an der Zarge (bei 190 ein Klumpen).
- `2026-12-02_gitarrenhalter240_c5pro` (Nr. 2) – Halter 190 × 240/190, Passung 0 mm³, Kopf 3 schwarz + Kopf 2 Blende (silber, wenn Silber drin), 0,14 mm, 5 Wände, 30 %: **5 h 40, 33 g, 342 Wechsel** (einfarbig ~2 h – Tom angeboten).

**Umstellung aller 0,25er-Aufträge ERLEDIGT (02.12., 12:45–14:15, Werkzeug `werkzeug/umstellen.py`):** öffentlich Anhänger, Halter 160, Schecter 190/160/370 (160/370 mit `--kante 3` neu gebaut), Strat 190/240 als weiße Strat ohne Pause (190: 4 h 24 / 22,5 g, 240: 6 h 48 / 37,1 g), Verstärker (22 h 33, .gcode 98,8 MB – knapp unter GitHub-Grenze); privat Amp-Plektrumhalter, Buddha Mini 0,25 (`--figur`), Les Paul/Telecaster 6 cm, Drachen-Schale (`--figur`, Netz 1,5 Mio., ZIP). **Nicht gegangen:** Buddha 150 mit `--figur` (Slicer > 6 GB Speicher, dreimal abgebrochen → alter gedruckter Stand bleibt; Alternative: Tom schneidet in Flash Studio mit Stützen „überall“), Buddha Lotus 0,25 (alt) und Drachen Halter/Büste (keine 3MF/Modelle im Lager → nur Neuaufbau). **Offene Fragen an Tom:** doppelte Strat-Anhänger vom 27.11. (`anhaenger_strat` = `anhaenger_strat_2`) – einen löschen? · Strat-Anhänger hat jetzt schwarzes Schlagbrett (weißer Korpus) – ok? · Schecter 160 mit Wolken 4 / Armschräge 0,25 / Kante 3 gebaut (alte Bauwerte fehlten).

**LED-Leiste Keltenzopf (02.12. abends, Projekt `ledleiste`, nichts gedruckt):** eigener L-Winkel 20×20 nach Toms Vorlage (LED 8 mm auf 45°-Fläche), Diffusor flach 0,8 mm transparent zum Einklipsen (unten Nut, oben Rastlippe), 240-mm-Stücke mit Rautenzapfen/Tasche steckbar (5 m = 21 Stück), Sichtseite = Unterseite Bodenschenkel ohne Löcher mit Keltenzopf-Einlage Bordeaux (Muster 30 mm → läuft über Steckstellen durch), weiße Innenhaut 0,5 mm als Reflektor, Schrauben nur im Wandschenkel. Köpfe: 1 weiß · 2 transparent · 3 schwarz · 4 bordeaux. Bau `modelle/led_winkel.py --ziel <d> --knoten 1 --futter 1 [--laenge 60]`, Muster `modelle/keltenzopf.py`. 21:30 auf Toms Wunsch „nach innen, Struktur, fein, elegant“: Linien 0,4 mm, Enden gerundet, Rahmenlinien beidseitig, Linien (Bordeaux) und Grund zwischen den Strängen 0,24 mm vertieft → Stränge stehen erhaben; `--detail`. Aufträge: Test Profil 60 (1 h 27) + Diffusor 60 (8 min), Profil 240 (4 h 03, 27 g), Diffusor 240 (29 min, 5 g). 21:45 Tom: Test in 0,25, alles Weitere auf 0,4 → `--duese 0.4` (Linie 0,6, Bogen 3,6, Rillen 0,4); Profil 240 jetzt 0,4/0,20: 1 h 13, 31 g; neu **Innenecke 90°** (`--ecke 60`: Arme 60 mm ab Wand, Gehrung mit Bordeaux-Linie, Tasche an Arm A, Zapfen an Arm B, Muster läuft weiter; 44 min, 15,5 g) + Diffusor-Trapeze (5 min). Außenecke noch nicht gebaut. 21:55 Toms Wunsch „innen gewölbt, damit der Strip sich umlegen lässt“ → Gehrungsecke ersetzt durch **gewölbte Innenecke** (22:10 auf Tom-Foto: sein Streifen = RGB 5050, wohl 10 mm breit → LED-Sitz C=12,3 → 10,6 mm; Bogen jetzt `--bogen 68` → Biegeradius 87,5 mm (Tom: min. 80), 30 + Bogen + 59 = 180 mm, 1 h 03; Profil 240: 1 h 15; Test 60 neu: 1 h 28; Stand vorher: `--bogen 60`: gerade 30 mm + Viertelbogen Wandradius 60 + gerade 41,6 mm = 150 mm Zopf-Länge, Mittelteil per warp gebogen, Zopf läuft durch; LED-Sitz wird Kegel, Streifen muss sich seitlich mit R ≈ 77 mm biegen – bei normalen SMD-Streifen fraglich, COB/S-Form besser): 55 min, 21 g; Diffusor gerade Teile flach (3 min), Diffusor-Bogen in Einbaulage gedruckt mit Brim (11 min, einschieben vor den geraden Teilen). pruefen.py meldet nach STL-Reload Splitter/undicht – das Manifold-Netz ist dicht, Slicer-Schichten geprüft. Offen: Testteil drucken (Klipp, Zapfen, Licht), dann Platten mit 8 Stück (Längs in X, Turm-Zone frei), evtl. Diffusor gewölbt/PETG, Endkappen mit Kabeldurchlass.

**LED-Leiste Zubehör (02.12. 22:45, 0,4-Düse, nichts gedruckt):** `led_winkel.py --teil aussenecke|clip|kappen --duese 0.4`. Außenecke 90° als Gehrung (Arme 60 ab Wandkante, Wand innen; gewölbt ginge nur mit ~55 mm Abstand zur Mauerkante → Streifen an Außenecken schneiden und mit 4-adrigem Kabel überbrücken), 52 min + Diffusor-Trapeze 5 min. Wandclip (Platte 2 mm hinter dem Wandschenkel → Leiste 2 mm vor der Wand, Auflage 0,65 unter der Unterkante, Rastlippe über der Oberkanten-Fase, Senkloch 3 mm verdeckt; stehend gedruckt): 10 Stück 31 min, Passung nur gerechnet, Rastung ungetestet. Endkappen-Set (Anfang mit Zapfen 4 mm, Ende mit Tasche 11 mm, je mit/ohne Kabelloch; Rahmenlinien schließen als U): 21 min.

**Schecter 240 nach erstem Druck (03.12.):** Tom: Druck passt, aber zu dick und Saitenstifte viel zu hoch → `gitarre_rundum.py --dicke 38` (neu, Standard bleibt 44,5; Hals wandert mit: ZF/ZFB aus T_B) und Stifthöhe `KH = max(2.6, 13·F0)` auch im Groß-Modus (240: 3,2 statt 5 mm). Neu gerechnet als `2026-12-03_schecter240_c5pro` (`--wie` vom alten, Teile so verschoben, dass alle zusammen bei x 22,4 / y 8 beginnen, Wirbel an alte Stelle). 12:40 dazu: Kopf-Umrandung vorn schwarz (vorher grau), Wahlschalter-Schaft schwarz, Deckfläche `--extra top_surface_pattern=monotonicline --extra infill_direction=45` (gleichmäßigere Optik): 8 h 31, 39 g. Breite von oben stimmt mit dem Original (0,33). Nichts davon gedruckt.

**Deckentest Schecter (04.12.):** `modelle/schecter_deckentest.py <ordner> --ziel <d> --dicke 0.72` schneidet aus den Farb-STL nur den Korpus und die obersten 0,72 mm der Decke heraus (alles darüber weg). Zwei Aufträge im Projekt schecter240: Nr. 5 „Test Decke“ (monoton, 1 h 45, 6 g) und Nr. 6 „Test Decke gebügelt“ (`ironing_type=topmost`, 2 h 47). Tom vergleicht die Optik, dann entscheiden wir fürs Gitarren-Druck.

**Stiftehalter „Endlosknoten“ / „Hannah“ (04.12.):** `modelle/stiftehalter_knoten.py --ziel <d> --bild <png>` → `stiftehalter_futter.stl` (Kopf 4 bordeaux) + `stiftehalter_strang.stl` (Kopf 3 schwarz), schon in Bett-Koordinaten. Türkischer Bund 7 × 10 (ein Strang, 3 Kordeln, Relief 2,2 mm, 60 Kreuzungen) auf tailliertem Becher Ø 86 × 96 mm, Kronenrand aus den Buchten, Sockelwulst, Futter 2 mm. Als Radiusfeld r(θ, z) gebaut; Stützfrei-Regel seitlich + radial (45°-Stränge bleiben unangetastet); Strang überall ≥ 0,65 mm stark (als Einlage ins Futter). **Lehre:** zwei Höhenfeld-Körper auf demselben Raster schneiden gibt tausende Null-Dreiecke → zweites Raster um eine halbe Zelle versetzen. Probe-Slices 0,4/0,20 ohne Stützen: zweifarbig `--schoen` 9 h 23 / 116 g, ohne `--schoen` (Arachne) 6 h 56, einfarbig `--schoen` 9 h 47 / 100 g. 15:40 Tom: „Der Name Hannah müsste noch integriert werden“ (zu Form, Düse, Tempo keine Antwort) → `--name Hannah --hoehe 102`: statt der Sockelwulst läuft eine einzelne schwarze Kordel (1,9 mm breit, Relief 1,3) als Fußring um den Becher und schreibt vorn (−Y, gegenüber der Naht, mittig unter einer Kerbe zwischen zwei Buchten) den Namen in einem Zug (eigene Schreibschrift `zuege_hannah`, Mittelhöhe 7 mm, Oberlänge 11 mm; andere Namen müssten erst gesetzt werden); Knoten beginnt darüber (Strangwinkel 44,6°). **Auftrag `2026-12-04_stiftehalter_hannah_c5pro`** (0,4-Düse – Dateiname trägt „Duese_04“, weil bei Tom noch die 0,25er stecken können; 0,20, `--schoen`, ohne Stützen, Kopf 3 schwarz / Kopf 4 bordeaux 215 °C): 9 h 39, 47 + 75 g, ~495 Kopfwechsel. Nichts gedruckt. Offen: Toms Urteil zum Schriftzug; auf Wunsch normales Tempo (ohne `--schoen` etwa ein Viertel schneller) oder 0,25er-Fassung.

**LED-Leiste: größerer Querschnitt + Stückplan fürs Dachzimmer (04.12. abends, nichts gedruckt):** Tom: „an jeder Seite 5–10 mm länger, Diffusor noch dünner“ → `led_winkel.py`: Schenkel `SCH` 28,0 (vorher 20,2), Diffusor `DT` 0,4 (gedruckt 0,45: 2 Schichten bei 0,4-Düse, 4 bei 0,25; vorher 0,8), Rastlippe 0,8; Abstand LED–Diffusor 10,6 statt 5,1 mm, Diffusor 31,4 mm breit; alle Teile hängen an `SCH`/`HW` (`setze_masse`, `--schenkel`, `--diffusor`). Neu **`modelle/led_serie.py test|serie|pass|ecken|zubehoer|aussen|alles`** baut und slict das ganze Projekt (alte `2026-12-02_ledleiste_*` entfernt – passten nicht mehr zum Querschnitt). **Toms Einbaumaße (3 Fotos):** der Streifen sitzt heute in der Kehle zwischen Balken und Dachschräge, 3450 mm zwischen den Hölzern, an beiden Enden je 1000 mm die Schräge hinauf (links am Wand-Sparren, rechts an einem Sparren/Brett) = U in der Ebene der Schräge. **Angenommener Einbau – von Tom noch nicht bestätigt:** Lochschenkel aufs Holz (Balken-Oberseite bzw. Innenseite der Sparren), Knotenschenkel als Blende zum Raum, Licht fällt nach hinten auf den Putz → alle Knotenseiten in einer Ebene, Ecken = zwei gleiche gewölbte Innenecken, Steckrichtung links oben → unten → rechts → rechts oben. Neu **`modelle/led_plan.py --breite 3450 --arm 1000 [--luft 4] [--summe] [--bild x.png]`** → `modelle/led_plan.json` (Eckmaß und Passstücke; liest `led_serie.py`): 13 × 240 am Balken, Ecken 163 × 163 (`--bogen 68 --a1 95 --a2 95`, neu: Arme als Passmaß, Zopf nur im Bogen 6 % gedehnt), je Arm 3 × 240 + Passstück 120 + Kappe = 1007/1014 mm; zusammen 19 × 240, 2 × 120, 2 Ecken, 1 Kappen-Set; Streifen 5,37 m (eine 5-m-Rolle reicht nicht ganz – links endet er auf Toms Foto auch früher). Druck gesamt rund 40 h in 49 Läufen: Schwarz 821 g · Weiß 167 · Transparent 94 · Bordeaux 12. Zeiten 0,4/0,20: Profil 240 1 h 38 · Passstück 120 1 h 05 · Ecke 1 h 49 · Test 60 in 0,4: 50 min, in 0,25: 2 h 07 – **je Druck rund 32 min Sockel (Kopfwechsel/Turm)** → nach Toms Test Platten mit 4 Profilen bzw. 6 Diffusoren anbieten (spart ~8 h und 30 Starts; Turm-Lage prüfen). Bogen-Diffusor (0,4-mm-Kegelschale, stehend) braucht `wall_generator=arachne`. Bild für Tom: Stückplan mit Schnitt am Balken (`led_plan.py --bild`). Offen: Tom bestätigt Einbau und misst auf den mm nach (dann nur `led_plan.py` + `led_serie.py pass ecken`), Test (Klipp des dünnen Diffusors, Zapfen, Wärme im Dachzimmer), Einspeisung/Kabel, Zopf-Abschluss am Leistenende (Ideen-Speicher).

**LED-Leiste als Platten für die 0,4-mm-Düse (04.12., 17 Uhr):** Tom: „Ich habe jetzt schon die 0,4 Düsen drauf, mach alles so fertig und gib mir die Druckdateien“ → Einbau-Annahme damit stillschweigend übernommen (nicht ausdrücklich bestätigt). `led_serie.py` neu gegliedert: `test | platten | ecken | zubehoer | einzeln | aussen` (`test25` nur auf Wunsch); Projekt-Nummern = Druck-Reihenfolge: 1/2 Test 6 cm (50 + 2 min) · 3 Platte 4 × Profil 24 cm (5 h 08, 4× drucken) · 4 Platte 3 × Profil + 2 × Passstück 12 cm (5 h 12) · 5 Ecke gewölbt (1 h 49, 2×) · 6 Platte 6 × Diffusor (44 min, 4× = 24 Stück, 5 Ersatz) · 7 Platte Diffusoren für Passstücke und Ecken (20 min) · 8 Platte 2 × Bogen-Diffusor (16 min) · 9 Endkappen · 10/11 Einzelstücke als Ersatz · 12 Clips · 13/14 Außenecke. Zusammen rund 34 h in 16 Drucken (statt 40 h in 49), Schwarz 788 g · Weiß 134 · Transparent 116 · Bordeaux 12. Platten = mehrere Kopien in EINER STL je Farbe (`lege()`, Raster 33 mm), Orca ordnet Baugruppe und Turm selbst an: bei 4 Profilen bleibt zwischen Stück 4 und Turm nur 2,2 mm Luft (in der .gcode gemessen: Wand bis x 160,6, Turm ab 163,2) – am Gerät beobachten. 0,25er-Test und Einzel-Aufträge für Passstück/Eck-Diffusoren entfernt. An Tom: ZIP `LED-Leiste_Druckdateien.zip` (9 Dateien nummeriert + LIESMICH). Nichts gedruckt.

**Als Nächstes:** LED-Leiste: Toms Test 6 cm + Bestätigung Einbau/Maße · Toms Druck der Schecter 240 (Fotos: Buchse, Wirbel, Silber-Details) · Bordeaux-Spule trocknen · Testpaket Temperatur-Turm je Spule + 0,08 vs. 0,12 am Buddha-Kopf · Strom: Toms erster Lauf der Brücke mit Steckdose (danach Zustands-Namen des Druckers und Leerlauf-Watt nachtragen) · Brücke am Mac weiter ungetestet.

## STAND 28.11.–29.11.2026 (Verlauf, abgelöst)

**Am Gerät bestätigt (Toms Angaben):**
- **USB mit Druckwerk-.gcode druckt, Vorschaubild erscheint.** Stick vom Mac: nie die Begleitdatei `._<Name>.gcode` wählen (E0063 „Heizfehler“, kein Bild); E0166 = .3mf/.zip/`._` gewählt.
- **Köpfe: 1 grau · 2 bordeaux · 3 schwarz · 4 weiß – alles PLA, alle 0,25-mm-Düse** (Schwarz ist nicht mehr PETG). Firmware gleich nach Lieferung Mitte November aktualisiert (vermutlich 2.0.0), Kopf-Versatz am 27.11. kalibriert.
- **Buddha 150 zweifarbig** (privat: `druckwerk-modelle/buddha-lotus/auftraege/2026-11-27_buddha_lotus150_c5pro`; Kopf 1 grau Blüte + Kranz, Kopf 3 schwarz Buddha; 0,25/0,08 `--detail`, 12 %, Stützen auto, 220 °C, Bett 55; 1 d 17 h 26, 126 + 63 g, 473 Kopfwechsel): läuft per USB, am 28.11. 11 Uhr „sieht sehr gut aus, Einstellungen scheinen zu passen“, fertig etwa 29.11. abends.
- **Buddha 150 fertig (29.11. abends, Toms 8 Fotos):** sehr gutes Ergebnis – Gewandfalten glatt und seidig, Haarlocken, Gesicht, Hände und die Längsadern der Blüte (0,29 mm) sauber. Fehler: (1) Faden-Knäuel unter Kinn/zwischen Händen und Gesicht, an den Ohrläppchen und unter den Knien – Vermutung: freie Überhänge über der eigenen Figur, weil `--detail` „Stützen nur ab Platte“ setzt; (2) graue Flecken unten am schwarzen Gewand (Knie/Saum) = bekannte Grenze der Farbtrennung; (3) feine weiße Fäden an der Blüte in der Kopfwechsel-Zone. Eingetragen in `wissen/c5pro.json → probleme`. Vorschlag an Tom: für Figuren Stützen auch auf dem Modell + `--temp 210`, Trenngrenze an den Knien nachziehen – nicht ungefragt neu rechnen.
- **Strat-Anhänger** (27.11., über die 3MF in Flash Studio gesendet): alle vier Farben am richtigen Platz; **Rot aus Kopf 2 rau, verschmiert, Fäden** – Ursache offen.

- **29.11. 20:30 auf Toms „Stell alles so ein“:** `druck.py` c5pro jetzt Rückzug 1,0 mm ab 1 mm Fahrweg; neuer Schalter `--figur` (Stützen auch auf dem Modell). Prüfteil **Figur-Test** `auftraege/2026-11-29_figurtest_c5pro` (Projekt figurtest): Kopf 1 grau, 2 bordeaux bei 205 °C, 3 schwarz, 0,25/0,08 `--detail --figur`, 58 min, 81 Kopfwechsel, Stützen in der .gcode auf dem Sockel (z 2,4–8,7) nachgewiesen. Nicht gedruckt – Toms Foto offen (Kragen unten sauber? Fäden zwischen den Stiften? Rot glatt?). Ersetzt den einzelnen Rot-Test.

- **29.11. 21:40 Figur-Test gedruckt (Toms Fotos):** Stützen auf dem Modell haben getragen (Kragen-Oberseite sauber, schwarzer Stift steht, kaum Fäden). **Bordeaux aus Kopf 2 versagt auch bei 205 °C:** am Modell nur gekräuselte Locken, Stift und Rippen fehlen; auf dem Wischturm baut es Lagen. → Kopf 2 (Höhe oder Förderung), nicht Temperatur. Gegenprobe gesliced: `2026-11-29_figurtest_kopf4_c5pro` (Bordeaux-Spule in Kopf 4, 205 °C, 59 min) – Tom muss dafür Weiß aus Kopf 4 nehmen. Offen: wie leicht ließen sich die Stützen lösen?

- **29.11. 23:30 Gegenprobe gedruckt (`2026-11-29_figurtest_kopf4_c5pro`, Bordeaux in Kopf 4):** Rippen sauber → **Kopf 2 war schuld, nicht die Spule.** Tom hat Kopf 2 gereinigt und Weiß hineingelegt – **neue Belegung: 1 grau · 2 weiß · 3 schwarz · 4 bordeaux.** Ob Kopf 2 jetzt sauber druckt, zeigt der erste Weiß-Druck. Bordeaux-Stift klumpig (schwarzer sauber) → Spule trocknen, beim nächsten Mal 210–215 °C.

- **02.12.2026 12:30 Schecter 240 mm (Toms Wahl: größte Größe in einem Stück):** `auftraege/2026-12-02_schecter240_c5pro` (Projekt schecter240), Bau `gitarre_rundum.py --laenge 240 --wolken 4 --wirbel 1 --armschraege 0.25 --kante 3` (Wirbel im Groß-Modus, Rad Ø 6,4), Teile auf Bett verschoben (+62/+8, Wirbel +128/+24), slicen `--wie 2026-11-23_gitarre190_c5pro --temp 4=215`. Köpfe neu: 1 grau · 2 weiß (statt silber) · 3 schwarz · 4 bordeaux. **9 h 30, 43 g, 297 Kopfwechsel**, Rückzug 1,0. Größen-Grenzen (an Tom): große Wirbel Schecter ab 205/Strat 240, Regler ab 215, stabile Lochkugeln Strat ~265/Schecter ~300 (dann zweiteilig), ein Stück max ~245. Halter: separat drucken (andere Schicht, kein Risiko für die Gitarre) – Halter 240 noch nicht gebaut. Strat 240 noch nicht auf neue Köpfe/Turm/Rückzug umgestellt. Nicht gedruckt.

**Als Nächstes, in dieser Reihenfolge:**
1. **Buddha-Foto auswerten** → bestätigte Werte eintragen (`wissen/c5pro.json`, `wissen/filamente.json` Herkunft „Gerät“, CLAUDE.md, `lager`-Stand „gedruckt“). Nur bei Fäden zwischen den Teilen: Rückzug auf Herstellerwert 1,0 mm / Fahrweg 1 mm umstellen (bisher 0,8 / 2).
2. **Rot-Test Kopf 2:** Tom fördert von Hand (Faden gerade und glatt?) und druckt `Anhaenger_Strat_Kopf2_205C.gcode` (29 min; hat er aus dem Chat vom 28.11.; neu erzeugen: `druck.py --drucker c5pro --name anhaenger_strat_rot205 --ausgabe /tmp/rot/aus --wie <Kopie von auftraege/2026-11-27_anhaenger_strat_c5pro> --teil …:PLA:1–4 --zusammen --temp 2=205 --extra resolution=0.012`).
   Besser → Temperatur je Spule dauerhaft festhalten (Idee: Temperatur bei „Meine Köpfe“). Nicht besser → Düse Kopf 2 säubern und Kopf-Abstimmung wiederholen, Spule trocknen, Bordeaux in einen anderen Kopf legen (Fehler wandert mit = Filament).
3. Tom fragen: Sitzt unter jedem Kopf der Tropfschutz? Hat er den Link `#koepfe=…` angetippt (am iPhone ungetestet)?

**Offen, nicht dringend:** Strat 190/240 und private Aufträge noch mit großem Wischturm · alte 0,4-mm-Aufträge mit „Schwarz = PETG“ (Halter 190, Drehteller-Teller, Maßwürfel, Messmatte) erst auf Toms Wunsch auf PLA/Kopf 3 · Fluss-Kalibrierung am Gerät mit abgeschaltetem Druckvorschub für Fremd-Filament (Versuch, nicht eingebaut) · Druckwerk-Brücke am Mac testen · Schecter 370/160 mit neuer Kante.

**Neu seit 25.11. (Einzelheiten in den Zeilen darunter und in CLAUDE.md):** Wischturm auf Herstellerwerten (klein) · `--detail` mit Auflösung 0,012 · `druck.py --temp <kopf>=<°C>` · Startblock ohne nackte Heizzeile, `werkzeug/startheiz.py` · App v34: Köpfe per Link, Farbe bordeaux, Hilfe zu E0063/E0166/schmierender Farbe/Fluss-Kalibrierung, Kalibrier-Schritte · Halter Schecter 160 · Buddha zweifarbig getrennt (Skripte `druckwerk-modelle/buddha-lotus/modell/trennen_1…3`) · Nachrecherche `wissen/recherche_c5pro_2026-11-28.md`.

**Vorsicht im privaten Lager:** dort nur als Teil-Klon gearbeitet (`git clone --filter=blob:limit=200k --no-checkout`): `git reset -q`, nur einzelne Pfade `git add`, **nie `git add -A`, nie `katalog.py`** im Teil-Klon (`index.json` von Hand ergänzen); .gcode über 95 MB mit `gross.py` zippen.

**Toms Arbeitsweise:** kurze Antworten fürs Handy; genau das tun, was er sagt („mach nur den Buddha fertig“); Material und Farbe eines Kopfes nie aus alten Notizen annehmen; neue Wege erst mit einem kleinen Teil testen; ehrlich sagen, was nur gerechnet ist.

## Verlauf 24.–28.11.2026 (neueste Zeile oben)
- **28.11.2026 11:30 Nachrecherche Hersteller-Stand (Toms Frage „wirklich alle aktuellen Infos?“; Buddha 150 läuft, laut Tom „sieht sehr gut aus“, noch ~32 h):** Ergebnis in `wissen/recherche_c5pro_2026-11-28.md` und CLAUDE.md „Herstellerwerte“. Geändert: `--detail` Auflösung 0,012; neuer Schalter `--temp <kopf>=<°C>`; Hilfe-Einträge „Eine Farbe schmiert …“ und „Fluss-Kalibrierung …“, Firmware 2.0.0 im Verlauf; App v34. **Firmware:** Tom hat laut eigener Aussage (28.11.) gleich nach der Lieferung Mitte November aktualisiert → sehr wahrscheinlich 2.0.0 (Versionsnummer nicht abgelesen). **Kopf-Versatz kalibriert am 27.11. vor dem Anhänger (Toms Angabe).** **Offen bei Tom:** Tropfschutz unter den Köpfen montiert? Nach dem Buddha: Kopf 2 von Hand fördern, dann Strat-Anhänger mit Kopf 2 auf 205 °C drucken (Datei auf Zuruf: `--wie auftraege/2026-11-27_anhaenger_strat_c5pro --temp 2=205`), Foto. Rückzug 1,0/1 mm erst nach dem Buddha-Foto entscheiden.
- **28.11.2026 11:00 Von Tom bestätigt:** USB mit unserer .gcode druckt, **Vorschaubild erscheint am Drucker**; E0166 war eine falsch gewählte Datei. **Seine Köpfe: 1 grau, 2 bordeaux, 3 schwarz, 4 weiß, alles PLA** (steht in CLAUDE.md „Meine Köpfe“). Neu: Link `#koepfe=…` trägt die Köpfe auf seinem Gerät ein (App v33, Farbe „bordeaux“ in der Palette; mit Playwright geprüft). Offen: Brücke am Mac testen; Strat 190/240 und private Aufträge auf kleinen Turm; ältere 0,4er-Aufträge mit PETG-Schwarz (Halter 190, Drehteller-Teller, Würfel, Messmatte) bei Bedarf auf PLA/Kopf 3 umstellen.
- **28.11.2026 10:40 Buddha 150 läuft per USB mit unserer .gcode („scheint zu funktionieren“ – erster USB-Druck einer Druckwerk-Datei; E0166 am Vorabend kam von einer anderen gewählten Datei, vermutlich .3mf/.zip).** Auf Toms Wunsch: **Wischturm auf Herstellerwerte verkleinert** (siehe CLAUDE.md „Herstellerwerte“), 14 Mehrkopf-Aufträge neu gerechnet (Strat 190/240 und private noch nicht), Hinweise zu `._`-Datei/ZIP/3MF an den Laden-Knöpfen (index.html, projekte.js, privat.js; App v32, Playwright 390 ok). Offen von Toms Liste: seine Kopf-Belegung fest hinterlegen (bekannt: Kopf 1 grau PLA, Kopf 2 gelb PLA?, Kopf 3 schwarz PLA), Vorschaubild am Drucker (seine Antwort fehlt), Brücke am Mac testen.
- **27.11.2026 22:55 Tom: Kopf 3 (Schwarz) ist PLA, nicht PETG.** Buddha 150 zweifarbig neu gerechnet (alles PLA, 220 °C, Bett 55: 1 d 17 h 26, 126 + 63 g) und Halter Schecter 160 ebenso (Kopf 3 PLA schwarz, Kopf 2 PLA gelb: 4 h 13, 14,3 + 9,0 g). Ältere Aufträge mit „Schwarz = PETG“ (Halter 190, Drehteller-Teller, Maßwürfel) bei Bedarf mit `--wie` auf PLA umstellen – vorher fragen, was in welchem Kopf sitzt.
- **27.11.2026 18:10 Buddha 150 mm ZWEIFARBIG (ersetzt die einfarbige Fassung, gleicher Ordner im privaten Lager):** Buddha schwarz Kopf 3 (als PETG gerechnet – Toms Antwort zum Material steht aus), Blüte + Blattkränze grau PLA Kopf 1; 0,25/0,08 `--detail`: 1 d 17 h 49, 126 + 64 g, 473 Kopfwechsel (nur 19–57 mm). **Lehre: verschmolzene Figur trennen** = Oberfläche verkleinern (350k), gewichtetes Wachsen von zwei Seiten (Dijkstra, konkave Kanten ×40), Mehrheits-Glättung, Randkanten als Kegel zu einem Punkt im Innern schließen → zwei dichte Körper für `--zusammen` (Skripte `buddha-lotus/modell/trennen_*.py` im privaten Lager). Einfache Höhen-/Grundriss-Regeln und reines Fluten bis zur Kehle taugten nicht. Bemalte 3MF mit 3 Mio. Dreiecken bei 0,08 mm → Slicer aus dem Speicher geflogen (Code 137). `druck.py`: `--extra mmu_segmented_region_max_width=…` überschreibt jetzt die 1,2-mm-Schale bei bemalten Modellen.
- **27.11.2026 16:45 Buddha 150 mm (privat, druckwerk-modelle/buddha-lotus/auftraege/2026-11-27_buddha_lotus150_c5pro):** Fassung vom 23.11. neu gebaut und mit 150/103 vergrößert (Ø 152 mm), 0,25/0,08 `--detail`, 12 %, Stützen auto: 1 d 8 h 50, 153 g, .gcode 262 MB als ZIP. Tom druckte am selben Tag den Mini-Buddha (15 mm, 0,25) über Flash Studio einwandfrei. Hinweis: privates Lager hier nur teilweise geklont (ohne große Dateien) – dort nie `katalog.py`/`git add -A` auf einem Teil-Klon, Katalog von Hand nachgetragen.
- **27.11.2026 16:20 URSACHE Aufheizfehler per USB gefunden (von Tom bestätigt):** er hatte am Drucker die Mac-Begleitdatei `._<Name>.gcode` gewählt (FAT32-Stick vom Mac) → E0063 „Heizfehler bei Extruder 1“ und kein Vorschaubild. Mit der richtigen Datei geht es. Steht in `wissen/c5pro.json` (Hilfe + USB-Schritte), App v31. Die entfernte Zeile `M104` im Startblock war also nicht die Ursache (bleibt draußen, entspricht dem Hersteller-Profil). Ob der Drucker unser Vorschaubild bei der richtigen Datei zeigt, ist wieder offen.
- **27.11.2026 16:10 Halter für die Schecter 160:** Auftrag `2026-11-27_gitarrenhalter160_c5pro` (Projekt schecter160, Nr. 2) = Halter 190 mit 160/190 verkleinert (33,7 × 56,1 × 60,5 mm, Kanal 7,9 mm); Passung geprüft mit `gitarrenhalter190.py --auch160 1` (Schecter 160 hochgerechnet, Schnitt 0). Toms Belegung: Kopf 3 schwarz (als PETG angenommen), Kopf 2 gelb (PLA); 0,25-Düse, 0,12 mm, 5 Wände, 30 %, Brim, Bett 65: 4 h 33, 9,0 + 14,7 g inkl. Wischturm, 266 Kopfwechsel. Nicht gedruckt. Am selben Tag: Strat-Anhänger über Flash-Studio-3MF gedruckt (alle vier Farben richtig; Rot schmiert/zieht Fäden → Filament trocknen, dann 210 °C testen); USB-Test der korrigierten .gcode offen; Drucker zeigt unser Vorschaubild nicht (nur Datei-Symbol).
- **27.11.2026 15:00 Aufheizfehler beim Start (Anhänger, Toms Meldung; Code und Startweg nicht genannt, über Flash-Studio-3MF heizen die Köpfe normal):** Verdacht = Zeile `M104 S…` ohne Kopf-Nummer im Startblock (Orca-2.5-Profil heizt, bevor ein Kopf aufgenommen ist; Flash-Studio-Profil release_0817 hat sie nicht). `druck.py` nimmt sie für c5pro heraus, `werkzeug/startheiz.py` hat sie aus allen 30 vorhandenen .gcode entfernt (sonst nichts geändert, nicht neu gerechnet). **Am Gerät unbestätigt** – Toms Test mit der neuen Anhänger-.gcode per USB offen; bleibt der Fehler, Fehlernummer erfragen und Standby −100 °C / fehlendes M190 prüfen.
- **25.11.2026 13:45 Kalibrier-Schritte:** Drucker → Einrichten, Schritte e6/e7 ausführlicher (Menü „Move & Calibrate“ → „Calibrate“, Reihenfolge Kopf-Versatz ohne Platte → Platte auflegen → Nivellieren, wann wiederholen); nur Text in `wissen/c5pro.json`, App v30. Genaue Namen der Unterpunkte am Gerät unbestätigt – Tom um Foto des Menüs gebeten.
- **25.11.2026 Brücke für alle Geräte:** `bruecke.py --netz`, Seite mit Lager-Liste, Kamera, Adressen fürs iPad; App v29 merkt die Brücken-Adresse (`#bruecke=`). GitHub-Funde in CLAUDE.md. Alles nur nachgestellt geprüft.
- **25.11.2026 Druckwerk-Brücke (Versuch):** `werkzeug/bruecke.py` + Knopf „Direkt an den Drucker senden“ im Auftrag (App v28). Nur nachgestellt geprüft – Toms erster Test am Mac steht aus (Einrichten: IP, Seriennummer, Check Code vom Drucker). Details CLAUDE.md „Druckwerk-Brücke“.
- **25.11. 08:15 ERSTER ECHTER DRUCK (Schecter 190, Toms Flash-Studio-Schnitt) misslungen:** alles rot/weiß statt vier Farben (Kopf 1 und 3 nie benutzt – vermutlich Farb-Zuordnung beim Senden), Fäden, Wirbel nur Knäuel, Buchse ein Klumpen. Befund und Lehren in CLAUDE.md „Erster echter Druck“. Nächste Schritte mit Tom: Zuordnung im Sende-Dialog klären, Kalibrier-Set/kleines Teil zuerst, Buchse 190 vereinfachen, Wirbel getrennt.
- **18:45 Flash Studio:** Tom druckt die Schecter 190 aus Flash Studio (eigene Einstellungen von Hand nachgetragen). Ursache der verlorenen Einstellungen gefunden (`different_settings_to_system` leer) und mit `werkzeug/fs_3mf.py` behoben; sechs Gitarren-Aufträge umgestellt. **Offen: Tom testet die neue 3MF (Stützen da? ~33,7 g? „Print plate“ blau?)**, danach alle übrigen Aufträge nachziehen und den Hinweis in der App-Anleitung anpassen.
- **13:40:** Gitarrenhalter 190 fertig gesliced (schwarz PETG + goldene Blende PLA-Silk, 1 h 52, 24 g) – Tom hat die .gcode; Druck-Rückmeldung offen.
- **13:10:** App zeigt keine verwaisten Geräte-Karten mehr (index.html, sw.js v27); Kalibrier-Set ins Projekt Drehteller & Foto-Scan-Set verschoben (Nr. 14–18).
- **12:35 Nachtrag:** Anhänger neu (Öse weg, Loch in der Kopfplatte, Hals als Kiel, Schecter-Buchse klein) – gesliced und im Lager. Halter 190: dritter Entwurf (ohne Platte/Kufen, eine Querstrebe hinten, geschwungene Wangen) als Bild bei Tom, **noch nicht gesliced** – auf sein Ja warten, Material/Farbe fragen (Schwarz hat er nur als PETG).
- **Neu: Projekt `anhaenger` „Schlüsselanhänger 50 mm“** – `2026-11-24_anhaenger_strat_c5pro` (45 min, 3,8 g) und `2026-11-24_anhaenger_schecter_c5pro` (1 h 14, 5,8 g), je ein Teil mit Öse am Korpus-Ende, Hals von unten gefüllt.
  Werkzeug `werkzeug/anhaenger.py`, Strat-Schalter `--saiten 0`. Ablauf in CLAUDE.md. Offen: Tom fragen, ob die Öse unten passt (Gitarre hängt kopfüber) oder ans obere Horn soll.
- **Halter 190 mm:** Entwurf `modelle/gitarrenhalter190.py`, 12:20 nach Toms Skizze umgebaut (ohne Grundplatte, eingelassenes Lochblech in den Flossen), zweites Bild an Tom; nach seinem Ja slicen (Farbe/Material klären: er hat Schwarz nur als PETG), Projekt z. B. `gitarrenhalter190`, Bereich musik.
- Weiter offen: Schecter 370/160 mit neuer Kante, Regler-Farbe Strat 240, Druck-Rückmeldungen. Nichts gedruckt.

## STAND 24.11.2026, 11:30 Uhr – hier einsteigen (Rundungen: Strat umlaufend, Schecter oben/unten)
- **Strat 190 und 240:** Kantenrundung läuft jetzt auch entlang der Armauflage (umlaufend, r 7 wie am Original-Netz); beide neu gerechnet, Ordner gleich, Pausen wie gehabt (8,26 / 10,34 mm), `"farbe": "schwarz"` wieder eingetragen. Helfer für das Neu-Slicen samt Nacharbeit stand nur in /tmp (Ablauf: `--wie` → `spulenwechsel.py` → farbe → BERICHT-Abschnitt anhängen).
- **Schecter 190:** Kante oben (Rot → schwarzes Seitenband) und unten gerundet (`--kante 3`), Umriss feiner (`fein()`), neu gerechnet 7 h 17. **Schecter 370 und 160 haben noch die ALTE Kante** – Tom wurde zweimal gefragt, Antwort offen; dann mit `--kante 3` neu bauen und slicen.
- Offen: Regler-Farbe Strat 240 (weiß gewählt), Ständer, Druck-Rückmeldungen. Nichts gedruckt.

## STAND 24.11.2026, 09:45 Uhr – hier einsteigen (Strat 240 mit Steckreglern, Schecter-Kante gerundet)
- **Stratocaster 240 mm** neu: `2026-11-24_stratocaster240_c5pro` (Projekt `stratocaster240`, `Stratocaster_240_komplett`): Gitarre + 6 Wirbel + 8 Lochkugeln + **4 drehbare Steckregler** (3 + 1 Ersatz, Kopf 2 weiß) in einem Druck,
  0,25/0,08 `--detail`, **9 h 54, 56 g, 427 Kopfwechsel**, Pause bei 10,34 mm (Kopf 1 Creme → Schwarz). Bau: `gitarre_farben.py … 240 --schnur 1 --details 1 --regler 1`. Strat 190 bleibt daneben im Lager.
- **Schecter-Kante:** `gitarre_rundum.py --kante 3` (echte mm; 09:50 von 5 auf 3 verkleinert, Toms Wunsch) rundet die Decken-Kante; **10:25 nach Toms Korrektur umgebaut: Rot läuft in die Rundung, Schwarz als Band an der Seite (Rundung Rot → Schwarz, Grau erst darunter).** **11:00: gleiche Rundung auch an der Unterseite (statt Fase), Tom: „sehr schön“.** **Schecter 190 neu gerechnet** (gleicher Ordner `2026-11-23_gitarre190_c5pro`).
  **Offen:** Tom hat das Vorher/Nachher-Bild bekommen – nach seinem Ja zur Stärke Schecter 370 und 160 mit `--kante 3` neu bauen und slicen (noch alte Kante!).
- Offen sonst: Regler-Farbe (jetzt weiß) bestätigen · Ständer für die Gitarren · Druck-Rückmeldungen. Nichts gedruckt.

## STAND 24.11.2026, 09:00 Uhr – hier einsteigen (App: feinste Details und Stütz-Kopf ohne Chat)
- **Werkstatt → Slicen (`werkstatt.js`, sw v26):** neu „Düse“ 0,4 / 0,25 (0,25 stellt Schicht 0,08 und „Maximale Details“ ein), Haken „Maximale Details“ (= `--detail`, blendet „Schön“ aus),
  unter Stützen „Kontaktschicht aus anderem Material“ (Kopf wählen; freier Kopf erscheint als „nur Stützen“ mit Materialwahl, vorbelegt aus „Meine Köpfe“).
- **`eingang.py`** reicht `duese` (nur 0.4/0.25), `detail`, `stuetz_kopf`, `stuetz_material` durch; **`druck.py --stuetz-material`** neu (Stütz-Kopf ohne eigenes Teil).
- Geprüft: Playwright 390×844 (Blatt, abgeschickter Auftrag) und Probe durch `eingang.py` (Werte in der .gcode nachgewiesen, Probe wieder gelöscht). Echte Action und Druck offen.
- Weiter offen von Tom: Strat 240 mm mit drehbaren Steckreglern? · Ständer für Schecter/Strat 190 · Druck-Rückmeldungen.

## STAND 24.11.2026, 08:10 Uhr – hier einsteigen (Aufräumen nach Toms Bildschirmfoto der Bibliothek)
- **Privat:** `lespaul-komplett` + `lespaul-bausatz` → ein Ordner **`les-paul`** (les_paul.stl, bausatz_hals/halsfuss/korpus.stl, Auftrag Les Paul 6 cm, gruppe jetzt `les-paul`); **Kork-Diorama gelöscht**. Katalog neu.
- **App (`werkstatt.js`, sw v25):** einmaliges Aufräumen „Meine Modelle“ (Flag `druckwerk_aufr_2411`): vom Amp-Plektrumhalter nur die neueste Kopie, alte Kopien „Les paul“/„Bruecke“/„Korpus“ (vor 22.11.) weg; neu Knopf **Bearbeiten** → rotes ✕ je Modell löscht es vom Gerät. Mit Playwright 390×844 geprüft (nachgestellte Modelle); am iPad unbestätigt.
- Offen von Tom: Strat 240 mm mit drehbaren Steckreglern? (Minimum 215, Empfehlung 240, Regler-Farbe offen).

## STAND 24.11.2026, 06:00 Uhr – hier einsteigen (Strat 190: Schlagbrett-Kante und Buchsenplatte nach Toms App-Bildschirmfotos)
- **Schlagbrett** (0,30 mm = 3 Schichten): schwarzes Band nur noch an der senkrechten Außenkante in der mittleren Schicht (8,34 mm), oben und unten Weiß; die Linie oben auf der Fläche ist weg (`gitarre_farben.py`, `band`). Geprüft in der .gcode: T0 nur in 8,34.
- **Buchsenplatte (06:45, Toms zweites Foto: rechts unten Beule):** echtes spiegelgleiches Oval (`umriss`, 15,5 × 6,2 mm), Achse durch beide Schraubenköpfe; die alte Platte des Netzes ist schief → außerhalb unten bündig mit Korpus gefüllt, ab genau ZK weggeschnitten (ab ZK+0,01 blieb eine hauchdünne Haut, die die App grau zeigte). 6 h 12.
- Neu gerechnet `2026-11-23_stratocaster190_c5pro`: **6 h 12, 34 g, 273 Kopfwechsel**, Pause bei 8,26 wie gehabt, `"farbe": "schwarz"` für strat_schwarz.stl wieder eingetragen. Nichts gedruckt.

## STAND 23.11.2026, 19:15 Uhr – hier einsteigen (Strat 190 mit Details nach Toms 18 Fotos)
- **Stratocaster 190** (`2026-11-23_stratocaster190_c5pro`, Ordner/Datei gleich): jetzt fünf Farben auf vier Köpfen – Kopf 1 creme, **Pause bei 8,26 mm → Schwarz** (Schlagbrett-Linie, Pole, Griffbrett-Punkte),
  Kopf 2 weiß (neu: Sattel, Federfach-Deckel), 3 Holz, 4 silber (neu: alle Schrauben, Gurtknöpfe, Halsplatte, zwei Tremolo-Bolzen, Saitenniederhalter). 22. Bund, Halsstab-Tropfen vertieft, Rückseite plan auf dem Bett.
  **6 h 11, 34 g, 274 Kopfwechsel**, 0,25/0,08 `--detail`. Bau und Lehren: CLAUDE.md „Gitarren 190 mm …“. `spulenwechsel.py` hat neu `--bei <mm>`.
- **19:40 Nachbesserung (Toms Bildschirmfoto aus der App):** Buchsenplatte und Brückenecke waren am Rand weiß → jetzt ganz silber. Korpus erschien grau, weil der Farbname „creme (dann schwarz)“ der App unbekannt war → Kopf 1 heißt wieder „creme“; neu: **`"farbe"` je Teil in `auftrag.json`** (hier `strat_schwarz.stl` = schwarz) zeigt die App in der Werkstatt statt der Kopf-Farbe (`werkstatt.js`, sw.js v24). Nach jedem Neu-Slicen dieses Auftrags von Hand wieder eintragen (druck.py kennt das Feld nicht). 6 h 10.
- **20:00 Buchsenmulde neu (Toms Foto):** Hohlraum gefüllt, saubere Schale (tief am breiten Ende, flach zur Spitze), schräge Sechskantmutter + Hülse + Loch, innen komplett silber (`BW/BM/BT` in gitarre_farben.py). 6h 13m 11s, 274 Kopfwechsel.
- Offen (Tom fragen/Rückmeldung): Spulenwechsel am Gerät unerprobt (ohne Wechsel wird Schwarz creme) · dunkler Halsstreifen hinten fehlt · Reglerzahlen nicht machbar · Blocksättel wie am Original nicht nachgebaut
  (Netz hat Blechreiter) · Rig-Reiter in Loopsmiths nutzt noch das alte Strat-Modell. Nichts gedruckt.

## STAND 23.11.2026, 17:30 Uhr – hier einsteigen (Recherche beste Einstellungen Creator 5 Pro, alle Modelle neu gerechnet)
- **Recherche** (Flash-Studio-Profile `release_0817`, Flashforge-Wiki/FAQ/Handbuch, Tests): Ergebnis und Regeln in CLAUDE.md „Herstellerwerte Creator 5 Pro“, Probleme/Lösungen in `wissen/c5pro.json`, Stützmaterial-Tabelle in `wissen/filamente.json → mischen`.
- **druck.py neu:** Hersteller-Filamentprofile für die 0,25-Düse (`drucker/fs_025/`, automatisch: PLA 220 °C, max. 2,8 mm³/s, PA 0,1), Kopfwechsel −100 °C / Rückzug 2 mm, `--detail` (Paket maximale Details), `--stuetz-kopf <n>` [`--stuetz-koerper`] (Stützen-Kontaktschicht aus anderem Material). Neues Werkzeug `werkzeug/neu_rechnen.py`.
- **Neu gerechnet (Ordner/Dateinamen gleich):** Strat 190 6 h 19 · Schecter 160 5 h 41 · Schecter 190 7 h 16 · Schecter 370 23 h 51 · Loopsmiths-Verstärker 1 d 6 h 36 (resolution 0.012, sonst > 100 MB) · Messmatte, Maßwürfel, Teller, Kalibrier-Versatz (nur Kopfwechsel-Werte, Zeiten gleich). Einkopf-0,4-Aufträge unverändert (betrifft sie nicht).
- **Privat:** Telecaster, Les Paul, Amp-Plektrumhalter neu gerechnet; auf Toms Ja (18:29) auch Buddha (obj1.npz aus der 3MF per Regex → `buddha.py`) und Drachen (Originale → `verfeinern.py` Skala 1,0 / 0,88 / 0,6, `--bett`) neu aufgebaut, Einstellungen per `--wie` von der Schale (0,25/0,08, Arachne, resolution 0.05, 12 %, Stützen auto): Buddha 17 h 40 · Schale 14 h 25 · Halter 1 d 5 h 21 · Büste 2 d 4 h 28.
- Offen: App-Werkstatt kennt `--detail`/Stützkopf noch nicht (nur Chat); alles ungedruckt.

## STAND 23.11.2026, 16:30 Uhr – hier einsteigen (Aufräumen auf Toms Wunsch: „übersichtlicher, alles prüfen“)
- **Jede Gitarre ist jetzt EIN Druck:** Schecter 160 neu als `2026-11-23_schecter160_c5pro` (`Schecter_160_komplett`, Gitarre + 8 Wirbel auf einer Platte, `--wie` vom alten Auftrag, Wirbel um +36/+12 verschoben): 5 h 37, 25 g, 200 Kopfwechsel, 0,25/0,08, Arachne geprüft. Alte Einzelaufträge `…gitarre160_c5pro` und `…gitarre160_wirbel_c5pro` gelöscht. Wirbel laufen dadurch mit Stützen auto statt aus.
- **Lager öffentlich:** 8 Projekte, 24 Aufträge (Musik: Schecter 370/190/160, Strat 190, Loopsmiths-Verstärker – alle 0,25; Foto: Drehteller-Set 13 Teile; Deko: Lebensbaum; Drucker: Kalibrier-Set 5 Teile). Drehteller und Kalibrier bleiben bewusst bei 0,4.
- **Verwaiste Modelldateien gelöscht** (gehörten zu längst gelöschten Aufträgen, stehen in der Git-Geschichte): `ftz_fritz*`, `staender_note*`, `staender_schleife*`, `staender_baum*` (.scad + erzeugte STL), `gitarrenstaender.scad`, `vox_amp_*.stl`, alte `strat_*.stl` (200-mm-Fassung), `result.json`, alte `status/*.json`. Behalten: `ftz_hand_*` (gehört zu `werkzeug/hand`), `test_*`/`gitarre_rotschwarz.py`/`beispiel_winkel.py` (Muster in CLAUDE.md), `vogelring.py` (Toms Rückmeldung offen).
- **Karteikarten vereinheitlicht:** Schlagwort „0,25-mm-Düse“ überall gleich, „Schecter“ bei allen Schecter-Projekten, Herkunft Schecter 190 = eigen.
- **Privat (druckwerk-modelle):** 0,4-Fassungen gelöscht (Buddha `…buddha_lotus_c5pro`, Telecaster `…telecaster6cm_04_c5pro`) – dort jetzt nur noch 0,25 außer Albatros-Hueforge (0,4/0,12, Bild). Amp-Plektrumhalter von „Foto“ nach „Musik“. Auftragslisten und Katalog neu gebaut.
- Offen wie unten: Ständer für Schecter/Strat 190, Druck-Rückmeldungen. Nichts gedruckt.

## STAND 23.11.2026, 15:50 Uhr (neuer Chat: „Mach mit Druckwerk weiter“)
**Gültige Gitarren-Aufträge (alle 0,25/0,08 + Detailwerte, je EIN Druck, nichts gedruckt):**
- Schecter 370: `2026-11-23_schecter370_c5pro` (23 h 32, alles auf einer Platte) · Schecter 190: `2026-11-23_gitarre190_c5pro` (7 h 10) · Schecter 160: `2026-11-23_schecter160_c5pro` (5 h 37, ein Druck)
- Stratocaster 190: `2026-11-23_stratocaster190_c5pro` (6 h 13, Schnur-Saiten, Wirbel, Lochkugeln hinten) · Loopsmiths-Verstärker 0,25 (1 d 6 h) · Amp-Plektrumhalter privat (8 h 05, ohne Beschriftungsbalken)
**Offen / Ideen:** Ständer für Schecter 190 und Strat 190 (Wirbelräder ragen hinten über die Rückseite → liegend geht nicht) · Strat-Saitenniederhalter als Optik zurück? · Kerbenmaß Strat (0,40 × 0,18) und Kugeln Ø 1,8 erst nach Druck bewerten · Drehteller-Teile bewusst bei 0,4 gelassen · Rest wie in den Blöcken darunter (Lebensbaum-Fotos, Flash-Studio-Bestätigung, Kalibrier-Set, Zahnrad-Maße).
**Mehrere Aufträge auf eine Platte:** Umrisse per shapely (konvexe Hülle je Teil + 1 mm), Spülturm-Zone x140–195/y215–256 frei lassen, Teile verschieben und mit `--zusammen` in einem Aufruf slicen (Muster: Schecter 370 heute).

### Aufräumen 23.11. (Toms Wunsch: „übersichtlicher, nur noch 0,25 und feinste Details“)
- **Schecter:** Probefassungen gelöscht (160 einfarbig 0,4, Wirbel aus der App 0,4, Projekt schecter200). Übrig: `schecter370` (1 Wirbel, 2 Deckel, 3 Hals, 4 Korpus) und `schecter160` (1 Gitarre, 2 Wirbel), alle 0,25/0,08 mit den vollen Detailwerten (Wirbel und Deckel neu gerechnet).
- **Drehteller:** Messmatte und Makroschlitten gehören jetzt zum Projekt `drehteller` „Drehteller & Foto-Scan-Set“ (Nr. 11–13); Karten messmatte/makroschlitten/schecter200 entfernt. Dateien wurden nicht verschoben (Ordner bleiben, Projekt = Gruppe).
- **Loopsmiths-Verstärker** neu mit 0,25/0,08 und Detailwerten (Projekt `loopsmiths_amp`, Datei `Loopsmiths_Verstaerker_025`).
- **Amp-Plektrumhalter (privat):** Beschriftungsbalken entfernt (Leiste glatt), neu gerechnet. Schrift ist bei 3,4 mm je Regler nicht machbar.
- **Schecter 190 mm** (`2026-11-23_gitarre190_c5pro`, Projekt `schecter190`): Gitarre + 8 Wirbel auf EINER Platte, 0,25/0,08 + Detailwerte, 7 h 10, 34 g, 236 Kopfwechsel. Rundungen feiner (`SEG` 72, `KANTE` 14, Kreise 96), Armschräge 0,25 statt 0,33 (Tom: flacher). Bau: `gitarre_rundum.py --laenge 190 --wolken 4 --wirbel 1 --armschraege 0.25`, Wirbel neben den Korpus verschoben (`_wirbel_platte.stl`). Wirbel im selben Objekt = 15 % Füllung statt 100 % (bei 2,6-mm-Kegeln praktisch nur Wände).
- **Stratocaster 190 mm** (`2026-11-23_stratocaster190_c5pro`, ersetzt die 200-mm-Fassung vom 14.11.): `gitarre_farben.py <orig> <ziel> 190 --schnur 1` – keine festen Saiten, Sattel- und Reiterkerben 0,40 × 0,18 (geschätzt), sechs Kegellöcher (Klein-Modus, Ø 2,43 → 1,93) + `strat_wirbel.stl` (Räder Ø 6,4 auf zwei Ebenen), Saitenlöcher Ø 0,72 durch den Korpus, hinten wie bei der Schecter Lochkugeln (Toms Wunsch): Rinne 2,0 × 1,6 tief über allen sechs Löchern, 8 Kugeln Ø 1,8 × 1,5 mit Loch 0,5 (6 + 2 Ersatz) auf der Platte bei den Wirbeln, Federfach gefüllt, Saitenniederhalter weg, Rippenbogen und Armauflage wie bisher. Gitarre + Wirbel + Kugeln in einem Druck: 6 h 13, 35 g, 272 Kopfwechsel. Nicht gedruckt.
- **Schecter 370 mm zusammengeführt** (Tom, 23.11.): Korpus, Hals, Wirbel, Deckel + Kugeln auf EINER Platte → `2026-11-23_schecter370_c5pro` (`Schecter_370_komplett`), 23 h 32, 137 g, 519 Kopfwechsel; die vier Einzelaufträge gelöscht. Lage: Hals unverdreht oben rechts (+156,8/+155,3), Korpus unten links (+64,1/+85,2), Wirbel (+6,2/+172,2), Deckel (+16,3/+191,8) – Packskript-Idee: Umrisse per shapely, Spülturm-Zone x140–195/y215–256 frei gehalten. Wirbel/Deckel laufen jetzt mit Stützen auto und 15 % statt ohne Stützen.
- **Gelöscht auf Toms Wunsch:** Vox-Plektrumhalter (öffentlich) und Plektrumhalter 20 mm (privat) – nur der Amp-Plektrumhalter bleibt.
- **druck.py:** `--extra` gilt jetzt auch gegen `--wie`; `--wie` behält Düse und Schicht des alten Auftrags (vorher rechnete „An meine Köpfe anpassen“ einen 0,25er-Auftrag mit 0,4!). Nichts gedruckt.

## STAND 23.11.2026, 09:15 Uhr – Nachtrag 2 (App v22)
- **23.11. mittags:** Amp-Plektrumhalter **Fassung 4** (privat): Bedienfeld nach Toms Foto der Oberseite (11 Regler, goldene Tastenplatte, Beschriftungsleiste als Stufe, Balken statt Schrift), nur noch 0,25-mm-Düse (8 h 06, 506 Wechsel), alte Aufträge (0,4 und 0,25 alt) auf Toms Wunsch gelöscht. Drachen-Büste nur in 60 % rechenbar (2 d 4 h); volle Größe sprengt hier Speicher/Zeit.
- **23.11. abends:** `werkzeug/verfeinern.py` neu (fertige Figuren schärfer + Hautkorn, siehe CLAUDE.md); privat: Buddha fein 0,25 (17 h 34, .gcode als ZIP über `gross.py`), neues Projekt `drachen` (Schale, Halter 88 %, Büste) mit 0,25/0,08. App `privat.js` lädt `gcode_zip`. Nichts gedruckt.
- **Startseite ist jetzt die Bibliothek** (Toms Wunsch: „damit arbeite ich am meisten“): neuer erster Reiter „Bibliothek“, fünf Reiter unten (Bibliothek · Projekte · Neu · Drucker · Wissen), leere Adresse → `#bibliothek`.
- **Private Modelle lassen sich in 3D ansehen** (vorher nur Druckdatei laden, Scan „ging nicht auf“): im Detail Knopf „In 3D ansehen“ + je Druckdatei „Ansehen“ → holt die leichten `.app.stl`
  aus `auftrag.json` (`teile_app`) und öffnet sie in der Werkstatt mit den Kopf-Farben (`werkstatt.js privatAblegen`, ID `p_<projekt>_<auftrag>`, nur auf dem Gerät, Flag `privat`).
  Slicen aus der App ist für private Modelle gesperrt (Action läuft im öffentlichen Lager). Mit nachgestellter GitHub-API geprüft (390×844), am iPad offen.

## STAND 23.11.2026, 08:00 Uhr – Nachtrag (der Block vom 20.11. darunter gilt weiter)
- **Neu in der App (v21, nachgestellt geprüft, am echten GitHub/Gerät offen):** „Meine Köpfe“ (Ampel im Teil und Projekt, Blatt zum Wählen von Kopf + Material, Knopf „An meine Köpfe anpassen“ →
  Action slict mit `druck.py --wie` neu) und **Lager-Ordnung** (Karteikarten `lager/karten.json`, Bereichs-Knöpfe, Archiv, Einordnen, `lager/KATALOG.md`). Details: CLAUDE.md „Meine Köpfe und Lager-Ordnung“.
- Tom hat **nur schwarzes PETG** (kein schwarzes PLA): Drehteller-Teller, Würfel, Visier sind darauf umgestellt (Einlagen verankert, Bett 65 °C). Andere Projekte mit Schwarz kann er jetzt selbst in der App anpassen.
- Amp-Plektrumhalter (privat): Fassung mit Webmuster, goldenen Kedern, Ledernarbung; 0,4er in feinster Stufe 5 h 03, 0,25er 7 h 43. In der App unter Bibliothek → Private Modelle → „Fertige Druckdateien“.
- **Als Nächstes prüfen, wenn Tom es benutzt:** erster echter Lauf „anpassen“ (Status/Log der Action ansehen), Einordnen mit Zurückschreiben, Laden privater Druckdateien am iPad.
- Offen/Ideen: Verankerung für PLA+PETG-Einlagen als allgemeiner Helfer; `modell`-Pfade in neuen Karteikarten pflegen; Stand „gedruckt“ aus dem Geräte-Haken ins Lager zurückschreiben.

## STAND 20.11.2026, 06:40 Uhr – hier einsteigen (neuer Chat: „druckwerk: Weiterarbeiten“)
**Wo wir stehen**
- Drucker steht, WLAN läuft, **Flash Studio Desktop 1.7.22** ist am Mac installiert und mit dem Creator 5 Pro verbunden (Kopf 1 = PLA weiß, vier 0,4-mm-Düsen, Firmware 2.0.0-1.3.1).
- **Toms Weg zur Druckdatei, der funktioniert (bestätigt 20.11.):** App → Auftrag → **„Druckdatei laden“** → USB-Stick oder am Mac ins Flash-Studio-Fenster ziehen und senden.
  Ein direkter Link auf eine .gcode zeigt im Browser nur Text – immer den App-Link `…/#auftrag:<ordner>` oder `…/#projekt:<gruppe>` geben, nie die nackte Datei-Adresse.
- **Immer die .gcode geben, nicht die 3MF:** in Flash Studio kommen unsere Prozess-Einstellungen aus der .3mf nicht an (Probedruck: Stützen aus). Ursache offen – nächster technischer Punkt.
- Aktuelles Stück: **Lebensbaum-Lichtbild „Thomas & Sandra“** (`modelle/lebensbaum_licht.py`, Auftrag `2026-11-19_lebensbaum_licht_c5pro`, Projekt `lebensbaum`):
  stehendes, gebogenes Relief 181 × 41 × 182 mm in Weiß, Kopf 1, 0,12 mm, `--schoen`, Füllung 100 %, ohne Stützen, Brim an → **12 h 6 min, 112 g**. Tom hat die Datei geladen. **Noch nicht gedruckt.**

**Ideengebung (neu, Tom will, dass wir uns da weiterentwickeln):** `wissen/ideengebung.md` – der Weg zum Lebensbaum (vom Rahmen zur Idee, Bedeutung über die Form statt Symbol,
ein Gedanke zieht sich durch, Technik erzählt mit, Runden mit je einem Satz), Fragen zur Ideenfindung, **Ideen-Speicher** und was nach jedem Druck nachzutragen ist.
Bei jedem freien Entwurf zuerst lesen, am Ende ergänzen. Kurzfassung in CLAUDE.md („Ideengebung bei freien Entwürfen“).

**Neu 20.11. vormittags: Drehteller für Foto-Scans, komplett gedruckt** (Projekt `drehteller`, `modelle/drehteller.py`): 1 Sockel Ø212 mit Steckblock (3 h 23 min, 171 g),
2 Käfig + 48 Walzen (2 h 43 min, 53 g, 0,12 mm, 100 %), 3 Teller Ø226 mit Spülturm, 25 Felder oben und am Rand (4 h 44 min, 170 g weiß + 5 g schwarz),
4 Kimme und Korn steckbar (15 min, 4 g, Kopf 2 schwarz). Gesamthöhe 28 mm.
Danach (Toms „Mach alles fertig“): Teller mit Zufallsmuster + 4 CCTag3-Markern + 3 Podest-Löchern (6 h 2 min, 168 g + 7 g), 5 Podest + 8 Stifte (1 h 16 min, 53 g),
6 Maßwürfel 20 mm mit Ziffern (58 min, 13 g + 2 g). Spickzettel `modelle/drehteller_daten/MESHROOM.md`. Offen: erster echter Scan.
Danach: Rastung (Sockel 3 h 29 min/174 g, Teller 6 h 3 min/168 + 7 g neu), 7 Halter-Baukasten (1 h 4 min, 13 g), 8 Prüfkörper (39 min, 16 g),
`werkzeug/scan_aufbereiten.py` (nachgestellter Scan: 0,2 mm mittel). Tom will Motor-Teile zum Bestellen – Einkaufsliste im Chat gegeben (NEMA 17, TMC2209, Arduino Nano,
12-V-Netzteil, Optokoppler + N3-Kabel); Antrieb (Ritzel/Zahnkranz am Teller) erst bauen, wenn die Teile da sind. Nicht gedruckt – Rückmeldung zu Leichtgängigkeit, Steckpassung (Spiel 0,2) und Visier abwarten.

**Neu 20.11. mittags: Messmatte + Makroschlitten** (`modelle/foto_helfer.py`): Messmatte (2 h 26 min, 107 + 3 g, Köpfe 1/2) mit `werkzeug/messmatte.py`
(Foto → Umriss in mm, nachgestellt ±0,2 mm); Makroschlitten Schiene (2 h 18 min, 115 g) + Schlitten/Knopf (1 h 43 min, 69 g), Kaufteile M6/1/4". Nichts gedruckt.

**Als Nächstes**
1. Toms Fotos vom Lebensbaum (Tageslicht + Licht dahinter) auswerten: kommen Schrift (Strich 0,6 mm), Mond und Tau sauber? Stärken (Himmel 1,5 / dünn 0,85 mm) nachstellen, Ergebnis in
   `wissen/ideengebung.md` und `wissen/c5pro.json` (Herkunft „Gerät“) eintragen.
2. ~~3MF → Flash Studio~~ **Ursache gefunden (20.11. früh):** nicht die Version, sondern der Lade-Dialog – bei nicht leerer Platte ist „Nur Geometrie importieren“ vorausgewählt (auch ⌘I und Mehrfach-Öffnen laden nur Form). Hinweis in der App (sw.js v20), CLAUDE.md, `wissen/c5pro.json`. **Tom bestätigen lassen:** 3MF mit „Als Projekt öffnen“ laden → sind Stützen an? Dann Ladeverhalten auf „Alles laden“.
3. Offen von vorher: Probedruck `Schecter_160_Probe_einfarbig` und Kalibrier-Teile (keine Rückmeldung), ob der Drucker Unterordner auf dem Stick zeigt, 0,25-mm-Düsen für die Gitarre, Zahnrad-Maße.
4. Einen Einfall aus dem Ideen-Speicher vorschlagen, wenn Tom wieder „hau was raus“ sagt (z. B. Sternenhimmel eines Datums, Sockel mit LED-Teelicht).

## STAND 19.11.2026, 20:20 Uhr
**Erste Befunde am echten Gerät (Tom, 19.11.):**
- Mac: Slicer heißt **Flash Studio Desktop** (1.7.22, .pkg von flashforge.com/pages/flash-studio-desktop). Im Mac App Store gibt es nur die iPad-App „Flash Studio“ (= Mobile, kein Slicer);
  beide heißen im Ordner Programme „Flash Studio“ → Mobile-App erst löschen, dann .pkg installieren.
- Drucker ist im WLAN und in Flash Studio unter „Device“ verbunden (Firmware 2.0.0-1.3.1, vier 0,4-mm-Düsen, Kopf 1 PLA). Senden: Pfeil neben „Print plate“ → Print plate / Send / Export G-code.
- **Unsere .3mf öffnet sich in Flash Studio, aber die Prozess-Einstellungen kommen NICHT mit** (Probedruck: Stützen aus, 42 min / 13,1 g statt 51 min / 15,4 g, Warnung „floating regions“).
  Ursache offen (Vermutung: Projekt aus OrcaSlicer 2.5 ist „neuer“ als Flash Studio → nur Geometrie). **Bis das gelöst ist: Tom die fertige .gcode geben** (USB oder in Flash Studio ziehen
  und senden), nicht die 3MF neu slicen lassen. Offen: prüfen und beheben; ob der Knopf „In Flash Studio öffnen“ (orcaslicer://) ging oder Tom die 3MF von Hand lud, hat er nicht gesagt.
- Ob der Probedruck `Schecter_160_Probe_einfarbig` gedruckt wurde: keine Rückmeldung.

**Neu am 19.11.: Projekt `lebensbaum` – „Lebensbaum Lichtbild“** (Toms Auftrag: extrem detailliert, 0,4-mm-Düse, weiß, druckfertig)
- `modelle/lebensbaum_licht.py` (Saat 4): stehendes, gebogenes Relief 181 × 41 × 182 mm, Wand 0,85–6,9 mm, stützfrei (Überhänge rechnerisch ≤ 55°), Baum aus `baum_relief.py`,
  Mond/Sterne als dünne Stellen (leuchten mit LED-Teelicht dahinter). STL wird nicht eingecheckt (`python3 modelle/lebensbaum_licht.py --ziel modelle`, 15 s).
- Auftrag `2026-11-19_lebensbaum_licht_c5pro`: Kopf 1 PLA weiß, 0,12 mm, `--schoen`, Füllung 100 %, Stützen aus, Brim an, `resolution=0.05` → 11 h 25 min, 111 g, .gcode 87 MB.
- Stand 20:40 Uhr nach Toms Wünschen: Wurzeln laufen spitz bis zum Rahmen aus; zwei Wurzelstränge bilden unter dem Stamm eine **Endlos-Schleife (liegende Acht) als gedrehtes Tau aus zwei Strängen**, in den Schlaufen
  die Namen **Thomas** und **Sandra** als ultrafeine Ein-Strich-Kursive (TeX Gyre Chorus → Mittellinie, Strich 0,6 mm, dünn = leuchtet), Haarstriche verbinden Namen und Strang;
  Mond als Scheibe mit Kratern, Meeren und Erdschein. Tom wollte „endlose Liebe, kreativ, nicht kitschig“. Namen ändern: `NAMEN` im Skript.
  `pruefen.py` meldet bei Reliefs „Details < 0,45 mm“ und „Wand < 0,8 mm“ (Riefen der Oberfläche, kein Bruchrisiko) – so gelassen. **Nicht gedruckt.**

## STAND 18.11.2026, 19:15 Uhr
**Am echten Gerät ist weiterhin nichts bestätigt** – Drucker kam am 17.11., bisher keine Rückmeldung zu einem Druck. Alles unten ist gerechnet oder im Browser nachgestellt.

**App (seit 18.11., sw.js `druckwerk-v17`; Details CLAUDE.md → „App“)**
- Vier Reiter: Projekte · Neu · Drucker · Wissen. Projekt = Aufträge mit gleicher `gruppe`; Teile in Druck-Reihenfolge mit Haken; „Alles für den USB-Stick laden“ (ZIP mit
  Ordner, `1_…gcode`, LIESMICH.txt). Alles aus dem Lager erscheint von selbst; ausblenden statt löschen.
- Projekte im Lager: `schecter370` (1 Wirbel, 2 Saitenfach-Deckel, 3 Hals, 4 Korpus), `schecter160` (Probedruck einfarbig mit 0,4-mm-Düse, Wirbel, Gitarre, Wirbel aus der App),
  `schecter200` (erster Stand), `kalibrier` (1–5). Dateien heißen `Schecter_370_Korpus.gcode` usw. Neue Teile immer mit `--gruppe … --gruppe-titel … --nr … --titel … --datei …`.
- Mac: „Direkt in Flash Studio öffnen“ (`orcaslicer://open?file=…`) und Rückweg „Geänderte Fassung hochladen“ / „Flash-Studio-Ordner verbinden“ (Chrome), Anleitung unter
  Wissen → Hilfe. **Beides am Mac ungetestet** – beim ersten echten Lauf Action-Log und `status/<id>.json` ansehen. Vor dem Neu-Slicen `geaendert` in `auftrag.json` beachten.
- Wissen → Modelle verlinkt Printables.com („STL-Modelle“).

**Slicen (neu am 18.11.)**
- `druck.py --schoen` = Sichtteil-Paket für PLA mit 0,4-mm-Düse (3 Wände innen-außen-innen, Arachne, ≥ 5 Deck-/Bodenschichten, Außenwand ≤ 45, Innenwand ≤ 100, erste Schicht ≤ 30,
  Überhänge/Brücken ≤ 30 mm/s, Fahrwege meiden Wände, Naht hinten, Schrägnaht). Bei Deko/Sichtteilen aus PLA von selbst nehmen. `--schraegnaht` einzeln. In der Werkstatt: Haken
  „Schön (langsam)“, Füllmuster „Blitz“. Messwerte: Winkel-Teil 16:28 statt 12:27 min; Zylinder mit Schrägnaht +11 s.
- Videos ausgewertet am 18.11.: `videos/pla-einstellungen-bastlwastl.html`, `videos/z-naht-bastlwastl.html`, `videos/aimia-makerlab-bastlwastl.html` (Aimia → neues Werkzeug
  `werkzeug/teilen.py`: zu große/fremde STL gerade teilen mit Passstift-Löchern, siehe CLAUDE.md). sw.js jetzt `druckwerk-v18`. Ablauf für weitere Videos: CLAUDE.md → „Video auswerten und aneignen“.

**Neu am 18.11. abends**
- Vogel-Ring-Schlüsselanhänger, eigener Entwurf nach Toms Stilbild (das Albatros-Shopmodell wird nicht nachgebaut): `modelle/vogelring.py` (Höhenfeld → marching cubes, 45 mm, 8 mm,
  beidseitig gleich, halbrund, Öse). Vorschau an Tom geschickt, Rückmeldung offen; Plan: zwei Hälften mit flacher Rückseite + Filament-Passstiften, Hälften-Teil im Skript noch nicht fertig.
- Tom hat fremde Gitarren-Modelle geschickt (Strat-Bausatz 1:1, Les-Paul-Bausatz 1:1, Les Paul komplett, Telecaster-STEP von GrabCAD, Plektrumhalter, Kork-Diorama, Albatros-Hueforge).
  Statt druckwerk privat zu machen: **neues privates Lager `Tom444555/druckwerk-modelle`** (Tom hat es angelegt und für Claude freigegeben). Alle Dateien dort einsortiert
  (7 Projekte, `index.json`, Vorschaubilder). App: Bibliothek → „Private Modelle“ (`privat.js`, sw.js `druckwerk-v19`) – braucht Toms Schlüssel mit Zugriff auf druckwerk-modelle;
  am iPad ungetestet. Nichts davon geslict; Bausätze 1:1 bei Bedarf mit `teilen.py` teilen.

**Offen / wartet auf Tom**
- Erste Drucke: Kalibrier-Teil 1 (Haftung) und 2, dann `Schecter_160_Probe_einfarbig`; Rückmeldung per Tagebuch. Zeigt der Drucker Unterordner auf dem Stick?
- Vergleichsdrucke: kleines Teil normal/„schön“, Zylinder ohne/mit Schrägnaht (Testdateien noch nicht als Auftrag angelegt – auf Wunsch rechnen).
- Gitarre: alle Detail-Aufträge brauchen die **0,25-mm-Düse auf allen vier Köpfen** (Tom hat sie evtl. noch nicht). Filament bestellt bei filamentor.io: PLA matt grau/schwarz,
  PLA Silber (kein Silk), für Kopf 2 „Bordeaux“, PETG als Stütz-Material unter PLA (Stütz-Kopf in druck.py noch nicht eingebaut).
- Zahnrad: ca. Ø 10 mm, 20 Zähne, Dauereinsatz in einer Maschine – Tom misst noch (Außen-Ø, Bohrung, Breite, Gegenrad, Achsabstand, Wärme); Empfehlung PA12 mit 0,25-mm-Düse oder Kaufteil.
- Mac-Wege testen (Flash Studio öffnen, Zurücklegen). GitHub-Token am iPad ist eingerichtet (ein Slice aus der App lief: `gitarre160_wirbel_2`), am Mac noch nicht.
- Verworfen: Albatros-Anhänger (Tom wollte ihn nicht; ein Kaufmodell aus einem Shop wird nicht nachgebaut – eigener Entwurf oder gekaufte Datei von Tom).
- Nicht gebaut, weil unzuverlässig: direkte Verbindung App ↔ Drucker im WLAN (Tom: „zu wackelig“).

## STAND 17.11.2026, 12:45 Uhr – Gitarren-Miniatur (Einzelheiten zu Modell, Baubefehlen, Aufträgen)
- **Drucker:** nur Flashforge Creator 5 Pro (`c5pro`). Am echten Gerät ist weiterhin **nichts bestätigt**, auch von der Gitarre ist nichts gedruckt.
- **Laufendes Hauptvorhaben: Miniatur von Toms E-Gitarre** (T-Form, 24 Bünde, weinrot gewolkte Decke, graue Zarge). Tom: „Details sind absolute Priorität“, Druckzeit egal,
  alles mit 0,25-mm-Düse, alles Machbare auch grenzwertig. Modell: `modelle/gitarre_rundum.py` + `modelle/gitarre_rundum_daten.json` (Arbeitsweise: CLAUDE.md → „Detailgetreue Miniatur …“).
- **Gültige Aufträge** (Köpfe 1 grau · 2 weinrot · 3 schwarz · 4 silber; für Kopf 2 bestellt Tom „Bordeaux“ bei Filamentor, 17.11.; dazu PLA matt grau/schwarz, PLA Silber (kein Silk), PETG als Stütze für PLA):
  - `2026-11-17_gitarre370_korpus_c5pro` – 15 h 19 min; grau 62,9 / weinrot 8,0 / schwarz 16,0 / silber 1,3 g (braucht seit 17.11. auch Kopf 4 für die Buchsenhülse)
  - `2026-11-16_gitarre370_hals_c5pro` – 10 h 24 min, mit Kegellöchern für die Wirbel
  - `2026-11-16_gitarre370_wirbel_c5pro` (47 min, nur Kopf 3) · `2026-11-16_gitarre370_klappe_c5pro` (6 min, nur Kopf 3: Deckel + Lochkugeln)
  - `2026-11-17_gitarre160_c5pro` – Vergleichsstück 160 mm einteilig, 5 h 17 min, **seit 17.11. 07 Uhr mit Steckwirbeln** (Tom will Schnur als Saite spannen)
  - `2026-11-17_gitarre160_einfarbig_c5pro` – Probedruck für den ersten Tag: alle Farben vereint, Kopf 1 PLA grau, **0,4-mm-Serien-Düse**, 0.12, 51 min, 15 g (Drucker kommt 17.11.)
  - `2026-11-17_gitarre160_wirbel_c5pro` – acht kleine Steckwirbel, 25 min, 0,6 g, nur Kopf 3. Klein-Modus im Skript (`KLEIN`, greift, wenn das Gehäuse zu dünn ist):
    Kegelloch 2,08 → 1,45 mm (Wand im Gehäuse 0,45), Rändelrad Ø 4,1, Wirbel 2/4/6 mit 2,8 mm längerem Schaft (Räder auf zwei Ebenen, Mechaniken nur 3,3 mm auseinander),
    Saitenstift Ø 1,27 / 2,6 mm hoch, Querloch 0,5. Gedacht für Schnur bis ~0,3 mm (z. B. Angelschnur), Knoten hinten am Korpusloch Ø 0,72. Passung und Festigkeit ungedruckt.
  - App-Link: `https://tom444555.github.io/druckwerk/#hinzu=2026-11-17_gitarre370_korpus_c5pro,2026-11-16_gitarre370_hals_c5pro,2026-11-16_gitarre370_wirbel_c5pro,2026-11-16_gitarre370_klappe_c5pro,2026-11-17_gitarre160_c5pro,2026-11-17_gitarre160_wirbel_c5pro`
  - Veraltet (auf Toms Wort löschen): `2026-11-16_gitarre_rundum_c5pro` (200 mm, alter Fünf-Farben-Stand).
- **Neu bauen** (je ~20 s, STL liegen nicht im Lager):
  370: `python3 modelle/gitarre_rundum.py --laenge 370 --teilen 1 --wolken 4 --wirbel 1 --klappe 1 --ziel /tmp/gp` · 160: `… --laenge 160 --wolken 4 --wirbel 1 --ziel /tmp/gq` (Wirbel slicen: Kopf 3, infill 100, `--waende 4 --stuetzen aus --brim an`)
  Slicen: `druck.py --drucker c5pro --duese 0.25 --schicht 0.08 --infill 12 (160: 15) --stuetzen auto --zusammen --farben "grau,weinrot,schwarz,silber"` + Extras aus CLAUDE.md
  („Maximale Details mit 0,25-mm-Düse“, dazu `inner_wall_speed=60`). Prüfung: `M140 S55` (erste Schicht) und `S60`.
- **Stand der Details (alles nach Toms Fotos von schecter-guitars.de):** Decke = 0,16 mm Weinrot-Haut über schwarzem Muster (`--haut`), schwarzer Deckenrand; Armschräge Bassseite
  unterer Bogen (`--armschraege`; Toms Ansage, nicht anders deuten); Kopfplatte 10° geneigt (geschätzt); Ziffern in gebrochener Schrift, Bünde silber; Tonabnehmer versenkt in schwarz
  ausgekleideter Fräsung; Schalterhebel mittig; Brücke, Regler; Gurtknopf am Korpusende mittig; Deckel hinten mit zwei Schrauben; **Rippen-Ausfräsung kantig aus vier Ebenen**
  (Bassseite, Raute an der Taille, Tiefe `dR` = 0,5 × Korpusdicke – geschätzt); **Klinkenbuchse**: Linsenplatte, folgt der Zargenrundung und liegt rundum auf (Toms Korrektur 17.11.),
  Schale, Sechskantmutter, silberne Hülse. 370 mm: Hals steckbar (Zapfen, Spiel 0,12), drehbare Steckwirbel, Saitenfach hinten mit Klappe für echte Saiten. Kein Schriftzug/Markenname.
- **Offen bei Tom:** Druckergebnisse (Passung Zapfen/Wirbel/Klappe, scheint Schwarz durch die Weinrot-Haut?, Stützfläche der Ausfräsung); Ausfräsung tiefer/flacher?; Kopfplatte flacher (6°)?;
  Polschrauben als Innensechskant bei 370 mm (angeboten); später kleinere Maßstäbe. Außerdem weiter offen: Foto-Scan-ZIP aus Meshroom (Zielgröße erfragen), Auswahl Text-zu-Bild-Vorschläge.
- App: `sw.js` steht auf `druckwerk-v11`. Alles Übrige (App, Werkzeuge, Regeln) unverändert wie im Block darunter.

## Stand 16.11.2026 (Verlauf, nur bei Bedarf lesen)
- **Drucker:** nur Flashforge Creator 5 Pro (`c5pro`). **Am echten Gerät ist weiterhin nichts bestätigt** (Werte aus Profilen, Wiki, Tests, Videos; Spiele nur gerechnet).
- **Lager:** `2026-11-14_stratocaster_c5pro`, `2026-11-14_loopsmiths_amp_c5pro`, `2026-11-15_vox_plektrumhalter_c5pro` (3 h 38 min, 73 g, schwarz/rot/weiß),
  Kalibrier-Set `2026-11-14_kalibrier_1…5_c5pro`. Keine `_kobrax`-Aufträge mehr.
- **App:** sieben Reiter Start · Aufträge · Neu · Bibliothek · Material · Drucker · **Workflow** („Von der Idee zum Modell“; Tom fand die Seite unter „So geht's“ nicht →
  wieder eigener Reiter). `sw.js` steht auf `druckwerk-v9` (bei jeder App-Änderung hochzählen). Startseite mit „Nächster Schritt“ und Suche, gedruckt-Haken, Sicherung,
  Offline/PWA, KI-Ablauf in 6 Schritten (`kiweg.js`, Schritt 4 jetzt mit A fal.ai · B MakerLab · C „Bei Claude im Chat“), „Videos ausgewertet“ (`videos/`, vier Auswertungen).
- **Links zu Claude:** `https://claude.ai/code/new?repo=Tom444555%2Fdruckwerk&q=<Text>` (die alte Form `claude.ai/new?q=` tat am iPhone/iPad nichts; laut Anthropic-Hilfe
  reagiert die App nur auf `claude.ai/code…`). Beim Antippen wird der Text zusätzlich kopiert (Sammel-Handler in `index.html`). **Tom hat noch nicht bestätigt, ob es jetzt geht** –
  er soll auch sagen, ob er Druckwerk in Safari, als Home-Symbol oder in der Claude-App öffnet.
- **Modell-Quellen:** Liste in der App (Workflow → Werkzeuge → vier Gruppen „Modelle finden …“). Von hier NICHT abrufbar: Printables, Thingiverse, MakerWorld, Cults3D,
  MyMiniFactory, GrabCAD → Tom lädt und hängt die Datei an. Direkt nutzbar: GitHub (BOSL2, NopSCADlib, Gridfinity Rebuilt), Objaverse, Poly Haven; Thangs/Sketchfab nur Suche.
- **Lizenz-Regel (neu):** Repo ist öffentlich → Modelle mit „Standard Digital File License“, ND-Lizenz oder Kaufmodelle nicht einchecken (nur .gcode per Chat schicken).
  **Offen, Tom entscheidet:** Lizenz des Vox-Plektrumhalters (MakerWorld 1485935) ansehen; steht dort diese Lizenz, Ordner auf sein Wort aus dem Repo nehmen.
- **Gratis-KI im Chat (neu):** `python3 werkzeug/ki_lokal.py bild.png --name n --ziel-mm 120 --aus /tmp/n` – TripoSR ohne Grafikkarte, Einrichten ~2 Min., dann ~2 Min. je Bild
  inkl. `ki_rohling.py`. Grob (Entwurf, kompakte Figuren; dünne Teile fehlen). Getestet mit zwei Beispielbildern des Modells, **nichts gedruckt, noch kein Foto von Tom**.
  TRELLIS.2/Hunyuan/Rodin/Meshy laufen hier nicht (GPU nötig) → dafür weiter fal.ai (Schlüssel fehlt), MakerLab oder Meshy.
- **fal.ai-Code gegengeprüft (15.11. nachmittags):** `werkzeug/generieren.py` stimmt mit der aktuellen fal-Doku überein (Endpunkte, Feldnamen, Rodin-Stufen, Ausgabefelder,
  fal-client 1.0.3 ist aktuell). Einzige Unklarheit: TRELLIS.2 `resolution` als Zahl oder Text → bei 422 jetzt automatisch zweiter Versuch als Text. Echter Lauf weiter ungetestet.
- **Videos (neu):** My Engines DE „Technische Filamente“ (PA12-CF, PC-PBT-CF, ASA-CF mit wenig Verzug; PETG außen + TPU innen hält; Stützen bei Faser-Material kaum lösbar →
  stützfrei konstruieren) und Der Druckt Schon Wieder „Meshy 3D Agent“ (bemalte 3MF mit ≤ 4 Farben → `druck.py --bemalt`, ungetestet). Lehren stehen in CLAUDE.md
  („Lehren aus Videos zum Creator 5 Pro“), `wissen/filamente.json`, `wissen/c5pro.json`, `wissen/workflow.json`, `werkzeug/KI_MODELLE.md`.
- **Qualität:** `werkzeug/QUALITAET.md` (Pflicht-Schleife bauen → pruefen.py → ansichten.py ansehen → korrigieren), `profi.py`, Muster `modelle/profi/`. KI-Modelle: `ki_rohling.py`,
  `textur_farben.py` (Weg A bemalte 3MF, Weg B Farbkörper), `foto.py`, `werkzeug/KI_MODELLE.md`. Recherche: `wissen/recherche_modellqualitaet.md`.
- **Getestet:** App mit Playwright (320/390/820 px), alle neuen Seiten `scrollWidth` = Fensterbreite; Profi-Teile 0 Fehler; Farbwege A und B mit Orca-CLI; `ki_lokal.py` Ende zu Ende.
  **Nicht getestet:** alles am Drucker, Claude-Links und Offline-Speicher am echten iPhone/iPad, echter fal-Aufruf, bemalte Meshy-3MF, MakerLab.
- **Slicer-Lücken geschlossen (15.11. 15:30 Uhr, alles nur mit Orca-CLI/Playwright geprüft, nichts gedruckt):** gemischte Düsen `druck.py --duesen 0.4,0.25`;
  Vorschaubild 140×110 in der .gcode (Anzeige am Creator 5 Pro unbestätigt; alte Aufträge erst nach neuem Slicen); bemalte 3MF skalieren/drehen
  (`--groesse`, `--skala`, `--matrix`); bemalte 3MF aus der Werkstatt slicen (App hebt Original auf, `eingang.py` → `--bemalt`). In der App gibt es für gemischte Düsen noch keinen Schalter.
- **Raue Oberfläche / Fuzzy Skin (15.11. 18:45 Uhr):** Video von Bastlwastl ausgewertet (`videos/fuzzy-skin-bastlwastl.html`); `druck.py --rau fein|mittel|grob`
  (+ `--rau-wo`), `eingang.py` nimmt `rau`, Werkstatt-Slicen hat die Zeile „Oberfläche“. Gemessen: „mittel“ trägt je Seite 0,30 mm auf. Nichts gedruckt.
  Mögliche nächste Schritte: Testraster als Kalibrier-Teil 6, gezieltes Bemalen, Muster als Relief.
- **Text zu Bild (15.11. 20:45 Uhr):** Vorschlag 1/5/6 als Chat-Werkzeug gebaut: `werkzeug/bild_ki.py` (Entwürfe gratis, freistellen, Ampel, Übersicht; Test „Eule“ gut).
  In der App noch nichts; Schlüssel-Wege (fal, Pollinations-Schlüssel) im Skript vorbereitet, aber ungetestet. Rest der Recherche: `wissen/recherche_text_zu_bild.md` mit acht Vorschlägen; Test: Pollinations liefert von der
  Sitzung aus gratis Entwurfsbilder (768 px, Wasserzeichen). Tom wählt noch aus; empfohlen 1 (Entwurf gratis im Chat), 4 (Bild-Text schärfen), dann 2 + 3 mit `FAL_KEY`.
- **Gitarre rot-schwarz (15.11. 22:15 Uhr, wartet auf Tom):** eigener Entwurf in der Optik von Toms Gitarre, `modelle/gitarre_rotschwarz.py` → vier STL (schwarz/rot/gold/weiß), 200 mm,
  liegt flach, keine Stützen. `pruefen.py`: alle dicht; bleibende Meldungen sind gewollt (Einlagen 0,6–1 mm dick, einzelne rote Stege < 0,45 mm → beim Slicen Arachne-Zusätze nehmen).
  Vorschau an Tom geschickt, **noch nicht gesliced** – wartet auf sein Ja bzw. Wünsche (`--saat`, `--schwarz`, `--laenge`). Text-zu-Bild taugt für so ein Motiv nicht (getestet).
  Die STL liegen nicht im Lager: neu bauen mit `python3 modelle/gitarre_rotschwarz.py --ziel /tmp/git --bild /tmp/git/v.png` (Sekunden). Bauweise und Netz-Lehren: CLAUDE.md
  → „Mehrfarbige Teile aus 2D-Umrissen“.
- **Gitarre rundum (16.11. mittags, wartet auf Toms Ja zum Slicen):** Tom schickte 14 Bildschirmfotos eines 3D-Modells seiner Gitarre (T-Form, 24 Bünde, rot gewolkte Decke,
  graue Zarge) und ein Maßblatt (Mensur 648, Sattel 42, Halsdicke 20/22, Korpus ca. 400 × 320 × 45, Saitenabstand 10,5) mit „so präzise wie möglich“. Neu: `modelle/gitarre_rundum.py`
  + `modelle/gitarre_rundum_daten.json` (Umriss, Wolkung, Lage der Teile aus der geraden Vorderansicht vermessen; Perspektive über die 24 Bundabstände herausgerechnet, 1 px Restfehler).
  Rundum-Modell 200 mm: echte Korpusdicke, Halsprofil mit Fuß, um 10° geneigte Kopfplatte, Mechaniken, Brücke, Tonabnehmer mit roten Streifen, Regler, Schalter, Buchse, Gurtknöpfe,
  Rückseite mit Deckel, Saitenhülsen, Bauch-Ausfräsung, rote Halsstreifen; römische Ziffern bis XXI. Farben grau/rot/schwarz/weiß (Grau statt Gold, wie am Original). Kein Schriftzug, keine Saiten.
  Bauen: `python3 modelle/gitarre_rundum.py --ziel /tmp/g1 [--wolken 0|1|2] [--bauch 0] [--laenge 200]` (2 s). Vier STL dicht, Schnittvolumen 0. `pruefen.py` meldet gewollte
  Kleinteile (Einlagen < 1 mm³, Stege um 0,45 mm) → Arachne-Zusätze; Hals und Kopf schweben → Stützen `auto`. **Nur gerechnet, nichts gesliced/gedruckt.** Die flache Fassung
  (`gitarre_rotschwarz.py`) ist damit vermutlich überholt – Tom fragen.
  Nachtrag 13:15 Uhr: Tom schickte drei Vergleichsdateien (CAD einer T-Form mit Fender-Hals als STEP, eine S-Form als STL, ein Fender-Griffbrett als STL – alles andere
  Gitarren, Lizenz unbekannt → **nicht im Lager**, nur zum Abgleich benutzt). Ergebnis: der aus dem Foto vermessene Umriss deckt sich mit der CAD-T-Form auf wenige mm; echte
  Unterschiede nur am Cutaway/Horn (bei Toms Gitarre tiefer und kürzer). Übernommen: Korpusbreite 320 mm (`--breite`), Umriss stärker geglättet, Foto-Nase am Gurtknopf weg.
  Nachtrag 13:25 Uhr: nach Toms Nahaufnahme der Decke Muster wolkiger und zerklüfteter (`--wolken 1` = 38 % dunkel, wie Nahaufnahme; `2` = ruhiger; `0` = ohne),
  Klingenschalter mit zwei Schrauben und schrägem Hebel, Regler unten glatt mit vier Rillen oben. Vorschau 3 an Tom.
  **Gesliced 13:30 Uhr auf Toms Ja:** Auftrag `2026-11-16_gitarre_rundum_c5pro` – 2 h 09 min, 31 g (grau 19,3 · rot 4,1 · schwarz 7,6 · weiß 0,2), Schicht 0.12, Füllung 15 %,
  Stützen auto (nur unter Hals, Kopfplatte, Bauch-Ausfräsung, Gurtknopf; über der Decke keine – Regler-Rillen dafür unten 45° angeschrägt, Hebel steiler), Arachne-Zusätze,
  143 Kopfwechsel, Köpfe 1 grau · 2 rot · 3 schwarz · 4 weiß. In den Schichten geprüft: Ziffern III–XVII lesbar, XIX/XXI nur als Punkte. **Nicht gedruckt.**
  Nachtrag 13:40 Uhr: Ziffern auf Toms Wunsch „genauso“ wie am Griffbrett – gebrochene Schrift (dicker/dünner Strich, Rauten an den Enden), jetzt alle zehn inkl. XIX, XXI, XXIV;
  neu gesliced (gleicher Ordner, 2 h 09 min). Mit 0,4-mm-Düse zeigt die Schrift ihren Charakter nur bis etwa XII, XIX–XXIV werden kleine Kleckse (Feld nur 2 mm hoch).
  Feiner geht es mit `--strich 0.28` + `druck.py --duesen 0.4,0.4,0.4,0.25` (0,25-mm-Düse am weißen Kopf) oder größer (`--laenge 240`) – Tom angeboten, Antwort offen.
  **Stand 14:00 Uhr – gilt:** Tom druckt mit **0,25-mm-Düse** („stimm alles darauf ab, so detailreich wie möglich“; angenommen: alle vier Köpfe – er sprach von „einer“ Düse,
  Rückfrage gestellt). `gitarre_rundum.py --duese 0.25` ist jetzt Standard (`--duese 0.4` = alte Fassung): Ziffern als fette gebrochene Schrift nach Toms Nahaufnahme der „III“
  (schräg geschnittene Balken mit Zacken, Tabelle `GLYPH`), dünnster Strich 0,28 mm, feinere Wolkung, schmaler schwarzer Rand um die Decke, schmalerer Kopfplatten-Rand.
  Auftrag `2026-11-16_gitarre_rundum_c5pro` neu: `druck.py --duese 0.25 --schicht 0.08` + Arachne-Zusätze → **5 h 49 min, 34 g** (grau 19,7 · rot 5,0 · schwarz 8,7 · weiß 0,35),
  165 Schichten, 213 Kopfwechsel, keine Stützen über der Decke; in den Bahnen sind alle zehn Ziffern einzeln angelegt (XIX–XXIV nur etwa 1 mm hoch). **Nicht gedruckt.**
  **Stand 14:20 Uhr – gilt:** Details nach vier weiteren Nahaufnahmen: Regler (glatter Fuß, drei Ringe, Kappe mit Fase, Madenschraube), Klingenschalter (zwei Schrauben,
  grauer Schaft, schwarze Kegelkappe, 66° geneigt), Brücke (Grundplatte, Rückwand, sechs U-Reiter mit Langloch, Federn, Madenschrauben, sechs Schraubenköpfe hinten).
  Neu gesliced mit `--extra support_on_build_plate_only=1` (sonst setzt der Slicer Stützen an den Schalterhebel): **5 h 56 min, 34 g**, 223 Kopfwechsel. Nicht gedruckt.
  **Stand 14:45 Uhr – gilt:** Tom fand das schwarze Muster unpassend und will „probieren, was maximal möglich ist“ → **fünf Farben**: Wolken als eigener Körper
  `…_dunkelrot.stl` (feine Wolkung `--wolken 3`, Standard), beim Slicen zusammen mit Weiß auf Kopf 4; nach dem Slicen `M25` bei Z 9,3 eingefügt (Kopf 4 druckt bis 9,22 Dunkelrot,
  Weiß erst ab 10,82) – das Einfügen ist Handarbeit per Python nach `druck.py`, noch kein Schalter. Deckenrand wieder rot. **Saiten zum Einfädeln** (Tom: passt): Löcher Ø 0,72 mm
  durch Korpus und Kopfplatte, Kerben in Reitern und Sattel. Auftrag neu: **6 h 26 min, 35 g**, 231 Kopfwechsel. `dunkelrot` als Farbname in `druck.py` und App (sw.js v10).
  Offen: ob `M25` am Creator 5 Pro den Spulenwechsel erlaubt, ob Tom Dunkelrot hat, Düsen-Frage (alle Köpfe 0,25?). Nicht gedruckt.
  **Stand 15:30 Uhr – gilt (Toms Ansage: alles 0,25 mm, 370 mm, zweiteilig, „alles Machbare, auch grenzwertig“, Druckzeit egal; später auch kleiner):**
  `python3 modelle/gitarre_rundum.py --laenge 370 --teilen 1 --wolken 4 --ziel /tmp/g6` → `…_korpus_<farbe>.stl` und `…_hals_<farbe>.stl` (Hals 45° gedreht, 251 mm lang).
  Teilung: Hals mit **durchgehendem Zapfen** (Griffbrettbreite, bis hinter den 24. Bund, volle Korpusdicke – steht auf dem Bett), Korpus mit Schlitz, `--spiel 0.12` je Seite
  (ungedruckt). Neu im Modell: Armschräge (`--armschraege 0.33`, weiche Verformung aller Farben per `warp_batch`; Linie A1/A2 geschätzt, nicht aus den Fotos vermessen),
  Wolken auf der Kopfplatte (Rauschen, keine Foto-Vorlage), feinste Foto-Wolkung `--wolken 4`, Bünde in echter Breite mit Krone, höherer Sattel, Sechskant-Muttern,
  Tonabnehmer-Schrauben, Kreuzschlitze, mehr Feder-Windungen, vier Deckel-Schrauben, rote Streifen über Halsfuß und Zapfen.
  Aufträge: `2026-11-16_gitarre370_korpus_c5pro` (14 h 19 min, 83 g, Kopf 4 nur Dunkelrot) und `2026-11-16_gitarre370_hals_c5pro` (11 h 42 min, 61 g, Pause bei 17,62 mm:
  Kopf 4 Dunkelrot → Weiß). Einstellungen für maximale Details stehen in beiden BERICHT.md. Pause setzt jetzt `werkzeug/spulenwechsel.py <gcode> --kopf 4`.
  Bekannt: `korpus_rot.stl` hat 12 offene Kanten, `hals_grau.stl` zwei doppelt belegte Kanten (Slicer kam damit klar). Der 200-mm-Auftrag `…_gitarre_rundum_c5pro` bleibt
  auf dem Stand von 14:45 Uhr (ohne die neuen Details) – für „kleiner“ neu bauen mit `--laenge 200` bzw. `--laenge 250` (einteilig bis ~250 mm). **Nichts gedruckt.**
  Dazu als Vergleichsstück `2026-11-16_gitarre160_c5pro` (einteilig 160 mm, gleiche Details und Einstellungen, 5 h 38 min, 26 g, Pause bei 7,7 mm). Tom will später
  den Unterschied zwischen 160 und 370 mm sehen → nach den Drucken fragen, welche Details bei 160 mm noch herauskommen.
  **Stand 16:15 Uhr – gilt und ersetzt die Farbangaben darüber:** Tom will die Decke in **dunklem Weinrot** (besorgt das Filament) mit dem **schwarzen Muster darunter**
  und Bünde/Ziffern in **Silber/Hellgrau**. `--decke unter` (Standard; `einlage` = alte Fünf-Farben-Fassung mit Dunkelrot), `--haut 0.16` = Dicke der Weinrot-Haut über dem
  Muster im Druck. Wieder schmaler schwarzer Deckenrand; ovale Buchsenplatte mit zwei Schrauben (nach Toms Fotos). Nur noch vier Köpfe, **kein Spulenwechsel**:
  1 Grau · 2 Weinrot · 3 Schwarz · 4 Silber. Alle drei Aufträge neu: `…gitarre370_korpus` 14 h 01 min, 83 g (Köpfe 1–3) · `…gitarre370_hals` 10 h 23 min, 54 g ·
  `…gitarre160` 4 h 57 min, 23 g. Ob das Schwarz durch 0,16 mm Weinrot sichtbar durchscheint, ist ungedruckt – nach dem ersten Druck `--haut` nachstellen.
  `weinrot` als Farbname in `druck.py` und App (sw.js v11). Der 200-mm-Auftrag `…_gitarre_rundum_c5pro` ist veraltet (Fünf-Farben-Stand 14:45 Uhr).
  **Abflachung geklärt (17:10 Uhr):** Tom: „oben hinten, quasi über den Knöpfen“ = Bassseite, unterer Bogen, hinten (Spielhaltung). Das ist die erste Lage
  (`--armschraege 0.33`, A1/A2 im Skript) und steckt in allen drei Aufträgen im Lager. Ein Zwischenversuch am oberen Bogen war falsch und ist zurückgenommen.
  Offen: ob Breite/Tiefe passen; Kopfplatten-Winkel 10° (geschätzt), evtl. flacher gewünscht.
  **Steckwirbel (17:40 Uhr):** Tom will die Saiten wirklich spannen → `--wirbel 1`: Kegellöcher (Druck 2,70 → 2,10 mm) durch Kopfplatte und Gehäuse statt fester Achsen,
  dazu `…_wirbel.stl` (acht Wirbel: Rändelrad hinten, Kegel 2,84 → 2,16, Stift 1,96 mit Querloch 0,76). Reibschluss wie Geigenwirbel, kein Getriebe; Flügel bleiben Attrappe.
  Aufträge: `…gitarre370_hals` neu (10 h 24 min, mit Kegellöchern) und `…gitarre370_wirbel` (47 min, 1,6 g, nur Kopf 3). Passung ungedruckt – nach dem Druck Sitz erfragen
  (zu tief/zu lose → `WR_H`/`WR_V` bzw. Übermaß 0,05 im Skript). Für 160 mm nicht machbar (Stift unter 1 mm). `druck.py` kann jetzt Aufträge, die Kopf 1 nicht benutzen.
  **Saitenfach (18:30 Uhr):** Tom will die Saiten im Korpus festmachen → `--klappe 1`: Mulde auf der Rückseite über den sechs Löchern (Druck 24,5 × 3,6 × 3,4 mm) mit Stufe
  für einen steckbaren Deckel (26,6 × 5,7 × 1,0, Spiel 0,08, Griffmulde) und `…_klappe.stl` (Deckel + zehn Lochkugeln 2,4 × 2,0, Loch 0,9). Ersetzt die schwarzen Hülsen.
  Aufträge: `…gitarre370_korpus` neu (14 h 04 min) und `…gitarre370_klappe` (6 min, 0,3 g, nur Kopf 3). Vollständiger Satz 370 mm: korpus, hals, wirbel, klappe.
  Baubefehl: `gitarre_rundum.py --laenge 370 --teilen 1 --wolken 4 --wirbel 1 --klappe 1`. 160 mm hat weder Wirbel noch Fach. Alles ungedruckt.
  **Stand 17.11. nachts:** nach Toms Fotos Tonabnehmer in Fräsungen versenkt (`PU_G` Spalt, `PU_T` Tiefe 12 mm echt) und niedriger (Oberkante T_B + 5,5 / 6,5 statt 9 / 10,5,
  Saiten bei etwa T_B + 11), Schalterhebel senkrecht in der Schlitzmitte. Neu gesliced, **neue Ordnernamen wegen Datum**: `2026-11-17_gitarre370_korpus_c5pro` (14 h 24 min)
  und `2026-11-17_gitarre160_c5pro` (4 h 58 min); Hals, Wirbel, Klappe bleiben `2026-11-16_…`. Offen/nicht umgesetzt aus den Fotos: Polschrauben als Innensechskant,
  Stoffband am Tonabnehmer. Alles ungedruckt.
  Nachtrag 17.11., 03:10 Uhr: Fräsungen der Tonabnehmer schwarz ausgekleidet (`futter`, Stärke `PU_W` = 0,5 mm im Druck), weil Tom das Grau der Wände störte; Korpus 370 (14 h 36 min) und 160 mm (5 h 00 min) neu, gleiche Ordner.
  Nachtrag 17.11., 03:30 Uhr: Gurtknopf am Korpusende genau auf der Mittellinie (vorher am nächstgelegenen Randpunkt, leicht versetzt), Deckel hinten mit zwei statt vier Schrauben (Foto der Rückseite); Korpus 370 (14 h 35 min) und 160 mm (5 h 01 min) neu, gleiche Ordner.
  Toms Angabe: die drei Vergleichsdateien stammen von GrabCAD und seien frei – sie liegen trotzdem nicht im Lager (nur verglichen). Mögliche nächste Wünsche: größer (bis ~240 mm),
  Saiten, schwarzer Rand um die Decke, Ständer dazu.
- **Grenze Text zu Bild (15.11. nachts):** `bild_ki.py` ohne Schlüssel taugt nur für freie Figuren (Eule gut). Technische/reale Gegenstände (Test: Pistole, Karabiner, Toms
  Gitarre) werden unbrauchbar, die Ampel merkt das nicht → Foto, fertiges Modell, Foto-Scan oder eigene Konstruktion.
- **Foto-Scan (16.11., Plan, noch nichts geliefert):** Tom probiert Photogrammetrie selbst: Canon 5D Mark IV + Softboxen, Windows-Laptop Gigabyte G5 KD (RTX 3060 6 GB, 16 GB RAM)
  mit **Meshroom** (gratis). Tipps an ihn: 60–80 Fotos in 2–3 Höhenringen, Blende 8–11, Belichtung/Weißabgleich fest, Objekt unbewegt, Glanz mit Polfilter oder Scan-Spray.
  Er schickt OBJ + Textur als ZIP → `ki_rohling.py` → Bild zeigen → `textur_farben.py` → slicen. **Mit echtem Foto-Scan ungetestet** (Netze sind groß und löchrig: erst
  verkleinern/schließen). Empfohlen: Scan als Maß- und Formvorlage, das Druckteil sauber konstruieren. Ablauf: CLAUDE.md → „Foto-Scans“.
- **Bekannte Lücken:** Stützen kommen vom aktiven Kopf;
  WLAN-Senden, Abgleich iPhone↔iPad, Auftrag ohne Chat offen (Vorschläge in `wissen/workflow.json`).
- **Toms Geschmack:** detailreich, geschwungen, naturnah, breit statt hoch; Farben schwarz/gold/rot/weiß; erst schnelle Vorschau, kurze Antworten. Will Modellqualität „wie Hyper3D“.
- **Nächste Schritte:** 1) Toms Rückmeldung zum Druck der Gitarre rundum (`2026-11-16_gitarre_rundum_c5pro`); die flache `gitarre_rotschwarz.py` ist nicht gesliced und wohl überholt. 2) Erstes Meshroom-ZIP von Tom verarbeiten. 3) Toms Auswahl aus
  den acht Text-zu-Bild-Vorschlägen. 4) Rückmeldung zu den Claude-Links am iPhone/iPad. 5) Vox-Lizenz klären. 6) `FAL_KEY` → erster echter KI-Lauf; erste Meshy-3MF durch `--bemalt`.
  7) Kalibrier-Set drucken → Spiele in `profi.py`/`baukasten.scad`, Herkunft „Gerät“; evtl. Fuzzy-Skin-Testraster als Teil 6. 8) Gitarrenhalter aus `modelle/profi/` slicen, wenn gewünscht.
- **Nachtrag 17.11., 05:40 Uhr:** Nach Toms Fotos (Rückseite, Buchse): Rippen-Ausfräsung jetzt kantig aus vier Ebenen (Bassseite, Schulter bis unterer Bogen, Raute an der Taille; Tiefe an der Taille 0,5 × Korpusdicke, `dR` in `gitarre_rundum.py`), statt der runden Mulde. Klinkenbuchse: Linsenplatte mit spitzen Enden, Schale, Sechskantmutter, **silberne Hülse → Korpus braucht jetzt auch Kopf 4 (silber)**. Korpus 370 neu: 15 h 19 min (grau 62,9 / weinrot 8,0 / schwarz 16,1 / silber 1,3 g); 160 mm neu: 5 h 18 min. Ordnernamen unverändert. Ausfräsung liegt auf Stützen (Unterseite) – Oberfläche dort am Gerät prüfen. Nichts gedruckt.
- **Nachtrag 17.11., 06:40 Uhr:** Buchsenplatte folgt jetzt der Rundung der Zarge und liegt rundum auf (Tom: die Kante im Foto war nur Schatten, Platte minimal erhöht); Korpus 370 und 160 mm neu gesliced (Zeiten praktisch gleich).

---
## Verlauf (älter)

**Stand 10.11.2026 – Stufe 1 (USB) fertig und getestet (Slicen, ohne echten Drucker)**
- OrcaSlicer v2.5.0 CLI + Herstellerprofile Kobra X / Creator 5 Pro laufen headless.
- `werkzeug/druck.py`: mehrere Teile/Farben, Material je Slot, Schicht/Infill/Wände/Stützen/Brim, Bericht.
- Testauftrag `auftraege/2026-11-10_testwuerfel_kobrax` und `_c5pro` für beide Drucker (2 Farben).

- App `index.html` (v1): Aufträge/3D-Vorschau/Download, Neu (Prompt-Baukasten), Drucker, USB.
  Live unter https://tom444555.github.io/druckwerk/ sobald Pages aktiviert ist (Settings → Pages → main / root).

**Offen**
1. Erster echter Druck nach Kauf: Testwürfel von USB drucken, Ergebnis notieren (Startcode/Spülen ok?).
2. Vorschaubild (Thumbnail) fürs Druckerdisplay fehlt headless.
3. Stufe 2: Senden per LAN über Heim-Brücke (Raspberry Pi/PC), siehe CLAUDE.md.
4. Eigene Filamente (Fremdmarken) als Profile ergänzen, sobald bekannt.

## 2026-11-10 – Realistische Hände (werkzeug/hand/)
- `hand_pose.py`: rechte Hand + Unterarm aus dem MakeHuman-Basismodell (CC0, raw.githubusercontent.com/makehumancommunity/makehuman: base.obj, rigs/default.mhskel, default_weights.mhw) per Skelett biegen (mcp/pip/dip, Daumen th1/th1s, Handgelenk gerade), Ausgabe STL + Gelenkpunkte (.json).
- `baue_hand.py`: Hand an „FTZ“ ausrichten (Griff-Spalt messen), Loop-Unterteilung ×3 + Taubin-Glättung, Adern/Sehnen als Verschiebung auf dem Handrücken, Unterarm im Sockel kappen, mit manifold3d von Schrift/Brett/Leiste/Sockel freischneiden.
- Pakete: trimesh manifold3d shapely networkx mapbox_earcut rtree (pip --break-system-packages). Fürs Beispiel siehe Auftrag ftz_hand_real.

## 2026-11-10 – Aufträge löschbar
- App: Knopf „Auftrag löschen“ (Detailansicht) mit Abfrage; GitHub-Zugang (Fine-grained-Token) einmalig, Verwaltung im Tab USB.
- Getestet mit Playwright + gemockter GitHub-API (390×844).
- Gelöscht: ftz_fritz, ftz_fritz_3d, ftz_hand, ftz_hand_real (Modelle in modelle/ bleiben erhalten).

## 2026-11-10 – App wie Looper: Aufträge pro Gerät
- Eigene Liste im Gerät (localStorage), neue Besucher starten leer; Speichern per Link `#hinzu=<ordner>` oder „Aus dem Lager hinzufügen“.
- Löschen nur lokal (kein Token mehr nötig, Token-Code entfernt).
- `druck.py --quelle URL` → Knopf „Original auf MakerWorld/Printables … öffnen“; Tab Neu: Liste „Modelle finden“.
- Getestet mit Playwright (390×844).

## 2026-11-10 – Vorschaubild
- druck.py erzeugt vorschau.png, auftrag.json Feld "vorschau"; App zeigt Bild sofort + Ladeanzeige in %, 3D ersetzt es danach. Bestehende Aufträge nachgerüstet.

## 2026-11-10 – Loopsmiths v2
- Lederhaut: werkzeug/loopsmiths_farben.py baut die Rundbox als 0,3-mm-Netz und prägt Narbung (Worley) ein; Ausschnitte über teil="korpus_aus", Anbauten "korpus_dazu".
- Korbgeflecht-Bespannung (schwarz Fäden + weiße Kissen), Band versenkt, Biese + Nähte auf Spule 4 (gold). Nur Kobra X, c5pro-Auftrag entfernt.
- v3: 8,8 cm breit (B84 T55 H48), 8 Fächer à 28 mm, 5 Regler; Maße für die Lederhaut liest loopsmiths_farben.py per echo aus der .scad.
- App-3D: teile_app (reduzierte STLs) + Bild bleibt, bis das 3D-Bild gezeichnet ist; bei WebGL-Absturz zurück zum Bild.

## 2026-11-11 – Betttemperatur-Fehler behoben + 3MF
- Ursache misslungener Druck: Orca-CLI nahm „Cool Plate“ → PLA-Bett 35 °C statt 60 °C. druck.py setzt jetzt default_bed_type/curr_bed_type aus drucker/*.json („platte“).
- Alle Aufträge neu gesliced (60 °C), zusätzlich 3MF-Projekt (--export-3mf) + App-Knopf.

## 2026-11-11 – Stratocaster (Toms STL)
- werkzeug/gitarre_farben.py: Ein-Körper-STL per Höhen-/Zonen-Schnitt in 4 Farbteile (korpus, weiss, hals, metall), Saiten als 0,5-mm-Stege neu, Maßstab über Ziel-Länge. Original in modelle/quelle/.
- Strat v2: Saiten abgestuft 0,6–0,3 mm (braucht --extra wall_generator=arachne, min_bead_width=70%, min_feature_size=20%, sonst fallen Stege < 0,45 mm weg), Rippenbogen hinten. druck.py: neue Option --extra schluessel=wert.
- Strat v3: Rippenbogen flacher (11,5 mm), Armauflage vorne als Schrägschnitt (Keil).
- Strat v4: Armauflage als tangentialer Kreisbogen (95 mm breit, 19 mm am Rand), Halsrücken als Halbellipse (C-Profil) mit Übergängen.

## 2026-11-11 – Gitarrenständer
- modelle/gitarrenstaender.scad: Hänge-Ständer für die 20-cm-Strat (Gabel 11,2 mm, Gabelhöhe aus sattel_h), einteilig, liegend gedruckt. Passung per Boolean geprüft (Gitarre liegt bei ca. +0,7 mm auf, sonst kollisionsfrei).
- staender_schleife.scad: Zopf-Ständer zweifarbig (schwarz/gold), Farbteile über Wrapper-Dateien *_schwarz/_gold.scad (include + teil=…). abstand=11, damit Halsplatte/Tremolo-Deckel frei bleiben.
- Weitere Ständer-Entwürfe: staender_baum.scad (Lebensbaum, Wurzel-Relief) und staender_note.scad (Sechzehntelnote, Wulst-Module für plastische Formen). Tom fand staender_schleife hässlich.

## 2026-11-11 – Umbau zur Werkstatt, Stufe 1 (Bibliothek, Werkstatt, Export)
- Neu: `werkstatt.js` (wird von index.html bei Bedarf geladen), Tab „Bibliothek“ (5 Tabs), Knopf „In der Werkstatt umbauen“ im Auftrag.
- Getestet mit Playwright 390×844 (Skalieren, Drehen, Spiegeln, Farbe, Export, Sichern, Import STL); exportierte 3MF mit
  OrcaSlicer-CLI gesliced → beide Spulen (T0/T1) genutzt, Netze wasserdicht.
- Fahrplan: 1b Schneiden/Zusammensetzen/Text · 2 Slice-Knopf (GitHub Actions) + Detail-Einstellungen + Schichtvorschau ·
  3 Filamentlager + Druckprotokoll · 4 „Mit Claude bauen“.
- staender_baum v2 (fein, 3 Farben): Äste rekursiv mit Blättern/Locken, Dicke je Generation; Ablauf: OpenSCAD -> STL je Farbe -> werkzeug/lose_teile.py (lose Splitter raus; Blätter nur, wenn sie Gold berühren) -> modelle/staender_baum_*.stl -> druck.py mit arachne-Extras, 0.12. Rendern dauert ca. 4 Min. Vorlagenbilder von Tom nur als Stil genutzt, nicht nachgezeichnet.

## 2026-11-11 – Stufe 2: Slicen aus der App
- `.github/workflows/slicen.yml` + `werkzeug/eingang.py`; auf GitHub echt getestet (Probe-Auftrag, ~1 Min., Push + Pages laufen).
- App: Slice-Blatt in der Werkstatt, Token-Einrichtung, Fortschritt/Warten, automatische Übernahme; `schichten.js` Schichtvorschau.
- Playwright-Test mit gemockter GitHub-API (390×844) ok. Offen: echter Durchlauf mit Toms Token am Handy.
## Lebensbaum-Ständer v3 (11.11.2026, naturnah)
- Toms Rückmeldung zu v2: „zu unrealistisch, Struktur passt nicht, Halter auch als Ast“. v3 = `werkzeug/baum_relief.py` (ersetzt staender_baum.scad):
  Baum wächst nach Regeln (da-Vinci-Regel für Astdicken, unregelmäßige Winkel, Zug nach oben/ins Freie), Äste als halbrunde Wülste
  mit Borkenfurchen, 192 Blätter mit Mittelrippe/Adern, Wurzeln hinten + auf der Fußplatte, Halter = Astgabel (runde Zinken, Maße wie bisher).
- `--saat N` ändert den Wuchs (Standard 5), `--nur-bild x.png` zeigt schnell ein Schattenbild ohne Netze.
- Die STL `modelle/staender_baum_*.stl` sind groß und werden nicht eingecheckt (Skript erzeugt sie in ~10 s); im Auftrag liegen sie.
- Slots: schwarz (Fuß), holz (Baum+Gabel), grün (Blätter), gold (Blume des Lebens). 6 h 09 min, 29/20/7/3 g. Passung per Schnittvolumen geprüft (0 mm³),
  Gitarre hängt ca. 1,5 mm tiefer als bei v2 (runde Zinken). Tom fand den Weg „richtig“ (Vorschau), Druck noch offen.
- **v4 (11.11., 11 Uhr):** Tom: „Verzweigung gut, mehr Richtung Lebensbaum, noch realistischere Strukturen, Farben zum Verstärker (müssen nicht echt sein)“.
  Stamm = 6 Stränge, die sich umeinander winden, unten zu Wurzeln und oben zu Ästen werden; Leitast = 2 gedrehte Stränge bis zur Gabel;
  Borke mehrstufig (Furchen + Platten), knorrige Äste, 460 kleinere V-förmig gefaltete Blätter, Raster 0,125 mm, Saat 17.
  Slots jetzt wie beim Verstärker: schwarz (Fuß), gold (Baum, Datei *_holz.stl), rot (Blätter), weiß (Blume des Lebens, Datei *_gold.stl). 7 h 40 min, 29/21/8/3 g.
  Achtung: Auftragsordner ist 138 MB groß (feine Netze) – bei weiteren Varianten alte Stände nicht zusätzlich aufheben.
- **v4 Farbtausch (11.11., 13:20):** auf Toms Wunsch Baum schwarz (Slot 1, zusammen mit Fuß), Blätter gold (Slot 2), Blume des Lebens rot (Slot 3). 6 h 53 min, 42/8/3 g. Geometrie unverändert.
- **v5 (12.11.2026):** Tom schickte ein Bild (breiter Lebensbaum, leuchtende Adern, Wurzelgeflecht): „baut zu weit nach oben, mehr diese Optik, extrem viele Details“.
  `baum_relief.py` neu: kurzer gedrehter, geschwungener Stamm (z 14–58), Krone als breite Kuppel mit flacher Unterkante (155 mm breit),
  Kurztriebe → 2045 kleine Blätter, feine Zweige (r 0,6–1,1) als goldene „Adern“ über dem Laub (3,4 mm hoch), breite Fußplatte (132 mm)
  mit goldenem Wurzelgeflecht, Blume des Lebens weiß. Dateien: staender_baum_{schwarz,gold,blatt,weiss}.stl, Saat 6.
  Slots: 1 schwarz, 2 gold, 3 rot, 4 weiß. 11 h 55 min, 60/11/14/3 g (resolution=0.06, sonst wird die .gcode > 100 MB und GitHub lehnt sie ab). Passung geprüft (0 mm³). Auftrag jetzt `2026-11-12_staender_baum_kobrax`
  (der Ordner vom 11.11. wurde ersetzt). Eigenentwurf in der Optik des Bildes, kein Nachbau des Motivs.

## 2026-11-14 – Material, Drucker, Workflow in der App
- Neu: `wissen.js` + `wissen/filamente.json`, `zubehoer.json`, `c5pro.json`, `workflow.json`; index.html: Navigation mit 6 Tabs, alte Funktionen `drucker()`/`hilfe()` entfernt,
  Standarddrucker im Tab Neu = c5pro, Knopf „Verbrauch vom Filamentlager abbuchen“ im Auftrag, 3MF-Knopf nennt Flash Studio.
- Quellen der Recherche stehen je Datei unter `quellen` (Flashforge-Seite/Wiki/PDFs, Notebookcheck, drucktipps3d, China-Gadgets, printer-hub, EU-Shop).
- Filament-Sollwerte kommen aus den Profilen `resources/profiles/Flashforge/filament/* @FF C5P.json` (Orca v2.5.0, inherits-Kette aufgelöst).
- Früherer Einstiegsblock (Stand 12.11.) ist im neuen Block oben aufgegangen.

## 2026-11-14 (Nachmittag) – Aufräumen und Ausbau
- Gelöscht: 8 Aufträge (Ständer ×4, Vox-Amp, Stratocaster 2, beide Testwürfel), danach die Kobra-Fassungen von Strat und Verstärker durch c5pro-Fassungen ersetzt.
- `druck.py`: `--duese`, mehr Vorschaufarben (creme, holz …). `drucker/c5pro.json`: `duesen`, Hinweis Kammer aus bei PLA.
- Zwei Helfer (opus) parallel: App (tagebuch.js, geführter Auftrag, Filament-Check) und Werkzeug (Baukasten, Kalibrier, cad.py, bild_relief.py).
- Wissen als Markdown ins Offline-Paket (`offline-paket/werkzeuge/druckwissen_bauen.py`).

## 2026-11-15 – Programm-Durchsicht, Qualitäts-Werkzeuge, KI-Weg
- Fünf Helfer (opus): Recherche Modellqualität · App-Prüfung mit Umsetzung · Profi-CAD · KI-Rohling/Textur/Foto · KI-Erzeugung über Action + App · zwei Video-Auswertungen mit KI-Ablauf.
- Vox-Plektrumhalter für c5pro neu gesliced (Einstellungen aus der Historie von b2f109f^).
- CLAUDE.md um die Abschnitte „Qualität: technische Teile“ und „Qualität: Figuren und freie Formen über KI“ ergänzt.
