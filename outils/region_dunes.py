"""Fabrique la région des Dunes en blocs simples : relief du désert et scène Godot.
Usage : python3 outils/region_dunes.py   (depuis la racine du projet), puis  godot --headless -s outils/habits.gd -- dunes
Attention : relancer ce script remplace scenes/region/dunes_region.tscn. Ensuite, python3 outils/trappe.py y repose la sortie du Grand forage."""
import blocs
from blocs import *
def hauteur(x,z):
    plat=[boite(x,z,0,1,11,11),boite(x,z,20,4,10,9),boite(x,z,-5,35,8,21,3),boite(x,z,110,0,20,13),capsule(x,z,-92,-50,-116,-50,6.5),capsule(x,z,-50,-57,-36,-55,7),boite(x,z,235,-113,4.6,18,2),boite(x,z,-40,-12.75,9,7,2),boite(x,z,-116.5,-99.5,4.5,5.5,2)]
    dunes=[boite(x,z,-50,10,30,30,10),boite(x,z,-70,-60,25,20,8),boite(x,z,-70,65,22,16,8),boite(x,z,60,15,20,20,8),capsule(x,z,-8,2,-26,6,9),capsule(x,z,-6,-4,-56,-46,12),capsule(x,z,-58,-16,-62,-44,10),capsule(x,z,-65,36,-68,54,11),capsule(x,z,28,3,44,8,8),capsule(x,z,76,11,102,0,9),capsule(x,z,-82,-72,-111,-112,10),boite(x,z,65,62,10,24,5)]
    sp=np.minimum.reduce(plat);sd=np.minimum.reduce(dunes);s=np.minimum(sp,sd)
    ond=(np.sin(x*.105+z*.05+1)*.6+np.sin(z*.13-x*.06)*.5)*2.1+(bruit(x*.09,z*.09)-.5)*1.6
    k=lisse(0,9,-sd)*lisse(-1,8,sp)*lisse(-2,10,boite(x,z,65,60,10,28,5))
    sol=ond*k
    sol=sol+5.*(1-np.clip(boite(x,z,-70,66,21,15,8)/14,0,1))
    sol=sol-10.*(1-np.clip(boite(x,z,65,70,11,16,4)/20,0,1))
    sol=np.where(boite(x,z,-5,37,8,24,3)<0,-3.*np.clip((z-12)/8,0,1),sol)
    haut=17+(bruit(x*.05,z*.05)-.5)*9+(bruit(x*.2,z*.2)-.5)*2
    h=sol+(haut-sol)*lisse(0,7,s)
    b=boite(x,z,195,-26,67,74,10);return np.where(b<0,-14+(bruit(x*.12,z*.12)-.5)*2.4,0)*(1-lisse(-5,0,b))+h*lisse(-5,0,b)
blocs.sol=hauteur
x0,x1,z0,z1=-150,275,-120,105
# ouvertures dans le relief : la faille de la dune creuse, l'arrière-salle de l'abri
def trou(x,z):return (45<x<50 and 35<z<42.5) or (-127.5<x<-120 and -57.5<z<-47.5)
ajoute(np.arange(x0,x1+.1,2.5),np.arange(z0,z1+.1,2.5),hauteur,trou)
loin=lambda x,z:15.5+(bruit(x*.02,z*.02)-.5)*16*lisse(0,60,np.maximum(np.maximum(x0-x,x-x1),np.maximum(z0-z,z-z1)))
import descente as de
# les grandes mailles du lointain s'arrêtent au bord du bassin du camp, qui a son propre relief
bz=np.unique(np.r_[np.linspace(-520,de.CZ0,10),np.linspace(de.CZ0,de.CZ1,8),np.linspace(de.CZ1,470,24)]);camp=lambda x,z:de.CX0<x<de.CX1 and de.CZ0<z<de.CZ1
for a in((np.linspace(-520,x0,16),np.linspace(-520,470,40)),(np.unique(np.r_[np.linspace(x1,de.CX1,4),np.linspace(de.CX1,640,13)]),bz),(np.unique(np.r_[np.linspace(x0,0,9),np.linspace(0,x1,14)]),np.unique(np.r_[np.linspace(-520,de.CZ0,10),np.linspace(de.CZ0,z0,8)])),(np.linspace(x0,x1,20),np.linspace(z1,470,16))):ajoute(*a,loin,camp)
# le grand hall du temple est derrière la grande porte : le sable n'y entre pas
import percer;percer.evider(blocs,[(-160.,-121.2,-9,24.5,-149.8,-100.2),(-121.3,-119.9,-9,12.9,-119,-105),(-166,-159.9,-9,9,-116.5,-107.5)])
ecrire_relief('scenes/region/terrain.obj')
de.ecrire_bassin('scenes/region/camp_terrain.obj','scenes/region/coulee.obj')
O.append('[node name="DesertCamp" type="StaticBody3D" parent="."]\nscript = ExtResource("terrain")\n\n[node name="Dessin" type="MeshInstance3D" parent="DesertCamp"]\ncast_shadow = 0\nmesh = ExtResource("camp_relief")\nmaterial_override = SubResource("mdune")\n')
# --- épave
g=groupe('E1_Cockpit');B(g,'Plancher',(1,8),(-.6,.12),(3,11),SOMBRE);B(g,'FlancG',(.6,1.2),(0,2.8),(3,11),ROUILLE);B(g,'FlancD',(7.8,8.4),(0,2.2),(4,11),ROUILLE);B(g,'Fond',(.6,8.4),(0,3),(10.6,11.4),SOMBRE);B(g,'Toit',(.6,8.4),(2.9,3.2),(6.5,11.4),ROUILLE)
inst(g,'Aile','aile',-7,1.2,6,.7,2.2,.25);inst(g,'Tole','tole',9.5,.2,-6,1.1,2);inst(g,'Reacteur','reacteur',-10,1.2,-2.2,2.2,2.2)
g=groupe('E2_Soute');B(g,'Plancher',(13,28),(-.6,.1),(-1,11),SOMBRE);B(g,'MurSud',(13,28),(0,5),(11,11.8),ROUILLE);B(g,'MurNord',(16,28),(0,7),(-1.8,-1),ROUILLE);porte(g,28,28.8,0,5,-1.8,11.8,ROUILLE,oz=(.5,6.5),oy=(0,4.2));B(g,'Toit',(20,28.8),(5,5.4),(4,11.8),ROUILLE)
for a in((21,23.4,1.4,6.6,8.4),(23.4,25,2.6,6.4,8.4),(17.6,19,1.2,-.6,.8),(25.6,27.4,1.6,-.8,.4)):B(g,'Caisse',a[:2],(0,a[2]),a[3:],COQUE)
O.append(f'[node name="MonteCharge" type="AnimatableBody3D" parent="{g}"]\ntransform = {tr(16.9,.12,8.2)}\nscript = ExtResource("montecharge")\ncourse = 0.0\nvers = "grottes"\ncode = "g10"\n');inst(g,'Caisse3D','caisse',14.6,.7,.6,.4,1.2)
g=groupe('E3_Sillon');B(g,'Fond',(-13,3),(-4,-2.95),(20.5,57),ROCHE);B(g,'BarreBasse',(-13.5,3.5),(-1.78,2.2),(27.5,29),DORE);B(g,'Rebord',(-13.5,3.5),(-.9,.1),(36,42),ROCHE);B(g,'RebordBas',(-8.8,3.5),(-3.5,-.9),(36,42),ROCHE);B(g,'RebordBas',(-13.5,-8.8),(-1.72,-.9),(36,37.4),ROCHE);B(g,'RebordBas',(-13.5,-8.8),(-3.5,-.9),(41.2,42),ROCHE);B(g,'LisereDore',(-13.5,3.5),(.1,.16),(36,36.5),DORE);B(g,'Rebord2',(-13.5,3.5),(-3.5,1.3),(47.5,57),ROCHE);B(g,'LisereDore',(-13.5,3.5),(1.3,1.36),(47.5,48),DORE);inst(g,'Reacteur','reacteur',-5,2.6,53,.4,2.6)
# --- dunes
g=groupe('D1_DuneDuTemple')
for i,(y0,y1,a,b,c,d) in enumerate(((-2,25,-160,-120,-150,-100),(25,50,-157,-124,-147,-105),(50,74,-153,-128,-142,-111),(74,112,-146,-135,-132,-120))):B(g,'Temple',(a,b),(y0,y1),(c,d),PALE)
O.append(f'[node name="GrandePorte" type="Node3D" parent="{g}"]\ntransform = {tr(-121,0,-112)}\nscript = ExtResource("porte")\ngenre = "grande"\ncle = "grande"\nvers = "temple"\ncode = "t1"\nentree = "porte"\nlumiere = Vector3(0.62, 0.60, 0.62)\n');B(g,'Jambage',(-120,-117.5),(-1,16),(-121,-118),PALE);B(g,'Jambage',(-120,-117.5),(-1,16),(-106,-103),PALE);B(g,'Linteau',(-120,-117.5),(12,16),(-118,-106),PALE);panneau(g,-117,1,-112,'La grande porte du temple. Elle ne s\'ouvre que de l\'intérieur.',7)
for x,z,l in((-90,-86,0),(-98,-79,0),(-101,-101,0),(-109,-94,0)):B(g,'Statue',(x-1,x+1),(-1,5.5),(z-1,z+1),PALE)
for a,b,c,d in((-39,-38,-58,-52),(-33,-32,-58,-52),(-39,-32,-59,-58),(-39,-32,-52,-51)):B(g,'Puits',(a,b),(-1,1.1),(c,d),PALE)
O.append(f'[node name="Margelle" type="Node3D" parent="{g}"]\ntransform = {tr(-35.5,0,-55)}\nscript = ExtResource("margelle")\n')
aig(g,-53,-74,16,2.2);aig(g,-90,-62,11,1.8)
g=groupe('D2_MerDeVerre')
for a in((-74,-4,20,2.6),(-24,37,15,2),(-30,-10,12,1.8),(-60,31,9,1.4),(-66,39,24,3),(-47,6,7,1.2)):aig(g,*a)
# le grand squelette et les arbres de foudre (dessinés par outils/mises_en_scene.py)
y=h1(-75,10);B(g,'Crane',(-79,-70.6),(y-1,y+3.2),(8,12),PALE)
for x,z,h in((-79,27,6.5),(-21,-25.5,5.5),(-9.6,12.2,4.6),(-70,-33,5.)):y=h1(x,z);B(g,'Fulgurite',(x-.22,x+.22),(y-1,y+h),(z-.22,z+.22),PALE)
g=groupe('D3_AiguillesHautes')
for n,x,z,h in(('Palier1',-58,56,8),('Palier2',-66,54,11),('Palier3',-74,54,14),('Palier4',-82,56,17),('Palier6',-73,76,20)):P(g,n,x,z,h,5,5,VERRE,h-3.5)
P(g,'Palier5',-82,75.5,17,5,9,VERRE,13.5)
P(g,'Belvedere',-64,74,23,7,7,VERRE,19);B(g,'MurDore',(-87,-84.1),(11,24.5),(53,77),DORE);panneau(g,-64,23.5,74,'Le nid des Ririrard est plus haut. Il faudra figer les débris qui tombent : outil Ancre.',4.5)
P(g,'Nid',-105,70,40,12,12,VERRE,2);aig(g,-105,70,36,6,4);aig(g,-54,70,19,2.4);aig(g,-90,66,26,3)
g=groupe('D5_DuneCreuse')
for x,z,h in((79,22,6.),(42,-3.4,5.)):y=h1(x,z);B(g,'Fulgurite',(x-.22,x+.22),(y-1,y+h),(z-.22,z+.22),PALE)
aig(g,47,28,14,2);aig(g,74,0,18,2.4);aig(g,60,-1,8,1.3)
g=groupe('D6_AbriDePierre')
B(g,'Sol',(-122,-99),(-1,.06),(-57.5,-42.5),PALE);B(g,'Toit',(-122,-99),(2.9,4.4),(-57.5,-42.5),PALE);porte(g,-101,-99.4,0,2.9,-57.5,-42.5,PALE,oz=(-51.6,-48.4),oy=(0,1.25));B(g,'Fond',(-122.5,-121),(0,2.9),(-54,-42.5),PALE);B(g,'Fond',(-122.5,-121),(1.25,2.9),(-55.5,-54),PALE);B(g,'Cote',(-122,-99),(0,2.9),(-58,-55.5),PALE);B(g,'Cote',(-122,-99),(0,2.9),(-44.5,-42),PALE)
B(g,'PetiteTable',(-113,-111.4),(0,.5),(-49,-47.6),SOMBRE);B(g,'PetitBanc',(-113,-111.6),(0,.28),(-46.9,-46.3),SOMBRE);B(g,'Etagere',(-120.8,-120),(0,1.4),(-53,-48),SOMBRE);B(g,'Seuil',(-99.4,-99),(1.25,1.5),(-52,-48),DORE)
g=groupe('D8_CanyonDesReflets')
for x,z,a in((59.5,60,.5),(70.5,67,-.55),(60,77,.35)):B(g,'Miroir',(x-3.2,x+3.2),(-10.5,-1.5),(z-.4,z+.4),VERRE,a)
B(g,'MurMince',(74.6,75.8),(-10.5,-2),(69,78),FERME);panneau(g,73,-9,73.5,'Un mur de verre très mince. L\'énigme des reflets viendra plus tard.',4.5)
# --- cimetière
g=groupe('C1_EntreeDesCoques')
for x in(100,109,118):
    B(g,'Cote',(x,x+1.2),(-1,13),(-12.5,-11),COQUE);B(g,'Cote',(x,x+1.2),(-1,13),(11,12.5),COQUE);B(g,'Arc',(x,x+1.2),(12,13.4),(-12.5,12.5),COQUE)
