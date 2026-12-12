# Druckauftrag: ledleiste_platte_profil4

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `LED_Platte_4_Profile.gcode`  
**Druckzeit (geschätzt):** 5h 24m 38s  
**Filament:** 0.00, 22.75, 136.80, 4.41 g (0.00 m, 7.63 m, 45.87 m, 1.48 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | leer | Flashforge PLA Basic @FF C5P |
| 2 | PLA | weiss | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 4 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.4 mm (alle Köpfe)
- Schichthöhe: 0.20 mm (Standard)
- Füllung: 15 %
- Wände: Profil-Standard
- Kopf 4: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Stützen: aus
- Brim: auto
- Düsentemperatur: 210,210,210,215 °C, Bett: 60,60,60,60 °C

## Teile

- `led_futter.stl` → Slot 2 (PLA)
- `led_profil.stl` → Slot 3 (PLA)
- `led_zopf.stl` → Slot 4 (PLA)

Kopfwechsel in der .gcode: 114, benutzte Köpfe: 2, 3, 4
> ⚠ Kopf 1 wird nicht benutzt – Farbe/Slot prüfen.

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.
