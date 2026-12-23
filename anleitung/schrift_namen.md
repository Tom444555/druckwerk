# Schrift, Namen, Anhänger

> Lesen bei: Namensschildern, Schrift auf Teilen, Schlüsselanhängern.
> Ausgelagert aus CLAUDE.md am 23.12.2026, Wortlaut unverändert.

## Schrift an senkrechten Flächen (Lehre Loopsmiths-Verstärker 40 mm, Toms Druck 20.12.2026)
- **Erhabene Schrift auf einer stehend gedruckten Fläche wird Fadengewirr:** jede Buchstaben-Unterkante ist ein 90°-Überhang ohne Stütze (Schriftzug stand 1,1 mm vor dem Band, weiß zerfranst, Fäden über die ganze Front).
  Schrift an senkrechten Flächen immer **bündig einlegen** (0,02 vor, ≥ 1 mm tief, Farbe dahinter abziehen) oder höchstens mit 45°-Unterseite erhaben. Liegt die Schrift oben, darf sie erhaben sein.
- **Gilt auch für Schilder und Platten** (Typenschild hinten am Verstärker, 0,58 mm vorstehend → Unterkante als rotes Fadengewirr, Toms Druck 21.12.2026): an senkrechten Flächen alles bündig einlegen (`schild_bd=1`).
- Vor dem Slicen jeder Front mit Schrift: vorstehende Teile an senkrechten Flächen suchen (Bild von der Seite/Schnitt) – bei kleinen Teilen auch Zierlinien, Unterstriche, Schrauben.

## Schrift- und Namensanhänger (Erfahrung Namen Marmor, Sandra, „MS Bullshit“, 13.–19.12.2026)
Werkzeuge im Lager: `modelle/namensanhaenger/` (`bau.py`: Schrift Knewave (OFL), `rund()`, `adern()` = Marmor, `bauen_marmor()`; `platte.py`: viele Namen auf zwei Platten) und `modelle/ms_bullshit.py` (Silhouette mit Schrift, beidseitig gleich).
1. Erst Vorschau-Bild, dann slicen. Neue Anhänger bekommen eine **eigene Gruppe** (`--gruppe <name>`), nie eine bestehende – sonst überschreiben `--bereich/--schlagworte` deren Karteikarte (passiert mit `anhaenger`).
2. Grenzen mit 0,4-mm-Düse (Strichmessung): Marmor mit schwarzem Rand und Adern braucht Striche ≥ 1,2 mm → Schrift ≥ 8 mm (schmale Buchstaben wie i mit Rand 0,3 statt 0,55, sonst fehlt das Weiß); ganz weiße Schrift ohne Rand ab 6 mm. Kleiner nur mit 0,25er.
3. Buchstaben eines Namens müssen **stabil haften** (Tom: „nicht gerade berührt“): ≥ 3 mm² Überlappung und ≥ 1,2 mm breite Verbindung, auf schwarzem Sockel; Öse rund (Ø 10/5, klein 8/4,2), Kanten gerundet.
4. **„Beide Seiten gleich“ = liegend drucken**, alle Farben auf beiden Seiten 0,6 mm bündig eingelegt (Unterseite bekommt die Plattenstruktur), Rückseite mit gespiegelter, lesbarer Schrift. Stehend kippte der 3 mm dicke Anhänger um (am Gerät 19.12.) – dünne Teile (< ~6 mm) nie stehend; dünne Farbstreifen (< 1 mm) nie in den ersten Schichten eines stehenden Drucks (wurden Fadengewirr).
5. Für feine Sichtteile mit 0,4er: Schicht 0,12, `--schoen`, PLA `--temp 1=205 --temp 2=205 --temp 3=205`, Bordeaux 215 (gegen Fäden; am Gerät noch unbestätigt).
6. Tom kann in der App selbst slicen (Werkstatt) – dabei entstehen Doppel wie `<name>_2`. Bei Verwechslung nachsehen, Datum/Einstellungen nennen, auf sein Ja löschen. Brücke „Aus dem Lager“ lädt die Liste nur beim Öffnen → nach neuem Auftrag ⌘R.

## Namen in ein fertiges (fremdes) Teil einarbeiten (Erfahrung Stiftehalter „Hannah“, 04.12.2026 – nur gerechnet)
Nutzen, wenn Tom STL schickt und einen Namen oder ein Zeichen darin haben will. Werkzeug: `modelle/stiftehalter_name.py` (für den schrägen Stiftehalter mit Lamellen-Hülle; als Muster für andere Teile).

1. Teile zuerst vermessen und rendern (Maße, Körper, Wandstärken, Spiel zwischen den Teilen, Bodenneigung) und Tom sagen, wo der Name sauber Platz hat. Stammt die Datei von MakerWorld o. Ä. ohne bekannte freie Lizenz: nichts ins öffentliche Lager, Druckdateien nur im Chat, privates Lager erst auf Toms Ja.
2. **Erst ein Bild mit zwei Varianten**, dann ein Gesamtbild, dann bauen. Tom entscheidet am Bild („so wie auf dem Bild“) und verschiebt danach gern noch den Ort („auf die lange Seite, zentriert, unten auch noch schwarz“).
3. Schrift als **bündige Einlage** in der Wand (Tasche 0,02 größer abziehen, Schrift als eigener Körper; Tiefe ≤ Wandstärke − 1,2 mm, lieber 0,9–1,0 als 0,6, damit die dunkle Wand nicht durchscheint). Erhaben nur, wenn das Spiel zum Nachbarteil es zulässt.
4. Verdecken Lamellen oder Rippen die Schrift: Fenster in die Hülle schneiden, dessen Kanten **auf die Lücken zwischen den Rippen** rasten (Rippen per `contains`-Abtastung finden, nicht per Strahl); frei endende Rippen über dem Fenster unter 45° anschrägen. Rundum geschlossenes Fenster = Rechteck mit kleinen Eckradien, damit alle Rippen gleich hoch enden.
5. Schräger Boden: Normale der Bodenfläche flächengewichtet aus den echten Normalen nehmen (nicht gerundet), Teile so drehen, dass der Boden flach liegt; getrennte Drucke jedes für sich aufs Bett setzen.
6. Schrift **waagerecht** legen spart Kopfwechsel (32 statt 236) und Stunden, wird aber kleiner, wenn die ebene Wand schmal ist – Tom die Schrifthöhe in mm nennen. Passung fremder Steckteile prüfen (hier nur 0,12 mm Spiel → Hülle mit `--weite 0.2` gleichmäßig vergrößert). Sichtteil-Einstellungen nur dort, wo man sie sieht; verdeckte oder massive Teile normal slicen (hier zusammen 8 h und 72 g gespart).
7. Die weiße Schrift auf den Kopf legen, in dem Toms Weiß wirklich sitzt – vorher fragen, nicht aus älteren Notizen annehmen.
