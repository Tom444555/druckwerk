// „Loopsmiths“ – eigener Mini-Verstärker als Plektrumhalter (12 Fächer), Eigenentwurf
// Jedes Bauteil einzeln exportierbar:  openscad -D 'teil="korpus"' -o korpus.stl loopsmiths_amp.scad
// Farben werden danach in werkzeug/loopsmiths_farben.py zusammengesetzt (Überschneidungen werden abgezogen).
use <../schriften/Pacifico-Regular.ttf>
use <../schriften/Oswald.ttf>

teil = "vorschau";
$fn = 48;

// ---------- Maße (mm) ----------
B = 84;  T = 55;  H = 48;       // Korpus Breite (X), Tiefe (Y), Höhe (Z) – außen mit Ecken ca. 88 mm breit
R = 4.5;                        // Kantenradius
fuss = 0;                       // Korpus steht direkt auf der Druckplatte (Füße nur als Ring-Andeutung)
z0 = fuss;                      // Unterkante Korpus
zt = z0 + H;                    // Oberkante Korpus
// Front (Y = 0 ist die Vorderseite)
gr_x = 36;  gr_z1 = z0 + 5;  gr_z2 = z0 + 28.5; // Lautsprecher-Fenster
gr_tief = 4.6;                                   // Tasche für die Bespannung (sitzt ca. 1,8 mm tief)
bd_z1 = z0 + 31;  bd_z2 = z0 + 41.5;  st_dz = 1.5;           // Logo-Band
// Bedienfeld oben
pf_y1 = 6.4;  pf_y2 = 21.4;  pf_x = 37;  pf_d = 1.6;
kn_y = 12.3;
paspel_y = 4.9;   // Ziernaht (Paspel) rundum hinter der Frontkante
knoepfe = [[-20,"GAIN"],[-10,"BASS"],[0,"MID"],[10,"TREBLE"],[20,"MASTER"]];
x_buchse = -30.5;  x_schalter = 28.6;  x_lampe = 33.6;   // Eingang, Kippschalter, Lampe
sch_z = z0 + 34;                                          // Typenschild hinten (Mitte)
// Plektrum-Fächer
f_anz = 8;  f_teil = 8.4;  f_b = 2.4;  f_y1 = 23.6;  f_y2 = 51.6;  f_tief = 21;   // 8 Fächer, 28 mm lang
f_n2 = 0;  f_b2 = 3.3;  f_y2b = -1;  f_y1b = -1;   // f_y1b > 0: Anfang der breiten Fächer (mittig zu den langen setzen)
   // f_y2b > 0: die breiten Fächer enden dort (kürzer, vorn bündig mit den anderen)   // die ersten f_n2 Fächer (von vorn gesehen links) mit Breite f_b2 – für dicke Plektren (Toms Wunsch 20.12.2026)

// ---------- Hilfsmodule ----------
module rundbox(b,t,h,r){ hull() for(x=[-b/2+r,b/2-r], y=[r,t-r], z=[r,h-r]) translate([x,y,z]) sphere(r); }
module rundplatte(b,t,d,r){ hull() for(x=[-b/2+r,b/2-r], y=[-t/2+r,t/2-r]) translate([x,y,0]) cylinder(r=r,h=d); }
// Kreuzschlitz-Linsenkopfschraube, Achse +Z
module schraube(d=2.6){
  difference(){ scale([1,1,0.45]) sphere(d/2, $fn=24);
    for(a=[0,90]) rotate([0,0,a]) translate([0,0,d*0.18]) cube([d*0.8,d*0.16,d], center=true);
    translate([0,0,-d]) cube(2*d, center=true); }
}

