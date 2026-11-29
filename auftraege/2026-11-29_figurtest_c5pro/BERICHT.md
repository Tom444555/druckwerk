# Druckauftrag: figurtest

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Figur_Test.gcode`  
**Druckzeit (geschätzt):** 58m 25s  
**Filament:** 1.96, 1.15, 1.75 g (0.66 m, 0.39 m, 0.59 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | grau | Flashforge PLA Basic @FF C5P |
| 2 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.25 mm (alle Köpfe)
- Schichthöhe: 0.08 mm (Standard)
- Füllung: 15 %
- Wände: Profil-Standard
- Detail-Paket: Arachne (70 %/20 %), Auflösung 0,012 (Herstellerwert), eine Wand oben, Außenwand 30 / Kleinumfang 20 / Oberfläche 40 mm/s, Außenwand-Beschleunigung 3000, 8 Deckschichten, Stützen auch auf dem Modell (--figur).
- Kopf 1: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Kopf 3: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Stützen: auto
- Brim: auto
- Düsentemperatur: 220,205,220 °C, Bett: 55,55,55 °C

## Teile

- `figurtest_grau.stl` → Slot 1 (PLA)
- `figurtest_bordeaux.stl` → Slot 2 (PLA)
- `figurtest_schwarz.stl` → Slot 3 (PLA)

Kopfwechsel in der .gcode: 79, benutzte Köpfe: 1, 2, 3

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.
