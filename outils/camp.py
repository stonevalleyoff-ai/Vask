"""Le camp de la Main Noire. Importé par region_dunes.py.
Sol plat à y = 0, de x = 217 à 339 et de z = -188 à -132. Soren arrive par l'ouest, en bas de la grande descente.
Cour (k2) > hangar (k5, le chef) > forage (k7). Au nord : dortoirs (k3), radio (k4), armurerie (k6)."""
import math
import blocs
from blocs import *
JAUNE,ORANGE,VERT,BLEU='1, 0.8, 0.45','1, 0.45, 0.2','0.35, 1, 0.6','0.45, 0.85, 1'
def noeud(p,n,genre,x,y,z,script,props,yaw=0):O.append(f'[node name="{nom(n,p)}" type="{genre}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\nscript = ExtResource("{script}")\n'+props+'\n')
def lampe(p,x,y,z,c=JAUNE,portee=11,force=1.6):O.append(f'[node name="{nom("Lampe",p)}" type="OmniLight3D" parent="{p}"]\ntransform = {tr(x,y,z)}\nlight_color = Color({c}, 1)\nlight_energy = {force}\nomni_range = {portee}\nshadow_enabled = false\n')
def pente(p,n,xa,ya,xb,yb,z,l,ep,m,dessous=False):
    """dalle inclinée qui descend vers l'est : sa face du dessus (ou du dessous) passe par (xa,ya) et (xb,yb)"""
    t=math.atan2(ya-yb,xb-xa);L=math.hypot(xb-xa,yb-ya);s=(1 if dessous else -1)*ep/2;x=(xa+xb)/2+math.sin(t)*s;y=(ya+yb)/2+math.cos(t)*s
    O.append(f'[node name="{nom(n,p)}" type="StaticBody3D" parent="{p}"]\ntransform = {tr(x,y,z,math.pi/2,1,t)}\nscript = ExtResource("bloc")\ntaille = Vector3({l:.4g}, {ep:.4g}, {L:.4g})\nmatiere = {m}\n')
def conteneur(p,x,z,l,pr,n=1,k=0):
    for i in range(n):B(p,'Conteneur',(x-l/2,x+l/2),(i*2.6,.0+(i+1)*2.6-.03),(z-pr/2,z+pr/2),[ROUILLE,COQUE,SOMBRE][(k+i)%3])
def batiment(g,x,z,haut,m,portes,toit=.4):
    """quatre murs et un toit. portes : (côté, début, fin, hauteur)"""
    e=.6;q={p[0]:p for p in portes}
    for c,a,b in(('s',z[1]-e,z[1]),('n',z[0],z[0]+e)):
        if c in q:porte(g,x[0],x[1],0,haut,a,b,m,ox=q[c][1:3],oy=(0,q[c][3]))
        else:B(g,'Mur',x,(0,haut),(a,b),m)
    for c,a,b in(('o',x[0],x[0]+e),('e',x[1]-e,x[1])):
        if c in q:porte(g,a,b,0,haut,z[0]+e,z[1]-e,m,oz=q[c][1:3],oy=(0,q[c][3]))
        else:B(g,'Mur',(a,b),(0,haut),(z[0]+e,z[1]-e),m)
    B(g,'Toit',x,(haut,haut+toit),z,m);B(g,'Dalle',(x[0]+e,x[1]-e),(-.5,.04),(z[0]+e,z[1]-.1),SOMBRE)
def pont():
    """pont de ravitaillement : le raccourci entre la cour du camp et la cale"""
    g=groupe('PontDuCamp');B(g,'Tablier',(231.5,238.5),(-.7,.02),(-132,-94),COQUE);B(g,'Tablier',(231.5,238.5),(-.7,.02),(-94,-82),ROUILLE);B(g,'Tablier',(231.5,238.5),(-.7,.02),(-66,-42),COQUE)
    B(g,'MurDore',(238.7,239.5),(-3,7),(-88,-61),DORE)
    for z in(-98,-84,-64,-50):
        B(g,'Arceau',(230.7,231.5),(-1,6),(z-.6,z+.6),ROUILLE);B(g,'Arceau',(238.5,239.3),(-1,6),(z-.6,z+.6),ROUILLE);B(g,'Arceau',(230.7,239.3),(6,6.7),(z-.6,z+.6),ROUILLE)
        B(g,'Pylone',(234.2,235.8),(-15,-.7),(z-.8,z+.8),SOMBRE)
    noeud(g,'Raccourci','Marker3D',235,.6,-44.6,'raccourci','bloc = "C7_Cale/Grille"\nrayon = 3.4\ntexte = "La grille du camp est ouverte. Raccourci vers la cale."')