// ---------- Korpus (schwarz) ----------
module korpus_ausschnitte(){   // alles, was aus dem Korpus herausgenommen wird (für die Lederhaut)
    // Lautsprecher-Tasche
    translate([-gr_x,-1,gr_z1]) cube([2*gr_x, gr_tief+1, gr_z2-gr_z1]);
    // Tasche für das versenkte Logo-Band
    translate([0, 0.7, (bd_z1+bd_z2)/2]) rotate([90,0,0]) rundplatte(2*gr_x, bd_z2-bd_z1, 2, 2);
    // Plektrum-Fächer mit Einführtrichter
    for(i=[0:f_anz-1]) let(x = -(f_anz-1)*f_teil/2 + i*f_teil, f_b = (i < f_n2) ? f_b2 : f_b, f_y2 = (i < f_n2 && f_y2b > 0) ? f_y2b : f_y2, f_y1 = (i < f_n2 && f_y1b > 0) ? f_y1b : f_y1) {
      hull(){ translate([x-f_b/2, f_y1, zt-f_tief]) cube([f_b, f_y2-f_y1, 1]);
              translate([x-f_b/2, f_y1, zt-3]) cube([f_b, f_y2-f_y1, 0.1]); }
      hull(){ translate([x-f_b/2, f_y1, zt-3]) cube([f_b, f_y2-f_y1, 0.1]);
              translate([x-f_b/2-0.9, f_y1-0.9, zt+0.01]) cube([f_b+1.8, f_y2-f_y1+1.8, 0.1]); }
    }
    // Rückseite: Lüftungsschlitze
    for(i=[0:5]) translate([-24, T-1.6, z0+6+i*3.6]) rundschlitz(48, 1.6);
    hinten_loecher();
    // Rückseite: Kabeldurchführung
    translate([31, T-3, z0+9]) rotate([-90,0,0]) cylinder(d=3.8, h=5);
}
module korpus_dazu(){ for(s=[-1,1]) seitengriff_riemen(s); }
module korpus(){
  difference(){
    translate([0,0,z0]) rundbox(B,T,H,R);
    korpus_ausschnitte();
  }
  korpus_dazu();
}
module rundschlitz(l, h){ hull(){ translate([h/2,0,0]) rotate([-90,0,0]) cylinder(d=h, h=3, $fn=16);
                                  translate([l-h/2,0,0]) rotate([-90,0,0]) cylinder(d=h, h=3, $fn=16); } }

// ---------- Lautsprecher: Stoff (rot) + Lochgitter (schwarz) + Keder (weiß) ----------
module stoff(){   // Bespannung hinten in der Tasche, mit feiner Webstruktur
  translate([-gr_x, 3.6, gr_z1]) cube([2*gr_x, 1.01, gr_z2-gr_z1]);
  for(z=[gr_z1+0.6:0.9:gr_z2-0.5]) translate([-gr_x, 3.35, z]) cube([2*gr_x, 0.3, 0.35]);
}
gl_r = 1.3;  gl_p = 3.15;   // Sechskant-Löcher: Umkreisradius, Raster
// Korbgeflecht-Bespannung: schwarzer Fadengrund mit senkrechten Fäden + helle Kissen im Versatz
gw_px = 4.0;  gw_pz = 3.0;      // Raster der Kissen (X, Z)
gw_kb = 2.8;  gw_kh = 1.6;      // Kissengröße
gw_front = 1.8;                 // Vorderkante der Kissen (Abstand zur Korpusfront)
gw_web = 0;   // 1 = Korbgeflecht (20.12.2026, für die 0,25er-Düse) statt Kissen
gw_c = 3.0;  gw_s = 0.95;  gw_g = 0.6;   // Zelle, Strangbreite, Lücke zwischen den zwei Strängen einer Zelle
module gitter(){   // schwarz: Grund + Fadenbündel
  translate([-gr_x, gw_front+0.45, gr_z1]) cube([2*gr_x, gr_tief-gw_front-0.44, gr_z2-gr_z1]);
  if (!gw_web)
  for(row=[0:floor((gr_z2-gr_z1)/gw_pz)], col=[-1:ceil(2*gr_x/gw_px)])
    let(x = -gr_x + col*gw_px + (row%2)*gw_px/2 + gw_px/2, z = gr_z1 + row*gw_pz + gw_pz/2)
      intersection(){
        translate([-gr_x, 0, gr_z1]) cube([2*gr_x, 10, gr_z2-gr_z1]);
        for(dx=[-0.55,0,0.55]) translate([x+dx, gw_front+0.45, z-gw_pz/2-0.2]) rotate([-90,0,0])
          hull(){ cylinder(d=0.42, h=0.01, $fn=8); translate([0,-gw_pz-0.4,0]) cylinder(d=0.42, h=0.01, $fn=8);
                  translate([0,0,-0.35]) cylinder(d=0.3, h=0.01, $fn=8); translate([0,-gw_pz-0.4,-0.35]) cylinder(d=0.3, h=0.01, $fn=8); }
      }
}
// ein Strang des Geflechts: liegt auf dem Grund (y = gw_front+0.45), steht 0,5 vor, Unterseite 45° (stützfrei stehend)
module strang(x1, z1, x2, z2){ hull(){ translate([x1, gw_front+0.45, z1]) cube([x2-x1, 0.05, z2-z1]);
                                       translate([x1, gw_front-0.05, z1+0.5]) cube([x2-x1, 0.05, max(0.05, z2-z1-0.5)]); } }
