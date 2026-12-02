# Druckauftrag: stratocaster240

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Stratocaster_240_komplett.gcode`  
**Druckzeit (geschätzt):** 6h 48m 4s  
**Filament:** 11.60, 25.43, 0.09 g (3.89 m, 8.53 m, 0.03 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | grau | Flashforge PLA Basic @FF C5P |
| 2 | PLA | weiss | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.25 mm (alle Köpfe)
- Schichthöhe: 0.08 mm (Standard)
- Füllung: 15 %
- Wände: Profil-Standard
- Kopf 1: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Kopf 3: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Stützen: aus
- Brim: auto
- Düsentemperatur: 220,215,220 °C, Bett: 55,55,55 °C

## Teile

- `strat_korpus.stl` → Slot 2 (PLA)
- `strat_weiss.stl` → Slot 2 (PLA)
- `strat_hals.stl` → Slot 1 (PLA)
- `strat_metall.stl` → Slot 1 (PLA)
- `strat_schwarz.stl` → Slot 3 (PLA)
- `strat_wirbel_platte.stl` → Slot 1 (PLA)
- `strat_regler_platte.stl` → Slot 2 (PLA)

Kopfwechsel in der .gcode: 204, benutzte Köpfe: 1, 2, 3

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.

## Umgestellt am 02.12.2026
- Auf Toms Köpfe 1 grau · 2 weiß · 3 schwarz · 4 bordeaux (alles PLA, Bordeaux 215 °C) und die neuen Werte (Rückzug 1,0 mm ab 1 mm, kleiner Wischturm, Auflösung 0,012).
- **Kopf 2 = was gerade drin ist (silber Silk oder weiß)**, deshalb Kopf 2 immer mit 215 °C.
- Vorher (vor dem 02.12.2026): 9h 53m 32s / 27.73, 9.17, 10.92, 8.30 g · Köpfe vorher: 1 PLA creme, 2 PLA weiß, 3 PLA holz, 4 PLA silber
