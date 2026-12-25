#!/usr/bin/env python3
"""blick.py – EIN Kontaktbogen mit mehreren Ansichten eines Mehrfarb-Modells, auf Wunsch mit Vorlagenfoto daneben (spart Bilder und Volumen).

  python3 werkzeug/blick.py /tmp/x/ligier_*.stl --aus /tmp/x/blick.jpg [--foto vorlage.png] [--sicht foto,seite,heck,vorn] [--nah x,y,z,breite ...]
Farbe = Endung des Dateinamens (…_bordeaux.stl). Sichten: foto (schräg vorn links), foto2 (schräg vorn rechts), heck, vorn, hinten, seite, rechts, oben, unten,
oder frei als Winkel  <dreh>:<hoch>  (0 = von vorn/−x, 90 = von −y). --nah zeigt eine Stelle groß (Mitte in STL-Koordinaten, Bildbreite in mm), Blickrichtung über die erste Sicht.
Keine geglätteten Normalen: was hier kantig oder ausgefranst ist, ist es auch im Netz."""
import argparse, math, os
os.environ.setdefault('VTK_DEFAULT_OPENGL_WINDOW', 'vtkEGLRenderWindow')
import cv2, numpy as np, pyvista as pv
FARBE = dict(schwarz='#26262a', braun='#8a4320', weiss='#fafafa', grau='#a3a7ae', silber='#b9bcc2', bordeaux='#b3131f', rot='#c8141e', gold='#d4a52a', creme='#efe3c2', holz='#b98a55', blau='#2f6fd0', gruen='#3a9a4a', transparent='#dfe9ee')
SICHT = dict(foto=(50, 22), foto2=(-50, 22), heck=(130, 24), vorn=(0, 6), hinten=(180, 8), seite=(90, 3), rechts=(-90, 3), oben=(90, 89), unten=(90, -89))

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('stl', nargs='+'); a.add_argument('--aus', required=True); a.add_argument('--foto', action='append', default=[]); a.add_argument('--sicht', default='foto,seite,heck,vorn')
    a.add_argument('--nah', action='append', default=[]); a.add_argument('--breite', type=int, default=900); a.add_argument('--farben', default=''); a = a.parse_args()
    netze = [pv.read(p) for p in a.stl]; vor = a.farben.split(',') if a.farben else [os.path.basename(p)[:-4].split('_')[-1] for p in a.stl]
    b = np.array([m.bounds for m in netze]); lo, hi = b[:, ::2].min(0), b[:, 1::2].max(0); W, H = a.breite, int(a.breite * 0.68); bilder = []
    p = pv.Plotter(off_screen=True, window_size=(W, H)); p.background_color = '#dfe6ee'
    for m, f in zip(netze, vor): p.add_mesh(m, color=FARBE.get(f, f if f.startswith('#') else '#8890a0'), smooth_shading=False, specular=0.3, specular_power=18, ambient=0.28, diffuse=0.8)
    p.enable_anti_aliasing('ssaa')
    wahl = [(s, None) for s in a.sicht.split(',') if s] + [(a.sicht.split(',')[0], [float(v) for v in n.split(',')]) for n in a.nah]
    for s, nah in wahl:
        d, h = [math.radians(float(v)) for v in (SICHT[s] if s in SICHT else s.split(':'))]; r = np.array([-math.cos(d) * math.cos(h), -math.sin(d) * math.cos(h), math.sin(h)])
        mitte = np.array(nah[:3]) if nah else (lo + hi) / 2; auf = np.array([0, 0, 1.0]) if abs(math.sin(h)) < 0.98 else np.array([-math.cos(d), 1.0, 0])
        re = np.cross(auf, r); re /= np.linalg.norm(re); ho = np.cross(r, re)
        e = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - mitte
        halb = nah[3] / 2 * H / W if nah else max(np.abs(e @ ho).max(), np.abs(e @ re).max() * H / W) * 1.02 + max(0, (e @ r).max()) * math.tan(math.radians(10))
        p.camera.view_angle = 20; p.camera.focal_point = mitte; p.camera.position = mitte + r * halb / math.tan(math.radians(10)); p.camera.up = auf; p.renderer.ResetCameraClippingRange(); p.render()
        im = cv2.cvtColor(p.screenshot(return_img=True), cv2.COLOR_RGB2BGR); cv2.putText(im, s if not nah else 'nah ' + ','.join(f'{v:g}' for v in nah), (12, 26), 0, 0.65, (90, 70, 60), 1, cv2.LINE_AA); bilder.append(im)
    p.close()
    for f in reversed(a.foto):
        q = cv2.imread(f); k = min(W / q.shape[1], H / q.shape[0]); q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); r = np.full((H, W, 3), 30, np.uint8); y, x = (H - q.shape[0]) // 2, (W - q.shape[1]) // 2; r[y:y + q.shape[0], x:x + q.shape[1]] = q; bilder.insert(0, r)
    while len(bilder) % 2: bilder.append(np.full((H, W, 3), 238, np.uint8))
    cv2.imwrite(a.aus, np.vstack([np.hstack(bilder[i:i + 2]) for i in range(0, len(bilder), 2)]), [1, 90]); print('Bild:', a.aus)
if __name__ == '__main__': main()