module gitter_kissen(){   // weiß: gewölbte Kissen bzw. Korbgeflecht
  if (gw_web) {
    nx = floor((2*gr_x-0.6)/gw_c); nz = floor((gr_z2-gr_z1-0.6)/gw_c);
    x0 = -nx*gw_c/2; z00 = (gr_z1+gr_z2)/2 - nz*gw_c/2; m = (gw_c - 2*gw_s - gw_g)/2;
    for(i=[0:nx-1], j=[0:nz-1]) let(x = x0+i*gw_c, z = z00+j*gw_c)
      if ((i+j)%2==0) for(k=[0,1]) strang(x+0.25, z+m+k*(gw_s+gw_g), x+gw_c-0.25, z+m+k*(gw_s+gw_g)+gw_s);   // waagrecht
      else            for(k=[0,1]) strang(x+m+k*(gw_s+gw_g), z+0.25, x+m+k*(gw_s+gw_g)+gw_s, z+gw_c-0.25);   // senkrecht
  } else
  intersection(){
    translate([-gr_x+0.3, 0, gr_z1+0.3]) cube([2*gr_x-0.6, 10, gr_z2-gr_z1-0.6]);
    for(row=[0:floor((gr_z2-gr_z1)/gw_pz)], col=[-1:ceil(2*gr_x/gw_px)])
      let(x = -gr_x + col*gw_px + (row%2)*gw_px/2 + gw_px, z = gr_z1 + row*gw_pz + gw_pz/2)
        translate([x, gw_front+0.5, z]) hull(){
          for(sx=[-1,1]) translate([sx*(gw_kb/2-gw_kh/2), 0, 0]) scale([1, 0.55, 1]) sphere(gw_kh/2, $fn=16);
          translate([0, 0.6, 0]) cube([gw_kb, 0.1, gw_kh], center=true);
        }
  }
}
module keder_rahmen(x1,z1,x2,z2,y,d=1.3,r=2.5){   // runder Keder um ein Rechteck (in XZ-Ebene)
  for(p=[[x1+r,z1,x2-r,z1],[x1+r,z2,x2-r,z2]]) hull(){ translate([p[0],y,p[1]]) sphere(d/2,$fn=16); translate([p[2],y,p[3]]) sphere(d/2,$fn=16); }
  for(p=[[x1,z1+r,x1,z2-r],[x2,z1+r,x2,z2-r]]) hull(){ translate([p[0],y,p[1]]) sphere(d/2,$fn=16); translate([p[2],y,p[3]]) sphere(d/2,$fn=16); }
  for(c=[[x1+r,z1+r,180],[x2-r,z1+r,270],[x2-r,z2-r,0],[x1+r,z2-r,90]])
    translate([c[0],y,c[1]]) rotate([90,0,0]) rotate([0,0,c[2]]) rotate_extrude(angle=90,$fn=24) translate([r,0]) circle(d/2,$fn=16);
}
module keder(){ keder_rahmen(-gr_x-0.6, gr_z1-0.6, gr_x+0.6, gr_z2+0.6, 0.15); }

