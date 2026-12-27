"""Fabrique les salles d'épreuve oumées, une par pouvoir : des pièces géométriques, à la façon de Tron, dessinées par les Oumé.
Usage, depuis la racine du projet :
  python3 outils/epreuve.py ancre && godot --headless -s outils/habits.gd -- epreuve_ancre
Noms : portail, frein, ancre, memoire, echo, moteur. Le dessin est dans outils/tron.py."""
import sys
from tron import *

def depart(g,fond=True,cotes=(-6,6)):
    """la plateforme où tout commence"""
    B(g,'Sol',(-7,7),(-1.2,0),(-8,8),SOMBRE);B(g,'Fond',(-8,8),(0,8),(8,9),COQUE)
    for x in cotes:
        for z in(-5.5,0,5.5):B(g,'Colonne',(x-.4,x+.4),(0,6.4),(z-.4,z+.4),PALE)
        B(g,'Poutre',(x-.6,x+.6),(6.4,7),(-7,7),COQUE)
def salle_libre(g,y,z0,z1,trophee,h=14,texte='Épreuve réussie.',x=14):
    """grande salle fermée ; trophee : (x, y, z) du solide d'or"""
    LIBRES.add(g);B(g,'Mur',(-x-1,-x),(y,y+h),(z1,z0),COQUE);B(g,'Mur',(x,x+1),(y,y+h),(z1,z0),COQUE);B(g,'Mur',(-x,x),(y,y+h),(z1-1,z1),COQUE)
    noeud('.','Trophee',*trophee,'trophee',f'texte = "{texte}"')
