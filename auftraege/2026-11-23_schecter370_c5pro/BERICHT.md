# Druckauftrag: schecter370

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Schecter_370_komplett.gcode`  
**Druckzeit (geschätzt):** 21h 55m 6s  
**Filament:** 76.82, 1.76, 25.68, 14.64 g (25.75 m, 0.59 m, 8.61 m, 4.91 m)  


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

- `schecter370_korpus_grau.stl` → Slot 1 (PLA)
- `schecter370_korpus_weiss.stl` → Slot 2 (PLA-SILK)
- `schecter370_korpus_schwarz.stl` → Slot 3 (PLA)
- `schecter370_korpus_rot.stl` → Slot 4 (PLA)
- `schecter370_hals_grau.stl` → Slot 1 (PLA)
- `schecter370_hals_weiss.stl` → Slot 2 (PLA-SILK)
- `schecter370_hals_schwarz.stl` → Slot 3 (PLA)
- `schecter370_hals_rot.stl` → Slot 4 (PLA)
- `schecter370_wirbel.stl` → Slot 3 (PLA)
- `schecter370_klappe.stl` → Slot 3 (PLA)

Kopfwechsel in der .gcode: 522, benutzte Köpfe: 1, 2, 3, 4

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
- Vorher (vor dem 02.12.2026): 21h 29m 54s / 76.99, 14.19, 25.69, 2.02 g · Köpfe vorher: 1 PLA grau, 2 PLA weinrot, 3 PLA schwarz, 4 PLA silber
- Neu gebaut 02.12.2026 mit runder Kante (`gitarre_rundum.py --kante 3`, Rot läuft in die Rundung, Schwarz als Band an der Seite, unten gleiche Rundung). Bau: `--laenge 370 --teilen 1 --wolken 4 --wirbel 1 --klappe 1 --kante 3`, Teile wie bisher auf einer Platte (gleiche Verschiebung je Gruppe), Schnittvolumen Korpus/Hals/Wirbel/Klappe 0.