// ---------- Logo-Band (rot) + Schriftzug (weiß) ----------
module band(){
  difference(){
    translate([0, 2.3, (bd_z1+bd_z2)/2]) rotate([90,0,0]) rundplatte(2*gr_x, bd_z2-bd_z1, 1.75, 2);   // Vorderseite bei y=0.55 (versenkt, deckt die Tasche ganz)
  }
  // feine Zierlinien oben/unten (rot, erhaben)
}
// Schrift BÜNDIG im Band (Vorderseite y=0.55, 1,2 tief eingelegt): stand früher 1,1 erhaben vor – stehend gedruckt hingen
// die Buchstaben-Unterkanten frei und wurden zu Fadengewirr (Toms Druck 20.12.2026, 40-mm-Fassung).
logo_v = 0.53;  logo_t = 1.2;
schild_klein = true;  schild_neu = 0;   // schild_neu = 1: kräftigere Schrift, kurze zweite Zeile (0,25er-Düse)   // kleine Zeile auf dem Typenschild – unter ~70 mm Höhe mit 0,4er-Düse nicht druckbar (-D schild_klein=false)
module logo(){ translate([0, logo_v + logo_t, 0]) rotate([90,0,0]) linear_extrude(logo_t) logo_2d(); }

logo_rd = 0;  logo_s = 6.6;  logo_dz = 0;   // Schriftgröße / Höhenversatz – mit Rand muss alles im Band bleiben   // > 0: schwarzer Rand dieser Breite um Schriftzug und Schwung (bündig im Band)
module logo_2d(){ translate([0, (bd_z1+bd_z2)/2 - 2.0*logo_s/6.6 + logo_dz]) text("Loopsmiths", size=logo_s, font="Pacifico", halign="center", valign="baseline");
                  translate([0, bd_z1+1.7+logo_dz+(6.6-logo_s)*0.25]) hull(){ translate([-21*logo_s/6.6,0]) circle(0.45,$fn=12); translate([21*logo_s/6.6,0.25]) circle(0.6,$fn=12); } }
module logo_rand(){ if (logo_rd > 0) translate([0, logo_v + logo_t, 0]) rotate([90,0,0]) linear_extrude(logo_t)
                      difference(){ offset(r=logo_rd) logo_2d(); offset(delta=0.01) logo_2d(); } }

// ---------- Ecken-Schoner (weiß) mit Schrauben ----------
module ecken(){
  for(sx=[-1,1], sy=[0,1], sz=[0,1]) let(cx = sx*(B/2-R), cy = sy ? T-R : R, cz = sz ? zt-R : z0+R)
    difference(){
      intersection(){ translate([cx,cy,cz]) sphere(R+0.8, $fn=40);
        translate([sx>0 ? cx-1.2 : cx-20+1.2, sy ? cy-1.2 : cy-20+1.2, sz ? cz-1.2 : cz-20+1.2]) cube(20); }
      translate([0,0,z0]) rundbox(B,T,H,R);
    }
}
module ecken_schrauben(){
  for(sx=[-1,1], sz=[0,1]) let(cx = sx*(B/2-R), cz = sz ? zt-R : z0+R)
    translate([cx + sx*1.9, -0.25, cz + (sz?1.9:-1.9)]) rotate([90,0,0]) schraube(1.8);
}