def cour():
    g=groupe('K2_Cour')
    porte(g,221.5,222.5,-1,6,-171.5,-131.5,ROUILLE,oz=(-156,-144),oy=(-1,5));B(g,'Enseigne',(221.3,221.5),(5,8),(-154,-146),SOMBRE)
    porte(g,222.5,258,-1,6,-132.5,-131.5,ROUILLE,ox=(231,239),oy=(0,5.2))
    porte(g,257,258,0,6,-172,-132.5,ROUILLE,oz=(-160,-152),oy=(0,5))
    B(g,'Mur',(221.5,223),(-1,6),(-187,-171.5),ROUILLE)
    B(g,'CouloirMur',(258,264),(0,6),(-161,-160),SOMBRE);B(g,'CouloirMur',(258,264),(0,6),(-152,-151),SOMBRE);B(g,'CouloirToit',(258,264),(5,5.6),(-160,-152),SOMBRE)
    for a in((228.6,-161.5,6,2.5,2,0),(229,-141,6,2.5,1,1),(236.2,-150.4,2.5,6,1,2),(236.6,-160.4,6,2.5,1,1),(244.6,-144.8,6,2.5,2,0),(244.4,-156.6,2.5,6,2,2),(251.2,-148.4,6,2.5,1,1),(251.6,-164.6,2.5,6,1,0)):conteneur(g,*a)
    for x,z,y,e in((226.4,-150.6,.4,1.2),(227.6,-149.4,1.1,1),(240.6,-138.4,.2,1.2),(247.6,-168.4,.9,1),(232.4,-168.2,.5,1.1)):inst(g,'Caisse','caisse',x,.62*e,z,y,e)
    for x,z,t in((226.6,-155.4,1),(232.6,-147.4,0),(233.2,-164.4,0),(240.6,-157.4,1),(246.6,-150.6,0),(248.2,-163,1),(231.4,-137.6,1),(254.6,-160.6,0)):barricade(g,x,z,2.4,bool(t))
    # mirador
    for x in(251.2,255.4):
        for z in(-138.8,-134.6):B(g,'Pied',(x-.2,x+.2),(0,5.2),(z-.2,z+.2),SOMBRE)
    B(g,'Plateforme',(250.6,256),(5.2,5.6),(-139.4,-134),ROUILLE);B(g,'Garde',(250.6,250.8),(5.6,6.5),(-139.4,-134),SOMBRE);B(g,'Garde',(250.8,256),(5.6,6.5),(-139.4,-139.2),SOMBRE);B(g,'Mat',(254.8,255.1),(5.6,8.6),(-135.4,-135.1),SOMBRE)
    noeud(g,'Projecteur','StaticBody3D',253.4,8,-137.4,'projecteur','amplitude = 0.75\ninclinaison = -0.42',1.0)
    noeud(g,'Sirene','StaticBody3D',245.4,0,-170.6,'sirene','renforts = PackedVector3Array(260, 0.2, -157, 260, 0.2, -154.6, 254, 6, -158)\nsecours = PackedVector3Array(250, 0.1, -177, 231, 0.1, -175.4, 226, 6, -165)')
    lampe(g,241,4.4,-151);lampe(g,253,4,-168.6,ORANGE,9)
    panneau(g,218.6,.6,-150,'Le camp de la Main Noire. Ils ne t\'ont pas encore vu. Un tir s\'entend de loin ; une approche dans le dos, non.',3.6)