def portail():
    O.append('[node name="Dalles" type="Node3D" parent="."]\n')
    # --- 1. franchir : un vide de 24 m
    g=groupe('E1_Franchir');B(g,'Sol',(-7,7),(-1.2,0),(-6,8),SOMBRE);B(g,'Fond',(-8,8),(0,8),(8,9),COQUE);porte(g,-8,-7,0,7,-6,8,COQUE,oz=(-3.2,1.2),oy=(0,3.4));dalle('D1a',(-7,1.7,-1),(4.4,3.4),'+x',True)
    for z in(-4.5,.5,5.5):B(g,'Colonne',(6.1,6.9),(0,7),(z-.4,z+.4),PALE)
    B(g,'Poutre',(6,7),(7,7.6),(-6,8),COQUE)
    # --- 2. monter : la dalle du bas est sur le mur de gauche, celle du haut au-dessus de la corniche
    g=groupe('E2_Monter');B(g,'Sol',(-7,7),(-1.2,0),(-56,-30),SOMBRE);porte(g,.2,6.2,0,4.4,-41,-40,COQUE,ox=(1,5.4),oy=(0,3.4));dalle('D1b',(3.2,1.7,-40),(4.4,3.4),'+z',True)
    porte(g,-8,-7,0,8,-56,-38,COQUE,oz=(-52.2,-47.8),oy=(0,3.4));dalle('D2a',(-7,1.7,-50),(4.4,3.4),'+x',True)
    for z in(-33,-37,-45,-53):B(g,'Colonne',(6.1,6.9),(0,7),(z-.4,z+.4),PALE)
    # --- 3. l'élan : un puits de 22 m, et une dalle très haut au-dessus du vide
    g=groupe('E3_Elan');sol_troue(g,'Corniche',(-7,7),(-1.2,8),(-70,-56),(-6,-1.6),(-68,-63.6))
    porte(g,7,8,8,16,-70,-56,COQUE,oz=(-63.2,-58.8),oy=(9.6,13.2));dalle('D2b',(7,11.4,-61),(4.4,3.6),'-x')
    sol_troue(g,'Fond',(-8.5,.9),(-15.2,-14),(-70.5,-61.1),(-6.2,-1.4),(-68.2,-63.4));dalle('D3a',(-3.8,-14,-65.8),(4.8,4.8),'+y')
    porte(g,-7,2.6,8,23,-71,-70,COQUE,ox=(-2.4,2.4),oy=(17.,21.));dalle('D3b',(0,19,-71),(4.8,4.),'-z');B(g,'Balcon',(2.6,7),(6.8,8),(-77,-70),SOMBRE)
    # --- 4. tirer au travers : la cible est derrière le mur de la fenêtre
    g=groupe('E4_Viser');B(g,'Sol',(-7,7),(4.8,6),(-117,-97),SOMBRE);porte(g,-8,-7,6,13,-117,-103,COQUE,oz=(-112.2,-107.8),oy=(6,9.4));dalle('D4a',(-7,7.7,-110),(4.4,3.4),'+x',True)
    porte(g,7,8,6,13,-117,-99,COQUE,oz=(-108,-104.6),oy=(7,9.6));B(g,'SolCache',(8,17),(4.8,6),(-117,-99),SOMBRE);porte(g,17,18,6,13,-117,-99,COQUE,oz=(-108.8,-103.8),oy=(6.4,10.4));dalle('D4b',(17,8.4,-106.3),(5,4),'-x')
    B(g,'MurCache',(8,18),(6,13),(-99,-98),COQUE);B(g,'MurCache',(8,14),(6,13),(-118,-117),COQUE);porte(g,-14,14,6,20,-118,-117,COQUE,ox=(-2.6,2.6),oy=(6,11));O.append(f'[node name="Herse" type="StaticBody3D" parent="{g}"]\ntransform = {tr(0,8.5,-117.5)}\nscript = ExtResource("bloc")\ntaille = Vector3(5.2, 5, 0.6)\nmatiere = {FERME}\n')
    O.append(f'[node name="Cible" type="StaticBody3D" parent="{g}"]\ntransform = {tr(8.75,8.7,-111.6,math.pi/2)}\nscript = ExtResource("interrupteur")\nporte = NodePath("../Herse")\nduree = 10.0\n')
    # --- 5. la salle libre
    g=groupe('E5_Libre');sol_troue(g,'Sol',(-14,14),(4.8,6),(-148,-118),(-9,-3),(-136,-130));dalle('D5sol',(-6,6,-133),(6,6),'+y')
    sol_troue(g,'Plafond',(-14,14),(20,21.2),(-148,-118),(-9,-3),(-136,-130),COQUE);dalle('D5plafond',(-6,20,-133),(6,6),'-y')
    porte(g,-15,-14,6,20,-148,-118,COQUE,oz=(-128,-121),oy=(6,9.4));dalle('D5ouest',(-14,7.7,-124.5),(7,3.4),'+x',True);porte(g,14,15,6,20,-148,-118,COQUE,oz=(-141,-134),oy=(12,16));dalle('D5est',(14,14,-137.5),(7,4),'-x')
    porte(g,-14,14,6,20,-149,-148,COQUE,ox=(-4,4),oy=(6,10.85));dalle('D5fond',(0,8.425,-148),(8,4.85),'+z',True)
    B(g,'Estrade',(5,13),(6,9),(-131,-123),SOMBRE)
    def noeud(p,n,x,y,z,s,props='',yaw=0,genre='Node3D'):O.append(f'[node name="{n}" type="{genre}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\nscript = ExtResource("{s}")\n{props}\n')
    O.append('[node name="Eclats" type="Node3D" parent="."]\n')
    for i,(x,y,z) in enumerate(((-4.6,0,6),(4,0,-34.5),(-4.5,0,-44),(4.6,8,-66),(4.8,8,-75.4),(4.4,6,-100),(13,6,-114),(-11,6,-141),(9,9,-127))):noeud('Eclats',f'Eclat{i+1}',x,y,z,'eclat')
    O.append('[node name="Caisses" type="Node3D" parent="."]\n')
    for i,(x,z) in enumerate(((3,-124),(4,-125),(-11,-128),(10,-140))):noeud('Caisses',f'Caisse{i+1}',x,6.6,z,'objet_libre','genre = "caisse"\ntaille = 1.3',x,'RigidBody3D')
    terminaux(9.5,6.2,6,-145)
    O.append('[node name="Portails" type="Node3D" parent="."]\nscript = ExtResource("portails")\n')
    LIBRES.add('E5_Libre')
    ecrire('portail',[[(0,.05,4.5),99,"Ouvre deux portails, puis traverse","Charge le canon jusqu'au bip, puis tire un bloc sur la pierre claire. Recommence ailleurs : les deux iris s'ouvrent."],
        [(0,.05,-32.5),-31,"Monte sur la corniche","Un portail en bas, un portail en haut."],
        [(4.5,8.05,-59),-57,"Tombe de haut : l'élan te suit","Un portail tout au fond du puits, l'autre sur la dalle claire, en haut, au-dessus du balcon."],
        [(0,6.05,-100),-98,"Ouvre la porte en tirant à travers les portails","Tes tirs passent aussi par les portails. Cherche la cible derrière la fenêtre."],
        [(0,6.05,-121),-119,"Salle libre : essaie ce que tu veux","Sol, plafond, murs : tout est clair ici. Les pinces peuvent aussi lancer les caisses au travers."]],
        -66,-150,((-13,-3,13),(-22,-3,13),(-86,2,15),(-92,2,15)),[(x,-1.5 if z>-90 else 4.6,z) for x,z in((-6,7),(6,-5),(-6,-31),(6,-55),(6,-69),(-6,-57),(-6,-98),(6,-98),(-13,-119),(13,-119),(-13,-147),(13,-147))])
