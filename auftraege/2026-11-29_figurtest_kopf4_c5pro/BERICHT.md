# Druckauftrag: figurtest_kopf4

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Figur_Test_Bordeaux_Kopf4.gcode`  
**Druckzeit (geschätzt):** 58m 59s  
**Filament:** 1.96, 0.00, 1.78, 1.15 g (0.66 m, 0.00 m, 0.60 m, 0.39 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | grau | Flashforge PLA Basic @FF C5P |
| 2 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 3 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |
| 4 | PLA | - | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.25 mm (alle Köpfe)
- Schichthöhe: 0.08 mm (Standard)
- Füllung: 15 %
- Wände: Profil-Standard
- Detail-Paket: Arachne (70 %/20 %), Auflösung 0,012 (Herstellerwert), eine Wand oben, Außenwand 30 / Kleinumfang 20 / Oberfläche 40 mm/s, Außenwand-Beschleunigung 3000, 8 Deckschichten, Stützen auch auf dem Modell (--figur).
- Kopf 1: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 3: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Stützen: auto
- Brim: auto
- Düsentemperatur: 220,220,220,205 °C, Bett: 55,55,55,55 °C

## Teile

- `figurtest_grau.stl` → Slot 1 (PLA)
- `figurtest_schwarz.stl` → Slot 3 (PLA)
- `figurtest_bordeaux.stl` → Slot 4 (PLA)

Kopfwechsel in der .gcode: 80, benutzte Köpfe: 1, 3, 4
> ⚠ Kopf 2 wird nicht benutzt – Farbe/Slot prüfen.

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.