def dortoirs(cache,secret):
    g=groupe('K3_Dortoirs');batiment(g,(223,240),(-187,-172),3.2,COQUE,[('s',229.6,232.4,2.7)])
    for i,x in enumerate((225.4,228.6,234.4,237.6)):
        for y in(.35,1.65):B(g,'Lit',(x-.55,x+.55),(y,y+.22),(-186,-183.6),SOMBRE if (i+y)%2 else ROUILLE)
        for a in(-.55,.55):B(g,'Montant',(x+a-.05,x+a+.05),(0,2.1),(-186.1,-186),SOMBRE)
    B(g,'Table',(230.6,232.6),(.72,.84),(-179.6,-178),ROUILLE);B(g,'PiedTable',(231.3,231.9),(0,.72),(-179.1,-178.5),SOMBRE)
    for x,z in((230,-178.8),(233.2,-178.8),(231.6,-177.2)):B(g,'Tabouret',(x-.25,x+.25),(0,.46),(z-.25,z+.25),COQUE)
    for i in range(5):B(g,'Carte',(231+i*.28,231.18+i*.28),(.84,.85),(-179+.3*(i%3),-178.75+.3*(i%3)),PALE)
    B(g,'Casiers',(223.6,224.3),(0,2),(-181,-175),SOMBRE);B(g,'Cloison',(234.6,234.9),(0,2.2),(-177.2,-172.6),ROUILLE);inst(g,'Caisse','caisse',238.2,.62,-174,.3,1.1)
    lampe(g,231.6,2.7,-179.4,JAUNE,10,1.8)
    cache('CarnetDortoir1',225.2,.02,-178,7,'Lettre jamais envoyée : « Maman, on creuse depuis un mois. La nuit, le verre chante. Hier, on était neuf. Ce matin, on est sept. »')
    cache('CarnetDortoir2',237.8,.02,-179.6,7,'Tableau des dettes : « Le Ferrailleur me doit douze rations. Delk, une réponse : qu\'est-ce qu\'on cherche ? »')
    # le passage entre les deux bâtiments : une cheminée vers le toit
    g2=groupe('S24_ToitDesDortoirs');B(g2,'Fond',(240,243),(0,9),(-187,-186.2),SOMBRE);B(g2,'Blindage',(239.3,240),(3.6,6.2),(-187,-172),ROUILLE);B(g2,'Blindage',(243,243.7),(3.6,9),(-187,-172),SOMBRE)
    B(g2,'Parapet',(223,239.3),(3.6,5.4),(-172.6,-172),SOMBRE);B(g2,'Parapet',(223,223.6),(3.6,5.4),(-187,-172.6),SOMBRE);B(g2,'Marche',(237.6,239.3),(3.6,4.9),(-181,-178),COQUE);B(g2,'Lisere',(239.3,240),(6.2,6.24),(-181,-178),DORE)
    B(g2,'Abri',(224.4,228.4),(5.7,5.9),(-185.6,-181.6),ROUILLE)
    for x in(224.5,228.3):
        for z in(-185.5,-181.7):B(g2,'Pied',(x-.1,x+.1),(3.6,5.7),(z-.1,z+.1),SOMBRE)
    secret('s24','Toit des dortoirs',(223,240),(3.5,9),(-187,-172),(234,3.7,-179.5),1.57,-7.);cache('Eclat24',226.4,3.6,-183.6,6);cache('CarnetToit',225.4,3.6,-176,7,'Carnet d\'un guetteur : « D\'ici on voit tout le camp. On voit aussi la fille aux cheveux noirs, qui parle toute seule au bord du puits. »')
def radio():
    g=groupe('K4_Radio');batiment(g,(243,257),(-187,-172),3.2,SOMBRE,[('s',248.6,251.4,2.7)])
    B(g,'Console',(247.4,252.6),(0,.95),(-186.2,-184.8),ROUILLE);B(g,'Ecrans',(247.4,252.6),(.95,2.3),(-186.4,-185.9),SOMBRE);B(g,'Voyant',(248,252),(1.35,1.9),(-185.92,-185.86),VERRE);B(g,'Siege',(249.7,250.3),(0,.5),(-183.6,-183),COQUE)
    B(g,'Armoire',(243.6,244.6),(0,2.4),(-184,-176),ROUILLE);B(g,'Armoire',(255.4,256.4),(0,2.4),(-184,-179),COQUE);B(g,'Carte',(256.3,256.4),(1,2.4),(-178,-174.4),PALE)
    B(g,'Antenne',(249.7,250.3),(3.6,17),(-180.3,-179.7),SOMBRE)
    for y in(8,12,16):B(g,'Bras',(247.6,252.4),(y,y+.15),(-180.1,-179.9),ROUILLE)
    B(g,'Feu',(249.7,250.3),(17,17.5),(-180.3,-179.7),FERME)
    noeud(g,'Poste','Marker3D',250,.1,-184.1,'radio','rayon = 1.25');lampe(g,250,2.6,-182,BLEU,10,1.6)