def frein():
    g=groupe('E1_Presses');depart(g);B(g,'Sol',(-7,7),(-1.2,0),(-42,-8),SOMBRE)
    for a,b in((-7,-3.55),(3.55,7)):B(g,'Mur',(a,b),(0,9),(-33,-9),COQUE)
    for i,z in enumerate((-14,-21,-28)):O.append(f'[node name="Presse{i+1}" parent="{g}" instance=ExtResource("presse")]\ntransform = {tr(0,2.5,z)}\ndecalage = {i*1.3}\nmatiere = 1\n')
    g=groupe('E2_Navettes');mobile(g,'Navette1',0,-.4,-48,(5,.8,5),'frein',(6,0,0),1.6);mobile(g,'Navette2',0,-.4,-57,(5,.8,5),'frein',(6,0,0),1.6,phase=.08)
    g=groupe('E3_Rotor');B(g,'Sol',(-7,7),(-1.2,0),(-86,-63),SOMBRE);porte(g,-7,7,0,9,-73.3,-72.3,COQUE,ox=(-3.2,3.2),oy=(0,6.2));noeud(g,'Rotor',0,3.0,-72.8,'helice')
    for z in(-66,-79):
        for x in(-6,6):B(g,'Colonne',(x-.4,x+.4),(0,6.4),(z-.4,z+.4),PALE)
    g=groupe('E4_Libre');B(g,'Sol',(-14,14),(-1.2,0),(-118,-86),SOMBRE);salle_libre(g,0,-86,-118,(4,13,-113.5),20,'Le Frein te répond. Épreuve réussie.')
    porte(g,-14,14,0,20,-87,-86,COQUE,ox=(-3,3),oy=(0,6));B(g,'Corniche',(-14,-5),(0,6.6),(-118,-109),SOMBRE);B(g,'Estrade',(0,8),(0,13),(-118,-109),SOMBRE)
    mobile(g,'Monte1',-9.5,3.0,-106.6,(3.6,.8,3.6),'frein',(0,3.2,0),1.2);mobile(g,'Monte2',-2.5,9.6,-112,(3.6,.8,3.6),'frein',(0,3.2,0),1.3,phase=.4)
    terminaux(11,7.8,0,-90,math.pi,(-10,0,-90))
    ecrire('frein',[[(0,.05,4.5),99,"Passe les presses avec le Frein","Charge le canon jusqu'au bip, puis tire le Frein sur ce qui va trop vite. Sans charge, il ne part pas."],
        [(0,.05,-38),-36,"Ralentis les navettes et traverse","Une seule bulle peut prendre les deux navettes."],
        [(0,.05,-65),-64,"Traverse le rotor entre deux pales","Attends que la pale soit passée, puis avance."],
        [(0,.05,-89.5),-88,"Salle libre : atteins le solide d'or","Les monte-charge sont trop rapides : ralentis-les pour grimper."]],
        -56,-118,((-46,-4,15),(-52.5,-4,15),(-59,-4,15)),[(x,-1.5,z) for x in(-6,6) for z in(7,-7,-41,-64,-85)]+[(x,-1.5,z) for x in(-13,13) for z in(-88,-117)],True)
