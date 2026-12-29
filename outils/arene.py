"""Fabrique l'arène de la Fouisseuse : terrasse ouest, couloir de l'hélice, cuvette, terrier et sortie vers les Chutes.
Usage : python3 outils/arene.py   (depuis la racine du projet), puis  godot --headless -s outils/habits.gd -- arene
Attention : relancer ce script remplace scenes/region/arene.tscn."""
import blocs
from blocs import *
CX,FOND=-75.,-20.                                    # centre de la cuvette, niveau de son sol
def hauteur(x,z):
    r=np.hypot(x-CX,z);haut=10+(bruit(x*.05+3,z*.05)-.5)*8+(bruit(x*.2,z*.2)-.5)*2
    h=FOND+(haut-FOND)*lisse(21,37,r)
    t=np.minimum(boite(x,z,0,0,12,15,5),boite(x,z,13.5,0,4.5,3.2,1.));h=np.where(t<8,-.05+(h+.05)*lisse(0,8,t),h)          # terrasse
    t=boite(x,z,-134,0,9,9,4);return np.where(t<8,-1+(h+1)*lisse(0,8,t),h)         # sortie vers les Chutes
blocs.sol=hauteur
def trou(x,z):
    return (abs(z)<3.4 and -158.6<x<-143.2) or (abs(z)<4.4 and (-20<x<-9.5 or -47<x<-36)) or (abs(z)<4.9 and -126<x<-95.6) or (abs(x-CX)<4.4 and 21<z<37)
ajoute(np.arange(-160,40.1,1.5),np.arange(-60,60.1,1.5),hauteur,trou)
loin=lambda x,z:9+(bruit(x*.02,z*.02)-.5)*14
x0,x1,z0,z1=-160,39.5,-60,60
for a in((np.linspace(-520,x0,14),np.linspace(-460,460,30)),(np.linspace(x1,400,14),np.linspace(-460,460,30)),(np.linspace(x0,x1,16),np.linspace(-460,z0,14)),(np.linspace(x0,x1,16),np.linspace(z1,460,14))):ajoute(*a,loin)
# le temple est là, à l'est, et son couloir débouche sur la terrasse
import percer;percer.evider(blocs,[(13.4,18.,-1.2,9,-4.8,4.8),(17.9,57.7,-9,24.5,-37.8,11.8)])
ecrire_relief('scenes/region/arene_terrain.obj')
# --- terrasse
g=groupe('T2_TerrasseOuest');B(g,'Dalle',(-11,11),(-1,.05),(-14,14),COQUE)
for x,z in((-7,-10),(-7,10),(5,-10),(5,10)):B(g,'Pilier',(x-1,x+1),(0,7),(z-1,z+1),PALE)
B(g,'LisereDore',(-9,11),(.05,.09),(-.25,.25),DORE)
for s in(-1,1):B(g,'Jambage',(10.6,13.6),(-1,7.4),(min(s*2.4,s*5.2),max(s*2.4,s*5.2)),PALE)
B(g,'Linteau',(10.6,13.6),(5.2,8.4),(-5.2,5.2),PALE);B(g,'Seuil',(10.4,14),(-1,.05),(-2.6,2.6),COQUE)
O.append(f'[node name="PorteTemple" type="Node3D" parent="{g}"]\ntransform = {tr(14.8,.05,0)}\nscript = ExtResource("porte")\ncle = "terrasse"\nvers = "temple"\ncode = "t1"\nentree = "terrasse"\ncote = -1.0\nlumiere = Vector3(1.02, 0.92, 0.80)\n')
g=groupe('TempleOuest')
for s in(-1,1):B(g,'Porche',(13.6,17.9),(-1,9.4),(min(s*4.7,s*6.2),max(s*4.7,s*6.2)),PALE)
B(g,'Porche',(13.6,17.9),(7.85,9.4),(-4.7,4.7),PALE)
for y0,y1,a,b,c,d in((-2,25,-160,-120,-150,-100),(25,50,-157,-124,-147,-105),(50,74,-153,-128,-142,-111),(74,112,-146,-135,-132,-120)):B(g,'Temple',(a+177.8,b+177.8),(y0,y1),(c+112,d+112),PALE)
# --- couloir de l'hélice
g=groupe('AR3_CouloirDeLHelice');X=(-44,-10)
B(g,'Sol',X,(-1.5,0.05),(-4.8,4.8),SOMBRE);B(g,'Toit',X,(6.6,8.2),(-4.8,4.8),COQUE);B(g,'Mur',X,(0,6.6),(-4.8,-3.3),COQUE);B(g,'Mur',X,(0,6.6),(3.3,4.8),COQUE)
for x in(-12,-44.6):
    for s in(-1,1):B(g,'Portail',(x,x+2.6),(-3,11),(min(s*3.3,s*6.4),max(s*3.3,s*6.4)),PALE)
    B(g,'Linteau',(x,x+2.6),(6.6,11.5),(-6.4,6.4),PALE)
