# 3D-Modelle bauen – der Weg (Stand 23.12.2026)

> Lesen vor JEDEM neuen oder zu überarbeitenden Modell. Ziel: beim ersten Vorzeigen so nah am Vorbild, dass Tom nur noch Feinheiten nennt.

## 1. Verfahren wählen

| Aufgabe | Verfahren | Muster |
|---|---|---|
| Fahrzeug, Gerät, Gehäuse, alles mit gewölbten Flächen und Details | **`werkzeug/form.py`** (Abstandsfeld + Reliefkarten + Farbeinlagen) | `modelle/ligier_js50.py`, klein: `form.py → muster()` |
| Funktionsteil mit Maßen, Gewinde, Schnapper, Zahnrad, STEP | build123d + `werkzeug/profi.py` (Zahlen in `werkzeug/QUALITAET.md`) | `modelle/profi/` |
| Klotz, Halter, Kiste ohne Rundungen | OpenSCAD + `modelle/baukasten/` | `modelle/baukasten/LIESMICH.md` |
| Flaches Motiv, Gitarre von oben, Logo, Schrift | 2D-Umrisse je Farbe → extrudieren (manifold3d) | `modelle/gitarre_rundum.py`, `ms_bullshit.py`; `anleitung/schrift_namen.md` |
| Baum, Borke, Blätter, Wandbild | Höhenrelief | `werkzeug/baum_relief.py`, `bild_relief.py` |
| Freie Figur, Tier, Gesicht | KI-Rohling + Nacharbeit (nicht aus Formeln nachbauen) | `anleitung/figuren_ki.md` |
| Fremde STL ändern | Netz messen, Zonen umfärben, Fehlendes neu setzen | `anleitung/figuren_ki.md`, `gitarren.md` |

Mischen ist erlaubt: Karosserie als Feld, Räder/Spiegel/Öse als exakte Körper (Drehkörper, Prismen) dazu – so ist der Ligier gebaut.

## 2. Vorbild verstehen (vor der ersten Zeile Code)
1. **Alle Bilder selbst ansehen**, in voller Größe, `/mnt/user-data/uploads/`. Ein Foto von Tom ist die Hauptvorlage und geht vor jedem Bild aus dem Netz.
2. **Baujahr/Ausführung feststellen** und mit Toms Foto abgleichen (Lampen, Grill, Fenster). Am 20.12. wurde das falsche Ligier-Modell nachgebaut, weil die Herstellerseite das neuere zeigte.
3. **Merkmalsliste schreiben**, nach Wirkung sortiert: erst Umriss und Proportionen, dann Farbaufteilung, dann die 5 Dinge, an denen man das Original erkennt, dann Kleinkram. Diese Liste kommt als Kommentar ins Skript und wird am Ende abgehakt.
4. **Echte Maße** (Länge × Breite × Höhe, Radstand, Raddurchmesser) suchen, Maßstab ausrechnen. Was unter 0,28 mm (0,25er) bzw. 0,45 mm (0,4er) fällt: vergrößern, vereinfachen oder weglassen – bewusst entscheiden.
5. Was auf keinem Bild zu sehen ist, Tom als Annahme nennen. Markennamen und Logos nur als neutrale Form.

## 3. Bauen mit `form.py`
Reihenfolge: **Grundform → Vergleich mit dem Foto → Farbflächen → Vertiefungen → Anbauteile.** Kein Detail, solange die Grundform nicht stimmt.

- Umrisse als Punktlisten in mm (Seite, Draufsicht, Front), `glatt()`/`linie()` macht Kurven daraus, `Karte()` das Abstandsfeld.
- Verschneiden `smax(a, b, r)`, verschmelzen `smin(a, b, r)`: r = Breite des weichen Übergangs. Karosserie-Schulter 2–3, Dachkante 1,5–2, Übergang Kabine/Karosserie 0,5.
- **Nie nur zwei Umrisse verschneiden** – das gibt den Seifenstück-Look. Dritter Umriss (Front, nach oben schmaler) und eine Wölbung quer (`Z + k·y²`) machen es echt.
- Relief: je Blickrichtung eine Karte, gewichtet mit der Flächennormale (`stufe(ny, .35, .6)` …). `fuge()` Türspalt 0,30 breit/0,34 tief · Sicke 0,4–0,5 breit/0,18 tief mit weich 0,12 · Gitterstäbe 0,24–0,3 breit/0,5 tief · Glas 0,16 zurück · Verbreiterung −0,4.
- Leisten, Embleme, Lampen über einem Gitter mit `setze()` (festes Plateau) statt `flaeche()` (Summe), Plateau 0,08–0,12 größer als die Farbfläche – sonst franst die Farbkante aus.
- Farben mit `farben(K, I, zonen, grund)`: Reihenfolge = Vorrang, Tiefe 1,0 mm. Zonen als Prismen, die nur die gemeinte Fläche durchstoßen (Tiefe begrenzen: Chrom lief sonst bis in den Radlauf).
- Halbseitig rechnen und spiegeln (`netz`), Unsymmetrisches (Wischer) nur über Farbe, nicht über Relief.
- Entwurf mit Raster 0,2 (25 s), fertig 0,1 (70 s). Kleiner als 0,1 bringt bei 0,08er-Schichten nichts Sichtbares.

