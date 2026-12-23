# App, Bibliothek, Werkstatt, Wissens-Seiten

> Lesen bei: Änderung an index.html/*.js, Fehler in der App, Slicen aus der App, Links aus der App.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## App (index.html, GitHub Pages)
- Live: https://tom444555.github.io/druckwerk/ – liest `drucker/*.json` und `auftraege/index.json`.
- **Seit 18.11.2026 vier Reiter** (Tom fand sieben nicht intuitiv): **Projekte** (`projekte.js`: Startseite, eine Karte je Projekt, „Als Nächstes drucken“, Suche über alles) ·
  **Neu** (eine Frage „Was willst du drucken?“, Wege als Auswahl, Feinheiten eingeklappt) · **Drucker** (Überblick mit „Meine Spulen“, Einrichten, Wartung, Hilfe, Tagebuch) ·
  **Wissen** (`mehr.js`: Material, Von der Idee zum Modell, Bibliothek & Werkstatt, KI-Weg, Videos, Gerät & Daten). Interne Seiten-Kennungen (`material`, `workflow`, `bibliothek`,
  `kiweg`) gibt es weiter; sie gehören zum Reiter Wissen und bekommen den Knopf „‹ Wissen“. `start.js` gibt es nicht mehr. Prompts aus der App beginnen mit `druckwerk:`.
- **Projekt = mehrere Aufträge mit gleicher `gruppe`** in `auftrag.json` (Felder `gruppe`, `gruppe_titel`, `nr` = Druck-Reihenfolge, `titel` = Name des Teils, `datei` = Dateiname
  ohne Endung). Beim Slicen angeben: `--gruppe schecter370 --gruppe-titel "Schecter 370 mm" --nr 4 --titel Korpus --datei Schecter_370_Korpus`. Fehlen die Angaben, übernimmt
  `druck.py` sie vom Vorgänger (gleicher Ordner oder gleicher `--name` im Lager) – beim Neu-Slicen eines Teils bleiben Projekt und Dateiname also erhalten. Aufträge ohne Gruppe
  sind ein Projekt für sich. **Jedes neue mehrteilige Vorhaben bekommt eine Gruppe und sprechende Dateinamen** (Tom will „Schecter Korpus“ statt „gitarre370_korpus_c5pro“).
- Projektseite: Köpfe und Düse einmal oben, Teile in Reihenfolge mit Haken, **„Alles für den USB-Stick laden“** = ZIP ohne Kompression, im Browser gebaut (`projekte.js → zip`):
  Ordner `<Projekt>/` mit `1_<datei>.gcode`, `2_…` und `LIESMICH.txt` (Köpfe, Reihenfolge, Zeiten). Zweiter Knopf: dieselben Teile als 3MF für Flash Studio am Mac.
  Ob der Creator 5 Pro am Bildschirm Unterordner des Sticks anzeigt, ist **am Gerät unbestätigt** – die Nummern vorn sortieren auch ohne Ordner.
- **Seit 24.11.2026:** alte Einträge vom Gerät (`druckwerk_meine`), die es im Lager nicht mehr gibt, zeigt die App nicht mehr (waren Karten ohne Bild); nur ohne Netz gilt die gemerkte Liste. Das Kalibrier-Set gehört jetzt zum Projekt `drehteller` (Nr. 14–18, Titel „Kalibrieren: …“).
- Alles aus dem Lager erscheint von selbst (kein „Speichern“ per Link mehr nötig); „ausblenden“ merkt sich das Gerät in `druckwerk_weg`, zurückholen unter Projekte ganz unten.
  Der Link `#hinzu=<ordner>[,…]` geht weiter und öffnet das Projekt; neu: `#projekt:<gruppe>`. Alte Adressen `#start`/`#auftraege` führen zu `#projekte`.
- Direkte Verbindung App ↔ Drucker: geprüft 18.11.2026, **nicht zuverlässig möglich** (Webseite darf nicht ins Heimnetz, keine offizielle Schnittstelle; Tom will nichts Wackeliges).
  Kabellos nur über Flash Studio Desktop am Mac (3MF), sonst USB.
- **Mac ↔ Flash Studio (seit 18.11.2026):** Am Rechner (nicht iPhone/iPad) zeigt die Projektseite „Direkt in Flash Studio öffnen“ und das Teil den Knopf „In Flash Studio öffnen“:
  Link `orcaslicer://open?file=<Adresse der .3mf auf Pages, URL-kodiert>` (`projekte.js → studioLink`). Das Schema steht in der Info.plist des öffentlichen Flash-Studio-Quelltexts
  (FlashForge/Orca-Flashforge: `orcaslicer`, `orcasliceropen`, `bambustudioopen`); Flash Studio braucht einen Download-Ordner in den Einstellungen. **Auf Toms Mac ungetestet**
  (auch ob die aktuelle Fassung das Schema noch so registriert); Rückweg ZIP/3MF bleibt. Nur Richtung druckwerk → Flash Studio, kein Status zurück.
- **Rückweg Mac → Druckwerk (seit 18.11.2026, `zurueck.js`):** Tom ändert ein Teil selbst in Flash Studio und legt es zurück. (1) Im Teil „Geänderte Fassung hochladen“
  (.gcode und/oder .3mf + Notiz, jeder Browser). (2) In Chrome/Edge am Rechner „Flash-Studio-Ordner verbinden“ (Projektseite): beim Zurückkommen in die App sucht Druckwerk dort
  nach .gcode/.3mf, deren Name mit dem `datei`-Namen eines Teils beginnt, und fragt, ob es sie hochladen soll (Safari kann das nicht). Ablage wie beim Slicen:
  `eingang/<id>/neu.gcode|neu.3mf` + `auftrag.json {art:"zurueck", ordner, notiz}` → Action → `eingang.py → zurueck()` ersetzt die Dateien im Auftrag (Namen bleiben), liest Zeit/Gramm
  aus der .gcode, schreibt `geaendert {datum, notiz, von, gcode, projekt, id, hinweis}` in `auftrag.json` und einen Abschnitt in BERICHT.md. STL/Vorschau bleiben der alte Stand.
  **Vor jedem Neu-Slicen eines Teils `geaendert` in `auftrag.json` ansehen** – `druck.py` warnt dann laut; Toms Änderung (Notiz) in die neuen Einstellungen übernehmen und ihm
  sagen, dass seine Fassung ersetzt wird. Mit echtem Flash Studio, echtem GitHub und am Mac **ungetestet** (nur mit nachgestellter Schnittstelle geprüft).
- Anleitung für Tom zum ganzen Mac-Weg steht in der App: Wissen → Hilfe → „Anleitung: Mac und Flash Studio“ (`zurueck.js → anleitung`); bei Änderungen am Ablauf dort mitziehen. Wissen → Modelle verlinkt Printables.com („STL-Modelle“).
- Jede Ansicht hat eine Adresse (`#projekte`, `#projekt:<gruppe>`, `#auftrag:<ordner>`, `#werkstatt:…`, `#kiweg:<schritt>`); Zurück/Vor funktionieren.
- **Sicherung** (`sicherung.js`): alle `druckwerk_*`-Schlüssel + IndexedDB (eigene Modelle, Tagebuch-Fotos) als eine Datei; `druckwerk_gesichert` = Datum.
- **Offline/PWA**: `manifest.webmanifest`, `symbol-*.png`, `sw.js` (immer zuerst Netz, Zwischenspeicher nur ohne Netz; .gcode/STL nie).
  **Bei jeder Änderung an App-Dateien `CACHE` in `sw.js` hochzählen** (Stand `druckwerk-v37`) und neue Dateien dort eintragen.
- „Aus dem Lager hinzufügen“ heißt in der App jetzt „Weitere Aufträge von Claude“. Überall „Kopf 1–4“, nie „Spule“; Werkstatt-Slicen sendet `c5pro`.
- Aufträge sind wie die Ideen im Looper **pro Gerät gespeichert** (localStorage `druckwerk_meine`): neue Besucher
  sehen eine leere Liste. Tom speichert einen Auftrag über den Link `https://tom444555.github.io/druckwerk/#hinzu=<ordner>`
  (mehrere mit Komma) oder über „Aus dem Lager hinzufügen“. „Auftrag löschen“ entfernt ihn nur aus seiner Liste.
  Dateien endgültig aus dem Repo löschen (nur auf Wunsch): `git rm -r auftraege/<ordner>` + `druck.index_neu(Path('auftraege'))`.
- **Modell-Quellen (geprüft 15.11.2026, Liste in `wissen/workflow.json` → „Modelle finden …“):** Von der Cloud-Sitzung aus NICHT abrufbar (weder Shell noch WebFetch):
  Printables, Thingiverse, MakerWorld, Cults3D, MyMiniFactory, GrabCAD, Yeggi, TraceParts → Tom lädt am iPad und hängt STL/3MF/STEP an (Link nur für `--quelle`).
  Direkt nutzbar: GitHub per `git clone` (BOSL2, NopSCADlib, gridfinity-rebuilt-openscad), Hugging Face (Objaverse), Poly-Haven-API (CC0), Thangs-Suche
  (`/api/search/v5/search-by-text?searchTerm=…`, nur suchen), Sketchfab-Suche (`api.sketchfab.com/v3/search?downloadable=true`, Download braucht Toms Token), NIH 3D.
- **Privates Modell-Lager `Tom444555/druckwerk-modelle` (seit 18.11.2026):** fremde Modelle mit unbekannter/unfreier Lizenz (gekauft, GrabCAD, Shops) kommen dorthin
  (Ordner je Projekt, `projekt.json`, `katalog.py` → `index.json` + Vorschau; Regeln in dessen CLAUDE.md). Slicen mit den Werkzeugen hier, Auftragsordner aber **dort**
  unter `<projekt>/auftraege/` ablegen, nie hier. Die App zeigt es in der Bibliothek unter „Private Modelle“ (`privat.js`: GitHub-API mit Toms Schlüssel `druckwerk_token`,
  der Zugriff auf beide Lager braucht; Knopf „Werkstatt“ lädt ein Teil bis 30 MB in „Meine Modelle“, „Mit Claude drucken“ öffnet Claude). Mit nachgestellter API geprüft, am iPad offen.
- **Lizenz fremder Modelle:** Das Repo ist öffentlich. Modelle mit „Standard Digital File License“, ND-Lizenz oder Kaufmodelle NICHT einchecken (weder STL noch .gcode/3MF):
  slicen, .gcode nur per SendUserFile schicken, Auftragsordner nicht committen. CC0/CC-BY/CC-BY-SA dürfen ins Repo, Urheber + Lizenz in BERICHT.md nennen.
- **Links aus der App zu Claude** (seit 15.11.2026): `https://claude.ai/code/new?repo=Tom444555%2Fdruckwerk&q=<Text>` – die Claude-App am iPhone/iPad reagiert laut
  Hilfeseite nur auf `claude.ai/code…` (neue Sitzung mit Lager, Text vorausgefüllt); `claude.ai/new?q=` tat dort nichts. Beim Antippen wird der Text zusätzlich kopiert
  (Sammel-Handler in index.html). Neue Claude-Links immer in dieser Form bauen; Preissuche ohne `repo`. Am echten Gerät von Tom noch zu bestätigen.
- Original-Modell verlinken: `--quelle <URL>` (MakerWorld, Printables …) → Knopf „Original auf … öffnen“ im Auftrag.
- Nach Änderung an index.html: lokal mit Playwright (390×844) prüfen, dann pushen.
- **Leere Seite / „Konnte nicht geladen werden“ bei Tom (18.12.2026):** lag nicht an der App (in WebKit 26.6 einwandfrei), sondern sehr wahrscheinlich an Toms **VPN** bzw. altem Zwischenspeicher – nach ⌥⌘R/VPN aus ging es am Mac wieder. Seitdem **Notbremse** in index.html: bleibt `#app` 8 s leer, Kasten mit Fehlermeldung + „Neu starten (ohne Zwischenspeicher)“ (meldet SW ab, leert Caches, Daten bleiben). Bei solchen Meldungen zuerst VPN und ⌥⌘R erfragen.

## Bibliothek & Werkstatt (werkstatt.js, seit 11.11.2026)
- Tab **Bibliothek**: alle Modelle aus `auftraege/index.json` (je Name einmal) + „Meine Modelle“ (IndexedDB `druckwerk/modelle`
  auf dem Gerät; Import STL/3MF/OBJ). Tippen öffnet die **Werkstatt** (`werkstatt:l:<ordner>` bzw. `werkstatt:e:<id>`).
- Werkstatt: skalieren (% oder mm, proportional/frei), drehen (X/Y/Z ±15/±90°), auf angetippte Fläche legen, spiegeln,
  4 Spulenfarben, Teil → Spule, Teile aus-/entfernen, Rückgängig. Alle Änderungen werden direkt in die Geometrie gerechnet
  und das Modell danach mittig auf die Platte gesetzt.
- Export: 3MF (Teile als eine Baugruppe, Spule je Teil in `Metadata/model_settings.config` – in OrcaSlicer 2.5 getestet,
  slict mehrfarbig), STL gesamt, STL einzeln (ZIP), OBJ+MTL (ZIP), GLB.
- **Auftrag aus der Werkstatt** („An Claude zum Slicen schicken“): Prompt nennt Lager-Ordner, Änderungsliste und eine
  3×4-Matrix (Zeilen mit ` | ` getrennt). Diese Matrix mit trimesh auf **alle** Original-STL des Ordners anwenden
  (`mesh.apply_transform`, 4. Zeile 0 0 0 1; bei negativer Determinante dreht trimesh die Flächen selbst), dann normal slicen.
  Bei eigenen Modellen hängt Tom die exportierte 3MF an.
- **Slicen aus der App (Stufe 2, seit 11.11.2026):** Werkstatt → „Slicen“ → Einstellungen (Voreinstellung, Schicht, Wände,
  Füllung/Muster, Deck-/Bodenschichten, Stützen, Brim, Oberfläche glatt/rau (`rau`), Naht, Bügeln, Material je Spule) → App legt per GitHub-API
  `eingang/<id>/auftrag.json` ab (Lager-Modelle: nur Pfade + Matrix; eigene: STL-Teile dazu). Workflow
  `.github/workflows/slicen.yml` startet `werkzeug/eingang.py` → `druck.py` → Ergebnis in `auftraege/`, Rückmeldung in
  `status/<id>.json`, App übernimmt den Auftrag automatisch (~1–3 Min.). Token (Fine-grained, Contents RW) liegt nur
  im Gerät (localStorage `druckwerk_token`). Erlaubte Extra-Schlüssel stehen in `EXTRA_OK` (eingang.py) – dort erweitern.
- **Seit 24.11.2026 im Slicen-Blatt der Werkstatt:** „Düse“ (0,4 Serie / 0,25 fein → Schichten 0,08–0,14, schaltet „Maximale Details“ ein), Haken „Maximale Details“ (`detail` → `druck.py --detail`,
  ersetzt „Schön“) und unter Stützen „Kontaktschicht aus anderem Material“ (Kopf 1–4; liegt dort kein Teil, erscheint der Kopf als „nur Stützen“ bei „Material je Kopf“).
  Auftrag: `duese`, `detail`, `stuetz_kopf`, `stuetz_material` → `eingang.py` → `--duese`, `--detail`, `--stuetz-kopf`, neu **`--stuetz-material <MAT>`** (belegt einen sonst leeren Kopf; PVA/BVOH/HIPS → auch `--stuetz-koerper`).
  Probe über `eingang.py` (Brücken-Teil, 0,25/0,08, PETG-Kontakt Kopf 2): in der .gcode Düse 0,25, Arachne, `support_interface_filament = 2`, PLA 225 / PETG 235, Bett 65. Mit echter Action und am Gerät ungetestet.
- Schichtvorschau: `schichten.js` (Knopf „Schichten ansehen“ im Auftrag) liest die .gcode und zeichnet jede Schicht.
- **Bemalte 3MF in der Werkstatt (seit 15.11.2026):** Beim Import erkennt die App `paint_color` und hebt das Original auf (`bemalt: {daten, matrix}` am eigenen Modell,
  höchstens 25 MB). Slicen schickt `eingang/<id>/bemalt.3mf` + `bemalt`/`matrix`/`materialien` in `auftrag.json`; `eingang.py` ruft `druck.py --bemalt … --matrix …`.
  Die 3D-Ansicht zeigt die Bemalung nicht; Teile entfernen wirkt bei bemalten Modellen nicht.
- Noch offen: 1b schneiden/zusammensetzen/Text · Senden per WLAN · Abgleich iPhone↔iPad über das Repo · Auftrag ohne Chat. Erledigt: Filamentlager mit Check und Kosten, Druck-Tagebuch, geführter Auftrag (14.11.), Start/Sicherung/Offline/KI-Weg (15.11.).

## Wissen: Material, Drucker, Workflow (wissen.js + wissen/*.json, seit 14.11.2026)
- **Inhalte stehen in `wissen/*.json`, nicht im Code.** Neue Erkenntnisse (Toms Druckergebnisse, neue Preise, Firmware) dort eintragen und
  `stand` + `quellen` mitziehen. `herkunft` je Wert: „Profil“ (Hersteller-Profil Orca 2.5), „Wiki“ (Flashforge), „Richtwert“. Nichts erfinden –
  was am echten Gerät bestätigt ist, im Text auch so nennen.
  - `filamente.json` – Materialkarten (Düse/Bett/Kammer/Lüfter/Trocknen/Durchfluss, Wofür, Achtung), Finder-Schlagworte `eignung`,
    Mischregeln, Grundausstattung. Feld `druckwerk` = Schlüssel aus `drucker/c5pro.json` (leer = Profil fehlt noch).
    Dazu `vergleich` (Segment „Vergleich“: 15 Materialien, Hitze in °C und Punkte 1–5 für Festigkeit, Steifigkeit, Zähigkeit, Weichheit, Wetter, Einfachheit –
    alles Richtwerte, nach Toms Drucken nachschärfen), `stabil` (Kurzantwort „Was ist am stabilsten?“) und `shops` (Filamentor, Flashforge).
  - `zubehoer.json` – Gruppen mit Teilen (`prio` Muss/Sinnvoll/Später, Preis, Shop-Link).
  - `c5pro.json` – Steckbrief, Stärken/Grenzen, Programme, Einrichtungs-Liste, Vor-dem-Druck, Wartung (`tage` = Erinnerungs-Abstand),
    Probleme+Lösungen (durchsuchbar), Firmware-Verlauf, USB-Schritte.
  - `workflow.json` – fünf Wege Idee → Modell (mit `vorlage` für den Tab Neu), Werkzeugliste, Ausbau-Vorschläge (`status` pflegen!).
- Tab **Material**: Filamente (Finder + Karten), Vergleich (sortierbare Rangliste), **Mein Lager** (Spulen im Gerät, `druckwerk_spulen`; Kopf-Zuordnung), Zubehör (Haken `druckwerk_habe`).
  Im Auftrag: „Verbrauch vom Filamentlager abbuchen“ (`wissen.abbuchen`, merkt sich `druckwerk_gebucht`).
  Im Filament-Blatt öffnet „Günstigsten Preis suchen“ Claude mit `filament-preise: <Material> …` (Skill `filament-preise`, sucht Preise nur auf Abruf; keine Preise im Lager speichern).
- Tab **Drucker**: Überblick, Einrichten (`druckwerk_c5_ein`), Wartung (`druckwerk_c5_wartung`), Hilfe, Tagebuch (`druckwerk_tagebuch`, Fotos in IndexedDB `druckwerk_fotos`). Die frühere USB-Seite steht jetzt hier.
- **„Von der Idee zum Modell“** (Reiter Workflow; auch über Neu und Start erreichbar): Weg (Knopf „Auftrag so beginnen“ öffnet den geführten Auftrag), Werkzeuge, Vorschläge (Auswahl `druckwerk_wunsch` → Prompt).
  Kommt ein Prompt „Bitte diese Vorschläge aus der App umsetzen“, sind die Titel aus `workflow.json → vorschlaege` gemeint.
- Prüfskript-Muster: Playwright 390×844, alle vier Reiter und Unterseiten durchklicken, ZIP eines Projekts laden und prüfen, `scrollWidth` muss 390 bleiben.