for x in(-19,-34,-39):
    for s in(-1,1):B(g,'Nervure',(x-.3,x+.3),(0,6.6),(min(s*2.95,s*3.3),max(s*2.95,s*3.3)),ROUILLE)
for x in(-28.4,-25.6):
    for s in(-1,1):B(g,'Cadre',(x-.35,x+.35),(0,2.5),(min(s*1.7,s*3.3),max(s*1.7,s*3.3)),ROUILLE)
    B(g,'Rayure',(x-.36,x+.36),(.05,.1),(-1.7,1.7),DORE)
O.append(f'[node name="Helice" type="Node3D" parent="{g}" groups=["freinable"]]\ntransform = {tr(-27,3.3,0,math.pi/2)}\nscript = ExtResource("helice")\n')
O.append(f'[node name="Pales" parent="{g}/Helice" instance=ExtResource("pales")]\ntransform = Transform3D(3.1, 0, 0, 0, 3.1, 0, 0, 0, 3.1, 0, 0, 0)\n')
panneau(g,-20,.5,0,'L\'hélice tourne trop vite pour passer. Ralentis-la avec le Frein.',3.5)
# --- cuvette
g=groupe('AR2_Cuvette')
for i,(a,r,h) in enumerate(((.75,13,8),(2.2,14.5,9.5),(3.75,12.5,7),(5.2,14,8.5),(1.5,6,6.5),(4.5,5.5,6))):
    O.append(f'[node name="Cassable{i+1}" type="StaticBody3D" parent="{g}" groups=["cassable"]]\ntransform = {tr(CX+math.cos(a)*r,FOND-.3,math.sin(a)*r,a)}\nscript = ExtResource("aiguille")\nhauteur = {h}\nrayon = 1.3\n')
for a,r,h,e in((.5,41,24,3.2),(1.25,43,18,2.6),(2.4,42,26,3.4),(3.9,42,20,2.8),(4.9,41,28,3.6),(5.7,43,19,2.6)):aig(g,CX+math.cos(a)*r,math.sin(a)*r,h,e)
for n,res,a,r,e,yaw in(('Reacteur','reacteur',2.75,20.6,1.6,.6),('Aile','aile',5.75,21,2.6,2.),('Tole','tole',.95,21,2,.4)):inst(g,n,res,CX+math.cos(a)*r,FOND+1,math.sin(a)*r,yaw,e,.3)
# --- terrier
g=groupe('AR4_TunnelCreuse');Z=lambda a:h1(CX,a)+1.2
B(g,'Sol',(CX-4.8,CX+4.8),(-21.5,-19.99),(20.4,32),ROCHE)
for a,b in((21,26),(26,30),(30,34),(34,38)):
    B(g,'Toit',(CX-4.8,CX+4.8),(-15,Z(b)),(a,b),ROCHE)
    if a<30:
        for s in(-1,1):B(g,'Mur',(CX+min(s*3,s*4.8),CX+max(s*3,s*4.8)),(-21,-15),(a,b),ROCHE)