B(g,'Quai',(120,143),(-14,.06),(-7,7),SOMBRE)
g=groupe('C2_GrandeCoque')
for z in(-15.5,14.5):
    B(g,'Flanc',(135,185),(-8,20),(z,z+1),COQUE)
    for x in range(138,184,9):B(g,'Nervure',(x,x+1),(-8,21),((z-1,z+2)),ROUILLE)
B(g,'Pont',(135,150),(20,21),(-15.5,15.5),COQUE);B(g,'Pont',(168,185),(20,21),(-15.5,15.5),COQUE)
B(g,'MurDore',(136,162),(-3.4,6.6),(2.2,4.2),DORE);B(g,'MurDore',(136,162),(-3.4,6.6),(-4.2,-2.2),DORE);B(g,'Quai',(165,185),(-1,.05),(-7,7),SOMBRE)
for x0_,x1_,h in((137,143,3),(146,151,6),(154,160,9),(163,171,10)):B(g,'Passerelle',(x0_,x1_),(h-.7,h),(8,14.4),SOMBRE)
B(g,'SocleReacteur',(150,160),(-8,1.5),(-14.4,-8),SOMBRE);inst(g,'Reacteur','reacteur',155,4,-11.4,1.57,3.4)
g=groupe('C3_SalleDesMoteurs');B(g,'Sol',(185,205),(-2,.05),(-10,10),SOMBRE)
porte(g,184.5,185.5,0,12,-10,10,COQUE,oz=(-4,4),oy=(0,5));porte(g,204.5,205.5,0,12,-10,3,COQUE,oz=(-8,-2),oy=(0,5));porte(g,204.5,205.5,0,12,3,10,COQUE,oz=(5,7.4),oy=(0,2.4));porte(g,185,205,0,12,-10.5,-9.5,COQUE,ox=(192,198),oy=(0,5));porte(g,185,205,0,12,9.5,10.5,COQUE,ox=(191.5,198.5),oy=(0,12))
B(g,'Moteur',(193,197.5),(0,3.6),(-2.4,2.4),ROUILLE);B(g,'Abri',(188.5,190.5),(0,1.2),(3.5,6.5),COQUE);B(g,'Abri',(188.5,191),(0,1.2),(-7,-5),COQUE);B(g,'Abri',(200.5,202.5),(0,1.2),(1,4),COQUE)
barricade(g,203.2,-5.6,2.4,True);barricade(g,201.6,-8.2,2.2);barricade(g,203.3,7.6,2.2,True)
g=groupe('C4_Turbine');B(g,'Couloir',(190.5,199.5),(-1,.05),(10,18),SOMBRE);B(g,'Paroi',(190.4,191.5),(0,17),(10.5,18),COQUE);B(g,'Paroi',(198.5,199.6),(0,17),(10.5,18),COQUE);inst(g,'Presse','presse',195,2.55,14)
B(g,'Sol',(186,204),(-4,-2.95),(18,38),SOMBRE);B(g,'Mur',(185,186),(-3,8),(18,26.5),COQUE);B(g,'Mur',(185,186),(-.8,8),(26.5,28.5),COQUE);B(g,'Mur',(185,186),(-3,8),(28.5,38),COQUE);B(g,'Mur',(204,205),(-3,8),(18,34),COQUE);B(g,'Mur',(204,205),(-3,4.8),(34,36),COQUE);B(g,'Mur',(204,205),(6.05,8),(34,36),COQUE);B(g,'Mur',(204,205),(-3,8),(36,38),COQUE);B(g,'Mur',(185,205),(-3,8),(38,39),COQUE);B(g,'Mur',(185,191),(-3,8),(17.4,18.2),COQUE);B(g,'Mur',(199,205),(-3,8),(17.4,18.2),COQUE);inst(g,'Reacteur','reacteur',190,-1,34,.8,2.4)
B(g,'Conduit',(200.2,201),(-3,4.5),(25.5,32.4),ROUILLE);B(g,'Corniche',(200.2,204),(2,4.8),(32.4,38),SOMBRE);B(g,'Parapet',(200.2,200.8),(4.8,5.9),(32.4,38),ROUILLE)
panneau(g,195,.6,9,'La turbine tourne trop vite pour passer. Le Frein la ralentirait.',4)
g=groupe('C5_PuitsDeLAscenseur');B(g,'Sol',(188,202),(-2,.05),(-35,-10),SOMBRE)
B(g,'Mur',(201,202),(0,52),(-35,-21),COQUE);B(g,'Mur',(188,189),(0,52),(-35,-31),COQUE);B(g,'Mur',(188,189),(0,43.4),(-31,-25.2),COQUE);B(g,'Mur',(188,189),(48.4,52),(-31,-25.2),COQUE);B(g,'Mur',(188,189),(0,24.8),(-25.2,-23.4),COQUE);B(g,'Mur',(188,189),(26.05,52),(-25.2,-23.4),COQUE);B(g,'Mur',(188,189),(0,52),(-23.4,-21),COQUE);porte(g,188,202,0,52,-22,-21,COQUE,ox=(192,198),oy=(0,5));porte(g,188,202,0,52,-35,-34,COQUE,ox=(192,198),oy=(40.3,46))
B(g,'CouloirMur',(190.6,192),(0,5.5),(-21,-10),COQUE);B(g,'CouloirMur',(198,199.4),(0,5.5),(-21,-10),COQUE)
co=[((196.5,201),(-26.5,-22)),((196.5,201),(-34,-29.5)),((189,193.5),(-34,-29.5)),((189,193.5),(-26.5,-22))]
for i in range(12):
    h=3.1*(i+1);x,z=co[i%4];B(g,'Palier',x,(h-.6 if i else 0,h),z,ROCHE);B(g,'Lisere',(x[0],x[1]),(h,h+.05),(z[0],z[0]+.3) if i%4 in(1,2) and False else (z[1]-.3,z[1]) if i%4 in(1,2) else (z[0],z[0]+.3),DORE)
