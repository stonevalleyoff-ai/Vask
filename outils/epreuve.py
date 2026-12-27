"""Fabrique la salle d'épreuve du portail : une pièce géométrique, à la façon de Tron, dessinée par les Oumé.
Usage : python3 outils/epreuve.py   (depuis la racine du projet), puis  godot --headless -s outils/habits.gd -- epreuve
Pierre bleu nuit, joints de lumière turquoise, filets d'or, et la pierre claire qui accepte les portails."""
import math, numpy as np
import blocs
from blocs import *
import habillage as ha
from formes import *
NUIT_=['#27324d','#2b3753','#232d46','#2e3b59'];MURS_=['#1f2840','#232d48','#1c2439'];IVOIRE,TURQ_,OR2,OR_='#cdb893','#2f9c9a','#c98a35','#d8963c'
blocs.sol=lambda x,z:np.full(np.shape(x),-500.);DALLES=[]
DIRS={'+x':((0,0,-1),(0,1,0),(1,0,0)),'-x':((0,0,1),(0,1,0),(-1,0,0)),'+z':((1,0,0),(0,1,0),(0,0,1)),'-z':((-1,0,0),(0,1,0),(0,0,-1)),'+y':((1,0,0),(0,0,-1),(0,1,0)),'-y':((1,0,0),(0,0,1),(0,-1,0))}
def dalle(n,p,t,d,sol=False):
    x,y,z=[np.array(a,float) for a in DIRS[d]];m=np.stack([x,y,z],1);DALLES.append((np.array(p,float),x,y,z,t))
    O.append(f'[node name="{n}" type="StaticBody3D" parent="Dalles"]\ntransform = Transform3D({", ".join("%g"%v for v in m.ravel())}, {p[0]}, {p[1]}, {p[2]})\nscript = ExtResource("dalle")\ntaille = Vector2({t[0]}, {t[1]})\n'+('au_sol = true\n' if sol else ''))
def sol_troue(g,n,x,y,z,tx,tz,m=SOMBRE):
    """dalle de sol percée : tx, tz = le trou"""
    for a,b in(((x[0],x[1]),(tz[1],z[1])),((x[0],x[1]),(z[0],tz[0])),((x[0],tx[0]),tz),((tx[1],x[1]),tz)):
        if a[1]-a[0]>.05 and b[1]-b[0]>.05:B(g,n,a,y,b,m)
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
noeud('.','Sortie',9.5,6,-145,'terminal','texte = "Retour à la zone d\'essai. Reste devant."');noeud('.','Debut',6.2,6,-145,'terminal','texte = "Recommencer les épreuves. Reste devant."')
O.append('[node name="Volants" type="Node3D" parent="."]\n');O.append('[node name="Portails" type="Node3D" parent="."]\nscript = ExtResource("portails")\n')
# ======================================================================= dessin
def ligne(m,R,cx,cy,w,h,c=TURQ_,z=.006):m.add([pt(R,cx+a*w,cy+b*h,z) for a,b in ha._BB],R[3],c,LUEUR,[(0,1,2),(0,2,3)])
def cadre(m,R,cx,cy,w,h,e,c,z=.006):
    for x,y,a,b in((0,h-e,w,e),(0,-h+e,w,e),(w-e,0,e,h-2*e),(-w+e,0,e,h-2*e)):ligne(m,R,cx+x,cy+y,a,b,c,z)
def cercle(m,R,cx,cy,r,e,c,k=LUEUR,z=.008,nb=28,a0=0.,a1=2*math.pi):
    an=np.linspace(a0,a1,nb+1);P=[pt(R,cx+math.cos(t)*q,cy+math.sin(t)*q,z) for t in an for q in(r-e,r+e)];m.add(P,R[3],c,k,[t for i in range(nb) for t in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2))])