B(g,'Sol',(CX-9,CX+9),(-30.5,-29),(30,49),ROCHE);B(g,'Toit',(CX-9,CX+9),(-15,-13.5),(38,49),ROCHE);B(g,'Mur',(CX-10,CX-9),(-30,-13.5),(30,49),ROCHE);B(g,'Mur',(CX+9,CX+10),(-30,-13.5),(30,49),ROCHE);B(g,'Mur',(CX-10,CX+10),(-30,-13.5),(49,50),ROCHE)
B(g,'Mur',(CX-9,CX-3),(-30,-13.5),(30,31),ROCHE);B(g,'Mur',(CX+3,CX+9),(-30,-13.5),(30,31),ROCHE);B(g,'Mur',(CX-3,CX+3),(-30,-21.5),(30.8,32),ROCHE)
for i,(z,y) in enumerate(((33.5,-21.9),(36.5,-23.8),(39.5,-25.6),(42.5,-27.3))):B(g,'Marche',(CX+5,CX+9),(y-1,y),(z-1.6,z+1.6),ROCHE);B(g,'Lisere',(CX+5,CX+5.3),(y,y+.05),(z-1.6,z+1.6),DORE)
B(g,'Rebord',(CX+3,CX+9),(-21,-19.95),(31,32.2),ROCHE)
inst(g,'Reacteur','reacteur',CX+1,-27.4,46,.6,1.8,.2);inst(g,'Caisse','caisse',CX-4,-28.2,34,.4,1.6);B(g,'Lame',(CX-6,-81+0.8),(-29,-20.6),(43,48.6),ROCHE);B(g,'Corniche',(CX-9,CX-5.2),(-23,-20),(37.4,43),ROCHE);B(g,'Lisere',(CX-9,CX-5.2),(-20,-19.96),(42.7,43),DORE);inst(g,'Aile','aile',CX-1.5,-28.4,38.5,2.4,1.5,.12)
panneau(g,CX,-29,42,'Le terrier de la machine. Elle empilait ici tout ce qu\'elle arrachait aux épaves.',5)
# --- sortie vers les Chutes
g=groupe('AR1_RouteDesChutes');B(g,'Sol',(-101,-94.9),(-21.5,-19.99),(-4,4),PALE)
for i in range(10):
    x=-101-2.4*i;y=FOND+2*(i+1);B(g,'Marche',(x-2.4,x),(-23,y),(-4,4),PALE);B(g,'Lisere',(x-.3,x),(y,y+.04),(-4,4),DORE)
for i in range(8):
    x=-95.4-3.8*i;t=max(h1(x-3.8,5.6),h1(x,5.6),-14)+1.4
    for s in(-1,1):B(g,'Paroi',(x-3.8,x),(-23,t),(min(s*4,s*6),max(s*4,s*6)),PALE)