def hangar(cache,secret):
    g=groupe('K5_Hangar');h=14
    porte(g,263.6,264.4,0,h,-176,-138,SOMBRE,oz=(-158,-154),oy=(0,4.5));B(g,'PorteEntree',(263.7,264.3),(0,4.5),(-158,-154),FERME)
    porte(g,299.6,300.4,0,h,-176,-138,SOMBRE,oz=(-161,-153),oy=(0,6));B(g,'PorteForage',(299.7,300.3),(0,6),(-161,-153),FERME)
    porte(g,264.4,299.6,0,h,-176,-175.2,COQUE,ox=(277,280),oy=(0,3));B(g,'PorteArmurerie',(277,280),(0,3),(-175.9,-175.3),FERME);B(g,'Mur',(264.4,299.6),(0,h),(-138.8,-138),COQUE)
    B(g,'Toit',(263.6,300.4),(h,h+.8),(-176,-170),ROUILLE);B(g,'Toit',(263.6,300.4),(h,h+.8),(-144,-138),ROUILLE)
    for x in(264,273,282,291,300):B(g,'Poutre',(x-.4,x+.4),(h,h+.8),(-170,-144),SOMBRE)
    B(g,'Dalle',(266,298),(-.5,.04),(-173.5,-140.5),SOMBRE)
    for x in(273,291):
        for z in(-166,-148):B(g,'Pilier',(x-1,x+1),(0,h),(z-1,z+1),ROUILLE)
    for x,z,l,p in((282,-168.6,4,1),(282,-145.4,4,1),(270,-157,1,3.4)):B(g,'Muret',(x-l/2,x+l/2),(0,1.15),(z-p/2,z+p/2),COQUE)
    # l'atelier des drones : des carcasses sur les établis, contre les murs
    for x,z,m,y in((268,-173.8,'d_guetteur',.4),(286,-173.8,'d_crecelle',-.5),(294,-173.8,'d_cogneur',.2)):
        B(g,'Etabli',(x-1.6,x+1.6),(0,.95),(z-.9,z+.9),ROUILLE);inst(g,'Carcasse',m,x,1.75,z,y,1,.25)
    for x,z,y,e in((296.8,-171,.5,1.5),(297.6,-168.6,1.2,1.2),(266.8,-170.6,.2,1.3)):inst(g,'Caisse','caisse',x,.62*e,z,y,e)
    B(g,'PosteDeCode',(280.5,281.1),(1,1.7),(-175.2,-175.05),VERRE);noeud(g,'Digicode','Marker3D',280.8,.1,-174.1,'digicode','bloc = "K5_Hangar/PorteArmurerie"\nrayon = 1.2')
    lampe(g,273,9,-157,ORANGE,18,1.8);lampe(g,291,9,-157,JAUNE,18,1.8);lampe(g,280,3.4,-173.4,BLEU,6,1.2)
    # portique : pile de conteneurs, mur doré, puis deux tôles à grimper
    g2=groupe('S26_PortiqueDuHangar');conteneur(g2,268.2,-140.2,5.6,2.6,2,0);conteneur(g2,267.2,-143,3.4,2.6,1,1)
    B(g2,'MurDore',(272.4,290),(3.4,11),(-139.6,-138.8),DORE);B(g2,'Relais',(290.8,299.6),(4.8,5.4),(-142.4,-138.8),ROUILLE);B(g2,'Tole',(295.9,296.6),(5.4,10.6),(-147.4,-142.4),SOMBRE);B(g2,'Rebord',(295.9,299.6),(4.8,5.4),(-152,-142.4),ROUILLE)
    B(g2,'Retour',(290,299.6),(10,10.6),(-158.4,-147.4),SOMBRE);B(g2,'Portique',(267,290),(10,10.6),(-158.4,-155.6),SOMBRE);B(g2,'Lisere',(296.6,299.6),(10.6,10.64),(-147.8,-147.4),DORE)
    for x in(272,286):B(g2,'Tirant',(x-.15,x+.15),(10.6,h),(-158.4,-158.1),SOMBRE)
    B(g2,'Treuil',(278,280),(8.6,10),(-158,-156),ROUILLE);B(g2,'Cable',(278.9,279.1),(6.4,8.6),(-157.1,-156.9),SOMBRE)
    secret('s26','Portique du hangar',(266.5,299.6),(10,14),(-158.6,-147.2),(296,10.7,-150),1.57,-7.);cache('Eclat26',268.4,10.6,-157,6);cache('CarnetPortique',293,10.6,-149,7,'Note du Ferrailleur en chef : « Celui qui touche à mes drones finit dans le puits. Celui qui touche à mon compresseur aussi. »')
    # le chef
    O.append(f'[node name="Chef" type="CharacterBody3D" parent="."]\ntransform = {tr(291.4,.1,-157,1.4)}\nscript = ExtResource("chef")\n')
    O.append(f'[node name="Hangar" type="Node3D" parent="."]\ntransform = {tr(282,0,-157)}\nscript = ExtResource("hangar")\nentree = NodePath("../K5_Hangar/PorteEntree")\nsortie = NodePath("../K5_Hangar/PorteForage")\nchef = NodePath("../Chef")\ndemi = Vector2(16.4, 17.6)\n')
