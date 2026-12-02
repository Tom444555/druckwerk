# Druckauftrag: loopsmiths_amp

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Loopsmiths_Verstaerker_025.gcode`  
**Druckzeit (geschätzt):** 22h 33m 12s  
**Filament:** 0.00, 21.02, 80.96, 5.01 g (0.00 m, 7.05 m, 27.15 m, 1.68 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | leer | Flashforge PLA Basic @FF C5P |
| 2 | PLA-SILK | silber | Flashforge PLA Silk @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 4 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.25 mm (alle Köpfe)
- Schichthöhe: 0.08 mm (Standard)
- Füllung: 15 %
- Wände: Profil-Standard
- Kopf 1: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Hersteller-Filamentprofil für 0,25-mm-Düse (230 °C, höchstens 2.8 mm³/s).
- Kopf 2: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Kopf 3: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Stützen: aus
- Brim: auto
- Düsentemperatur: 220,215,220,215 °C, Bett: 55,60,55,55 °C

## Teile

- `loopsmiths_amp_schwarz.stl` → Slot 3 (PLA)
- `loopsmiths_amp_rot.stl` → Slot 4 (PLA)
- `loopsmiths_amp_weiss.stl` → Slot 2 (PLA-SILK)
- `loopsmiths_amp_gold.stl` → Slot 2 (PLA-SILK)

Kopfwechsel in der .gcode: 818, benutzte Köpfe: 2, 3, 4
> ⚠ Kopf 1 wird nicht benutzt – Farbe/Slot prüfen.

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.

> ⚠ Unterschiedliche Materialien in einem Druck (PLA, PLA-SILK) – Haftung zwischen den Materialien und Temperaturen prüfen.

## Umgestellt am 02.12.2026
- Auf Toms Köpfe 1 grau · 2 weiß · 3 schwarz · 4 bordeaux (alles PLA, Bordeaux 215 °C) und die neuen Werte (Rückzug 1,0 mm ab 1 mm, kleiner Wischturm, Auflösung 0,012).
- **Kopf 2 = was gerade drin ist (silber Silk oder weiß)**, deshalb Kopf 2 immer mit 215 °C (hier als PLA-Silk silber gerechnet).
- Vorher (vor dem 02.12.2026): 1d 0h 56m 27s / 86.05, 6.66, 11.36, 14.97 g · Köpfe vorher: 1 PLA schwarz, 2 PLA rot, 3 PLA weiß, 4 PLA-SILK gold