## 4. Druckbar von Anfang an
- Unterseite: unter allem, was vorsteht, 45°-Schräge bis aufs Bett (Hülle aus dem Grundriss: oben −0,75, unten −3,9 bei 3,2 mm Höhe). Spiegel, Griffe, Nasen mit 45°-Unterseite.
- Senkrechte Flächen: Schrift, Schilder, Logos **bündig** (0,02 vor), nie erhaben – sonst Fadengewirr (zweimal passiert).
- Bettseite: keine Farbe über einer leeren Rille, dünne Farbstreifen nicht in den ersten Schichten.
- Öse am Teil: Loch ≥ 3 mm, Wand ≥ 1,2 mm, als Finne in Fahrtrichtung.

## 5. Feste Schleife (höchstens 3 Runden, dann Tom zeigen)
```
python3 modelle/<x>.py --ziel /tmp/x --h 0.2
python3 werkzeug/blick.py /tmp/x/<x>_*.stl --foto <Toms Foto> --aus /tmp/x/blick.jpg --sicht foto,seite,heck,vorn
```
Bild ansehen und **die fünf größten Abweichungen zum Foto aufschreiben**, größte zuerst beheben. Nahaufnahme nur für die geänderte Stelle (`--nah x,y,z,breite`). Wenn die Form stimmt: Raster 0,1, dann
```
python3 -W ignore werkzeug/pruefen.py /tmp/x/<x>_*.stl --duese 0.25     # 0 Fehler; Stellen „ohne Unterlage“ > 1 mm Weite beheben
python3 werkzeug/druck.py … --ausgabe auftraege/<ordner>                 # Schalter: CLAUDE.md, anleitung/slicen.md
python3 werkzeug/gcode_pruefen.py auftraege/<ordner> --bild /tmp/x/spur.png
```
Das **Bahnenbild** ansehen: Fehlt eine Linie, ein Logo oder eine Felgenkante, dann war sie zu fein → verbreitern und neu. Das 3D-Bild beweist nicht, dass es gedruckt wird.

An Tom geht EIN Bild (Foto neben Modell) mit zwei, drei Sätzen: was neu ist, was angenommen wurde, dass es nur gerechnet ist.

**Farbgrenze auf flacher Fläche** (Ligier, 25.12.2026): Wo eine Fläche fast waagrecht liegt (Übergang Haube → Scheibe), nie den Rand aus der Vorder- oder Seitenansicht nehmen, das gibt Zacken. Dort die Draufsicht nehmen (`SCHEIBE_X`, `RAND_X`) und Vertiefungen weich auslaufen lassen. Immer eine Nahansicht der Scheibenunterkante ansehen.

### Mechanik mit Gewinde und Zahnrädern (24.12.2026, nur gerechnet)
Muster `modelle/zentrier_schraubstock.py`, ganz in manifold3d (5 s Bauzeit): Gewinde und Schnecke als **verdrehter Querschnitt** (`schraube()`, links = gespiegelt, Mutter = gleiches Teil mit Spiel `c`), Schneckenrad als verdrehte Evolvente. Zusammenbau in mehreren Stellungen auf 0 mm³ prüfen, Schnecke und Rad gemeinsam weiterdrehen – nur so fällt ein falscher Drehsinn auf. Lange Spindel liegend drucken (oben und unten auf 70 % abgeflacht). Vor dem Slicen `simplify(.004)`, sonst 8 min Rechenzeit. Bei Passungen immer eine kleine Passprobe als Nr. 1 mitliefern.
**Belastbare Teile vor dem Slicen testen** (Artefakt-Typ „3D Builds“): STL grob ausgeben (Gewinde 24 Schritte je Umdrehung), importieren, `made by print(walls, infill)` und `print_bed` angeben, Kräfte aus der Handkraft rechnen (0,5 N·m am Griff ≈ 200 N Spannkraft), Ziel Faktor 2 bei 100 h. Teile mit Gewinde für den Test glatt bohren, sonst rechnet er über 8 min; Netz nicht so weit vereinfachen, dass die Einspannfläche in Streifen zerfällt. Lehre: U-Profile, deren Wände nach außen gedrückt werden, **stehend** drucken (Schichten quer zur Wand), Ecken innen 2 mm anfasen, voll füllen.

