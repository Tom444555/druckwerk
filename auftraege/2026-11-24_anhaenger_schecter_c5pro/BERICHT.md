# Druckauftrag: anhaenger_schecter

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Anhaenger_Schecter_50.gcode`  
**Druckzeit (geschätzt):** 49m 4s  
**Filament:** 1.50, 0.27, 0.65, 0.41 g (0.50 m, 0.09 m, 0.22 m, 0.14 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | grau | Flashforge PLA Basic @FF C5P |
| 2 | PLA | weiss | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 4 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.25 mm (alle Köpfe)
- Schichthöhe: 0.08 mm (Standard)
- Füllung: 15 %
- Wände: Profil-Standard
- Kopf 1: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 3: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Stützen: aus
- Brim: auto
- Düsentemperatur: 220,220,220,215 °C, Bett: 55,55,55,55 °C

## Teile

- `sch50_grau.stl` → Slot 1 (PLA)
- `sch50_rot.stl` → Slot 4 (PLA)
- `sch50_schwarz.stl` → Slot 3 (PLA)
- `sch50_weiss.stl` → Slot 2 (PLA)

Kopfwechsel in der .gcode: 68, benutzte Köpfe: 1, 2, 3, 4

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.

## Umgestellt am 02.12.2026
- Auf Toms Köpfe 1 grau · 2 weiß · 3 schwarz · 4 bordeaux (alles PLA, Bordeaux 215 °C) und die neuen Werte (Rückzug 1,0 mm ab 1 mm, kleiner Wischturm, Auflösung 0,012).
- Vorher: 45m 36s / 1.47, 0.48, 0.67, 0.19 g · Köpfe vorher: 1 PLA leer, 2 PLA leer, 3 PLA leer, 4 PLA leer