// ---------- Bedienfeld (weiß) mit Beschriftung/Skalen (schwarz) ----------
module panel(){ translate([0,(pf_y1+pf_y2)/2,zt-pf_d+0.3]) rundplatte(2*pf_x, pf_y2-pf_y1, pf_d, 1.5); }
skala_fein = 0;   // 1 = kräftigere Teilstriche, ohne die winzigen Zahlen 0/10 (für kleine Maßstäbe)
module panel_druck(){   // schwarze Einlagen, 0.6 mm tief, bündig mit der Oberfläche
  zz = zt+0.3-0.6;
  for(k=knoepfe){
    for(i=[0:10]) let(a = -135 + i*27) translate([k[0], kn_y, zz]) rotate([0,0,-a]) translate([-0.2, 3.9, 0])
      linear_extrude(0.6) square(skala_fein ? [i%5==0 ? 0.62 : 0.46, i%5==0 ? 1.45 : 0.95] : [i%5==0 ? 0.5 : 0.42, i%5==0 ? 1.1 : 0.8]);
    if (!skala_fein) translate([k[0], kn_y-0.0, zz]) for(n=[0,10]) let(a=-135+n*27) rotate([0,0,-a]) translate([0,5.8,0]) rotate([0,0,a])
      linear_extrude(0.6) text(n==0?"0":"10", size=1.3, font="Oswald", halign="center", valign="center");
    translate([k[0], kn_y+7.0, zz]) linear_extrude(0.6) text(k[1], size=1.9, font="Oswald", halign="center", valign="center");
  }
  translate([x_buchse, kn_y+7.0, zz]) linear_extrude(0.6) text("INPUT", size=1.7, font="Oswald", halign="center", valign="center");
  translate([x_schalter, kn_y+7.0, zz]) linear_extrude(0.6) text("ON", size=1.7, font="Oswald", halign="center", valign="center");
  translate([x_lampe+0.4, kn_y+7.0, zz]) linear_extrude(0.6) text("PWR", size=1.4, font="Oswald", halign="center", valign="center");
}

// ---------- Regler: Rock (schwarz, Skala), Knopf (weiß, geriffelt), Kappe (rot), Zeiger (schwarz) ----------
kn_h = 4.6;  kn_d = 5.6;
module regler_rock(){ for(k=knoepfe) translate([k[0],kn_y,zt+0.3]) { cylinder(d1=6.9, d2=6.6, h=0.9);
    for(i=[0:23]) rotate([0,0,i*15]) translate([3.25,0,0.45]) cube([0.45,0.35,0.9], center=true); } }
module regler_knopf(){ for(k=knoepfe) translate([k[0],kn_y,zt+1.2]) difference(){
    union(){ cylinder(d1=kn_d+0.3, d2=kn_d-0.5, h=kn_h);
             // Riffelung
             for(i=[0:23]) rotate([0,0,i*15]) translate([kn_d/2-0.15,0,0]) cylinder(d1=0.7, d2=0.45, h=kn_h-0.8, $fn=8); }
    // Mulde für die Kappe
    translate([0,0,kn_h-0.5]) cylinder(d=3.2, h=1);
    // Zeigernut
    translate([0, kn_d/4+0.3, kn_h-0.4]) cube([0.7, kn_d/2+0.6, 1], center=true);
  } }
module regler_kappe(){ for(k=knoepfe) translate([k[0],kn_y,zt+1.2+kn_h-0.5]) { cylinder(d=3.2, h=0.5); translate([0,0,0.5]) scale([1,1,0.25]) sphere(1.6,$fn=32); } }
module regler_zeiger(){ for(k=knoepfe) translate([k[0], kn_y + kn_d/4+0.3, zt+1.2+kn_h-0.4]) translate([0,0,0.2]) cube([0.7, kn_d/2-0.2, 0.6], center=true); }

// ---------- Buchse, Schalter, Lampe ----------
module buchse_schwarz(){ translate([x_buchse,kn_y,zt+0.3]) difference(){ cylinder(d=5.6, h=1.0, $fn=6); translate([0,0,-1]) cylinder(d=2.7,h=5); } }
module buchse_weiss(){ translate([x_buchse,kn_y,zt+1.3]) difference(){ cylinder(d=4.0, h=1.3); translate([0,0,-1]) cylinder(d=2.5,h=5);
    for(i=[0:11]) rotate([0,0,i*30]) translate([2.0,0,0.65]) cube([0.4,0.3,1.4],center=true); } }
module buchse_loch(){ translate([x_buchse,kn_y,zt-2.5]) cylinder(d=2.7,h=5.2); }
module schalter_schwarz(){ translate([x_schalter,kn_y,zt+0.3]) cylinder(d=4.6, h=1.1, $fn=6); }
module schalter_weiss(){ translate([x_schalter,kn_y,zt+1.4]) { cylinder(d=3.0,h=0.9);
    translate([0,0,0.9]) rotate([18,0,0]) { cylinder(d1=1.4, d2=1.1, h=4.4, $fn=20); translate([0,0,4.4]) sphere(0.75,$fn=16); } } }
