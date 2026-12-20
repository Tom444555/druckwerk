"""Ligier JS50 (Bauart ab 2025) als Schlüsselanhänger, ~50 mm, eigene vereinfachte Form, ohne Marken-Logo.
Farben als Volumen in Höhenbändern (wenig Kopfwechsel): unten schwarz (Schweller, Reifen), Mitte bordeaux,
Glasdach/Fenster schwarz, Felgen + Chromleisten silber/grau, Scheinwerfer weiß.  Liegt auf dem Bett (Unterboden gefüllt) -> ohne Stützen.
python3 modelle/ligier_anhaenger.py --ziel <ordner> [--bild x.png]"""
import argparse, json, numpy as np, manifold3d as mf, trimesh
from pathlib import Path
L, B = 50.0, 25.0                     # Länge, Breite (echt ca. 3,0 x 1,5 m)
G = 7.6                               # Oberkante schwarzer Schweller
GU = 16.9                             # ab hier Glas/Dach schwarz
def CS(p): 
    p=np.asarray(p,float)
    if (np.roll(p[:,0],-1)-p[:,0])@(np.roll(p[:,1],-1)+p[:,1])>0: p=p[::-1]   # gegen den Uhrzeigersinn
    return mf.CrossSection([p])
def seite(pts,b=B,y0=0):   # Seitenprofil (x,z) über die Breite extrudieren
    return mf.Manifold.extrude(CS(pts),b).rotate([90,0,0]).translate([0,y0+b,0])
def front(pts,l=L+2,x0=-1): # Frontprofil (y,z) über die Länge
    return mf.Manifold.extrude(CS(pts),l).rotate([90,0,90]).translate([x0,0,0])
def box(x0,x1,y0,y1,z0,z1): return mf.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def zyl_y(x,z,r,y0=-1,y1=B+1,n=72): return mf.Manifold.cylinder(y1-y0,r,r,n).rotate([-90,0,0]).translate([x,y0,z])