def ancre():
    def ch(g,n,x,z,t,**k):noeud(g,n,x,k.pop('y',0),z,'chute',f'taille = {v3(t)}\n'+'\n'.join(f'{a} = {b}' for a,b in k.items()),genre='AnimatableBody3D')
    g=groupe('E1_Vide');depart(g)
    for i,(x,z) in enumerate(((-1.5,-12.6),(2,-18.4),(-1,-24.4))):ch(g,f'Bloc{i+1}',x,z,(3.4,.9,3.4),haut=10,bas=-8,vitesse=4.5,decalage=i*.37%1)
    g=groupe('E2_Paroi');B(g,'Sol',(-7,7),(-1.2,0),(-46,-30),SOMBRE);B(g,'Corniche',(-7,7),(-1.2,8),(-60,-46),SOMBRE)
    for i,x in enumerate((-2.8,2.8)):
        for j in(0,1):ch(g,f'Bloc{2*i+j+1}',x,-43.4,(3,.9,3),haut=17,bas=.5,vitesse=3.4,decalage=(j*.5+i*.25)%1)
    g=groupe('E3_Lances')
    for i,z in enumerate((-64.7,-71.1,-77.5,-83.7)):
        s=1 if i%2 else -1;ch(g,f'Bloc{i+1}',17*s,z,(3.4,.9,3.4),y=1.6,vers=f'Vector3({-34*s}, 0, 0)',fleche=6.0,vitesse=9.0,decalage=i*.29%1)
        for x in(-18.5,18.5):B(g,'Lanceur',(x-1.5,x+1.5),(-1,3),(z-1.5,z+1.5),PALE)
    g=groupe('E4_Pluie');B(g,'Sol',(-14,14),(6.8,8),(-99,-88),SOMBRE);B(g,'Estrade',(-5,5),(6.8,18),(-131,-123),SOMBRE);salle_libre(g,0,-88,-131,(0,18,-127),30,"L'Ancre te répond. Épreuve réussie.")
    for i,(x,z) in enumerate(((-7,-103),(0,-104),(7,-103),(-4,-109.5),(4,-109.5),(-7,-116),(0,-115),(7,-116),(-3,-120.4),(3,-120.4))):ch(g,f'Bloc{i+1}',x,z,(3.2,.9,3.2),haut=27,bas=-8,vitesse=4.6,decalage=i*.31%1)
    terminaux(11,7.8,8,-92,math.pi)
    O.append('[node name="Outil" type="Node3D" parent="."]\nscript = ExtResource("ancre")\n')
    ecrire('ancre',[[(0,.05,4.5),99,"Fige les pierres qui tombent, et traverse","Charge le canon jusqu'au bip, puis lance l'Ancre sur une pierre qui tombe : elle s'arrête en l'air, dix-huit secondes. Trois à la fois."],
        [(0,.05,-33),-31,"Grimpe la paroi","Fige une pierre à ta hauteur, monte dessus, et fige la suivante plus haut."],
        [(0,8.05,-50),-47,"Traverse sur les pierres lancées","Des machines les lancent en cloche. Fige-les quand elles passent devant toi."],
        [(0,8.05,-90.5),-89,"Salle libre : atteins le solide d'or","Il pleut des pierres. Fais-toi un escalier."]],
        -62,-131,((-13,-4,16),(-25,-4,16)),[(x,-1.5,z) for x in(-6,6) for z in(7,-7,-31,-45)]+[(x,6.5,z) for x in(-13,13) for z in(-89,-98)])