module lampe_weiss(){ translate([x_lampe,kn_y,zt+0.3]) difference(){ cylinder(d=3.8,h=0.9); translate([0,0,-1]) cylinder(d=2.5,h=3); } }
module lampe_rot(){ translate([x_lampe,kn_y,zt+0.3]) { cylinder(d=2.5,h=0.9); translate([0,0,0.9]) scale([1,1,0.8]) sphere(1.25,$fn=24); } }

// ---------- Seitengriffe: Riemen (schwarz) + Endkappen (weiß) ----------
module seitengriff_riemen(s){
  translate([s*(B/2-0.6), T/2, z0+H-14]) rotate([0,s*90,0]) {
    // Riemen mit leichtem Bogen
    hull(){ for(y=[-12,12]) translate([0,y,0]) cylinder(d=5.4, h=1.6); }
    translate([0,0,1.2]) hull(){ for(y=[-9.5,9.5]) translate([0,y,0]) scale([1,1,0.6]) cylinder(d=4.6, h=2.4); }
  }
}
module seitengriff_kappen(){
  for(s=[-1,1], y=[-12,12]) translate([s*(B/2-0.6), T/2+y, z0+H-14]) rotate([0,s*90,0]) {
    translate([0,0,1.1]) cube([7,6,2.6],center=true);
    for(d=[-2,2]) translate([d,0,2.4]) schraube(1.6);
  }
}

// ---------- Rückseite: Typenschild (rot) + Schrift/Schrauben (weiß) ----------
schild_bd = 0;   // 1: Typenschild bündig in der Rückwand (stehend gedruckt hing die Unterkante als Fadengewirr, Toms Druck 21.12.2026)
sb_dy = schild_bd ? -0.78 : 0;
module typenschild(){ translate([0,T-0.6+sb_dy,sch_z]) rotate([-90,0,0]) rundplatte(46, 10, 1.4, 1.5); }
module typenschild_text(){
  // Schrift BÜNDIG im Schild (Schildrücken y=T+0.8, 1,0 tief) – erhaben wurde sie stehend gedruckt zum Klumpen (Toms Druck 20.12.2026)
  translate([0,T+0.82-1.0+sb_dy,sch_z+1.8]) rotate([90,0,180]) linear_extrude(1.0)
    offset(delta = schild_neu ? 0.1 : 0) text("LOOPSMITHS", size=3.2, font="Oswald", halign="center", valign="center", spacing=1.25);
  if (schild_klein && schild_neu) translate([0,T+0.82-1.0+sb_dy,sch_z-2.5]) rotate([90,0,180]) linear_extrude(1.0)
    offset(delta=0.15) text("PICK AMP  ·  HANDMADE", size=2.3, font="Oswald", halign="center", valign="center", spacing=1.1);
  else if (schild_klein) translate([0,T+0.82-1.0,sch_z-2.6]) rotate([90,0,180]) linear_extrude(1.0)
    text("PICK AMP 8  ·  HANDMADE  ·  No. 001", size=1.6, font="Oswald", halign="center", valign="center");
  intersection(){
    union(){
      for(x=[-20.5,20.5]) translate([x, T+0.7+sb_dy, sch_z]) rotate([-90,0,0]) schraube(1.8);
      for(x=[-(B/2-7),B/2-7], z=[z0+6.5, zt-6.5]) translate([x, T-0.1+(schild_bd ? -0.5 : 0), z]) rotate([-90,0,0]) schraube(2.0);
    }
    translate([-B, -T, z0-5]) cube([2*B, (schild_bd ? 2*T+0.02 : 3*T), H+20]);
  }
}

// ---------- Paspel (weiß): Ziernaht rundum hinter der Frontkante ----------
module paspel(){
  intersection(){
    translate([0,0,z0]) translate([0,-0.45,-0.45]) rundbox_o(B+0.9, T+0.9, H+0.9, R+0.45);
    translate([-B, paspel_y-0.55, -5]) cube([2*B, 1.1, H+20]);
  }
}
module rundbox_o(b,t,h,r){ hull() for(x=[-b/2+r,b/2-r], y=[r,t-r], z=[r,h-r]) translate([x,y,z]) sphere(r, $fn=40); }

