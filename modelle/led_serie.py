#!/usr/bin/env python3
"""Baut und slict das ganze Projekt „LED-Leiste Keltenzopf“ (Gruppe `ledleiste`) neu – nach jeder Maßänderung
in `led_winkel.py` (Schenkel, Diffusor, Zopf) oder im Stückplan einmal laufen lassen, damit alle Teile zueinander passen.

  python3 modelle/led_serie.py test | platten | ecken | zubehoer | einzeln | aussen | alles      (test25 = Test für 0,25-mm-Düse, nur auf Wunsch)

Seit 04.12.2026 hat Tom die 0,4-mm-Düsen drauf: alles für 0,4 / Schicht 0,20. Gedruckt wird in PLATTEN (mehrere Stücke je Druck,
je Druck kostet der Kopfwechsel rund eine halbe Stunde Sockelzeit); die Nummern im Projekt sind die Druck-Reihenfolge.
Eckmaß, Passstücke und Plattenzahl kommen aus `modelle/led_plan.json` (vorher `python3 modelle/led_plan.py --breite … --arm …`).
Köpfe: 1 weiß (Innenhaut) · 2 transparent (Diffusor) · 3 schwarz (Profil) · 4 bordeaux (Zopf).
Ältere Ordner desselben Namens (anderes Datum) und nicht mehr gebaute Teile danach mit `git rm -r` entfernen.
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMP = Path('/tmp/led_serie')
PY = sys.executable


def bau(ziel, *args):
    subprocess.run([PY, 'modelle/led_winkel.py', '--ziel', str(TMP / ziel), *args], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)


def slice_(name, nr, titel, datei, teile, *args):
    cmd = [PY, 'werkzeug/druck.py', '--drucker', 'c5pro', '--name', name, '--gruppe', 'ledleiste', '--gruppe-titel', 'LED-Leiste Keltenzopf',
           '--bereich', 'deko', '--nr', str(nr), '--titel', titel, '--datei', datei]
    for t in teile:
        cmd += ['--teil', t]
    r = subprocess.run(cmd + list(args), cwd=ROOT, capture_output=True, text=True)
    zeit = [z.strip() for z in r.stdout.splitlines() if 'Zeit' in z]
    print(f'{nr:>2} {titel}: {zeit[-1] if zeit else "FEHLER " + (r.stdout + r.stderr)[-400:]}', flush=True)


def drei(d):
    return [f'{TMP / d}/led_futter.stl:PLA:2', f'{TMP / d}/led_profil.stl:PLA:3', f'{TMP / d}/led_zopf.stl:PLA:4']


PROFIL = ['--zusammen', '--farben', 'leer,weiss,schwarz,bordeaux', '--infill', '15', '--waende', '3', '--stuetzen', 'aus', '--brim', 'aus', '--temp', '4=215']
P04 = PROFIL + ['--schicht', '0.20', '--extra', 'wall_generator=arachne']
DIFF = ['--farben', 'leer,transparent', '--infill', '100', '--stuetzen', 'aus', '--temp', '2=220']
D04 = DIFF + ['--schicht', '0.20', '--brim', 'aus']


NP = int(__import__('os').environ.get('LED_NP', 4))            # Profile je volle Platte (5 gehen auch, sparen aber keine Platte; 6 scheitern, siehe TURM)

# Versuch 04.12.2026 (Toms Frage „da ist noch Platz“): Orca schiebt die Teile an den linken Rand und lässt den Wischturm bei x 165 stehen.
# 5 Profile (160 mm) gehen, 6 (183–193 mm) geben Code -101 – auch mit --extra wipe_tower_x=222. 21 Bahnen brauchen bei 4 wie bei 5 je Platte fünf Drucke.
TURM = []

def plan():
    f = ROOT / 'modelle' / 'led_plan.json'
    return json.loads(f.read_text()) if f.exists() else {'a': 30.0, 'passstuecke': {}, 'stueck_240': 4, 'platten': {'voll': 1, 'rest_240': 0, 'diffusor6': 1}}


def lege(ziel, datei, quellen):
    """Mehrere Kopien nebeneinander in EINE STL: quellen = [(Ordner, Dateiname, dx, dy), …]."""
    import trimesh
    netze = []
    for d, f, dx, dy in quellen:
        m = trimesh.load(TMP / d / f, process=False); m.apply_translation((dx, dy, 0)); netze.append(m)
    (TMP / ziel).mkdir(parents=True, exist_ok=True)
    trimesh.util.concatenate(netze).export(TMP / ziel / datei)


def bau_gerade():
    pl = plan()
    bau('s240', '--knoten', '1', '--futter', '1', '--duese', '0.4')
    for L in pl['passstuecke']:
        bau(f'p{L}', '--knoten', '1', '--futter', '1', '--laenge', str(L), '--duese', '0.4')
    return pl


def test():
    bau('t40', '--knoten', '1', '--futter', '1', '--laenge', '60', '--duese', '0.4')
    slice_('ledleiste_profil60_duese04', 1, 'Test: Profil 6 cm', 'LED_Test_Profil_60_Duese_04', drei('t40'), *P04)
    slice_('ledleiste_diffusor60_duese04', 2, 'Test: Diffusor 6 cm', 'LED_Test_Diffusor_60_Duese_04', [f'{TMP}/t40/led_diffusor.stl:PLA:2'], *D04)


def test25():
    bau('t25', '--knoten', '1', '--futter', '1', '--laenge', '60', '--duese', '0.25')
    slice_('ledleiste_profil60', 20, 'Test 0,25: Profil 6 cm', 'LED_Test_Profil_60', drei('t25'), *PROFIL, '--duese', '0.25', '--schicht', '0.14', '--detail')
    slice_('ledleiste_diffusor60', 21, 'Test 0,25: Diffusor 6 cm', 'LED_Test_Diffusor_60', [f'{TMP}/t25/led_diffusor.stl:PLA:2'], *DIFF, '--duese', '0.25', '--schicht', '0.12', '--brim', 'aus')


RAST = float(__import__('os').environ.get('LED_RAST', 33.0))      # Abstand der Profile auf der Platte (28 mm breit + 5 mm Gasse)


def platten():
    pl = bau_gerade(); pp = pl['platten']
    pas = [int(L) for L, anz in pl['passstuecke'].items() for _ in range(anz)]
    # Platte A: NP Profile 24 cm
    voll, rest = divmod(pl['stueck_240'], NP); pp = dict(pp, voll=voll, rest_240=rest)
    for f in ('led_futter.stl', 'led_profil.stl', 'led_zopf.stl'):
        lege('plv', f, [('s240', f, i * RAST, 0) for i in range(NP)])
        lege('plr', f, [('s240', f, i * RAST, 0) for i in range(pp['rest_240'])] + [(f'p{L}', f, (pp['rest_240'] + i) * RAST, 0) for i, L in enumerate(pas)])
    slice_(f'ledleiste_platte_profil{NP}', 3, f"Platte: {NP} × Profil 24 cm ({pp['voll']}× drucken)", f'LED_Platte_{NP}_Profile', drei('plv'), *P04, *TURM)
    rest_t = ' + '.join(x for x in (f"{pp['rest_240']} × Profil 24 cm" if pp['rest_240'] else '', f'{len(pas)} × Passstück' if pas else '') if x)
    if rest_t:
        slice_('ledleiste_platte_profil_rest', 4, f'Platte: {rest_t} (1× drucken)', 'LED_Platte_Profile_Rest', drei('plr'), *P04)
    # Diffusoren: 6 je Platte (ein Kopf, kein Turm)
    lege('d6', 'led_diffusor.stl', [('s240', 'led_diffusor.stl', i * 35.5, 0) for i in range(6)])
    slice_('ledleiste_platte_diffusor6', 6, f"Platte: 6 × Diffusor 24 cm ({pp['diffusor6']}× drucken)", 'LED_Platte_6_Diffusoren', [f'{TMP}/d6/led_diffusor.stl:PLA:2'], *D04)


def ecken():
    pl = plan(); a = pl['a']
    pas = [int(L) for L, anz in pl['passstuecke'].items() for _ in range(anz)]
    bau('bogen', '--bogen', '68', '--a1', str(a), '--a2', str(a), '--duese', '0.4')
    slice_('ledleiste_ecke_bogen', 5, f'Ecke gewölbt {(68 + a) / 10:.1f} cm (2× drucken)'.replace('.', ','), 'LED_Ecke_gewoelbt', drei('bogen'), *P04)
    # Rest-Diffusoren auf einer Platte: Passstücke hintereinander, daneben die geraden Teile beider Ecken
    q, y = [], 0.0
    for L in pas:
        if not (TMP / f'p{L}').exists():
            bau(f'p{L}', '--knoten', '1', '--futter', '1', '--laenge', str(L), '--duese', '0.4')
        q.append((f'p{L}', 'led_diffusor.stl', -33.0, y)); y += L + 4      # Diffusor liegt im Bau bei x = 33
    q += [('bogen', 'led_diffusor.stl', 36.0, 0.0), ('bogen', 'led_diffusor.stl', 36.0, a + 8)]
    lege('drest', 'led_diffusor.stl', q)
    slice_('ledleiste_platte_diffusor_rest', 7, 'Platte: Diffusoren für Passstücke und Ecken (1× drucken)', 'LED_Platte_Diffusoren_Rest', [f'{TMP}/drest/led_diffusor.stl:PLA:2'], *D04)
    # Bogen-Diffusor steht als 0,4 mm dünne Kegelschale: nur mit Arachne wird daraus eine durchgehende Bahn
    lege('dbogen', 'led_diffusor_bogen.stl', [('bogen', 'led_diffusor_bogen.stl', 0, 0), ('bogen', 'led_diffusor_bogen.stl', 78, 0)])
    slice_('ledleiste_platte_diffusor_bogen', 8, 'Platte: 2 × Bogen-Diffusor (1× drucken)', 'LED_Platte_Bogen_Diffusor', [f'{TMP}/dbogen/led_diffusor_bogen.stl:PLA:2'],
           *DIFF, '--schicht', '0.20', '--waende', '2', '--brim', 'an', '--extra', 'wall_generator=arachne')


def zubehoer():
    bau('kappen', '--teil', 'kappen', '--duese', '0.4')
    slice_('ledleiste_kappen', 9, 'Endkappen-Set (4 Stück)', 'LED_Endkappen', [f'{TMP}/kappen/led_kappen.stl:PLA:3', f'{TMP}/kappen/led_kappen_linien.stl:PLA:4'],
           '--zusammen', '--farben', 'leer,leer,schwarz,bordeaux', '--schicht', '0.20', '--infill', '20', '--waende', '3', '--stuetzen', 'aus', '--brim', 'aus',
           '--temp', '4=215', '--extra', 'wall_generator=arachne')


def einzeln():
    bau('s240', '--knoten', '1', '--futter', '1', '--duese', '0.4')
    slice_('ledleiste_profil240', 10, 'Einzeln: Profil 24 cm (Ersatz)', 'LED_Profil_240', drei('s240'), *P04)
    slice_('ledleiste_diffusor240', 11, 'Einzeln: Diffusor 24 cm (Ersatz)', 'LED_Diffusor_240', [f'{TMP}/s240/led_diffusor.stl:PLA:2'], *D04)


def aussen():
    bau('clip', '--teil', 'clip', '--duese', '0.4')
    slice_('ledleiste_clips', 12, 'Wandclips (10 Stück)', 'LED_Clips_10', [f'{TMP}/clip/led_clips10.stl:PLA:3'],
           '--farben', 'leer,leer,schwarz', '--schicht', '0.20', '--infill', '40', '--waende', '4', '--stuetzen', 'aus', '--brim', 'an')
    bau('aussen', '--teil', 'aussenecke', '--duese', '0.4')
    slice_('ledleiste_aussenecke', 13, 'Außenecke 90°', 'LED_Aussenecke', drei('aussen'), *P04)
    slice_('ledleiste_aussenecke_diffusor', 14, 'Diffusor Außenecke', 'LED_Aussenecke_Diffusor', [f'{TMP}/aussen/led_diffusor.stl:PLA:2'], *D04)


if __name__ == '__main__':
    BLOECKE = {'test': test, 'platten': platten, 'ecken': ecken, 'zubehoer': zubehoer, 'einzeln': einzeln, 'aussen': aussen, 'test25': test25}
    was = sys.argv[1:] or ['alles']
    for w in (['test', 'platten', 'ecken', 'zubehoer', 'einzeln', 'aussen'] if 'alles' in was else was):
        BLOECKE[w]()