### Pendelmechanik / Wackelfigur (25.12.2026, nur gerechnet)
Muster `modelle/wackeldackel.py`: Figur aus weich verschmolzenen Ellipsoiden (`ell`, `kap`, `smin`), Hebel mit Stahlachse in zwei runden Mulden (rollt, stellt sich zurück). Im Skript mitrechnen: Lage des Gegengewichts, Schwerpunkt 2–6 mm **unter** der Achse, Freigang in Schritten von 4° samt seitlichem Verdrehen, und ob sich der Hebel überhaupt einfädeln lässt (Suche über x/z/Winkel). Spitze oder Kettenglied als Lager stellt seitlich nicht zurück. Gewicht des Kopfs aus einem Probe-Slice (`--ausgabe /tmp/…`, Bauteil ohne Turm und Stützen) nehmen und als `mass` in 3D Builds eintragen: mit den dortigen Standardwänden kippte der Kopf nach vorn. Verstellweg des Gegengewichts großzügig (±40 %).

**Fell** (`wackeldackel_sitz.py`): `fell()` verschiebt das Feld mit Rauschen, das entlang der Haarrichtung gestreckt ist (Haare 1,05 x 9 mm, Büschel 3,6 x 13 mm, zusammen rund 0,7 mm), nur nahe der Oberfläche gerechnet; `zone()` macht ausgefranste Farbränder. Augen, Nase, Pfoten per Maske glatt lassen. Vor dem Slicen `simplify(.02)`, sonst dauert ein Kopf über 4 Minuten Rechenzeit.

**Tierrassen nie aus dem Kopf bauen** (25.12.2026, zwei Fehlversuche beim Dackel): zuerst mit der Bildersuche zwei, drei Typen zeigen, Tom wählen lassen, ein Foto genau ansehen (die Bildersuche zeigt mir nur Titel, nicht die Bilder: bei „das 2. Bild“ um einen Screenshot bitten, nicht raten), dann Profil (Stirn–Schnauze), Ohrenansatz und Körperlänge treffen, erst danach Fell.

## 6. Volumen sparen
Ein Kontaktbogen statt vieler Einzelbilder · Entwurf grob, fein nur einmal · Skript gezielt ändern statt neu schreiben · Prüfausgaben mit `grep -E "Fehler|Unterlage|Ergebnis"` kürzen · Skript mit Parametern (`--laenge`, `--name`, `--oese`), damit Varianten keinen Neubau brauchen.

## 7. Bekannte Fallen
| Zeichen | Ursache → Abhilfe |
|---|---|
| Broadcast-Fehler | Feld ist D[y, z, x]; Front-/Heckkarte (z, y) mit `.T[:, :, None]`, Dachkarte (y, x) mit `[:, None, :]` |
| Rote/helle Splitter an Farbgrenzen | zwei Flächen fast deckungsgleich → Radien 0,05–0,2 überlappen lassen, Vorrang nutzen |
| Schnittvolumen ≠ 0 an Rädern | Einlage ragt ins Rad → jede Farbe vor dem Anfügen um das Rad kürzen |
| „nicht mannigfaltig“ nach Export | Körper berühren sich nur an einer Kante → 0,02 überlappen |
| Streifen im Bild, die keine sind | geglättete Normalen oder Farbstufen → `blick.py` zeigt das Netz ungeglättet |
| Speicher weg | `decompose()` auf Netzen mit > 1000 Stücken, > 5 Mio. Dreiecke |
| Boolean mit Löchern falsch | manifold3d 4.x kennt kein FillRule: Ringe mit `orient(p, 1.0)` (macht `cs()`) |