B(g,'Sommet',(196.5,201),(39.7,40.3),(-34,-22),ROCHE);B(g,'Sommet',(192,196.5),(39.7,40.3),(-34,-30.5),ROCHE);B(g,'Rebord',(189,191.6),(42.8,43.4),(-31,-25),ROCHE);panneau(g,190.5,44,-28,'Les hautes épaves. Il faudra figer les débris pour traverser : outil Ancre.',3.5)
g=groupe('C6_Passerelle');P(g,'Depart',195,-38.7,40.3,8,9.4,COQUE,1.2);P(g,'Relais',196,-50.5,41.3,6,7,COQUE,1.2)
B(g,'MurDore',(198.2,200.2),(37.9,47.9),(-73,-50.5),DORE);B(g,'MurDore',(191.8,193.8),(37.9,47.9),(-73,-50.5),DORE)
for n,x,z,h,l,p in(('Detour1',203.4,-50.4,41.8,4.4,6.4),('Detour2',204,-60,42.4,4.4,5),('Detour3',204,-69.5,42.6,4.4,5)):P(g,n,x,z,h,l,p,SOMBRE,.8)
P(g,'Plateforme',201.5,-81,41.3,21,10,COQUE,1.4);P(g,'Arrivee',205,-94,41.3,16,7.5,COQUE,1.4)
for x,z in((195.5,-79),(203,-82.5),(209,-78.6)):B(g,'Abri',(x-1.1,x+1.1),(41.3,42.5),(z-.6,z+.6),ROUILLE)
for x,z in((195,-38),(201.5,-81),(205,-94),(196,-50.5)):B(g,'Pylone',(x-.8,x+.8),(-15,39.5),(z-.8,z+.8),SOMBRE)
porte(g,197,213,41.3,50,-98.4,-97.4,SOMBRE,ox=(201,209),oy=(41.3,47.5));B(g,'GrilleEntree',(201,209),(41.3,47.5),(-98.2,-97.6),FERME)
g='C6_Passerelle';barricade(g,200.6,-79.4,2.6,False,41.3);barricade(g,210.4,-79.2,2.6,False,41.3);barricade(g,204,-82.6,2.2,False,41.3)
g=groupe('C7_Cale');B(g,'Quai',(205,210.5),(-1,.05),(-9,-1),SOMBRE);B(g,'Quai',(214.5,222),(-1,.05),(-15,-6),SOMBRE);B(g,'Sol',(222,249),(-2,.05),(-41,-9),SOMBRE)
B(g,'Mur',(249,250),(0,9),(-41,-9),COQUE);B(g,'Mur',(222,249),(0,9),(-9,-8),COQUE);porte(g,221,222,0,9,-41,-15.5,COQUE,oz=(-27.6,-24.8),oy=(0,2.6));porte(g,222,249,0,9,-42,-41,COQUE,ox=(231,239),oy=(0,5));B(g,'Grille',(231,239),(0,5),(-41.8,-41.2),FERME);panneau(g,235,.5,-39,'La grille du camp. Elle s\'ouvre de l\'autre côté.',5)
for x,z,l,p,n in((227,-14.7,6,2.5,1),(236,-13,6,2.5,1),(229,-23,2.5,6,1),(236,-21,6,2.5,2),(243.2,-27,2.5,6,1),(227,-34.7,6,2.5,1),(245.5,-18,2.5,6,2)):
    for k in range(n):B(g,'Conteneur',(x-l/2,x+l/2),(.05+k*2.6,.02+(k+1)*2.6),(z-p/2,z+p/2),[ROUILLE,COQUE,SOMBRE][int(x*7+k)%3])
B(g,'Cache',(241.4,242.6),(0,5.2),(-41,-33),ROUILLE);B(g,'Cache',(242.6,249),(0,5.2),(-34.2,-33),COQUE)
barricade(g,241.4,-14.6,2.4,True);barricade(g,235,-18,2.4,True);barricade(g,231.5,-30.6,2.4,True);barricade(g,239.2,-26.2,2.4);barricade(g,246.6,-13,2.2,True)
g=groupe('HautesEpaves')
B(g,'Coque',(143,167),(43.6,45),(-44,-24),COQUE);B(g,'Flanc',(143,167),(45,60),(-45,-44),COQUE);B(g,'Flanc',(143,160),(45,53),(-24,-23),COQUE);B(g,'Cabine',(124,137),(44,56),(-41,-28),ROUILLE);B(g,'Mat',(154,157),(45,86),(-45,-42),SOMBRE);B(g,'Vigie',(150,161),(64,65.2),(-64,-44),COQUE)
for x,z in((149,-40),(162,-28),(130,-34)):B(g,'Pylone',(x-1.2,x+1.2),(-15,44),(z-1.2,z+1.2),SOMBRE)
for x,z,a,e,t in((158,-62,.6,3.4,.12),(232,18,2.4,3,-.2),(176,-84,-1.1,2.6,.25),(246,-80,1.9,3.2,.1)):inst(g,'Vaisseau','raider',x,-12,z,a,e,t)
g=groupe('Lointain')
B(g,'Falaise',(248,340),(-5,68),(-290,-188),ROCHE);B(g,'Observatoire',(264,298),(68,95),(-262,-198),PALE);B(g,'Coupole',(266,294),(95,118),(-260,-232),PALE)
for a in(0,1):B(g,'Grue',(311+a*18,314+a*18),(0,62),(-137,-134),ROUILLE)
B(g,'Grue',(306,336),(62,66),(-138,-133),ROUILLE)
for i in range(46):
    a=R.random()*6.28;d=R.uniform(0,1);x,z=(R.uniform(-145,115),R.uniform(-118,103))
    if h1(x,z)>13:aig(g,x,z,R.uniform(8,26),R.uniform(1.4,3.6))