def armurerie(cache,secret):
    g=groupe('K6_Armurerie');x=(270,293);B(g,'Dalle',(270.6,292.4),(-.5,.04),(-186.8,-176.1),SOMBRE)
    B(g,'Mur',x,(0,3.4),(-187.4,-186.8),SOMBRE);B(g,'Mur',(270,270.6),(0,3.4),(-186.8,-176),SOMBRE);B(g,'Mur',(292.4,293),(0,3.4),(-186.8,-176),SOMBRE);B(g,'Toit',x,(3.4,3.9),(-187.4,-176),SOMBRE)
    for z in(-185.6,-183,-180.4):B(g,'Ratelier',(270.6,271.2),(.4,2.4),(z-1,z+1),ROUILLE);B(g,'Arme',(271.2,271.35),(.9,1.05),(z-.8,z+.8),COQUE);B(g,'Arme',(271.2,271.35),(1.6,1.75),(z-.7,z+.7),COQUE)
    B(g,'Socle',(277.6,279.4),(0,.7),(-184.6,-182.8),DORE);B(g,'Etabli',(273,276.4),(0,.95),(-186.8,-185.6),ROUILLE)
    for a,z,y in((273.4,-178,.3),(275,-177.4,.9),(284.2,-177.6,.2)):inst(g,'Caisse','caisse',a,.62,z,y,1)
    lampe(g,278.5,2.8,-181,BLEU,10,1.8)
    cache('TirEclats',278.5,.7,-183.7,12,'Tir en éclats : une gerbe courte et large. Le bouton Arme passe d\'un tir à l\'autre. Il brise les cristaux violets.')
    # la cellule : ses cristaux ne cèdent qu'à l'arme qu'on vient de prendre
    g2=groupe('S25_Cellule');porte(g2,286,286.6,0,3.4,-186.8,-176,SOMBRE,oz=(-183,-180.6),oy=(0,2.5));noeud(g2,'Cristaux','StaticBody3D',286.3,1.25,-181.8,'barriere','taille = Vector3(0.5, 2.5, 2.4)\nbesoin = "eclats"\ntransparent = true')
    B(g2,'Couchette',(289,292.4),(.3,.5),(-186.6,-185.2),SOMBRE);lampe(g2,289.6,2.6,-181,'0.75, 0.6, 1',7,1.4)
    for i in range(9):B(g2,'Trait',(292.3,292.42),(1.2,1.6),(-183+i*.16,-182.96+i*.16),PALE)
    secret('s25','La cellule',(286.6,292.4),(-.5,3.4),(-186.8,-176),(288,.1,-181.8),1.57,-7.);cache('Eclat25',290.6,.02,-178,6);cache('CarnetCellule',290.8,.02,-183.4,7,'Gravé au mur, neuf traits, puis : « Elle m\'a dit de me taire pour les cristaux. Ils poussent la nuit, vers le puits. »')