def memoire():
    def sv(g,n,x,y,z,t,passe=True,**k):noeud(g,n,x,y,z,'souvenir',f'taille = {v3(t)}\ndu_passe = {str(passe).lower()}\n'+'\n'.join(f'{a} = {b}' for a,b in k.items()),genre='StaticBody3D')
    def fantome(g,n,pts,**k):noeud(g,n,*pts[0],'oume','chemin = PackedVector3Array('+', '.join('%g'%v for p in pts for v in p)+')\n'+'\n'.join(f'{a} = {b}' for a,b in k.items()))
    g=groupe('E1_Pont');depart(g);B(g,'Moignon',(-2.2,2.2),(-1,0),(-10.6,-8),SOMBRE);B(g,'Moignon',(-2.2,2.2),(-1,0),(-34,-31.4),SOMBRE)
    sv(g,'Tablier',0,-.35,-21,(4.2,.7,20.8));sv(g,'ParapetG',-1.95,.35,-21,(.3,.7,20.8));sv(g,'ParapetD',1.95,.35,-21,(.3,.7,20.8));fantome(g,'Passant1',[(-.8,0,-9),(-.8,0,-33)],vitesse=3.4);fantome(g,'Passant2',[(.9,0,-32),(.9,0,-10)],vitesse=2.8)
    g=groupe('E2_Mur');B(g,'Sol',(-7,7),(-1.2,0),(-66,-34),SOMBRE)
    for a,b in((-7,-4),(4,7)):B(g,'Mur',(a,b),(0,8),(-64,-40),COQUE)
    sv(g,'Gravats',0,3.2,-46,(8,6.4,3),False,gravats='true');sv(g,'Portail',0,3.6,-55.5,(8,7.2,.8),True)
    g=groupe('E3_Code');B(g,'Sol',(-10,10),(-1.2,0),(-90,-66),SOMBRE);porte(g,-10,10,0,8,-90,-89,COQUE,ox=(-2.4,2.4),oy=(0,5));herse(g,'Herse',0,2.5,-89.5,(4.8,5,.6))
    for x in(-10.5,10.5):B(g,'Mur',(x-.5,x+.5),(0,8),(-90,-66),COQUE)
    noeud(g,'Code',0,0,0,'code','porte = NodePath("../Herse")\nrecul = 1.4')
    for i,x in enumerate((-6,-2,2,6)):B(g,'Stele',(x-.95,x+.95),(0,3),(-81.8,-81),PALE);noeud(g+'/Code',f'Signe{i+1}',x,1.8,-80.85,'glyphe',f'signe = {i}\nduree = 1.0',genre='StaticBody3D')
    g=groupe('E4_Dalles');B(g,'Sol',(-7,7),(-1.2,0),(-95,-90),SOMBRE);noeud(g,'Champ',0,0,-95,'champ')
    g=groupe('E5_Place');B(g,'Sol',(-14,14),(-1.2,0),(-150,-113.2),SOMBRE);salle_libre(g,0,-113.2,-150,(0,9.6,-146),16,"La Mémoire te répond. Épreuve réussie.");B(g,'Estrade',(-6,6),(0,9.6),(-150,-142),SOMBRE)
    for i in range(7):sv(g,f'Marche{i+1}',-9.5,.6+i*1.2-.6,-125-i*2.3,(4.6,1.2,2.4))
    sv(g,'Palier',-8.6,8.6,-143.6,(5.2,1.2,5))
    for i,(x,z,h) in enumerate(((8,-124,2.6),(10,-131,3.2),(3.6,-133,2.4),(-3.5,-136,2.2),(9.6,-138,2.6))):sv(g,f'Maison{i+1}',x,h/2,z,(3.4,h,3.2));sv(g,f'Toit{i+1}',x,h+.25,z,(4.2,.5,4),matiere=2)
    for i,(x,z) in enumerate(((5.6,-127.6),(-4.6,-128),(1.2,-126))):B(g,'Ruine',(x-.7,x+.7),(0,.7+.3*i),(z-.6,z+.6),PALE)
    for i,p in enumerate((((-6,-118),(5,-118),(5,-129),(-5,-131)),((11,-120),(4,-121),(5.6,-135),(12,-134.5)),((0,-124),(0,-138),(5.6,-138)),((-12,-120),(-3,-125),(-4,-138)),((7,-135),(1,-129.6),(-1,-136)))):fantome(g,f'Badaud{i+1}',[(x,0,z) for x,z in p],vitesse=1.6+.3*i,pause=.9)
    terminaux(11.5,8.3,0,-116.5,math.pi)
    O.append('[node name="Outil" type="Node3D" parent="."]\nscript = ExtResource("memoire")\n')
    ecrire('memoire',[[(0,.05,4.5),99,"Rappelle le pont, et traverse","Charge le canon jusqu'au bip, puis lance la Mémoire : le passé du lieu revient quatorze secondes. Le pont y tient encore."],
        [(0,.05,-36.5),-35,"Un mur aujourd'hui, une porte hier","Dans le passé, pas de gravats, mais une porte fermée. Un second appui revient au présent."],
        [(0,.05,-68),-66.5,"Trouve l'ordre des quatre signes","Un Oumé les touchait dans le bon ordre. Regarde-le faire, puis tire dessus dans le présent."],
        [(0,.05,-92),-90.5,"Traverse sur les dalles sûres","Les fausses dalles s'effondrent. Suis les pas du fantôme."],
        [(0,.05,-115.5),-114,"Salle libre : atteins le solide d'or","C'était une place. L'escalier d'autrefois monte encore, le temps d'un souvenir."]],
        -74,-150,((-15,-4,14),(-21,-4,14),(-27,-4,14),(-101,-5,15),(-107,-5,15)),[(x,-1.5,z) for x in(-6,6) for z in(7,-7,-35,-65,-91,-94)]+[(x,-1.5,z) for x in(-13,13) for z in(-115,-149)])