for i in range(26):
    a=R.random()*6.28;d=R.uniform(250,420);x,z,ha,ra=60+math.cos(a)*d,math.sin(a)*d*.8,R.uniform(30,90),R.uniform(5,14)
    if de.CX0-20<x<de.CX1+20 and de.CZ0-20<z<-100:R.random();continue                 # rien sur la piste ni dans le camp
    aig(g,x,z,ha,ra,10)
# ---------------------------------------------------------------- recoins cachés
# Règle : deux murs à 3 m l'un de l'autre = une cheminée, qui se grimpe de rebond en rebond.
SEC=[];OBJ=[]                                # salles secrètes et ce qu'elles cachent
def secret(c,n,x,y,z,depart,lacet,fond):SEC.append((c,n,x,y,z,depart,lacet,fond))
def cache(n,x,y,z,genre,texte=''):OBJ.append((n,x,y,z,genre,texte))
RESERVE,FREIN,CHARGE,AIMANT,MOT,CLE,ECLAT,CARNET,ESQUIVE,PLAQUES=range(10)
def noeud(p,n,genre,x,y,z,script,props,yaw=0):O.append(f'[node name="{nom(n,p)}" type="{genre}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\nscript = ExtResource("{script}")\n'+props+'\n')
g=groupe('S01_ToitDuCockpit');B(g,'Caisson',(1.2,3.4),(3.2,4.6),(7.4,8.2),SOMBRE)
secret('s01','Toit du cockpit',(.2,8.8),(3,7),(6.2,11.6),(6.5,3.3,9),.5,-30.);cache('Carnet01',2.2,3.2,9.6,CARNET,'Boîte noire du vaisseau : « Trois impacts. Moteur gauche perdu. Le pilote refuse de s\'éjecter. »')
secret('s02','Sous le rebord',(-13.4,-8.8),(-3.4,-1),(37.4,41.3),(-11,-2.9,38.5),0,-30.);B('E3_Sillon','Eboulis',(-10.6,-8.8),(-2.95,-1.4),(33.6,34.8),ROCHE);noeud('E3_Sillon','Fissure','StaticBody3D',-11.15,-2.34,36.4,'barriere','taille = Vector3(4.7, 1.24, 0.5)');cache('Eclat02',-9.8,-2.95,40.3,ECLAT)
# toit de la soute : première cheminée, avec son explication
g=groupe('S03_ToitDeLaSoute');B(g,'Rebord',(19,28),(6.6,7),(-1,.8),ROUILLE);B(g,'Blindage',(17.5,28),(-1,7.6),(-5.6,-4.8),ROUILLE);panneau(g,22,.5,-3.3,'Deux murs proches : saute, puis saute encore dès que tu frôles le mur d\'en face. Sans toucher au joystick.',3.4)
secret('s03','Toit de la soute',(19.5,29),(5.2,9),(3.8,12),(22,5.5,6),0,-30.);cache('Eclat03',27.6,5.4,10.6,ECLAT);B(g,'Caisse',(24.4,26.2),(5.4,7),(9.2,11.6),COQUE)
# les grandes lames : cheminée, puis trois murs à enchaîner sans toucher le sable
g=groupe('S04_GrandesLames');B(g,'Lame',(-26,-20.5),(-3,10.6),(19.9,20.7),VERRE);B(g,'Lame',(-26,-20.5),(-3,10.6),(23.7,24.5),VERRE);B(g,'Perchoir',(-30.5,-26),(-3,8),(19,25.4),VERRE)
# un escalier de verre brisé sur la face que l'on voit de la mer : la cheminée, derrière, reste un raccourci
for x0,x1,z0,z1,h in((-25.6,-22.2,15.4,18.9,1.5),(-29.2,-25.6,15.2,19,3.7),(-33,-29.2,15.6,19,5.9)):
    B(g,'Marche',(x0,x1),(-3-h*.3,h-.35),(z0,z1),VERRE);B(g,'Dessus',(x0-.05,x1+.05),(h-.35,h),(z0-.14,z1),DORE)      # le dessus doré, comme le mur : c'est par là
B(g,'Dessus',(-30.6,-26),(7.7,8.04),(18.9,25.5),DORE)
panneau(g,-28.2,8.4,22,'La nacelle ne ralentit jamais. Il faut courir sur le mur doré, et la figer avec le Frein avant de sauter.',2.6)
B(g,'Mur1',(-45,-33.5),(5,14),(17.2,18),DORE);B(g,'Pied',(-39.5,-38.5),(-4,5),(17.2,18),SOMBRE);noeud(g,'Nacelle','AnimatableBody3D',-55.75,7.4,20,'nacelle','taille = Vector3(6.5, 0.8, 5.2)\nphase = 1.7')
B(g,'Arrivee',(-75,-67.5),(-3,7.5),(17,24.6),VERRE);B(g,'Butee',(-75.6,-75),(-3,11),(17,24.6),VERRE)
secret('s04','Les grandes lames',(-75.5,-67.3),(7,12),(16.6,25),(-70,7.6,21),-1.57,-30.)
# coque ensablée : on entre en glissant par l'arrière
g=groupe('S05_CoqueEnsablee');B(g,'Fond',(-46,-34),(-1,.06),(-16.5,-9),SOMBRE);B(g,'Flanc',(-46.6,-45.6),(-1,8.6),(-16.5,-9),COQUE);B(g,'Flanc',(-34.4,-33.4),(-1,8.6),(-16.5,-9),COQUE);B(g,'Flanc',(-46.6,-33.4),(-1,8.6),(-9.4,-8.6),COQUE)
B(g,'Arriere',(-46.6,-37.2),(-1,8.6),(-16.9,-16.1),COQUE);B(g,'Arriere',(-35.6,-33.4),(-1,8.6),(-16.9,-16.1),COQUE);B(g,'Arriere',(-37.2,-35.6),(1.28,8.6),(-16.9,-16.1),COQUE);B(g,'Toit',(-46.6,-33.4),(8.6,9.2),(-16.9,-8.6),ROUILLE)
B(g,'Etage',(-42.6,-34.4),(5,5.5),(-16.1,-9.4),SOMBRE);B(g,'Cloison',(-42.6,-41.8),(2.3,5),(-16.1,-9.4),ROUILLE);B(g,'Cloison',(-42.6,-41.8),(0,2.3),(-13,-9.4),ROUILLE);inst(g,'Aile','aile',-32.4,1.2,-12,1.2,2,.5);inst(g,'Caisse','caisse',-36.2,.75,-10.4,.5,1.3)
secret('s05','Coque ensablée',(-46,-34),(-.5,8.6),(-16,-9),(-36.4,.1,-14),3.14,-30.);cache('Carnet05',-39.5,.06,-10.6,CARNET,'Carnet d\'un récupérateur : « Le désert a avalé la coque en une nuit. On a laissé les caisses, et gardé nos bottes. »');cache('Eclat05',-36,5.5,-11,ECLAT)
# derrière le belvédère : on ne la voit qu'en se penchant
g=groupe('S06_DerriereLeBelvedere');B(g,'Corniche',(-67.4,-60.6),(15,16),(77.5,81.4),VERRE);B(g,'Lame',(-65,-60.6),(16,22.2),(80.6,81.4),VERRE)
secret('s06','Derrière le belvédère',(-67.5,-60.5),(15.5,20),(77.4,81.5),(-63,16.1,79),0,-30.);cache('Eclat06',-66.5,16,80.4,ECLAT)
# la faille : une fente dans la dune, cachée par l'aiguille
g=groupe('S07_LaFaille')
for a,b,t in((34.4,37.6,None),(37.6,40.1,None),(40.1,43,None)):
    t=max(h1(x,b) for x in(44,47,51))+1.2;B(g,'Roche',(43.5,46.3),(-1,t),(a,b),ROCHE);B(g,'Roche',(47.9,51.5),(-1,t),(a,b),ROCHE);B(g,'Roche',(46.3,47.9),(3.4,t),(a,b),ROCHE)