// ---------- Nähte (weiß): feine Stiche, halb eingebettet ----------
stich_p = 1.8;  stich_l = 1.0;  stich_d = 0.5;
module stichlinie(a, b){   // a, b: Punkte auf der Oberfläche
  l = norm(b-a);  n = floor(l/stich_p);  u = (b-a)/l;
  for(i=[0:n-1]) let(m = a + u*(i*stich_p + stich_p/2))
    hull(){ translate(m - u*stich_l/2) sphere(stich_d/2, $fn=10); translate(m + u*stich_l/2) sphere(stich_d/2, $fn=10); }
}
module stichlinie2(a, b, p, l, d){
  ln = norm(b-a);  n = max(1, floor(ln/p));  u = (b-a)/ln;  pp = ln/n;
  for(i=[0:n-1]) let(m = a + u*(i*pp + pp/2))
    hull(){ translate(m - u*l/2) sphere(d/2, $fn=12); translate(m + u*l/2) sphere(d/2, $fn=12); }
}
// Nähte rund um die Fächer (weiß), vorn am Bedienfeld abgeschnitten – Toms Wunsch 20.12.2026
f_naht = 0;  fn_ab = 0.8;  fn_p = 2.0;  fn_l = 1.2;  fn_d = 0.7;
module f_naht(){ if (f_naht > 0) intersection(){
  for(i=[0:f_anz-1]) let(x = -(f_anz-1)*f_teil/2 + i*f_teil, b = (i < f_n2) ? f_b2 : f_b,
                         y2 = (i < f_n2 && f_y2b > 0) ? f_y2b : f_y2, y1 = (i < f_n2 && f_y1b > 0) ? f_y1b : f_y1,
                         ox = b/2 + 0.9 + f_rb + fn_ab, oy0 = y1 - 0.9 - f_rb - fn_ab, oy1 = y2 + 0.9 + f_rb + fn_ab, z = zt + 0.02) {
    stichlinie2([x-ox, oy0, z], [x-ox, oy1, z], fn_p, fn_l, fn_d);
    stichlinie2([x+ox, oy0, z], [x+ox, oy1, z], fn_p, fn_l, fn_d);
    stichlinie2([x-ox+0.6, oy1, z], [x+ox-0.6, oy1, z], fn_p, fn_l, fn_d);
    stichlinie2([x-ox+0.6, oy0, z], [x+ox-0.6, oy0, z], fn_p, fn_l, fn_d);
  }
  translate([-B, pf_y2 + 0.3, z0 - 1]) cube([2*B, T, H + 10]);
} }
module naehte(){
  // vorne über dem Logo-Band
  stichlinie([-gr_x, -0.02, bd_z2+st_dz], [gr_x, -0.02, bd_z2+st_dz]);
  // oben: zwischen Bedienfeld und Fächern, seitlich an der Oberseite
  if (f_naht == 0) stichlinie([-(B/2-9), (pf_y2+f_y1)/2, zt+0.02], [B/2-9, (pf_y2+f_y1)/2, zt+0.02]);
  for(sx=[-1,1]) stichlinie([sx*(B/2-5.4), paspel_y+2, zt+0.02], [sx*(B/2-5.4), T-6, zt+0.02]);
  // Seiten: hinter der Paspel senkrecht
  for(sx=[-1,1]) stichlinie([sx*(B/2+0.02), paspel_y+1.9, z0+6], [sx*(B/2+0.02), paspel_y+1.9, zt-6]);
  // hinten: rund um das Typenschild
  for(z=[sch_z-6.8, sch_z+6.8]) stichlinie([-25, T+0.02, z], [25, T+0.02, z]);
}

