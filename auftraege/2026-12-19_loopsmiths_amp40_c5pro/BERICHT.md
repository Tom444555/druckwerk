# Druckauftrag: loopsmiths_amp40

**Drucker:** Flashforge Creator 5 Pro  
**Datei für USB:** `Loopsmiths_Verstaerker_40hoch_04.gcode`  
**Druckzeit (geschätzt):** 11h 45m 38s  
**Filament:** 16.82, 11.46, 49.39, 3.69 g (5.64 m, 3.84 m, 16.56 m, 1.24 m)  


## Spulen / Köpfe einlegen

| Slot | Material | Farbe | Profil |
|---|---|---|---|
| 1 | PLA | grau | Flashforge PLA Basic @FF C5P |
| 2 | PLA | weiss | Flashforge PLA Basic @FF C5P |
| 3 | PLA | schwarz | Flashforge PLA Basic @FF C5P |
| 4 | PLA | bordeaux | Flashforge PLA Basic @FF C5P |

## Einstellungen

- Düse: 0.4 mm (alle Köpfe)
- Schichthöhe: 0.08 mm (Profil 0.12 mit layer_height 0.08 – feinste Stufe für die 0,4-mm-Düse; erste Schicht 0,25)
- Füllung: 15 %
- Wände: 3
- Sichtteil-Paket: 3 Wände (innen-außen-innen), Arachne, 5 Deck- und 5 Bodenschichten, Außenwand ≤ 45, Innenwand ≤ 100, erste Schicht ≤ 30, Überhänge/Brücken ≤ 30 mm/s, Fahrwege meiden Wände, Naht hinten. Gerechnet, am Gerät noch nicht bestätigt.
- Detail-Paket: Arachne (70 %/20 %), Auflösung 0,012 (Herstellerwert), eine Wand oben, Außenwand 30 / Kleinumfang 20 / Oberfläche 40 mm/s, Außenwand-Beschleunigung 3000, 8 Deckschichten, Stützen nur ab Platte.
- Kopf 1: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Kopf 2: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Kopf 3: Düsentemperatur von Hand auf 205 °C gesetzt (--temp).
- Kopf 4: Düsentemperatur von Hand auf 215 °C gesetzt (--temp).
- Schrägnaht an der Außenkontur (Start 10 % der Schichthöhe, Rampe 8 mm, nur an runden Konturen, nicht in der ersten Schicht). Gerechnet, am Gerät nicht bestätigt.
- Stützen: aus
- Brim: auto
- Düsentemperatur: 205,205,205,215 °C, Bett: 60,60,60,60 °C

## Teile

- `plek_schwarz.stl` → Slot 3 (PLA)
- `plek_rot.stl` → Slot 4 (PLA)
- `plek_weiss.stl` → Slot 2 (PLA)
- `plek_gold.stl` → Slot 1 (PLA)

Kopfwechsel in der .gcode: 913, benutzte Köpfe: 1, 2, 3, 4

## Am Drucker

- Geschlossen + Kammerheizung bis 65 °C: erste Wahl für ABS, ASA, Nylon/CF.
- 4 echte Druckköpfe: Farbwechsel ohne Spülabfall, Kopf 1–4 = Farbe 1–4.
- PLA/PETG/TPU: Kammerheizung aus (unter 45 °C), sonst kann die Düse verstopfen.
- USB: .gcode auf FAT32-Stick, am Drucker unter Dateien/USB auswählen.
- Vor dem Start: Druckplatte sauber und leer, richtige Spulen in den Slots.