B(g,'Sol',(43.5,51.5),(-1,.02),(34.4,43),ROCHE);B(g,'Sol',(36.5,48.5),(-1,.02),(42.2,55),ROCHE);B(g,'Mur',(35.5,36.5),(-1,10),(43,55),ROCHE);B(g,'Mur',(48.5,49.5),(-1,10),(43,55),ROCHE);B(g,'Mur',(35.5,49.5),(-1,10),(55,56),ROCHE);porte(g,35.5,49.5,-1,10,42.2,43,ROCHE,ox=(46.3,47.9),oy=(0,3.4));B(g,'Voute',(35.5,49.5),(10,11),(42.2,56),ROCHE)
B(g,'Lame',(39.5,40.3),(0,6.4),(46,52.4),ROCHE);B(g,'Corniche',(36.5,43),(3.6,6.6),(52.4,55),ROCHE);B(g,'Lisere',(36.5,43),(6.6,6.64),(52.4,52.7),DORE)
secret('s07','La faille',(36.4,48.6),(-1,10),(42,55),(47,.1,45),3.14,-30.);noeud(g,'Fissure','StaticBody3D',47.1,1.7,39.4,'barriere','taille = Vector3(1.62, 3.42, 0.9)');cache('Mot07',47,.02,53.4,MOT,'Un mot gravé au fond de la faille : le même signe que dans l\'abri, à l\'envers.');cache('Eclat07',42,6.6,54,ECLAT)
# corniche du canyon des reflets
g=groupe('S08_CornicheDuCanyon');B(g,'Lame',(57,57.8),(-11,-2.6),(79.6,84),VERRE);B(g,'Lame',(60.8,61.6),(-11,-2.6),(79.6,84),VERRE);B(g,'Corniche',(57,70),(-6,-2.4),(84,87.4),ROCHE)
secret('s08','Corniche du canyon',(56.8,70.2),(-2.6,3),(83.8,87.6),(59.5,-2.3,85.6),-1.57,-30.);cache('Eclat08',69,-2.4,85.8,ECLAT)
# linteau du temple : la plus haute cheminée de la région
g=groupe('S09_LinteauDuTemple');B(g,'Stele',(-117,-116),(-1,15),(-102.6,-97),PALE);B(g,'Lisere',(-117.05,-117),(0,.5),(-102.6,-97),DORE)
secret('s09','Linteau du temple',(-120,-117),(15.6,20),(-121.2,-102.9),(-118.7,16.1,-105),0,-30.);cache('Mot09',-118.7,16,-112,MOT,'Un mot gravé, tourné vers le ciel. Personne ne pouvait le lire d\'en bas.');cache('Eclat09',-118.7,16,-119.8,ECLAT);inst(g,'Anneau','anneau',-119.7,22,-112,0,1);panneau(g,-118.7,16,-114.5,'Un anneau d\'ancrage, là-haut. Avec un grappin, on monterait sur le temple.',3)
# sur les arches
g=groupe('S10_SurLesArches');B(g,'Tole',(100,101.2),(-1,12),(7.4,11),COQUE);B(g,'Tole',(104.3,105.4),(-1,13.4),(7.4,12.5),COQUE);B(g,'Planche',(98.6,102.6),(13.4,13.6),(1,6),ROUILLE);B(g,'Planche',(107.6,111.6),(13.4,13.6),(1,6),ROUILLE);B(g,'Planche',(115.8,122.8),(13.4,13.6),(-3,3),ROUILLE)
secret('s10','Sur les arches',(114,123),(12.8,18),(-13,4),(118.6,13.7,1),0,-30.);cache('Eclat10',118.6,13.4,-11.6,ECLAT)
# balcon : le vide est trop large pour une seule esquive
g=groupe('S21_BalconDeLaCoque');B(g,'Balcon',(143.8,150),(12.6,13.4),(-4,4),ROUILLE);B(g,'Dossier',(149.4,150),(13.4,15.4),(-4,4),COQUE);panneau(g,121.4,13.5,0,'Trop loin pour une seule esquive.',2.6)
secret('s21','Balcon de la coque',(143.8,150),(13,18),(-4.4,4.4),(147,13.5,-2),-1.57,-10.5);cache('ReserveBalcon',148.4,13.4,0,RESERVE,'Réserve d\'énergie : 20 points de plus, pour toujours.')
# pont supérieur de la grande coque
g=groupe('S11_PontSuperieur');B(g,'Tole',(163.8,167.6),(10,20.4),(10.4,11),ROUILLE);inst(g,'Tole3D','tole',182,21.2,9,.7,2)
# l'interrupteur ne se voit qu'en sautant : tir en plein saut, sprint, puis glissade sous la herse
porte(g,168,185,21,26.4,-3.8,-3,SOMBRE,ox=(175.4,177.6),oy=(21,22.25));B(g,'Herse',(175.4,177.6),(21,22.25),(-3.7,-3.1),FERME);B(g,'Seuil',(175.4,177.6),(21,21.04),(-2.9,-1),DORE)
B(g,'Flanc',(168,168.8),(21,26.4),(-15.5,-3.8),SOMBRE);B(g,'Flanc',(184.2,185),(21,26.4),(-15.5,-3.8),SOMBRE);B(g,'Dos',(168.8,184.2),(21,26.4),(-15.5,-14.7),SOMBRE);B(g,'Mat',(176.3,176.7),(21,26.9),(-9.2,-8.8),ROUILLE)
noeud(g,'Interrupteur','StaticBody3D',176.5,27.75,-9,'interrupteur','porte = NodePath("../Herse")\nduree = 3.4');noeud(g,'InterrupteurSortie','StaticBody3D',181.5,23,-14.4,'interrupteur','porte = NodePath("../Herse")\nduree = 5.0')
secret('s11','Pont supérieur',(168,185),(20.6,32),(-16,16),(170,21.1,12.5),0,-10.5);cache('Plaques11',171.5,21,-12,PLAQUES,'Plaques trempées : 15 % de dégâts en moins, et le verre coupant ne blesse plus.')
secret('s12','Conduit de la turbine',(200.2,204),(4.4,8),(32.4,38),(202.6,4.9,34),3.14,-10.5)
# niche dans le puits de l'ascenseur : une fente au ras d'un palier
g=groupe('S13_NicheDuPuits');B(g,'Sol',(182,188),(24.2,24.8),(-27.4,-21.4),SOMBRE);B(g,'Toit',(182,188),(27.4,28),(-27.4,-21.4),SOMBRE);B(g,'Mur',(181.4,182),(24.2,28),(-27.4,-21.4),SOMBRE);B(g,'Mur',(182,188),(24.8,27.4),(-28,-27.4),SOMBRE);B(g,'Mur',(182,188),(24.8,27.4),(-21.4,-20.8),SOMBRE)
secret('s13','Niche du puits',(181.8,188),(24.4,27.6),(-27.6,-21.2),(185.5,24.9,-24.3),-1.57,-10.5);cache('Eclat13',183.2,24.8,-26.2,ECLAT)
# sous la passerelle : on saute dans le vide pour y aller, on remonte par la cheminée
g=groupe('S14_SousLaPasserelle');B(g,'Passerelle',(206.6,213),(33,33.6),(-87,-64),SOMBRE);B(g,'Tole',(207,207.6),(35.6,40.8),(-75.8,-70.8),ROUILLE);B(g,'Tole',(207,207.6),(33.6,35.6),(-75.8,-73),ROUILLE);B(g,'Tole',(210.7,211.3),(33.6,40.8),(-75.8,-70.8),ROUILLE);B(g,'Lisere',(206.6,213),(33.6,33.66),(-64.4,-64),DORE);B(g,'Suspente',(212,212.6),(33.6,40),(-86.6,-86),SOMBRE)
secret('s14','Sous la passerelle',(206.4,213.2),(33,39.6),(-87.2,-63.8),(210,33.7,-66.5),0,24.);cache('Eclat14',208,33.6,-85.6,ECLAT)
# chemin de ronde de la cale
g=groupe('S15_CheminDeRonde');B(g,'Tole',(245.2,246),(0,8.4),(-31,-25),ROUILLE);B(g,'Ronde',(248.8,251.4),(8.6,9),(-32,-23),SOMBRE);B(g,'Ronde',(248.8,251.4),(8.6,9),(-43,-37.4),SOMBRE)
secret('s15','Chemin de ronde',(248.8,251.6),(8.8,14),(-43.2,-22.8),(250,9.1,-27),0,-10.5)
# un conteneur creux parmi les autres
g=groupe('S16_ConteneurCreux');B(g,'Flanc',(234,240),(.05,2.62),(-30.95,-30.75),SOMBRE);B(g,'Bout',(234,234.2),(.05,2.62),(-33.25,-30.95),SOMBRE);B(g,'Bout',(239.8,240),(.05,2.62),(-33.25,-30.95),SOMBRE);B(g,'Flanc',(234.2,238),(.05,2.62),(-33.25,-33.05),SOMBRE);B(g,'Flanc',(238,239.8),(1.3,2.62),(-33.25,-33.05),SOMBRE);B(g,'Conteneur',(234,240),(2.65,5.22),(-33.25,-30.75),COQUE)
secret('s16','Conteneur creux',(234.1,239.9),(-.2,2.6),(-33.1,-30.8),(238.6,.1,-32),1.57,-10.5);cache('Carnet16',235.2,.05,-32,CARNET,'Carnet d\'un contrebandier : « Quelque chose creuse sous la cuvette de l\'ouest. Les chefs l\'appellent la Fouisseuse. »')
# arrière-salle de l'abri de pierre
g=groupe('S17_ArriereSalle');t=max(h1(x,z) for x in(-127.5,-125,-122.5) for z in(-57.5,-52.5,-47.5))+1
B(g,'Sol',(-128.4,-122),(-1,.06),(-58.4,-46.6),PALE);B(g,'Tumulus',(-128.4,-121.9),(2.5,t),(-58.4,-46.6),ROCHE);B(g,'Mur',(-128.4,-127.6),(0,2.5),(-58.4,-46.6),PALE);B(g,'Mur',(-127.6,-122.4),(0,2.5),(-58.4,-55.9),PALE);B(g,'Mur',(-127.6,-122.4),(0,2.5),(-50.4,-46.6),PALE);B(g,'PetitLit',(-127.4,-126.2),(.06,.4),(-53.4,-51),SOMBRE)
secret('s17','Arrière-salle',(-128,-122.5),(-1,2.6),(-56,-50.3),(-124,.1,-54.7),1.57,-30.);cache('Mot17',-126.6,.06,-54.6,MOT,'Un mot gravé au-dessus d\'un lit minuscule. Le même que dans l\'abri, en plus petit.')
# ---------------------------------------------------------------- parcours techniques
# le chantier suspendu : fente, course murale avec tir de Frein sur la nacelle, saut, fente, puis deux murs à enchaîner
# (vides de plus de 22 m entre deux appuis : la nacelle est indispensable tant qu'on n'a qu'une esquive)
g=groupe('S18_ChantierSuspendu');B(g,'Depart',(205,211.5),(3.8,4.8),(32,38.2),SOMBRE);B(g,'Mur1',(212.5,222),(3,13),(38.4,39.2),DORE)
noeud(g,'Nacelle','AnimatableBody3D',232.75,4.2,35.5,'nacelle','taille = Vector3(6.5, 0.8, 5.2)')
for z in(28.5,42.5):B(g,'Rail',(232.7,233.3),(8.5,9),(z-.3,z+.3),SOMBRE);B(g,'Pylone',(232.5,233.5),(-15,8.5),(z-.5,z+.5),SOMBRE)
B(g,'RailHaut',(232.8,233.2),(9,9.4),(28,43),SOMBRE)
B(g,'Rebord',(244.5,246.5),(3.6,4.6),(32,39),SOMBRE);porte(g,246.5,249.5,-2,13,29,42,COQUE,oz=(34.2,36.8),oy=(4.6,5.82));B(g,'Lisere',(246.1,246.5),(4.6,4.64),(34.2,36.8),DORE)
B(g,'Sol',(249.5,257.5),(3.6,4.6),(29,42),SOMBRE);B(g,'Mur',(256.7,257.5),(4.6,10),(31,42),COQUE);B(g,'Mur',(249.5,257.5),(4.6,10),(41.2,42),COQUE);B(g,'Toit',(249.5,257.5),(10,10.6),(31,42),COQUE);porte(g,249.5,257.5,4.6,10,30.2,31,COQUE,ox=(252.8,256.2),oy=(4.6,7.6));inst(g,'Caisse','caisse',251,5.3,40,.3,1.5)
B(g,'Dore2',(257.2,258),(3,13),(10,25.5),DORE);B(g,'Dore3',(251.8,252.6),(3,13),(-4,12),DORE);B(g,'Arrivee',(243,257),(5.2,6.2),(-8,-4.5),SOMBRE)
for x,z in((206.5,35),(215,38.8),(253,36),(257.6,18),(252.2,4)):B(g,'Pylone',(x-.5,x+.5),(-15,3.2),(z-.5,z+.5),SOMBRE)
secret('s18','Le chantier suspendu',(205.1,247),(3,20),(26,45),(206.3,4.9,35),-1.57,-4.)
secret('s19','Atelier du chantier',(249.4,259),(3,20),(4,43),(251.5,4.7,35.5),-1.57,-4.);cache('ModuleEsquive',254.6,4.6,39.4,ESQUIVE,'Module d\'esquive : deux esquives à la suite, même en l\'air.')
g=groupe('CachesScellees')
for n,x0_,x1_,z0_,z1_,h,xb,bes,tr_ in(('Cristal',205.5,209.4,4.4,8,2.4,205.2,'eclats','true'),('Blindage',217,221,-28.2,-24.2,2.6,221.5,'percuteur','true')):
    B(g,n+'Sol',(x0_,x1_),(-1,.05),(z0_,z1_),SOMBRE);B(g,n+'Toit',(x0_,x1_),(h,h+.6),(z0_,z1_),SOMBRE);B(g,n+'Cote',(x0_,x1_),(0,h),(z0_-.6,z0_),SOMBRE);B(g,n+'Cote',(x0_,x1_),(0,h),(z1_,z1_+.6),SOMBRE);xf=x1_ if xb<x0_ else x0_-.6;B(g,n+'Fond',(xf,xf+.6),(0,h),(z0_,z1_),SOMBRE)