B(g,'Linteau',(-98.2,-97),(-14,-10.5),(-6,6),PALE)
B(g,'Palier',(-143,-125),(-1.5,.02),(-8,8),COQUE);B(g,'LisereDore',(-141,-126),(.02,.06),(-.25,.25),DORE)
for z in(-6,6):B(g,'Pilier',(-141,-139),(0,8),(z-1,z+1),PALE)
B(g,'Arche',(-141,-139),(8,9.6),(-7,7),PALE);panneau(g,-136,.5,0,'La faille des Chutes. L\'escalier des Oumé descend dans le défilé.',5)
# l'escalier qui s'enfonce sous la dune, vers les Chutes suspendues
for i in range(10):B(g,'Marche',(-144.7-1.4*i,-143.3-1.4*i),(-12.5,-.85*(i+1)),(-3,3),PALE)
B(g,'LisereDore',(-143.45,-143.3),(-.85,-.81),(-3,3),DORE)
for s in(-1,1):B(g,'Paroi',(-158.6,-143.),(-12.5,6.2),(min(s*3,s*4.6),max(s*3,s*4.6)),PALE)
B(g,'Paroi',(-160.,-158.6),(-12.5,6.2),(-4.6,4.6),PALE);B(g,'Toit',(-160.,-143.),(5.,6.4),(-4.6,4.6),PALE)
O.append(f'[node name="VersLesChutes" type="Node3D" parent="{g}"]\ntransform = {tr(-154.5,-5.5,0)}\nscript = ExtResource("passage")\ntaille = Vector3(2.4, 9, 6)\nvers = "chutes"\ncode = "ch1"\nentree = "arene"\n')
g=groupe('Portes');B(g,'PorteDesChutes',(-98,-97.2),(-20,-14),(-4,4),FERME);B(g,'Eboulis',(CX-3,CX+3),(-20,-15),(22.4,23.4),FERME)
# --- la machine
O.append(f'[node name="Fouisseuse" type="Node3D" parent="."]\ntransform = {tr(CX,FOND,0)}\nscript = ExtResource("fouisseuse")\n')
# --- salles, objets
O.append('[node name="Salles" type="Node3D" parent="."]\n')
W=1.57
salle('t2','Terrasse ouest',(-10,16.4),(-3,30),(-18,18),(8,.1,0),W,-12.,'Avance vers l\'ouest')
salle('ar3','Couloir de l\'hélice',(-44,-10),(-3,8.5),(-6,6),(-13,.1,0),W,-12.,'Ralentis l\'hélice, puis cours')
salle('ar4','Terrier de la machine',(CX-10,CX+10),(-31,-13),(23,50),(CX,-19.9,26),3.14,-40.,secret=True)
salle('ar1','Route des Chutes',(-144,-97.6),(-24,25),(-9,9),(-99.5,-19.9,0),W,-40.,'Monte vers la sortie')
salle('ar2','Cuvette',(-97.6,-44),(-24,50),(-34,34),(-58,-19.9,0),W,-40.,'Survis à la Fouisseuse')
O.append('[node name="Objets" type="Node3D" parent="."]\n')
objet('ReserveTerrier',CX-7.6,-20,38.6,0,'Réserve d\'énergie : 20 points de plus, pour toujours.')
O.append('[node name="Pirates" type="Node3D" parent="."]\n')
# --- habillage : ce qu'on voit (outils/habillage.py)
import habillage as ha, mises_en_scene as mi
def extra(ch,pose=mi.decor_arene(h1,CX,FOND)):pose(ch);ha.ombre_relief(hauteur,-160,40,-60,60,3.,trou)
ha.SANS.append((17,19,0,8,-6,6))
ha.habiller('arene',h1,mi.STYLES_ARENE,extra)
percer.trouer_habits('arene',[(16.8,18.9,-3,6.2,-2.75,2.75)])
percer.coquille(O,B,'TempleOuest','Temple',[((17.8,18.8),(-2,25),(-38,-2.75)),((17.8,18.8),(-2,25),(2.75,12)),((17.8,18.8),(6.2,25),(-2.75,2.75))],PALE)
R_='''[ext_resource type="Script" path="res://scripts/porte.gd" id="porte"]
[ext_resource type="Script" path="res://scripts/helice.gd" id="helice"]
[ext_resource type="Script" path="res://scripts/passage.gd" id="passage"]
[ext_resource type="Script" path="res://scripts/fouisseuse.gd" id="fouisseuse"]
[ext_resource type="PackedScene" path="res://modeles/helice.glb" id="pales"]
[ext_resource type="PackedScene" path="res://scenes/region/arene_habits.scn" id="habits"]
'''
ecrire_scene('scenes/region/arene.tscn','Arene','arene.gd','arene_terrain.obj',(8,.1,0),R_)
# tout est dessiné autour de la terrasse ; dans le jeu, l'arène est à sa place, à l'ouest du temple
percer.decaler('scenes/region/arene.tscn',(-177.8,-.05,-112))