DATEN=json.load(open(Path(__file__).with_name("ligier_daten.json")))
RAD=[tuple(r) for r in DATEN["rad"]]; RR=RAD[0][1]; RF=0.64*RR; H=24.45
DET = False   # --details: Türfugen, Türgriffe, Ladeklappe, Linsen im Scheinwerfer (ab 0,25er-Düse, Striche ≥ 0,35 mm)
def bauen():
    def rund(cs,r): return cs.offset(-r,mf.JoinType.Round).offset(r,mf.JoinType.Round)
    u=CS(DATEN["umriss"]).simplify(0.05)
    sp=mf.Manifold.extrude(rund(u,0.6),B).rotate([90,0,0]).translate([0,B,0])
    f=[(0,0),(B,0),(B,14.2),(B-0.5,15.8),(B-2.1,16.9),(B-4.6,H+0.2),(4.6,H+0.2),(2.1,16.9),(0.5,15.8),(0,14.2)]
    fp=mf.Manifold.extrude(rund(CS(f),1.2),L+4).rotate([90,0,90]).translate([-2,0,0])
    vorn=mf.CrossSection.square([L,B]).offset(-5,mf.JoinType.Round).offset(5,mf.JoinType.Round)
    hint=mf.CrossSection.square([L,B]).offset(-3,mf.JoinType.Round).offset(3,mf.JoinType.Round)
    gr=mf.Manifold.extrude(vorn,40).translate([0,0,-1])^box(-2,L/2,-2,B+2,-2,40)
    gr=gr+(mf.Manifold.extrude(hint,40).translate([0,0,-1])^box(L/2,L+2,-2,B+2,-2,40))
    k=sp^fp^gr
    # Gürtellinie (Fensterunterkante) aus der Seitenansicht, geglättet
    g=np.array(DATEN["guertel"]); z=np.convolve(np.pad(g[:,1],3,mode="edge"),np.ones(7)/7,"valid")
    z=np.interp(g[:,0],[12.5,47.5],[16.9,17.9])             # Fensterkante wie bei Toms Auto: gerade, leicht steigend
    z=np.where((g[:,2]-z<0.6)|(g[:,0]<12.5),g[:,2]+2,z)   # Motorhaube: kein Schwarz
    poly=[(x,zz) for x,zz in zip(g[:,0],z)]+[(g[-1,0]+3,z[-1]),(g[-1,0]+3,45),(g[0,0]-3,45),(g[0,0]-3,z[0])]
    glas=seite(poly,B+6,-3)
    # Öse hinten auf dem Dach
    rx=40.0; dz=np.interp(rx,g[:,0],g[:,2])
    ring=(mf.Manifold.extrude(mf.CrossSection.circle(3.3,64),2.6)+mf.Manifold.extrude(mf.CrossSection.square([6.6,3.8]).translate([-3.3,-3.8]),2.6))
    ring=(ring-mf.Manifold.extrude(mf.CrossSection.circle(1.65,48),2.6)).rotate([90,0,0]).translate([rx,B/2+1.3,dz+3.1])
    k=k+ring
    # Außenspiegel (silberne Kappe, Unterseite 45°)
    sp_=mf.Manifold()
    mx=14.6; mz=float(np.interp(mx,g[:,0],z))
    for y,d in ((0,-1),(B,1)):
        yy=y-d*1.9      # Karosserie ist dort schmaler (Tumblehome)
        sp_=sp_+mf.Manifold.hull(box(mx,mx+1.8,yy-0.05,yy+0.05,mz-3.0,mz-2.9)+box(mx,mx+1.8,yy+d*2.8-0.3,yy+d*2.8+0.3,mz-0.2,mz+1.6))
    k=k+sp_
    # Rillen um die Reifen
    for x,zr in RAD:
        for y0,y1 in ((-1,0.4),(B-0.4,B+1)):
            k=k-((zyl_y(x,zr,RR+0.35,y0,y1)-zyl_y(x,zr,RR,y0,y1))-box(-5,60,-5,30,-5,0.6))
    unten=box(-3,53,-3,B+3,-1,5.6)
    for x,zr in RAD: unten=unten+zyl_y(x,zr,RR+1.6,-3,B+3)   # Radlauf-Verbreiterungen schwarz
    schwarz=k^(unten+glas+ring)
    schwarz=schwarz+(k^box(-2,1.4,6.6,18.4,5.8,9.4))           # Grill
    schwarz=schwarz+(k^(box(48.4,53,-3,3.6,11.5,17.0)+box(48.4,53,B-3.6,B+3,11.5,17.0)))  # Rückleuchten
    if DET:   # Türfugen (schwarz, 0,35 breit, ~1 tief), Türgriff, Ladeklappe – an beiden Seiten
        fug=mf.Manifold()
        for xs in (15.6, 33.6):
            fug=fug+box(xs,xs+0.35,-3,1.0+1.9,G-0.1,17.3)+box(xs,xs+0.35,B-1.0-1.9,B+3,G-0.1,17.3)
        fug=fug+box(30.4,32.9,-3,2.6,14.3,14.95)+box(30.4,32.9,B-2.6,B+3,14.3,14.95)
        for y,d in ((-3,1),(B+3,-1)):
            fug=fug+zyl_y(37.6,13.0,0.85,min(y,y+d*5.2),max(y,y+d*5.2),48)
        schwarz=schwarz+(k^fug)
    weiss=k^(box(-2,3.0,-3,5.6,10.4,11.9)+box(-2,3.0,B-5.6,B+3,10.4,11.9))   # Scheinwerfer, um die Ecke gezogen
    silber=mf.Manifold()
    for x,zr in RAD:
        fe=(zyl_y(x,zr,RF)-zyl_y(x,zr,RF-0.9))+zyl_y(x,zr,0.9)
        for w in range(5):
            fe=fe+box(-0.45,0.45,-1,B+1,0,RF-0.2).rotate([0,w*72+18,0]).translate([x,0,zr])
        silber=silber+((fe^zyl_y(x,zr,RF))-box(-5,60,0.8,B-0.8,-5,40))
    x0,x1=RAD[0][0]+RR+2.0,RAD[1][0]-RR-2.0
    silber=silber+box(x0,x1,-3,0.7,5.6,6.2)+box(x0,x1,B-0.7,B+3,5.6,6.2)      # Chromleiste am Schweller
    for y0,y1,yv in ((1.0,6.6,6.0),(B-6.6,B-1.0,B-6.6)):                     # Chromspangen vorn
        silber=silber+box(-2,1.0,y0,y1,4.2,4.8)+box(-2,1.0,yv,yv+0.6,4.2,8.6)
    if DET:   # Linse im Scheinwerfer (grau)
        for yl in (2.8, B-2.8):
            silber=silber+mf.Manifold.cylinder(4,0.5,0.5,40).rotate([0,90,0]).translate([-2.5,yl,11.15])
    silber=(k^silber)+sp_
    weiss=weiss-silber; schwarz=schwarz-silber-weiss
    bord=k-schwarz-silber-weiss
    for m in bord.decompose():
        if 0<m.volume()<1.0: schwarz=schwarz+m; bord=bord-m
    return {"bordeaux":bord,"schwarz":schwarz,"silber":silber,"weiss":weiss}

def tm(m):
    o=m.to_mesh(); return trimesh.Trimesh(o.vert_properties[:,:3],o.tri_verts)
if __name__=="__main__":
    a=argparse.ArgumentParser(); a.add_argument("--ziel",required=True); a.add_argument("--bild"); a.add_argument("--details",type=int,default=0); a=a.parse_args()
    DET=bool(a.details)
    Z=Path(a.ziel); Z.mkdir(parents=True,exist_ok=True); T=bauen()
    for n,m in T.items():
        t=tm(m); t.export(Z/f"ligier_{n}.stl"); print(n, round(t.volume,1),"mm³ dicht",t.is_watertight, np.round(t.bounds,1).tolist())
    ks=list(T); print("Schnitte:",[(p,q,round((T[p]^T[q]).volume(),3)) for i,p in enumerate(ks) for q in ks[i+1:]])
    if a.bild:
        import pyvista as pv
        C={"bordeaux":"#7a1426","schwarz":"#1a1a1a","silber":"#b8b8b8","weiss":"#f2f2f2"}
        pl=pv.Plotter(off_screen=True,window_size=(1600,800),shape=(1,2)); pl.background_color="white"
        for s,cam in ((0,[(-60,-70,45),(25,12,12),(0,0,1)]),(1,[(110,90,40),(25,12,12),(0,0,1)])):
            pl.subplot(0,s)
            for n,m in T.items(): pl.add_mesh(pv.wrap(tm(m)),color=C[n])
            pl.camera_position=cam
        pl.screenshot(a.bild)