noeud(g,'CristauxSerres','StaticBody3D',205,1.2,6.2,'barriere','taille = Vector3(0.6, 2.4, 2.4)\nbesoin = "eclats"\ntransparent = true');noeud(g,'PorteBlindee','StaticBody3D',221.5,1.3,-26.2,'barriere','taille = Vector3(0.6, 2.6, 2.8)\nbesoin = "percuteur"\ntransparent = true')
cache('ReserveScellee',208,.05,6.2,RESERVE,'Réserve d\'énergie : 20 points de plus, pour toujours.');cache('PlaquesScellees',218.6,.05,-26.2,PLAQUES,'Plaques trempées : 15 % de dégâts en moins, et le verre coupant ne blesse plus.')
# la fausse paroi : seul le scan la montre
g=groupe('S20_FausseParoi');B(g,'Sol',(178,185),(-3.6,-2.95),(23,32),SOMBRE);B(g,'Toit',(178,185),(1.6,2.2),(23,32),SOMBRE);B(g,'Mur',(177.4,178),(-3.6,2.2),(23,32),SOMBRE);B(g,'Mur',(178,185),(-2.95,1.6),(22.4,23),SOMBRE);B(g,'Mur',(178,185),(-2.95,1.6),(32,32.6),SOMBRE)
noeud(g,'Illusion','Node3D',185.6,-1.9,27.5,'illusion','taille = Vector3(0.78, 2.2, 2)\nmatiere = 4');inst(g,'Caisse','caisse',180,-2.2,30.6,.4,1.4)
secret('s20','Derrière la fausse paroi',(177.6,185),(-3.5,1.8),(23,32),(183.5,-2.9,27.5),1.57,-10.5);cache('Eclat20',179.6,-2.95,24.6,ECLAT)
# ---------------------------------------------------------------- dunes hostiles : verre coupant et pics
g=groupe('VerreCoupant')
for x,z,rx,rz,p in((-30,5,1.4,9,0),(-46,4,1.7,9,0),(-58,-12,9,1.6,0),(-68,-2,5,4,0),(-24,-12,4,3,0),(-41,-21.5,3,1.6,0),(-73,-60,4,3,0),(-94,-92,6,3,0),(-107,-86,5,3,0),(-89,-74,3,2.4,0),
 (-39,21,4.5,2.6,1),(-54,20.5,7,4.6,1),(-66,60,3,4,1),(-74,62,4,4.5,1),(-78,68,3,3,1),(-60,64,3,4,1),(-70,45,5,1.4,0),
 (55,14,3.4,3,0),(70,22,4,3,0),(60,27.5,9,1.4,0),(46,20,2.4,4,0),(60,53,2.6,5,1),(70.5,60,2.4,4,1),(65,72.5,3,1.4,0),(66,42,7,1.3,0),(90,7,3,2.4,0),(106,-6,3.4,2.4,0),(113.5,5,1.6,5,0)):
    y=h1(x,z);noeud(g,'Pics' if p else 'Eclats','Node3D',x,y,z,'verre',f'rayon = Vector2({rx}, {rz})'+('\ngrands_pics = true\ndegats = 12.0' if p else ''))
