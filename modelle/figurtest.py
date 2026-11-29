"""Figur-Test (29.11.2026) – kurzes Prüfteil für die Lehren aus dem Buddha 150.

Prüft in einem Druck (0,25-mm-Düse, 0,08 mm, --detail --figur):
  1. Stützen AUF dem Modell: schwarzer Pilz mit Kragen über dem grauen Sockel (wie Kinn/Hände über der Figur).
  2. Fäden bei Kopfwechseln und Fahrwegen: schwarzer und bordeaux Stift mit Abstand (Rückzug 1,0 mm / 1 mm).
  3. Rot/Bordeaux aus Kopf 2 bei 205 °C (Stift + feine Rippen).
  4. Farbgrenze Grau/Schwarz und feine Rippen 0,3 mm (wie die Blattadern).

Aufruf: python3 modelle/figurtest.py <zielordner>  → figurtest_grau.stl, figurtest_schwarz.stl, figurtest_bordeaux.stl
Alle Teile in Bett-Koordinaten (Mitte 128/128), damit --zusammen sie nicht verschiebt.
"""
import sys
from pathlib import Path
import numpy as np
import manifold3d as m3d
import trimesh

MX = MY = 128.0
SEG = 96


def zyl(r, h, z0=0.0, x=0.0, y=0.0, r2=None):
    k = m3d.Manifold.cylinder(h, r, r if r2 is None else r2, SEG)
    return k.translate((MX + x, MY + y, z0))


def quader(sx, sy, sz, x, y, z0, winkel=0.0):
    k = m3d.Manifold.cube((sx, sy, sz), True).translate((0, 0, sz / 2))
    return k.rotate((0, 0, winkel)).translate((MX + x, MY + y, z0))


def speichern(k, pfad):
    mg = k.to_mesh()
    t = trimesh.Trimesh(mg.vert_properties[:, :3], mg.tri_verts, process=True)
    t.export(pfad)
    return t


def main(ziel):
    ziel = Path(ziel); ziel.mkdir(parents=True, exist_ok=True)
    # Sockel grau Ø 34 × 2 mm, Fase unten 0,4 gegen Elefantenfuß
    sockel = zyl(16.6, 0.4, 0, r2=17.0) + zyl(17.0, 1.6, 0.4)
    # 1) Pilz schwarz: Stiel Ø 6, 0–9 mm über dem Sockel, Kragen Ø 18 × 1,2 (frei hängend, 5,5 mm über dem Sockel)
    stiel = zyl(3.0, 9.0, 2.0, x=-3.0)
    kragen = zyl(9.0, 1.2, 9.0, x=-3.0, r2=8.6)            # leicht konisch wie ein Kinn
    kopf = zyl(4.5, 2.0, 10.2, x=-3.0, r2=1.0)              # Spitze
    schwarz = stiel + kragen + kopf
    # 2) Stifte für Fäden: schwarz rechts hinten, bordeaux rechts vorn, 10 mm Abstand, je Ø 2,4 × 6 mm
    schwarz = schwarz + zyl(1.2, 6.0, 2.0, x=11.0, y=5.0)
    bordeaux = zyl(1.2, 6.0, 2.0, x=11.0, y=-5.0)
    # 3)+4) feine Rippen auf dem Sockel: 0,3 mm breit, 0,32 hoch – halb Bordeaux (vorn), halb Grau als Teil des Sockels (hinten)
    rippen_b, rippen_g = [], []
    for i in range(24):
        w = i * 360.0 / 24
        if 60 < w < 120 or 240 < w < 300:   # dort stehen Pilz-Kragen und Stifte nicht im Weg
            continue
        rad = np.radians(w)
        r = quader(5.0, 0.3, 0.32, 14.0 * np.cos(rad), 14.0 * np.sin(rad), 2.0, winkel=w)
        (rippen_b if np.sin(rad) < 0 else rippen_g).append(r)
    grau = sockel + m3d.Manifold.batch_boolean(rippen_g, m3d.OpType.Add) - schwarz
    bordeaux = bordeaux + m3d.Manifold.batch_boolean(rippen_b, m3d.OpType.Add)
    bordeaux = bordeaux - schwarz
    for a_, b_, n_ in ((grau, schwarz, "grau/schwarz"), (grau, bordeaux, "grau/bordeaux"), (schwarz, bordeaux, "schwarz/bordeaux")):
        print(f"Schnitt {n_}: {(a_ ^ b_).volume():.3f} mm³")
    for k, n in ((grau, "grau"), (schwarz, "schwarz"), (bordeaux, "bordeaux")):
        t = speichern(k, ziel / f"figurtest_{n}.stl")
        print(n, "dicht" if t.is_watertight else "UNDICHT", f"{t.volume:.0f} mm³", np.round(t.bounds, 1).tolist())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/figurtest")
