# Druckauftrag: ms_bullshit

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `MS_Bullshit.gcode`  
**Druckzeit (geschätzt):** 2h 0m 16s  
**Filament:** 3.66, 1.98, 8.43, 0.46 g (1.23 m, 0.67 m, 2.83 m, 0.15 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | grau | Flashforge PLA Basic @FF C5P |
| 2 | PLA | weiss | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 4 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.4 mm (alle Köpfe)
- Schichthöhe: 0.12 mm (Standard)
- Füllung: 15 %
- Wände: 3
- Sichtteil-Paket: 3 Wände (innen-außen-innen), Arachne, 5 Deck- und 5 Bodenschichten, Außenwand ≤ 45, Innenwand ≤ 100, erste Schicht ≤ 30, Überhänge/Brücken ≤ 30 mm/s, Fahrwege meiden Wände, Naht hinten. Gerechnet, am Gerät noch nicht bestätigt.
- Kopf 1: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Kopf 2: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Kopf 3: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Kopf 4: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Schrägnaht an der Außenkontur (Start 10 % der Schichthöhe, Rampe 8 mm, nur an runden Konturen, nicht in der ersten Schicht). Gerechnet, am Gerät nicht bestätigt.
- Stützen: aus
- Brim: an
- Düsentemperatur: 205,205,205,215 °C, Bett: 60,60,60,60 °C

## Teile

- `p_grau.stl` → Slot 1 (PLA)
- `p_weiss.stl` → Slot 2 (PLA)
- `p_schwarz.stl` → Slot 3 (PLA)
- `p_bordeaux.stl` → Slot 4 (PLA)

Kopfwechsel in der .gcode: 231, benutzte Köpfe: 1, 2, 3, 4

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.
