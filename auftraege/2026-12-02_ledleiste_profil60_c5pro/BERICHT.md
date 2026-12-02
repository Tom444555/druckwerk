# Druckauftrag: ledleiste_profil60

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `LED_Test_Profil_60.gcode`  
**Druckzeit (geschätzt):** 1h 27m 25s  
**Filament:** 1.75, 0.00, 7.07, 0.09 g (0.59 m, 0.00 m, 2.37 m, 0.03 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | weiss | Flashforge PLA Basic @FF C5P |
| 2 | PLA | leer | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 4 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.25 mm (alle Köpfe)
- Schichthöhe: 0.14 mm (Standard)
- Füllung: 15 %
- Wände: 3
- Detail-Paket: Arachne (70 %/20 %), Auflösung 0,012 (Herstellerwert), eine Wand oben, Außenwand 30 / Kleinumfang 20 / Oberfläche 40 mm/s, Außenwand-Beschleunigung 3000, 8 Deckschichten, Stützen nur ab Platte.
- Kopf 1: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 2: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 3: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Hersteller-Filamentprofil für 0,25-mm-Düse (220 °C, höchstens 2.8 mm³/s).
- Kopf 4: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Stützen: aus
- Brim: aus
- Düsentemperatur: 220,220,220,215 °C, Bett: 55,55,55,55 °C

## Teile

- `led_futter.stl` → Slot 1 (PLA)
- `led_profil.stl` → Slot 3 (PLA)
- `led_zopf.stl` → Slot 4 (PLA)

Kopfwechsel in der .gcode: 102, benutzte Köpfe: 1, 3, 4
> ⚠ Kopf 2 wird nicht benutzt – Farbe/Slot prüfen.

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.