// ---------- Chrom-Rahmen um die Fächer (grau, bündig) ----------
f_rb = 0;   // > 0: Rahmenbreite
module f_rahmen(){ if (f_rb > 0)
  for(i=[0:f_anz-1]) let(x = -(f_anz-1)*f_teil/2 + i*f_teil, b = (i < f_n2) ? f_b2 : f_b, y2 = (i < f_n2 && f_y2b > 0) ? f_y2b : f_y2, y1 = (i < f_n2 && f_y1b > 0) ? f_y1b : f_y1)
    translate([x, (y1+y2)/2, zt-0.8]) linear_extrude(0.85) difference(){
      offset(r=0.6) square([b+1.8+2*f_rb-1.2, y2-y1+1.8+2*f_rb-1.2], center=true);
      offset(r=0.3) square([b+1.8-0.6+0.02, y2-y1+1.8-0.6+0.02], center=true); } }
// ---------- Anschlüsse hinten: Buchsen (grau), Beschriftung (weiß), Loch (schwarz) ----------
hb = 0;   // 1 = Buchsen IN/OUT hinten rechts über der Kabeldurchführung
hb_x = 31;  hb_z = [z0+16.5, z0+25];  hb_t = ["OUT", "IN"];
module hinten_buchsen(){ if (hb) for(z=hb_z) translate([hb_x, T+0.02, z]) rotate([90,0,0]) difference(){ cylinder(d=4.0, h=0.9, $fn=40); translate([0,0,-1]) cylinder(d=2.2, h=3, $fn=32); } }
module hinten_loecher(){ if (hb) for(z=hb_z) translate([hb_x, T+0.5, z]) rotate([90,0,0]) cylinder(d=2.2, h=1.3, $fn=32); }
module hinten_text(){ if (hb) for(n=[0,1]) translate([hb_x, T+0.02-0.9, hb_z[n]+3.6]) rotate([90,0,180]) linear_extrude(0.9)
    offset(delta=0.12) text(hb_t[n], size=2.2, font="Oswald", halign="center", valign="center"); }

// ---------- Ausgabe ----------
if (teil=="korpus") korpus();
else if (teil=="korpus_aus") korpus_ausschnitte();
else if (teil=="korpus_dazu") korpus_dazu();
else if (teil=="stoff") stoff();
else if (teil=="gitter") gitter();
else if (teil=="kissen") gitter_kissen();
else if (teil=="keder") keder();
else if (teil=="band") band();
else if (teil=="logo") logo();
else if (teil=="ecken") { ecken(); ecken_schrauben(); }
else if (teil=="panel") panel();
else if (teil=="panel_druck") panel_druck();
else if (teil=="rock") regler_rock();
else if (teil=="knopf") regler_knopf();
else if (teil=="kappe") regler_kappe();
else if (teil=="zeiger") regler_zeiger();
else if (teil=="buchse_s") { buchse_schwarz(); }
else if (teil=="buchse_w") buchse_weiss();
else if (teil=="buchse_loch") buchse_loch();
else if (teil=="schalter_s") schalter_schwarz();
else if (teil=="schalter_w") schalter_weiss();
else if (teil=="lampe_w") lampe_weiss();
else if (teil=="lampe_r") lampe_rot();
else if (teil=="griff_kappen") seitengriff_kappen();
else if (teil=="schild") typenschild();
else if (teil=="schild_text") typenschild_text();
else if (teil=="paspel") paspel();
else if (teil=="naehte") naehte();
else if (teil=="f_naht") f_naht();
else if (teil=="logo_rand") logo_rand();
else if (teil=="f_rahmen") f_rahmen();
else if (teil=="hinten_buchsen") hinten_buchsen();
else if (teil=="hinten_text") hinten_text();
else {
  color([0.12,0.12,0.12]) { korpus(); gitter(); panel_druck(); regler_rock(); regler_zeiger(); buchse_schwarz(); schalter_schwarz(); }
  color([0.8,0.1,0.1]) { stoff(); band(); regler_kappe(); lampe_rot(); typenschild(); }
  color([0.95,0.95,0.93]) { keder(); logo(); ecken(); ecken_schrauben(); panel(); regler_knopf(); buchse_weiss(); schalter_weiss(); lampe_weiss(); seitengriff_kappen(); typenschild_text(); }
}

echo(LS_MASSE=[B, T, H, R]);
