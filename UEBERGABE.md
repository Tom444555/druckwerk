# Übergabe druckwerk – Stand 25.12.2026

Nur der aktuelle Stand. Älteres: `UEBERGABE_VERLAUF.md` (mit grep suchen). Köpfe und Regeln: `CLAUDE.md`.

## Umbau am 23.12.2026 (Toms Wunsch: Druckwerk auf Opus 5.6 abstimmen, vor allem die 3D-Modelle)
- `CLAUDE.md` von 100 KB auf unter 8 KB gekürzt, Einzelheiten im Wortlaut nach `anleitung/` verschoben (nichts gelöscht).
- Neu: `werkzeug/form.py` (Modell-Baukasten aus dem Ligier), `blick.py` (ein Kontaktbogen, Foto daneben), `gcode_pruefen.py` (Druckdatei prüfen + Bahnenbild), `ablegen.sh` (sicher hochladen), `anleitung/modellbau.md`.
- `pruefen.py`: `--duese 0.25`, Schichtprüfung „beginnt in der Luft“, keine Falschmeldungen mehr an Farbeinlagen.

## Wartet auf Tom
- **Wackeldackel fürs Armaturenbrett im echten Ligier JS50** (25.12.): gültig ist `modelle/wackeldackel_klassik.py` = klassischer samtbrauner Wackeldackel **nach Toms eigenem Foto** (Oldtimer-Hutablage; eigene Modellierung im Stil). schlanke Fassung (Tom: „süß, aber unheimlich fett“), Vorderbeine und Brust frei ausgeformt (Tom: „vorne anpassen mit Stützstrukturen“ → Körper unter der Brust **mit Stützen** drucken), Matte 107 x 61 mm, 6 Teile (Körper, Kopf, Halsstück, Halsring, Hebel, Matte), 1 Mutter M16, Stahlstift 3 x 22. Von Tom abgelehnt: liegend/schwarz, Rauhaar, roter Langhaar. Nicht löschen: `wackeldackel.py` und `wackeldackel_sitz.py` liefern Hilfsfunktionen. Nur gerechnet und in 3D Builds simuliert (https://claude.ai/artifact/Ero4D9PeALfVGWXLTEyDVz), **nicht gesliced**. Braucht **braunes Filament**; Halsring in beliebiger Farbe (Gold hat er nicht). Kopf und Körper mit `--figur`. Bau: `python3 modelle/wackeldackel_klassik.py --ziel /tmp/wk --h 0.2`. Offen: Toms Urteil, Material (Hitze → ASA), Größe, Düse.
- **Zentrier-Schraubstock mit Drehtisch** (24.12., Projekt `zentrier_schraubstock`, eigener Entwurf, `modelle/zentrier_schraubstock.py`, Zusammenbau im Kopf des Skripts): in der Nacht verstärkt, weil der Belastungstest in 3D Builds die Schiene (44 mm, liegend, 25 %) bei 200 N durchfallen ließ (Faktor 0,2) → jetzt 50 mm breit, stehend, 100 %, Faktor 2,24; Backen 100 %, Faktor 2,48. Sechs Dateien, 0,25/0,12, nur gerechnet; zuerst Nr. 1 Passprobe. Klemmt oder wackelt es: `S` (Schiene) und `c=.18` (Gewinde) ändern. 3D Builds: Schraubstock https://claude.ai/artifact/8M8B8ogz9t73V1cf2oMx1C · Ligier https://claude.ai/artifact/S3FurSvC9uNuyNXgk72Gza
- **Ligier JS50 neu** (`2026-12-23_ligier_js50_neu_025_c5pro`, Projekt `ligier`, 7 h 02, ~31 g, 25.12. nach Toms Foto Frontscheibe unten ohne Zacken neu gerechnet, Köpfe 1 grau · 2 weiß · 3 schwarz · 4 bordeaux): nur gerechnet. Vorlage ist Toms Foto (Vorgänger-Facelift, nicht das neue JS50 II). Heck nach Netzbildern, Toms Heckfoto fehlt. Die beiden alten 0,25er-Fassungen (Nr. 1 und Lilly Nr. 2) am 24.12. auf Toms Ja gelöscht.
- **Ligier mit Lilly auf dem neuen Modell:** Toms Ja dazu fehlt noch. Bau: `python3 modelle/ligier_js50.py --ziel /tmp/lilly --h 0.1 --name LILLY` (Schrift auf dem Kennzeichen noch nie angesehen → erst `blick.py`), dann slicen mit `--wie auftraege/2026-12-23_ligier_js50_neu_025_c5pro`.
- Ältester Ligier-Anhänger für die 0,4er-Düse (`2026-12-13_ligier_anhaenger_c5pro`, Projekt `anhaenger`) liegt noch da; dazu gehört `modelle/ligier_anhaenger.py`. `modelle/ligier_real.py` ist seit dem 24.12. ohne Auftrag. Nur auf Toms Ja löschen.
- **Lilly + Kerstin Doppeldruck** liegt nur vorübergehend im öffentlichen Lager (`auftraege/*lilly_kerstin_025*`): sobald Tom geladen hat, wieder entfernen.
- **MS Bullshit ×12** (`2026-12-21_ms_bullshit12_025_c5pro`): nach abgelösten Teilen mit Rand 2,5 mm, erster Schicht 20 mm/s, Bett 60, Düse +5 neu gerechnet – Druckergebnis offen.
- **Verstärker 40 mm** (`2026-12-20_loopsmiths_amp40_025_c5pro`, 12 h 13): Schrift und Schild jetzt bündig – Druckergebnis der letzten Fassung offen.
- Ältere offene Drucke: Sandra Marmor · Namensanhänger Platte 1+2 · Lichtschalter · Drachen-Halter 0,4 (0,4er-Düse nötig).

## Einstieg im neuen Chat
Skill `druckwerk` laden → `CLAUDE.md` → diese Datei → für ein Modell `anleitung/modellbau.md`. Zuerst nach Düse und Spulen fragen, falls der Stand in `CLAUDE.md` älter als ein paar Tage ist. Neuer Modellweg (`form.py`, `blick.py`, `gcode_pruefen.py`) ist mit Testteil und Ligier durchgerechnet, davon ist noch nichts gedruckt: Toms erster Druck daraus ist die wichtigste Rückmeldung.

## Zuletzt am Gerät bestätigt
- Druckwerk-Brücke am Mac (LAN-Modus an, Firmware 2.0.0), Kamera, Zeitraffer, Strommessung · USB mit unserer .gcode samt Vorschaubild · `--figur` · Rückzug 1,0 mm · LED-Sichtseite und Stoßkappe.
- Fehlgeschlagen und daraus gelernt: erhabene Schrift/Schild an stehenden Flächen (20./21.12.), dünner Anhänger stehend (19.12.), kleine Teile ohne Rand (21.12.).