def forage(cache,secret):
    g=groupe('K7_Forage')
    for z in(-162,-152):B(g,'CouloirMur',(300.4,303),(0,7),(z-.5,z+.5),SOMBRE)
    B(g,'Mur',(300.4,301.4),(0,8),(-187,-162.5),ROUILLE);B(g,'Mur',(300.4,301.4),(0,8),(-151.5,-133),ROUILLE);B(g,'Mur',(301.4,341),(-1,8),(-134,-133),ROUILLE);B(g,'Mur',(339,340),(-1,9),(-187,-134),ROUILLE)
    # le puits
    for a,b,c,d in((313.6,331.4,-167.4,-165.8),(313.6,331.4,-154.2,-152.6),(313.6,315.2,-165.8,-154.2),(329.8,331.4,-165.8,-154.2)):B(g,'Margelle',(a,b),(-15,.5),(c,d),ROCHE)
    B(g,'FondDuPuits',(315,330),(-16,-15),(-166,-154),VERRE)
    for i in range(12):B(g,'Barreau',(315.2+i*1.27,315.5+i*1.27),(.1,.4),(-165.8,-154.2),FERME)
    for z in(-162,-158):B(g,'Traverse',(315.2,329.8),(.05,.35),(z-.2,z+.2),FERME)
    O.append(f'[node name="GrilleInvisible" type="StaticBody3D" parent="{g}"]\ntransform = {tr(322.5,.3,-160)}\nvisible = false\nscript = ExtResource("bloc")\ntaille = Vector3(14.6, 0.3, 11.6)\nmatiere = {FERME}\n')
    lampe(g,322.5,-6,-160,VERT,17,4);lampe(g,322.5,3,-160,VERT,13,1.1)
    for x,z,t in((306.4,-157,1),(306.8,-143,1),(311,-172.4,1),(336.2,-157,0),(324.6,-149.6,0)):barricade(g,x,z,2.4,bool(t))
    # la foreuse
    for x in(312.6,332.4):
        for z in(-168.4,-151.6):B(g,'Patte',(x-.6,x+.6),(0,20),(z-.6,z+.6),ROUILLE)
    for z in(-168.4,-151.6):B(g,'Poutre',(312,333),(20,21.4),(z-.7,z+.7),SOMBRE)
    for x in(312.6,332.4):B(g,'Poutre',(x-.7,x+.7),(20,21.4),(-168.4,-151.6),SOMBRE)
    B(g,'Tete',(318.5,326.5),(17,23),(-164,-156),ROUILLE);B(g,'Bras',(312.6,332.4),(20.4,21.4),(-161,-159),SOMBRE);B(g,'Tige',(321.7,323.3),(.4,17),(-160.8,-159.2),COQUE)
    for y in range(2,17,3):B(g,'Spire',(321.2,323.8),(y,y+.35),(-161.3,-158.7),SOMBRE,.35*y)
    for x,z,l,p,n,k in((306,-173,2.5,6,2,0),(306.4,-142,2.5,6,1,1),(326,-139,6,2.5,2,2),(335.6,-159,2.5,6,1,0),(309.6,-156.6,1.2,4,0,0)):conteneur(g,x,z,l,p,n,k)
    for x,z in((309.6,-164),(309,-151.4),(334.6,-170.6)):B(g,'Muret',(x-1.8,x+1.8),(0,1.15),(z-.5,z+.5),COQUE)
    for x,z,y,e in((305.4,-166.8,.4,1.3),(334,-153,.8,1.2),(318,-150.4,.2,1)):inst(g,'Caisse','caisse',x,.62*e,z,y,e)
    panneau(g,322.5,.6,-152,'La grille est verrouillée. En dessous, une lumière verte, et quelque chose qui chante. La foreuse, elle, ne tient plus qu\'à trois attaches.',4.6)
    noeud(g,'Effondrement','Node3D',322.5,0,-160,'effondrement','groupe = NodePath("..")')
    cache('CarnetForage',311,.02,-171,7,'Rapport du chef : « Le foret casse tous les dix mètres. En dessous, ce n\'est plus du verre. C\'est creux, et c\'est éclairé. »')
    # l'évacuation : un conduit bas, une longue pente, une salle sous le forage. On ressort par une trappe
    g2=groupe('S27_Evacuation');t=math.tan(math.radians(25));f=lambda x:-(x-310)*t;zc=-146.5
    pente(g2,'Pente',310,0,328,f(328),zc,2.4,.6,VERRE);pente(g2,'Capot',310.6,f(310.6)+1.42,327.4,f(327.4)+1.42,zc,3.6,2.6,ROUILLE,True)
    B(g2,'Entree',(308.6,310.1),(-1,.03),(-148.4,-144.6),SOMBRE)
    for s in(-1,1):B(g2,'Joue',(309.6,315.4),(-6,1.6),(zc+s*1.5-.3,zc+s*1.5+.3),ROUILLE);B(g2,'Joue',(315.4,328),(-9,-1.2),(zc+s*1.5-.3,zc+s*1.5+.3),ROUILLE)
    y=round(f(327.6),2);B(g2,'Sol',(327,339),(y-1,y),(-151,-141),ROCHE);porte(g2,327,327.6,y,y+4,-151,-141,ROCHE,oz=(zc-1.2,zc+1.2),oy=(y,y+1.75));B(g2,'Mur',(338.4,339),(y,y+4),(-151,-141),ROCHE);B(g2,'Mur',(327,339),(y,y+4),(-151.6,-151),ROCHE);B(g2,'Mur',(327,339),(y,y+4),(-141,-140.4),ROCHE)
    for a,b,c,d in((327,333,-151,-141),(336,339,-151,-141),(333,336,-151,-148),(333,336,-145,-141)):B(g2,'Plafond',(a,b),(y+4,-.35),(c,d),ROCHE)
    for a,b,c,d in((332.4,333,-148.6,-144.4),(336,336.6,-148.6,-144.4),(333,336,-148.6,-148),(333,336,-145,-144.4)):B(g2,'Collerette',(a,b),(-.4,.28),(c,d),SOMBRE)
    for a,b in((332.4,333),(336,336.6)):B(g2,'Paroi',(a,b),(y,y+4),(-148.6,-144.4),SOMBRE);B(g2,'Lisere',(a-.02,b+.02),(y,y+.4),(-144.44,-144.36),DORE)
    B(g2,'Trappe',(333,336),(0,.24),(-148,-145),FERME);noeud(g2,'Raccourci','Marker3D',334.5,y+.6,zc,'raccourci','bloc = "S27_Evacuation/Trappe"\nrayon = 2.2\ntexte = "La trappe s\'ouvre. Une sortie, de mur en mur."')
    B(g2,'Verre',(337.6,338.4),(y,y+2.6),(-150,-142),VERRE);lampe(g2,336.6,y+2,-143.4,VERT,9,2.2)
    secret('s27','Évacuation du forage',(326,339),(y-.6,-.6),(-151,-141),(329.4,y+.1,zc),-1.57,-20.);cache('Eclat27',329,y,-142.6,6);cache('MotForage',337,y,-149.6,4,'Un mot oumé, gravé dans le verre bien avant le forage. Le même que dans l\'abri de pierre.')
    # au pied de la falaise : l'ascenseur oumé de l'observatoire
    g=groupe('K8_Falaise')
    porte(g,301.4,339,0,8,-176,-175,ROUILLE,ox=(317,328),oy=(0,6))
    for x in(314.4,330.6):B(g,'Colonne',(x-1.4,x+1.4),(0,15),(-188.4,-185),PALE)
    B(g,'Linteau',(313,332),(13,16.4),(-188.4,-184.6),PALE);B(g,'Seuil',(315.8,329.2),(-.4,.12),(-188.4,-183.4),PALE);B(g,'Dore',(315.8,316.2),(0,13),(-185.2,-185),DORE);B(g,'Dore',(328.8,329.2),(0,13),(-185.2,-185),DORE)
    inst(g,'Rouage','anneau',322.5,14.7,-184.2,0,2.2);lampe(g,322.5,6,-183,JAUNE,13,1.6)
    noeud(g,'Ascenseur','Node3D',322.5,.1,-186,'ascenseur','')
    panneau(g,322.5,.6,-181.5,'Un ascenseur oumé, taillé pour trois personnes minuscules et un géant. Il tourne bien trop vite pour y monter. Il faudrait le ralentir.',4.4)
