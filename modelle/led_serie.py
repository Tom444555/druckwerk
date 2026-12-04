#!/usr/bin/env python3
"""Baut und slict das ganze Projekt „LED-Leiste Keltenzopf“ (Gruppe `ledleiste`) neu – nach jeder Maßänderung
in `led_winkel.py` (Schenkel, Diffusor, Zopf) einmal laufen lassen, damit alle Teile wieder zueinander passen.

  python3 modelle/led_serie.py test | serie | pass | ecken | zubehoer | aussen | alles

Eckmaß und Passstücke kommen aus `modelle/led_plan.json` (vorher `python3 modelle/led_plan.py --breite … --arm …`).

Köpfe: 1 weiß (Innenhaut) · 2 transparent (Diffusor) · 3 schwarz (Profil) · 4 bordeaux (Zopf).
Test in 0,25 und in 0,4 (Dateiname „…_Duese_04“), alles Weitere für die 0,4-mm-Düse.
Ältere Ordner desselben Namens (anderes Datum) danach mit `git rm -r` entfernen.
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
    return [f'{TMP / d}/led_futter.stl:PLA:1', f'{TMP / d}/led_profil.stl:PLA:3', f'{TMP / d}/led_zopf.stl:PLA:4']


PROFIL = ['--zusammen', '--farben', 'weiss,leer,schwarz,bordeaux', '--infill', '15', '--waende', '3', '--stuetzen', 'aus', '--brim', 'aus', '--temp', '4=215']
P04 = PROFIL + ['--schicht', '0.20', '--extra', 'wall_generator=arachne']
DIFF = ['--farben', 'leer,transparent', '--infill', '100', '--stuetzen', 'aus', '--temp', '2=220']
D04 = DIFF + ['--schicht', '0.20', '--brim', 'aus']


def test():
    bau('t25', '--knoten', '1', '--futter', '1', '--laenge', '60', '--duese', '0.25')
    slice_('ledleiste_profil60', 1, 'Test: Profil 6 cm', 'LED_Test_Profil_60', drei('t25'), *PROFIL, '--duese', '0.25', '--schicht', '0.14', '--detail')
    slice_('ledleiste_diffusor60', 2, 'Test: Diffusor 6 cm', 'LED_Test_Diffusor_60', [f'{TMP}/t25/led_diffusor.stl:PLA:2'], *DIFF, '--duese', '0.25', '--schicht', '0.12', '--brim', 'aus')
    bau('t40', '--knoten', '1', '--futter', '1', '--laenge', '60', '--duese', '0.4')
    slice_('ledleiste_profil60_duese04', 3, 'Test 0,4: Profil 6 cm', 'LED_Test_Profil_60_Duese_04', drei('t40'), *P04)
    slice_('ledleiste_diffusor60_duese04', 4, 'Test 0,4: Diffusor 6 cm', 'LED_Test_Diffusor_60_Duese_04', [f'{TMP}/t40/led_diffusor.stl:PLA:2'], *D04)


def serie():
    bau('s240', '--knoten', '1', '--futter', '1', '--duese', '0.4')
    slice_('ledleiste_profil240', 5, 'Profil 24 cm', 'LED_Profil_240', drei('s240'), *P04)
    slice_('ledleiste_diffusor240', 6, 'Diffusor 24 cm', 'LED_Diffusor_240', [f'{TMP}/s240/led_diffusor.stl:PLA:2'], *D04)


def plan():
    """Eckmaß und Passstücke aus dem Stückplan (modelle/led_plan.py schreibt led_plan.json)."""
    f = ROOT / 'modelle' / 'led_plan.json'
    pl = json.loads(f.read_text()) if f.exists() else {'a': 30.0, 'passstuecke': {}}
    return pl['a'], sorted(int(k) for k in pl['passstuecke'])


def passstuecke():
    for i, L in enumerate(plan()[1]):
        bau(f'p{L}', '--knoten', '1', '--futter', '1', '--laenge', str(L), '--duese', '0.4')
        slice_(f'ledleiste_profil{L}', 7 + 2 * i, f'Passstück {L / 10:g} cm', f'LED_Profil_{L}', drei(f'p{L}'), *P04)
        slice_(f'ledleiste_diffusor{L}', 8 + 2 * i, f'Diffusor {L / 10:g} cm', f'LED_Diffusor_{L}', [f'{TMP}/p{L}/led_diffusor.stl:PLA:2'], *D04)


def ecken():
    a, pas = plan()
    nr = 7 + 2 * len(pas)
    bau('bogen', '--bogen', '68', '--a1', str(a), '--a2', str(a), '--duese', '0.4')
    slice_('ledleiste_ecke_bogen', nr, f'Ecke gewölbt {(68 + a) / 10:.1f} cm'.replace('.', ','), 'LED_Ecke_gewoelbt', drei('bogen'), *P04)
    slice_('ledleiste_ecke_diffusor_flach', nr + 1, 'Ecke: Diffusor gerade Teile', 'LED_Ecke_Diffusor_gerade', [f'{TMP}/bogen/led_diffusor.stl:PLA:2'], *D04)
    # Bogen-Diffusor steht als 0,4 mm dünne Kegelschale: nur mit Arachne wird daraus eine durchgehende Bahn
    slice_('ledleiste_ecke_diffusor_bogen', nr + 2, 'Ecke: Diffusor Bogen', 'LED_Ecke_Diffusor_Bogen', [f'{TMP}/bogen/led_diffusor_bogen.stl:PLA:2'],
           *DIFF, '--schicht', '0.20', '--waende', '2', '--brim', 'an', '--extra', 'wall_generator=arachne')


def aussen():
    nr = 12 + 2 * len(plan()[1])
    bau('aussen', '--teil', 'aussenecke', '--duese', '0.4')
    slice_('ledleiste_aussenecke', nr, 'Außenecke 90°', 'LED_Aussenecke', drei('aussen'), *P04)
    slice_('ledleiste_aussenecke_diffusor', nr + 1, 'Diffusor Außenecke', 'LED_Aussenecke_Diffusor', [f'{TMP}/aussen/led_diffusor.stl:PLA:2'], *D04)


def zubehoer():
    bau('kappen', '--teil', 'kappen', '--duese', '0.4')
    nr = 10 + 2 * len(plan()[1])
    slice_('ledleiste_kappen', nr, 'Endkappen-Set (4 Stück)', 'LED_Endkappen', [f'{TMP}/kappen/led_kappen.stl:PLA:3', f'{TMP}/kappen/led_kappen_linien.stl:PLA:4'],
           '--zusammen', '--farben', 'leer,leer,schwarz,bordeaux', '--schicht', '0.20', '--infill', '20', '--waende', '3', '--stuetzen', 'aus', '--brim', 'aus',
           '--temp', '4=215', '--extra', 'wall_generator=arachne')
    bau('clip', '--teil', 'clip', '--duese', '0.4')
    slice_('ledleiste_clips', nr + 1, 'Wandclips (10 Stück)', 'LED_Clips_10', [f'{TMP}/clip/led_clips10.stl:PLA:3'],
           '--farben', 'leer,leer,schwarz', '--schicht', '0.20', '--infill', '40', '--waende', '4', '--stuetzen', 'aus', '--brim', 'an')


if __name__ == '__main__':
    was = sys.argv[1:] or ['alles']
    for w in (['test', 'serie', 'pass', 'ecken', 'zubehoer', 'aussen'] if 'alles' in was else was):
        {'test': test, 'serie': serie, 'pass': passstuecke, 'ecken': ecken, 'zubehoer': zubehoer, 'aussen': aussen}[w]()