def echo():
    def serrure(g,src,verrou,n='Serrure'):O.append(f'[node name="{n}" type="Node" parent="{g}"]\nscript = ExtResource("serrure")\nsources = Array[NodePath](['+', '.join(f'NodePath("../{s}")' for s in src)+f'])\nporte = NodePath("../Herse")\nverrou = {str(verrou).lower()}\n')
    def cloison(g,z):porte(g,-7,7,0,8,z-1,z,COQUE,ox=(-2.2,2.2),oy=(0,5));herse(g,'Herse',0,2.5,z-.5,(4.4,5,.6))
    g=groupe('E1_Plaque');depart(g);B(g,'Sol',(-7,7),(-1.2,0),(-26,-8),SOMBRE);cloison(g,-25);noeud(g,'Plaque',-4.6,0,-11,'plaque');serrure(g,['Plaque'],False)
    g=groupe('E2_Deux');B(g,'Sol',(-7,7),(-1.2,0),(-52,-26),SOMBRE);cloison(g,-51);noeud(g,'PlaqueG',-5.4,0,-32,'plaque');noeud(g,'PlaqueD',5.4,0,-45,'plaque');serrure(g,['PlaqueG','PlaqueD'],True)
    g=groupe('E3_Cibles');B(g,'Sol',(-7,7),(-1.2,0),(-80,-52),SOMBRE);cloison(g,-79);porte(g,-.5,.5,0,6,-74,-54.5,COQUE,oz=(-62,-58),oy=(1.1,2.6))
    noeud(g,'SigneG',-.72,2.0,-69,'glyphe','signe = 0\nduree = 1.0',-math.pi/2,'StaticBody3D');noeud(g,'SigneD',.72,2.0,-69,'glyphe','signe = 1\nduree = 1.0',math.pi/2,'StaticBody3D');serrure(g,['SigneG','SigneD'],True)
    g=groupe('E4_Echelle');B(g,'Sol',(-7,7),(-1.2,0),(-94,-80),SOMBRE)
    for x in(-6,6):
        for z in(-83,-90):B(g,'Colonne',(x-.4,x+.4),(0,6.4),(z-.4,z+.4),PALE)
    g=groupe('E5_Libre');B(g,'Sol',(-14,14),(-1.2,4.9),(-128,-94),SOMBRE);salle_libre(g,4.9,-94,-128,(0,14.4,-124),16,"L'Écho te répond. Épreuve réussie.");B(g,'Estrade',(-5,5),(4.9,14.4),(-128,-120),SOMBRE)
    noeud(g,'Plaque',-10,4.9,-104,'plaque');mobile(g,'Monte',0,4.6,-117.6,(4,.8,4),'source',(0,9.3,0),2.4,source='NodePath("../Plaque")');terminaux(11.5,8.3,4.9,-98,math.pi,(11,4.9,-122))
    O.append('[node name="Outil" type="Node3D" parent="."]\nscript = ExtResource("echo")\n')
    ecrire('echo',[[(0,.05,4.5),99,"Laisse ton écho sur la plaque","Reste trois secondes sur la plaque en chargeant le canon, va devant la porte, puis lance l'Écho : il refait tes huit dernières secondes."],
        [(0,.05,-28),-27,"Les deux plaques en même temps","Une pour ton écho, une pour toi."],
        [(0,.05,-53.4),-53,"Les deux signes en même temps","Chaque signe reste allumé une seconde. Tire sur l'un, passe de l'autre côté, et laisse ton écho tirer avec toi."],
        [(0,.05,-82),-81,"Monte sur les épaules de ton écho","Tiens-toi un moment contre la paroi, recule, lance l'Écho, et saute sur sa tête."],
        [(0,4.95,-96),-94.5,"Salle libre : atteins le solide d'or","Le monte-charge ne monte que si la plaque est foulée."]],
        -60,-128,(),[(x,-1.5,z) for x in(-6,6) for z in(7,-7,-25,-51,-79,-93)]+[(x,-1.5,z) for x in(-13,13) for z in(-95,-127)])
