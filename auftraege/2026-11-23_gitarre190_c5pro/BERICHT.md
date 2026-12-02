# Druckauftrag: gitarre190

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Schecter_190_komplett.gcode`  
**Druckzeit (geschätzt):** 6h 29m 58s  
**Filament:** 15.03, 0.81, 7.38, 3.18 g (5.04 m, 0.27 m, 2.47 m, 1.07 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | grau | Flashforge PLA Basic @FF C5P |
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

- `gitarre190_grau.stl` → Slot 1 (PLA)
- `gitarre190_rot.stl` → Slot 4 (PLA)
- `gitarre190_schwarz.stl` → Slot 3 (PLA)
- `gitarre190_weiss.stl` → Slot 2 (PLA-SILK)
- `gitarre190_wirbel_platte.stl` → Slot 3 (PLA)

Kopfwechsel in der .gcode: 237, benutzte Köpfe: 1, 2, 3, 4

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
- Vorher (vor dem 02.12.2026): 6h 12m 2s / 15.05, 3.27, 7.35, 0.68 g · Köpfe vorher: 1 PLA grau, 2 PLA weinrot, 3 PLA schwarz, 4 PLA silber