def construire(cache,secret):
    """rend les salles et les apparitions du camp"""
    pont();cour();dortoirs(cache,secret);radio();hangar(cache,secret);armurerie(cache,secret);forage(cache,secret)
    salles=[('k3','Dortoirs',(222.4,240.4),(-1,3.3),(-187,-172),(231,-174),0,''),('k4','Salle radio',(243,257),(-1,3.3),(-187,-172),(250,-174),0,'Un poste radio tourne encore'),
    ('k6','Armurerie',(270,293),(-1,3.6),(-187.4,-176),(278.5,-177.4),0,''),('k5','Hangar des drones',(258.4,300),(-1,20),(-176,-138),(267,-156),-1.57,'Le Ferrailleur en chef règne ici'),
    ('k8','Pied de la falaise',(301,340),(-1,33),(-190,-175.5),(322.5,-177),0,'Un ascenseur oumé, bien trop rapide'),('k7','Le forage',(300,341),(-12,33),(-175.5,-132),(303.5,-157),-1.57,'La suite est sous la grille. Regarde la foreuse'),
    ('k2','Cour du camp',(214,258.4),(-6,33),(-187.5,-43),(212,-150),-1.57,'Traverse le camp. Le hangar est au fond, à l\'est')]
    app=[('k2',225,.1,-137.6,'rodeur',dict(qui='dur',ronde=[(225,-137.4),(247.6,-138),(248,-151.6),(240.6,-153.6),(240.6,-165),(225,-165.6)])),
    ('k2',226.6,.1,-139,'rodeur',dict(qui='bleu',ronde=[(226.6,-139),(246,-136.4),(249.6,-150.4),(242,-155.2),(239,-166.4),(226.6,-164)])),
    ('k2',249,.1,-153.6,'rodeur',dict(qui='gars',ronde=[(254.6,-155),(254.8,-169),(243.6,-169.6),(247.8,-161.4)])),
    ('k2',230.6,.1,-170,'rodeur',dict(yaw=1.5,qui='meneur',fait='parle')),('k2',232.2,.1,-170,'rodeur',dict(yaw=-1.6,qui='gars',fait='bras_croises')),('k2',253.2,5.7,-136.6,'rodeur',dict(yaw=-1.9,fixe=1,qui='dur')),
    ('k7',332,5.4,-166,'crecelle',{}),('k3',234.4,.6,-184.8,'rodeur',dict(yaw=0,qui='bleu',fait='dort')),('k3',229,.1,-180.4,'rodeur',dict(yaw=.7,qui='gars',fait='appuye')),('k4',250,.1,-181.4,'rodeur',dict(yaw=3.14,qui='gars',fait='radio')),
    ('k7',308,.1,-168,'rodeur',dict(qui='gars',ronde=[(308.4,-170.4),(320,-171.4),(335,-172.6),(320,-171.4)])),('k7',328,.1,-147,'rodeur',dict(qui='meneur',ronde=[(330.6,-149),(311,-148.6),(308.4,-154)])),('k7',334.6,.1,-164,'rodeur',dict(yaw=-1.57,qui='dur',fait='repare')),
    ('k7',320,.1,-170,'ferrailleur',dict(yaw=1.6,qui='dur')),('k7',318,6,-150,'guetteur',{}),('k8',326,.1,-180,'rodeur',dict(yaw=3.0,qui='bleu',fait='essouffle'))]
    return salles,app
