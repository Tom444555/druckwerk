# Druckauftrag: ledleiste_platte_profil_rest

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `LED_Platte_Profile_Rest.gcode`  
**Druckzeit (geschätzt):** 5h 11m 42s  
**Filament:** 22.75, 0.00, 136.70, 2.06 g (7.63 m, 0.00 m, 45.83 m, 0.69 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | weiss | Flashforge PLA Basic @FF C5P |
| 2 | PLA | leer | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 4 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.4 mm (alle Köpfe)
- Schichthöhe: 0.20 mm (Standard)
- Füllung: 15 %
- Wände: 3
- Kopf 4: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Stützen: aus
- Brim: aus
- Düsentemperatur: 210,210,210,215 °C, Bett: 60,60,60,60 °C

## Teile

- `led_futter.stl` → Slot 1 (PLA)
- `led_profil.stl` → Slot 3 (PLA)
- `led_zopf.stl` → Slot 4 (PLA)

Kopfwechsel in der .gcode: 112, benutzte Köpfe: 1, 3, 4
> ⚠ Kopf 2 wird nicht benutzt – Farbe/Slot prüfen.

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.