def dessin(ch,k,b):
    r=b.rng;m=ha.coque_(b.gr+'_%d'%(b.o[2]//24));p=min(b.t);n=b.base
    if n=='Colonne':
        R=(b.o-A([0,b.t[1]/2,0]),b.B[:,0],-b.B[:,2],A([0,1.,0]));w,H=b.t[0]/2,b.t[1];tour(m,R,0,0,[(w*1.15,0),(w*1.15,.35),(w*.72,.7),(w*.66,H*.5),(w*.72,H-.7),(w*1.15,H-.35),(w*1.15,H)],'#b7a083',PIERRE,12)
        for y in(1.4,H*.5,H-1.4):tour(m,R,0,0,[(w*.71,y-.07),(w*.80,y-.03),(w*.80,y+.03),(w*.71,y+.07)],TURQ_ if y==H*.5 else OR_,LUEUR if y==H*.5 else PIERRE,12)
        return
    for i,s,R,tu,tv,ep in ha.faces(b):
        if tu<.05 or tv<.05:continue
        if i==1 and s>0 and min(tu,tv)>1.2:                                   # sol : grandes pierres arrondies, joints de lumière
            nx,ny=max(1,round(tu/3.)),max(1,round(tv/3.));L=[((x+.5)/nx*tu-tu/2,(y+.5)/ny*tv-tv/2,tu/nx/2,tv/ny/2) for x in range(nx) for y in range(ny)]
            for x,y,w,h in ha.visibles(ch,k,R,L):
                ligne(m,R,x,y,w,h,'#1c5f64',-.05);plaque(m,R,x,y,w-.03,h-.03,ton(NUIT_[r.integers(4)],r.uniform(.94,1.06)),PIERRE,.05);q=r.random()
                if q<.10:cercle(m,R,x,y,min(w,h)*.62,.035,TURQ_);cercle(m,R,x,y,min(w,h)*.30,.05,OR2)
                elif q<.18:cadre(m,R,x,y,w*.66,h*.66,.03,TURQ_)
                elif q<.24:
                    for t in(-.5,0,.5):ligne(m,R,x+t*w,y,.03,h*.6*(1-abs(t)*.6),TURQ_)
        elif i==1 and s<0 and min(tu,tv)>2:                                   # dessous : gradins, comme un cristal renversé
            for x,y,w,h in ha.visibles(ch,k,R,[(0,0,tu/2,tv/2)]):
                plaque(m,R,x,y,w,h,MURS_[0],PIERRE,.1)
                if n!='Plafond':
                    for z in range(3):pave(m,R,0,0,w*(.78-.22*z),h*(.78-.22*z),1.1,ton(MURS_[z],1.1),PIERRE,.12,1.1*z);cadre(m,R,0,0,w*(.78-.22*z)-.2,h*(.78-.22*z)-.2,.05,TURQ_ if z!=2 else OR2,1.1*(z+1)+.01)
                else:cadre(m,R,0,0,w*.96,h*.96,.05,TURQ_);cadre(m,R,0,0,w*.62,h*.62,.04,OR2)
        else:
            if min(tu,tv)<.5:
                for q in ha.visibles(ch,k,R,[(0,0,tu/2,tv/2)]):plaque(m,R,*q,MURS_[1],PIERRE,.05)
                continue
            nx=max(1,round(tu/3.4));ny=max(1,round(tv/2.6));L=[((x+.5)/nx*tu-tu/2,(y+.5)/ny*tv-tv/2,tu/nx/2,tv/ny/2) for x in range(nx) for y in range(ny)]
            for x,y,w,h in ha.visibles(ch,k,R,L):
                ligne(m,R,x,y,w,h,'#174a52',-.06);plaque(m,R,x,y,w-.02,h-.03,ton(MURS_[r.integers(3)],r.uniform(.94,1.08)),PIERRE,.07);q=r.random()
                if q<.16 and min(w,h)>.8:cadre(m,R,x,y,w*.78,h*.74,.025,TURQ_);cercle(m,R,x,y,min(w,h)*.36,.03,OR2)
                elif q<.26 and min(w,h)>.8:cercle(m,R,x,y,min(w,h)*.70,.03,TURQ_);cercle(m,R,x,y,min(w,h)*.48,.03,TURQ_,a0=.4,a1=4.6);disque(m,R,x,y,min(w,h)*.14,OR_,PIERRE,12,.01)
                elif q<.36:
                    for t in(-.6,-.2,.2,.6):ligne(m,R,x+t*w,y-h*.1,.025,h*(.35+.35*r.random()),TURQ_)
    # filet d'or au bord des sols : on voit où ils s'arrêtent
    if n in('Sol','Corniche','Balcon','Estrade') and b.gr!='E5_Libre' or n=='Estrade':
        R=(b.o+A([0,b.t[1]/2,0]),A([1.,0,0]),A([0,0,-1.]),A([0,1.,0]));w,h=b.t[0]/2,b.t[2]/2
        for x,y,a,c in((0,h-.12,w,.035),(0,-h+.12,w,.035),(w-.12,0,.035,h),(-w+.12,0,.035,h)):
            q=pt(R,x*(1+.3/max(w,.1)),y*(1+.3/max(h,.1)),-.3)
            if not ch.dedans([q],k)[0]:ligne(m,R,x,y,a,c,OR2,.012)
def extra(ch):
    r=np.random.default_rng(3);g=lambda n:ha.MAILLES.setdefault('grand_'+n,M())
    for i,(p,x,y,z,t) in enumerate(DALLES):                                   # la pierre claire : bords ronds, cadre d'or, cercles gravés
        m=g('dalles%d'%(p[2]//40));R=(p,x,y,z);w,h=t[0]/2,t[1]/2;plaque(m,R,0,0,w,h,IVOIRE,PIERRE,.08);S=.035
        for a,b,c,d in((0,h-.16,w-.16,S),(0,-h+.16,w-.16,S),(w-.16,0,S,h-.16),(-w+.16,0,S,h-.16)):pave(m,R,a,b,c,d,.012,'#e0a24a',PIERRE,.004)
        for q in(.34,.62,.88):cercle(m,R,0,0,min(w,h)*q,.018,'#cbb48e',PIERRE,.004)
        for a,b in ha._BB:cercle(m,R,a*(w-.16),b*(h-.16),.16,.05,'#e0a24a',PIERRE,.006,14)
        R2=(p-z*.62,-x,y,-z);plaque(m,R2,0,0,w,h,'#85765f',PIERRE,.1)
    S0=lambda x,y,z:(A([x,y,z],float),A([1.,0,0]),A([0,0,-1.]),A([0,1.,0]))
    # très bas, le plan de lumière : cercles et rayons
    m=g('plan')
    for q,c in((14,OR2),(26,TURQ_),(40,TURQ_),(58,OR2),(80,TURQ_),(108,TURQ_),(140,OR2),(180,TURQ_)):cercle(m,S0(0,-52,-66),0,0,q,.10+q*.0016,ton(c,.8),nb=56)
    for i in range(24):a=i*math.pi/12;R=dep(S0(0,-52.2,-66),0,0,0,a);ligne(m,R,101,0,79,.09,ton(TURQ_,.55));
    # arches au-dessus du chemin et du vide
    for z,y,q in((-13,-3,13),(-22,-3,13),(-86,2,15),(-92,2,15)):
        m=g('arches');P=[A([math.cos(t)*q,y+math.sin(t)*q,z]) for t in np.linspace(-.25,math.pi+.25,30)]
        for i in range(29):
            if i%5==4:continue
            c=(P[i]+P[i+1])/2;t=unit(P[i+1]-P[i]);no=unit(c-A([0,y,z]));bloc(m,c,(t,no,A([0,0,1.])),(np.linalg.norm(P[i+1]-P[i])*.49,.55,.8),['#b7a083','#a58c70','#2b3753'][i%3],PIERRE,.12);bloc(m,c-no*.56,(t,no,A([0,0,1.])),(np.linalg.norm(P[i+1]-P[i])*.42,.03,.10),TURQ_,LUEUR,0)
    # grands anneaux au loin et solides qui flottent
    import mises_en_scene as mi
    for x,y,z,q,c in((-70,8,-40,24,.9),(82,14,-90,30,-.7),(-60,20,-150,22,.4)):mi.anneau_geant(g('loin%d'%(x+100)),(x,y,z),c,q,r,(.05,.14))
    m=g('solides')
    for i in range(46):
        a=r.uniform(0,6.28);q=r.uniform(24,95);x,y,z=math.cos(a)*q,r.uniform(-34,34),-66+math.sin(a)*q*1.3
        if abs(x)<19 and -150<z<12:continue
        s=r.uniform(.5,2.6);B_=np.linalg.qr(r.normal(size=(3,3)))[0]
        if i%3==0:tour(m,(A([x,y,z]),B_[0],B_[1],B_[2]),0,0,[(0,-s*1.6),(s,0),(0,s*1.6)],['#2b3753','#b7a083'][i%2],PIERRE,4,0,True)
        elif i%3==1:bloc(m,(x,y,z),B_,(s,s,s),NUIT_[i%4],PIERRE,.12*s);R=(A([x,y,z])+B_[2]*s,B_[0],B_[1],B_[2]);cadre(m,R,0,0,s*.7,s*.7,.05*s,TURQ_ if i%2 else OR2,.02)
        else:anneau(m,(A([x,y,z]),B_[0],B_[1],B_[2]),0,0,s*.8,s*1.25,s*.3,['#b7a083','#a58c70'][i%2],PIERRE,16)
    # colonnes de lumière : des filets qui montent du plan jusqu'aux plateformes
    m=g('filets')
    for x,z in((-6,7),(6,-5),(-6,-31),(6,-55),(6,-69),(-6,-57),(-6,-98),(6,-98),(-13,-119),(13,-119),(-13,-147),(13,-147)):tube(m,[(x,-52,z),(x,-1.5 if z>-90 else 4.6,z)],.05,TURQ_,LUEUR,4,False)
ha.habiller('epreuve',lambda x,z:-500.,{'':{}},extra,dessin)
R_=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for f,i in(('dalle_portail','dalle'),('interrupteur','interrupteur'),('eclat_portail','eclat'),('objet_libre','objet_libre'),('terminal','terminal'),('portails','portails')))+'[ext_resource type="PackedScene" path="res://scenes/region/epreuve_habits.scn" id="habits"]\n'
# un en-tête à part : ni désert, ni relief, un autre ciel
TETE='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/epreuve.gd" id="region"]
[ext_resource type="Script" path="res://scripts/bloc.gd" id="bloc"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/ciel_epreuve.gdshader" id="ciel"]
'''+R_+'''
[sub_resource type="ShaderMaterial" id="mciel"]
shader = ExtResource("ciel")

[sub_resource type="Sky" id="sky"]
sky_material = SubResource("mciel")
radiance_size = 2

[sub_resource type="Environment" id="env"]
background_mode = 2
sky = SubResource("sky")
ambient_light_source = 2
ambient_light_color = Color(0.52, 0.66, 0.84, 1)
ambient_light_energy = 0.80
tonemap_mode = 0

[node name="Epreuve" type="Node3D"]
script = ExtResource("region")

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Jour" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.866, 0.354, -0.354, 0, 0.707, 0.707, 0.5, -0.612, 0.612, 0, 40, 0)
light_color = Color(0.86, 0.95, 1, 1)
light_energy = 0.55
shadow_enabled = true
shadow_bias = 0.06
directional_shadow_mode = 1
directional_shadow_max_distance = 60.0

'''
open('scenes/epreuve.tscn','w').write(TETE+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(0,.05,4.5)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',sum(l.count('[node ') for l in O),'noeuds')
