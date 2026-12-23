# Übergabe druckwerk – Stand 23.12.2026

Nur der aktuelle Stand. Älteres: `UEBERGABE_VERLAUF.md` (mit grep suchen). Köpfe und Regeln: `CLAUDE.md`.

## Umbau am 23.12.2026 (Toms Wunsch: Druckwerk auf Opus 5.6 abstimmen, vor allem die 3D-Modelle)
- `CLAUDE.md` von 100 KB auf unter 8 KB gekürzt, Einzelheiten im Wortlaut nach `anleitung/` verschoben (nichts gelöscht).
- Neu: `werkzeug/form.py` (Modell-Baukasten aus dem Ligier), `blick.py` (ein Kontaktbogen, Foto daneben), `gcode_pruefen.py` (Druckdatei prüfen + Bahnenbild), `ablegen.sh` (sicher hochladen), `anleitung/modellbau.md`.
- `pruefen.py`: `--duese 0.25`, Schichtprüfung „beginnt in der Luft“, keine Falschmeldungen mehr an Farbeinlagen.

## Wartet auf Tom
- **Ligier JS50 neu** (`2026-12-23_ligier_js50_neu_025_c5pro`, Projekt `ligier` Nr. 3, 6 h 52, ~30 g): nur gerechnet. Heck nach Netzbildern, Toms Heckfoto fehlt. Frage offen: alte Nr. 1 und 2 löschen und Lilly auf dem neuen Modell (`--name LILLY`, noch ungeprüft)?
- **Lilly + Kerstin Doppeldruck** liegt nur vorübergehend im öffentlichen Lager (`auftraege/*lilly_kerstin_025*`): sobald Tom geladen hat, wieder entfernen.
- **MS Bullshit ×12** (`2026-12-21_ms_bullshit12_025_c5pro`): nach abgelösten Teilen mit Rand 2,5 mm, erster Schicht 20 mm/s, Bett 60, Düse +5 neu gerechnet – Druckergebnis offen.
- **Verstärker 40 mm** (`2026-12-20_loopsmiths_amp40_025_c5pro`, 12 h 13): Schrift und Schild jetzt bündig – Druckergebnis der letzten Fassung offen.
- Ältere offene Drucke: Sandra Marmor · Namensanhänger Platte 1+2 · Lichtschalter · Drachen-Halter 0,4 (0,4er-Düse nötig).

## Zuletzt am Gerät bestätigt
- Druckwerk-Brücke am Mac (LAN-Modus an, Firmware 2.0.0), Kamera, Zeitraffer, Strommessung · USB mit unserer .gcode samt Vorschaubild · `--figur` · Rückzug 1,0 mm · LED-Sichtseite und Stoßkappe.
- Fehlgeschlagen und daraus gelernt: erhabene Schrift/Schild an stehenden Flächen (20./21.12.), dünner Anhänger stehend (19.12.), kleine Teile ohne Rand (21.12.).