noeud(g,'Eclats','Node3D',-2.6,-2.9,33.6,'verre','rayon = Vector2(5, 0.6)')
# ---------------------------------------------------------------- cour du guet : le Colosse garde le Frein
g=groupe('CourDuGuet');B(g,'Sol',(186,224),(40,41.3),(-134.6,-98.4),COQUE);B(g,'Dalle',(193,217),(41.3,41.34),(-128,-104),SOMBRE)
B(g,'Mur',(186,187),(41.3,50.3),(-134.6,-98.4),COQUE);B(g,'Mur',(223,224),(41.3,50.3),(-134.6,-98.4),COQUE);B(g,'Mur',(186,197),(41.3,50),(-98.4,-97.4),SOMBRE);B(g,'Mur',(213,224),(41.3,50),(-98.4,-97.4),SOMBRE)
porte(g,186,212,41.3,50.3,-135.6,-134.6,COQUE,ox=(202,208),oy=(41.3,46));porte(g,212,224,41.3,50.3,-135.6,-134.6,COQUE,ox=(214.5,221),oy=(41.3,47.3));B(g,'PorteCamp',(214.5,221),(41.3,47.3),(-135.4,-134.8),FERME);panneau(g,217.7,41.5,-132.2,'Au nord, le verre a coulé dans les dunes jusqu\'au camp. Sans semelles spéciales, impossible d\'y tenir debout.',3.4)
B(g,'AlcoveSol',(201,209),(40,41.3),(-141.6,-134.6),SOMBRE);B(g,'AlcoveMur',(201,202),(41.3,46.6),(-141.6,-135.6),SOMBRE);B(g,'AlcoveMur',(208,209),(41.3,46.6),(-141.6,-135.6),SOMBRE);B(g,'AlcoveFond',(201,209),(41.3,46.6),(-142.2,-141.6),SOMBRE);B(g,'AlcoveToit',(201,209),(46,46.6),(-141.6,-135.6),SOMBRE);B(g,'Socle',(204,206),(41.3,42),(-139.6,-137.6),DORE)
for i in range(6):B(g,f'Barreau{i+1}',(202.35+i*1.02,202.55+i*1.02),(41.3,46),(-135.2,-135),FERME)
for x in(195,215):
    for z in(-108.5,-124.5):O.append(f'[node name="{nom("Pilier",g)}" type="StaticBody3D" parent="{g}" groups=["pilier"]]\ntransform = {tr(x,44.4,z)}\nscript = ExtResource("bloc")\ntaille = Vector3(2, 6.2, 2)\nmatiere = {ROUILLE}\n')
for x,z,y in((203.6,-119.6,.4),(207.4,-118.9,1.3)):inst(g,'Caisse','caisse',x,42,z,y,1.3)
for x,z in((188,-100),(222,-100),(188,-133),(222,-133),(205,-116)):B(g,'Pylone',(x-1,x+1),(-15,40),(z-1,z+1),SOMBRE)
O.append('[node name="Cour" type="Node3D" parent="."]\ntransform = '+tr(205,41.3,-116)+'\nscript = ExtResource("cour")\ngrilles = Array[NodePath](['+', '.join(f'NodePath("../CourDuGuet/Barreau{i+1}")' for i in range(6))+'])\nentree = NodePath("../C6_Passerelle/GrilleEntree")\n')
# --- la grande descente vers le camp
for c,n,o,s,k in de.construire():
    h=de.cap(s);yaw=de.lacet(h);r_=de.droite(s)
    if k=='eclat':secret(c,n,(o[0]-5,o[0]+5),(o[1]-1.5,o[1]+5),(o[2]-5,o[2]+5),(round(o[0],2),o[1]+.7,round(o[2],2)),yaw,-30.);cache('Eclat22',*(o+h*2.2+np.array([0,.1,0])),ECLAT)
    else:secret(c,n,(o[0]-5.4,o[0]+5.4),(o[1]-1.,o[1]+5.4),(o[2]-6,o[2]+6),(round(o[0],2),o[1]+.4,round(o[2],2)),yaw,-30.);cache('ReserveSousLaPiste',*(o-h*.8+r_*1.4+np.array([0,.02,0])),RESERVE,'Réserve d\'énergie : 20 points de plus, pour toujours.')
import camp as cp
SCAMP,ACAMP=cp.construire(cache,secret)
# --- bêtes des dunes : la raie sur la mer de verre, une meute dans la dune creuse, une autre devant le temple
O.append(f'[node name="Raie" type="Node3D" parent="."]\ntransform = {tr(-48,0,4.5)}\nscript = ExtResource("raie")\n')
for n,c,k,x,z,a,b in(('MeuteCreuse','d5',3,60,15.5,21,20),('MeuteTemple','d1',5,-75,-77,44,38)):O.append(f'[node name="{n}" type="Node3D" parent="."]\ntransform = {tr(x,0,z)}\nscript = ExtResource("meute")\ncode_salle = "{c}"\nnombre = {k}\ndemi_zone = Vector2({a}, {b})\n')
# --- salles
O.append('[node name="Salles" type="Node3D" parent="."]\n')
S=[('e1','Cockpit',(-12,11),(-6,20),(-11,14),(0,-2),.84,'Fouille l\'épave, puis pars vers l\'est'),('e2','Soute éventrée',(11,31),(-6,20),(-8,18),(13.5,3),-1.57,''),('e3','Sillon du crash',(-15,5),(-8,20),(14,60),(-5,15.5),3.14,'Glisse sous la barre, puis agrippe les rebords'),
('d6','Abri de pierre',(-124,-99.5),(-2,8),(-58,-42),(-96,-50),1.57,'Trop petit pour Soren. Glisse pour entrer'),('d8','Canyon des reflets',(50,80),(-16,25),(40,90),(65,42),3.14,''),('d5','Dune creuse',(36,84),(-6,35),(-9,40),(41,8),-1.57,'Le cimetière d\'épaves est à l\'est'),
('d3','Aiguilles hautes',(-96,-46),(-4,50),(43,92),(-68,48),3.14,'Grimpe de pointe en pointe'),('d2','Mer de verre',(-84,-12),(-6,40),(-34,43),(-17,5),1.57,'Le temple est au nord-ouest, les aiguilles au sud'),('d1','Dune du temple',(-124,-27),(-6,40),(-120,-34),(-61,-37),.6,'La grande porte est fermée'),
('c1','Entrée des coques',(90,133),(-6,30),(-17,17),(99,1),-1.57,'Traverse le cimetière d\'épaves'),('c2','Grande coque',(133,184.4),(-6,30),(-16,16),(140,0),-1.57,'Par les murs dorés, ou par les passerelles de droite'),('c4','Turbine',(185,205),(-7,14),(11.2,39),(195,8),3.14,'Ralentis la turbine pour passer'),
('c3','Salle des moteurs',(184.4,205.6),(-1,14),(-11,11.2),(187,0),-1.57,'Trois sorties : le puits au nord, la cale à l\'est, la turbine au sud'),('c5','Puits de l\'ascenseur',(187,203),(-1,56),(-35,-11),(195,-13),0,'Monte jusqu\'en haut'),('c6','Passerelle',(186,215),(34,62),(-98.3,-35),(195,-37),0,'Avance vers le camp, sans tomber'),('k1','Cour du guet',(186,224),(39,64),(-142,-98.4),(205,-100.4),0,'Traverse la cour'),('c7','Cale des contrebandiers',(205.6,251),(-1,22),(-43,-1),(207.5,-5),-1.57,'Une cache, derrière les conteneurs'),('k0','La grande descente',(84,222),(-20,64),(-250,-135.7),(217.75,-137),0,'Descends jusqu\'au camp')]
S[-1:-1]=SCAMP
for c,n,x,y,z,d,l,t in S:
    dy=.35 if c in('k2','k3','k4','k5','k6','k7','k8') else 41.35 if c in('k0','k1') else 40.4 if c=='c6' else .12 if c[0]=='c' and c!='c1' else h1(*d)+.3
    salle(c,n,x,y,z,(d[0],dy,d[1]),l,24. if c in("c6","k1") else -20. if c=="k7" else -7. if c in("k2","k3","k4","k5","k6","k8") else -10.5 if c[0]=="c" else -30.,t)
