# Köpfe, Anpassen ohne Chat, Lager-Ordnung

> Lesen bei: „An meine Köpfe anpassen“, --wie, Karteikarten. Die GÜLTIGE Kopf-Belegung steht nur in CLAUDE.md.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## Meine Köpfe und Lager-Ordnung (seit 23.11.2026)
- **Toms Köpfe, Stand 02.12.2026 (von ihm genannt): Kopf 1 grau · Kopf 2 silber (Silk-PLA Professional Lab, Etikett 190–220 °C → `--temp 2=215`; vorher weiß) · Kopf 3 schwarz · Kopf 4 bordeaux (`--temp 4=215`) – sonst PLA, alle mit 0,25-mm-Düse.** **Seit 04.12.2026 (Tom): alle Köpfe mit 0,4-mm-Düse** (für die LED-Leiste: 1 weiß · 2 transparent · 3 schwarz · 4 bordeaux) – 0,25er-Aufträge passen bis zum Rücktausch nicht; vor dem nächsten Auftrag nach Düse und Spulen fragen. (Bordeaux nach Kopf 4 verlegt, weil Kopf 2 teilweise verstopft war; Kopf 2 gereinigt, mit Weiß noch ungeprüft.) Neue Aufträge ohne andere Ansage so belegen
  (Schwarz ist PLA, nicht mehr PETG). Die Belegung ändert sich mit jedem Spulenwechsel – bei mehrfarbigen Aufträgen kurz fragen, wenn der Stand älter als ein paar Tage ist, und hier nachtragen.
  In die App kommt sie über einen Link, den Tom antippt: `https://tom444555.github.io/druckwerk/#koepfe=1:PLA:grau,2:PLA:weiss,3:PLA:schwarz,4:PLA:bordeaux` (fragt nach, schreibt „Mein Lager“ auf dem Gerät; `index.html → kpMerk`).
- **Meine Köpfe = eine Wahrheit:** Spulen mit Kopf-Zuordnung aus Wissen → Material → Mein Lager (`druckwerk_spulen`; Kopf-Zeile antippen → Spule wählen, `wissen.js → kopfBlatt`).
  `koepfe.js`: Ampel im Teil (`#kAmpel`) und im Projekt (`#pAmpel`) – passt / anderes Material / andere Farbe / Kopf leer; Blatt „Köpfe für diesen Druck“ (je Druckfarbe Kopf + Material wählbar,
  Vorschlag: Farbe dorthin, wo sie bei Tom sitzt; zwei Farben auf einem Kopf gesperrt; Misch-Hinweise PLA+PETG, TPU, ABS/ASA). Werkstatt → Slicen belegt „Material je Kopf“ daraus vor.
- **„An meine Köpfe anpassen“ ohne Chat:** App legt `eingang/<id>/auftrag.json {art:"anpassen", ordner, koepfe:[{von, kopf, material, farbe}]}` bzw. `{liste:[…]}` fürs ganze Projekt ab
  (`werkstatt.js → auftragSenden`) → `eingang.py → anpassen()` → **`druck.py --wie <ordner>`**: übernimmt ALLE Prozess-Einstellungen aus `Metadata/project_settings.config` der Projekt-3MF
  (Zusätze, `--schoen`, Detailwerte), nur Material/Kopf/Farbe neu; Ordner und Dateinamen bleiben, `angepasst {datum, id, koepfe, vorher}` in auftrag.json, Abschnitt im BERICHT.md.
  Gegenprobe 23.11.: sechs Aufträge unverändert neu gerechnet → Zeit und Gramm identisch; Schecter 160 mit Kopftausch + PETG läuft. Nicht anpassbar: bemalte Modelle, gemischte Düsen, private Aufträge (→ Chat).
  Farbe ändert das Anpassen nicht (nur Hinweis „Spule wechseln“). Neu gerechnete Dateien lädt die App mit `?v=<id>` (kein alter Stand aus dem Zwischenspeicher). **Mit echtem GitHub/Action ungetestet** (nachgestellt geprüft).
- **`druck.py`: PLA + PETG gemischt → Bett automatisch 65 °C** (ohne `--bett`); `"zusammen"` steht jetzt in auftrag.json. Auch hier im Chat gilt: Material tauschen = `--wie <ordner>` nehmen statt den Aufruf zu rekonstruieren. Seit 23.11.: `--wie` übernimmt auch Düse (`duese_mm`) und Schicht aus `auftrag.json`; `--extra` überschreibt danach (Reihenfolge: Profil → `--wie` → `--extra`).
- **Lager-Ordnung:** Karteikarte je Projekt in **`lager/karten.json`** (Schlüssel = `gruppe`, sonst `name`): `bereich` (musik | foto | werkstatt | deko | drucker | sonstiges), `stand` (idee | gerechnet | gedruckt | bewaehrt),
  `herkunft`, `schlagworte`, `archiv`, `modell` (Pfade der Quell-Skripte). **Bei jedem neuen Projekt `--bereich … --schlagworte "a,b"` beim Slicen angeben** (legt die Karte an) und `modell` von Hand ergänzen.
  `python3 werkzeug/katalog.py [--privat ../druckwerk-modelle]` → **`lager/KATALOG.md`** (Übersicht Bereich → Projekt → Teile → Modell-Quellen; meldet Projekte ohne Karte) – zuerst dort nachsehen, statt Ordner zu durchsuchen.
- App (`ordnung.js`): Projekte und Bibliothek haben Bereichs-Knöpfe (ein Filter für beide), Suche findet Schlagworte, Archiv ist ausgeblendet („Archiv zeigen“), Projekt → „Einordnen“ ändert die Karte
  (sofort auf dem Gerät `druckwerk_karten`, mit GitHub-Zugang auch zurück in `lager/karten.json`; neuere Änderung gewinnt über `t`). Private Modelle: `bereich`/`schlagworte` in `projekt.json`,
  `katalog.py` dort listet jetzt auch `auftraege` → in der App „Fertige Druckdateien“ mit Laden-Knopf (über die GitHub-API, bleibt privat). Dateien wurden nicht verschoben.