def moteur():
    def oume(g,n,pts,dits,**k):noeud(g,n,*pts[0],'oume','genre = "fige"\nchemin = PackedVector3Array('+', '.join('%g'%v for p in pts for v in p)+')\nparoles = PackedStringArray('+', '.join('"%s"'%d for d in dits)+')\n'+'\n'.join(f'{a} = {b}' for a,b in k.items()))
    g=groupe('E1_Pont');depart(g)
    for i,(z,c,p,f) in enumerate(((-13.5,8,9,.25),(-21,-9,11,.25),(-28.5,8,7.5,.25))):mobile(g,f'Dalle{i+1}',0,-.4,z,(5,.8,5),'temps',(c,0,0),p,phase=f)
    g=groupe('E2_Monte');B(g,'Sol',(-7,7),(-1.2,0),(-51,-34),SOMBRE);porte(g,-7,7,0,18,-52,-51,COQUE,ox=(-2.2,2.2),oy=(8,11.4));mobile(g,'Monte',0,7.0,-48.7,(4.2,.8,4.2),'temps',(0,6.6,0),9,phase=.75,arret=.05)
    g=groupe('E3_Herses');B(g,'Sol',(-7,7),(6.8,8),(-80,-52),SOMBRE)
    for a,b in((-7,-3.1),(3.1,7)):B(g,'Mur',(a,b),(8,14.2),(-78,-54),COQUE)
    for i,(z,p) in enumerate(((-58,3.2),(-62.4,4.4),(-68,5.4),(-72.4,2.6))):mobile(g,f'Herse{i+1}',0,14.1,z,(6.1,6.2,1.2),'temps',(0,3.1,0),p,phase=.75,arret=.5)
    g=groupe('E4_Place');B(g,'Sol',(-14,14),(6.8,8),(-116,-80),SOMBRE);salle_libre(g,8,-80,-116,(0,19,-112),18,"Le temps des Oumé te répond. Épreuve réussie.");B(g,'Estrade',(-5,5),(8,19),(-116,-108),SOMBRE)
    mobile(g,'Navette1',-9,9.6,-102,(3.6,.8,3.6),'temps',(0,2.2,0),6,phase=.75);mobile(g,'Navette2',-9,13.8,-108,(3.6,.8,3.6),'temps',(0,0,3.4),5,phase=.25);mobile(g,'Navette3',-7.2,17,-113,(3.4,.8,3.4),'temps',(0,1.8,0),6,phase=.0)
    for i,(x,z) in enumerate(((4,-92),(9,-98),(-4,-94))):B(g,'Table',(x-.9,x+.9),(8,8.6),(z-.6,z+.6),PALE)
    L=[["« Ah. Un géant. Tu es devant ma lumière. »","« Oui, oui, le temps s'arrête et repart. Pousse-toi. »"],["« Nous avons inventé le temps. Et toi, tu as inventé quoi ? »"],["« Ne touche à rien. Surtout avec ces mains. »"],["« Tu parles fort, pour quelqu'un d'aussi peu instruit. »","« Le monte-charge ? Trivial. Même toi, tu pourrais. »"],["« Quelle heure est-il ? Question piège. C'est nous qui décidons. »"]]
    for i,p in enumerate((((0,-86.5),),((5.6,-93.6),(5.6,-90),(9,-90)),((10.6,-99.6),(6,-101),(11,-104)),((-2.4,-95.6),(-2.6,-100)),((-11,-88),(-5,-90),(-11,-95)))):oume(g,f'Oume{i+1}',[(x,8,z) for x,z in p],L[i],vitesse=1.3+.15*i,pause=1.2)
    terminaux(11.5,8.3,8,-83.5,math.pi)
    O.append('[node name="Outil" type="Node3D" parent="."]\nscript = ExtResource("temps")\n')
    ecrire('moteur',[[(0,.05,4.5),99,"Fais couler le temps, puis fige le pont","Charge le canon jusqu'au bip, puis lance le moteur du temps : le lieu se remet en marche. Un second appui le fige, sans charge."],
        [(0,.05,-36.5),-35,"Prends le monte-charge","Monte dessus, lance le temps, et fige-le devant l'ouverture."],
        [(0,8.05,-54),-52.5,"Passe les quatre herses","Elles n'ont pas le même rythme. Fige-les quand la voie est libre."],
        [(0,8.05,-82),-80.5,"Salle libre : réveille les Oumé","Ils ne sont pas morts. Lance le temps, approche-toi, et écoute-les."]],
        -56,-116,((-13.5,-5,18),(-21,-5,18),(-28.5,-5,18)),[(x,-1.5,z) for x in(-6,6) for z in(7,-7,-35,-50)]+[(x,6.5,z) for x in(-13,13) for z in(-81,-115)])
globals()[sys.argv[1]]()