for a in SEC:salle(*a,secret=True)
O.append('[node name="Objets" type="Node3D" parent="."]\n')
for n,x,y,z,k,t in(('ReserveLames',-73.4,7.5,21,0,'Réserve d\'énergie : 20 points de plus, pour toujours.'),('Eclat12',202.6,4.8,37.2,6,''),('MotOume',-118,.06,-50,4,'Un mot gravé, répété trois fois : le premier mot oumé.'),('ModuleCharge',250.1,9,-41.6,2,'Module de charge : le tir chargé se prépare plus vite.'),('Bottes',205,42,-138.6,11,'Semelles de verre : elles tiennent debout sur le verre fondu. La porte du nord est ouverte.')):
    objet(n,x,y,z,k,t)
for a in OBJ:objet(*a)
# --- caisses, bidons et pierres que les pinces du canon attrapent
O.append('[node name="Libres" type="Node3D" parent="."]\n')
def libre(k,x,z,y=None,t=1.,yaw=0):noeud('Libres',k.capitalize(),'RigidBody3D',x,(h1(x,z) if y is None else y)+.45,z,'objet_libre',f'genre = "{k}"\ntaille = {t}',yaw)
for k,x,z in(('caisse',4.2,6.4),('caisse',5.1,6.9),('bidon',-5.6,3.2),('roche',-2.4,13.6),('bidon',14.5,6.2),('caisse',16.4,-1.6),('roche',-20,30),('roche',-62,-44),('roche',-64,-47),('roche',58,8),('roche',63,46),('bidon',100,-5),('caisse',101.4,-6),('bidon',118,4)):libre(k,x,z,yaw=x)
for k,x,y,z in(('caisse',138.4,.1,-3.6),('bidon',139,.1,4.4),('bidon',193,.1,6),('caisse',208.8,.05,-7.6),('bidon',231,.05,-19),('bidon',232,.05,-20),('caisse',239,.05,-29),('bidon',197.6,41.4,-85.4),('caisse',190,41.4,-106),('bidon',220,41.4,-128),
 ('bidon',226,.02,-146),('caisse',232,.02,-154),('caisse',233,.02,-155),('bidon',247,.02,-151),('bidon',241,.02,-165),('caisse',270,.04,-150),('bidon',269,.04,-164),('bidon',284,.04,-171),('caisse',284,.04,-143),('bidon',296,.04,-146)):libre(k,x,z,y,yaw=x)
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# caractère : bleu, gars, dur, fou, meneur. activite : ce qu'il fait avant de voir Soren.
PIR=[('c3',200,.1,-4.4,'rodeur',dict(yaw=1.2,qui='meneur',fait='parle')),('c3',201.5,.1,-3.8,'rodeur',dict(yaw=-1.9,qui='bleu',fait='ecoute',vers=(234.4,-29.8))),('c3',201.4,.1,5,'rodeur',dict(yaw=3.14,qui='gars',fait='repare')),
('c6',197,41.4,-83.5,'rodeur',dict(yaw=.3,qui='dur')),('c6',211,41.4,-83.4,'rodeur',dict(yaw=-.4,qui='gars',fait='appuye')),('c6',203,41.4,-84.6,'rodeur',dict(yaw=.2,qui='meneur',fait='radio')),
('c7',244.4,.1,-23,'rodeur',dict(qui='fou',ronde=[(244.4,-23),(244.4,-12.4),(238.4,-18.2)])),('c7',233.4,.1,-28.6,'rodeur',dict(yaw=1.3,qui='meneur',fait='bras_croises')),('c7',235.3,.1,-28.1,'rodeur',dict(yaw=-1.9,qui='gars',fait='assis')),
# drones de récup : dans les dunes d'abord, puis dans les épaves
('e3',-5,2.6,45,'guetteur'),('d2',-31,h1(-31,20)+4.5,20,'guetteur'),('d3',-62,h1(-62,46)+2.4,46,'cogneur'),('d3',-73,17.5,56,'guetteur'),('d8',62,-6.4,63,'crecelle'),('d8',66,-7,74,'cogneur'),('d6',-108,2.2,-47,'guetteur'),
('c1',112,3.2,2,'cogneur'),('c1',121,5.2,-3,'guetteur'),('c2',157,8,0,'guetteur'),('c2',172,5,3,'crecelle'),('c3',196,6,0,'guetteur'),('c5',195,14,-28,'crecelle'),('c6',203,43.6,-84,'cogneur'),('c7',232,4.6,-29,'crecelle')]
PIR=[a if len(a)==6 else a+({},) for a in PIR]+ACAMP
def poste(i,s,x,y,z,k,o):
    t=f'[node name="{k.capitalize()}{i+1}" type="Marker3D" parent="Pirates"]\ntransform = {tr(x,y,z,o.get("yaw",0))}\nscript = ExtResource("apparition")\nsalle = "{s}"\ngenre = "{k}"\n'
    if 'ronde' in o:t+='ronde = PackedVector3Array('+', '.join(f'{a}, 0.1, {b}' for a,b in o['ronde'])+')\n'
    if 'fixe' in o:t+='fixe = true\n'
    if 'qui' in o:t+=f'caractere = "{o["qui"]}"\n'
    if 'fait' in o:t+=f'activite = "{o["fait"]}"\n'
    if 'vers' in o:t+=f'prevenir = Vector3({o["vers"][0]}, {y}, {o["vers"][1]})\n'
    O.append(t)
for i,a in enumerate(PIR):poste(i,*a)
# ---------------------------------------------------------------- habillage : ce qu'on voit (outils/habillage.py)
import habillage as ha, mises_en_scene as mi
def terre(x,z):return float(de.relief(np.array([float(x)]),np.array([float(z)]))[0]) if z<-120 and 0<x<360 else h1(x,z)
def extra(ch,pose=mi.decor(terre,h1,de)):pose(ch);ha.ombre_relief(hauteur,-150,275,-120,105,trou=trou);ha.ombre_relief(de.relief,0,360,-292,-120,trou=de.trou)
ha.SANS.append((-121,-119,0,12,-118,-106))
ha.habiller('dunes',terre,mi.STYLES,extra)
percer.trouer_habits('dunes',[(-121.5,-119.72,-3,11.9,-117.9,-106.1),(-160.9,-158.9,-3,6.2,-114.75,-109.25)])
# le temple n'est plein que pour l'œil : on entre par la grande porte, et le hall est dans une autre scène
percer.coquille(O,B,'D1_DuneDuTemple','Temple',[((-121,-120),(-2,25),(-150,-117.9)),((-121,-120),(-2,25),(-106.1,-100)),((-121,-120),(11.8,25),(-117.9,-106.1)),((-160,-120),(-2,25),(-150,-149.4)),((-160,-120),(-2,25),(-100.6,-100))],PALE)
sy=h1(0,-2)+.3
ecrire_scene('scenes/region/dunes_region.tscn','RegionDunes','region.gd','terrain.obj',(0,sy,-2),''.join(f'[ext_resource type="Script" path="res://scripts/{n}.gd" id="{n}"]\n' for n in('nacelle','interrupteur','illusion','barriere','raie','meute','descente','raccourci','projecteur','sirene','radio','digicode','chef','hangar','ascenseur','montecharge','margelle','effondrement','objet_libre','porte'))+''.join(f'[ext_resource type="PackedScene" path="res://modeles/{n}.glb" id="d_{n}"]\n' for n in('guetteur','crecelle','cogneur'))+'[ext_resource type="PackedScene" path="res://scenes/region/anneau.tscn" id="anneau"]\n[ext_resource type="Script" path="res://scripts/verre_coupant.gd" id="verre"]\n[ext_resource type="Script" path="res://scripts/cour.gd" id="cour"]\n[ext_resource type="ArrayMesh" path="res://scenes/region/coulee.obj" id="coulee"]\n[ext_resource type="PackedScene" path="res://scenes/region/dunes_habits.scn" id="habits"]\n[ext_resource type="ArrayMesh" path="res://scenes/region/camp_terrain.obj" id="camp_relief"]\n')
