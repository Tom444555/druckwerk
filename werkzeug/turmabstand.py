#!/usr/bin/env python3
"""Prüft in den ersten Schichten einer .gcode, ob Wischturm und Teile (mit Rand) getrennte Inseln sind und wie weit sie auseinanderliegen.
  python3 werkzeug/turmabstand.py <datei.gcode> [schichten=10]
Lehre 11.12.2026: Rand der LED-Ecke wuchs in den Turm (Orca ordnet ohne Rand an)."""
import re, sys, numpy as np
from scipy.ndimage import label, distance_transform_edt, find_objects
g=open(sys.argv[1],errors='ignore').read().split('\n'); maxl=int(sys.argv[2]) if len(sys.argv)>2 else 10
occ=np.zeros((520,520),bool); x=y=None; lay=0
for l in g:
    if l.startswith(';LAYER_CHANGE'):
        lay+=1
        if lay>maxl: break
    if not l.startswith(('G1','G0')): continue
    mx=re.search(r'X(-?[\d.]+)',l); my=re.search(r'Y(-?[\d.]+)',l); me=re.search(r'E(-?[\d.]+)',l)
    nx=float(mx[1]) if mx else x; ny=float(my[1]) if my else y
    if me and float(me[1])>0 and x is not None and (mx or my) and l.startswith('G1'):
        n=int(np.hypot(nx-x,ny-y)*4)+2
        for t in np.linspace(0,1,n): occ[int((y+(ny-y)*t)*2),int((x+(nx-x)*t)*2)]=True
    x,y=nx,ny
lab,n=label(occ, structure=np.ones((3,3)))
sizes=np.bincount(lab.ravel())
big=[i for i in range(1,n+1) if sizes[i]>200]
print('Inseln:',len(big))
for i in big:
    sl=find_objects((lab==i).astype(int))[0]; print('  x %.1f–%.1f  y %.1f–%.1f'%(sl[1].start/2,sl[1].stop/2,sl[0].start/2,sl[0].stop/2))
if len(big)>1:
    print('kleinster Abstand mm:', round(min(( distance_transform_edt(lab!=i)[lab==j].min() for i in big for j in big if i<j))/2,1))
