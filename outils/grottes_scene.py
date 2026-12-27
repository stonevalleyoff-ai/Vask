# suite de grottes.py : écrit scenes/region/grottes.tscn
RES=[]
def res(n,t='ArrayMesh',ext='res'):
    k='x_'+n
    if k not in RES_:RES_[k]=f'[ext_resource type="{t}" path="res://scenes/region/grottes/{n}.{ext}" id="{k}"]\n'
    return k
RES_={}
def noeud(p,n,typ,x,y,z,script=None,plus='',yaw=0):O.append(f'[node name="{nom(n,p)}" type="{typ}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\n'+(f'script = ExtResource("{script}")\n' if script else '')+(plus+'\n' if plus else ''))
v3=lambda a:'Vector3(%.3f, %.3f, %.3f)'%tuple(a)
def lum_en(x,y,z):l=C.eclaire(np.array([[x,y,z]],float),np.array([[0,1.,0]]),LAM,ambiant)[0];return l/(1+l*.12)
# --- la matière de chaque salle : ce qui couvre le sol (deux tons), les plaques posées dessus (deux tons), la clarté des ombres
SABLE=dict(dessus_a=(.47,.33,.19),dessus_b=(.62,.45,.26),plaque_a=(.38,.26,.16),plaque_b=(.33,.23,.15),plaques=.640,monte=.52,touffes=0.,rides=1.,neutre=.30)
MATIERES=dict(g1=dict(SABLE,penombre=.85),g2=dict(mare='Vector4(240, -68.35, -104, 14)'),g3=dict(dessus_a=(.27,.18,.13),dessus_b=(.37,.26,.17),plaque_a=(.15,.26,.17),plaque_b=(.22,.34,.19),plaques=.592,monte=.42,touffes=.6,penombre=.92,neutre=.30),g4=dict(penombre=.42),
 g5=dict(SABLE,dessus_a=(.44,.28,.17),dessus_b=(.60,.40,.23),penombre=.90),g6=dict(plaques=.610,penombre=.90,neutre=.30),g7=dict(dessus_a=(.23,.26,.38),dessus_b=(.31,.35,.46),plaque_a=(.19,.19,.31),plaque_b=(.25,.22,.36),plaques=.610,monte=.55,touffes=0.,penombre=.85,neutre=.50),
 g8=dict(plaque_a=(.44,.25,.15),plaque_b=(.62,.38,.21),plaques=.595,mare='Vector4(80, -65.28, -31, 9.6)',penombre=.80,neutre=.45),g9=dict(dessus_a=(.25,.25,.36),dessus_b=(.33,.32,.43),plaque_a=(.20,.19,.31),plaque_b=(.17,.23,.35),plaques=.605,monte=.55,touffes=0.,penombre=.90,neutre=.55),
 g10=dict(dessus_a=(.27,.21,.17),dessus_b=(.37,.29,.22),plaque_a=(.13,.28,.21),plaque_b=(.20,.38,.22),plaques=.605,monte=.50,touffes=.5,penombre=.92,neutre=.30),g11=dict(dessus_a=(.20,.27,.38),dessus_b=(.28,.36,.47),plaque_a=(.15,.21,.32),plaque_b=(.19,.20,.33),plaques=.612,monte=.55,touffes=0.,penombre=.85,neutre=.50))
# --- décor sculpté, salle par salle
groupe('Vues')
for n in cles:
    O.append(f'[node name="{n}" type="Node3D" parent="Vues"]\n');p='Vues/'+n
    O.append(f'[node name="Roche" type="StaticBody3D" parent="{p}"]\nscript = ExtResource("roche")\n');O.append(f'[node name="Dessin" type="MeshInstance3D" parent="{p}/Roche"]\nmesh = ExtResource("{res("roche_"+n)}")\nmaterial_override = SubResource("m{n}")\n')
def piece(x,y,z):return cles[int(np.argmin([max(abs(x-c[0])/r[0],abs(y-c[1])/r[1],abs(z-c[2])/r[2]) for c,r in SALLES3D.values()]))]
for n,(pl,T_) in SE.items():
    c=T_[:,9:12].mean(0);O.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Vues/{SALLE_DE.get(n) or piece(*c)}"]\nmultimesh = ExtResource("{res(n,"MultiMesh")}")\nmaterial_override = SubResource("mflore")\nvisibility_range_end = {dict(mousse=32,champi=50,fougere=58,corolle=48,roseau=70,caillou=46,nid=40,bulbes=60,corail=52,etagere=62,etagere_b=62,os_crane=50,os_cotes=60,stalag=60,eclat_noir=64,racines=70,liane=75,rocaille=75,stalac=80,cheminee=70,jarre=60,jarre_cassee=50,tambour=70,grande_fougere=105,lanterne=90,cristal_bleu=85,cristal_mauve=75,cristal_rose=70).get(pl,0) if not n.startswith('geant') else 0}.0\n')
for i,(x,y,z,e,c,p) in enumerate(GEANTS):
    if x<204:continue      # au fond de la fosse, on passe au travers : s'y percher empêcherait la reprise
    O.append(f'[node name="Geant{i+1}" type="StaticBody3D" parent="Vues/{"g2" if x>204 else "g4"}"]\ntransform = {tr(x,y,z,0)}\n');O.append(f'[node name="Forme" type="CollisionShape3D" parent="Vues/{"g2" if x>204 else "g4"}/Geant{i+1}"]\ntransform = Transform3D(1, {-p[0]*.8:.3f}, 0, 0, 1, 0, 0, {-p[1]*.8:.3f}, 1, {-p[0]*e*.36:.2f}, {e*.36:.2f}, {-p[1]*e*.36:.2f})\nshape = SubResource("geant{i+1}")\n')
for x,z,y,r,c,b in PARA:
    h=y-C.sol(x,z,y-.6);pc=piece(x,y,z);noeud('Vues/'+pc,'Parasol','StaticBody3D',x,y,z,'parasol',f'rayon = {r}\nhaut = {h:.2f}\nteinte = "{c}"\nrebond = {float(b)}\nlumiere = {v3(np.clip(lum_en(x,y+.6,z),.12,1.6))}')
def rai(x,y,z,h,r,f,pc=None,tan=0.):
    noeud('Vues/'+(pc or piece(x,y-h/2,z)),'Rai','MeshInstance3D',x,y-h/2,z,'rai',f'rayon = {r}\nhauteur = {h}\nforce = {f}')
rai(322.5,-15,-160,46,6,.30,'g1')
for a in((246,-26,-100,42,7,.17),(268,-28,-112,38,5,.15),(224,-28,-94,36,4.6,.15),(238,-30,-120,34,3.,.12),(258,-28,-84,36,3.4,.13),(112,-20,-104,42,6,.16),(74,-20,-80,42,5,.13),(126,-24,-66,36,3.4,.13),(88,-40,-150,20,4.4,.20),(120,-40,-146,19,3,.14),(196,-48,-62,18,3.6,.13),(127,-12.6,-40,8,2,.2)):rai(*a)
def eau(x,z,y,rx,rz,fond,refl,pc,plus=''):noeud('Vues/'+pc,'Eau','MeshInstance3D',x,y,z,'eau',f'taille = Vector2({rx*2}, {rz*2})\nfond = {v3(fond)}\nreflet = {v3(refl)}'+plus)
eau(240,-104,-68.35,12.5,10.5,(.03,.17,.34),(.10,.42,.56),'g2','\ndessin = true');eau(80,-31,-65.28,8.4,7.,(.04,.33,.42),(.26,.62,.64),'g8','\ndessin = true')
exec(open('outils/grottes_jeu.py').read())
# ---------------------------------------------------------------- ce qui est construit : même dessin que la surface (outils/habillage.py)
import habillage as ha, mises_en_scene as mi
from formes import *
def terre(x,z):
    h=next((h for h in(-50.,-54.,-57.,-60.,-62.) if C.v(np.array([[x,h,z]],float))[0]<0),None);return -1e3 if h is None else C.sol(x,z,h)
def decor_grottes(ch):
    r=np.random.default_rng(8);m=ha.MAILLES.setdefault('grand_foreuse',M());X,Y,Z=A([1.,0,0]),A([0,1.,0]),A([0,0,1.])
    # la pointe de la foreuse : un cône à dents, planté de travers dans le sable
    b=next(b for b in ch.L if b.nom=='Foreuse');n=-b.B[:,2];u,v=b.B[:,0],b.B[:,1];R=(b.o+n*b.t[2]/2,u,v,n)
    tour(m,R,0,0,[(3.1,0),(3.0,.5),(2.4,1.7),(1.5,3.0),(.35,4.2),(0,4.4)],'#5a6472',PEINT,12)
    for k,(q,h) in enumerate(((2.95,.55),(2.35,1.8),(1.5,3.0))):
        anneau(m,R,0,0,q-.12,q+.10,.22,'#a95c39',PEINT,14,h-.1)
        for i in range(9-k*2):a=i*6.283/(9-k*2)+k*.3;p=dep(R,math.cos(a)*q,math.sin(a)*q,h,a);bloc(m,p[0]+p[1]*.16,(p[1],p[2],n),(.26,.16,.30),'#d8c49a' if (i+k)%3 else '#c8703a',NU,.05)
    main_noire(m,(b.o+b.B[:,1]*(b.t[1]/2+.02),b.B[:,0],-b.B[:,2],b.B[:,1]),0,0,2.2,'#d8c49a',.05)
    # ce qu'elle a semé en tombant
    for x,z,q in((338,-145,1.),(326,-143.4,.8),(341,-151,1.1)):
        y=terre(x,z)
        for i in range(5):a=r.uniform(0,6.3);p=A([x+math.cos(a)*q*r.random(),y+.05,z+math.sin(a)*q*r.random()]);w=r.uniform(.25,.7);bloc(m,p,(X*math.cos(a)+Z*math.sin(a),Y+X*r.uniform(-.5,.5),Z),(w,.05,w*.7),['#52627a','#a95c39','#d8c49a','#444953'][i%4],PEINT,.03)
    mi.touret(m,328.,terre(328,-141)-.1,-141.,.7,.8,.8,r)
    for a,b_,f in(((331,yf+4.2,-152),(326,terre(326,-143)+.1,-143),1.4),((334,yf+4,-146),(341,terre(341,-143)+.1,-143),1.)):tube(m,pend(a,b_,f,8),.09,'#1d1e24',MAT,5)
STY={'G1_':dict(genre='epave',dens=1.2,propre=1,galerie=1),'':dict(genre='oume',propre=1,galerie=1,dens=.6)}
ha.habiller('grottes',terre,STY,decor_grottes)
ENT='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/grottes.gd" id="region"]
'''+''.join(f'[ext_resource type="Script" path="res://scripts/{n}.gd" id="{n}"]\n' for n in SCRIPTS)+'''[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/region/grottes_habits.scn" id="habits"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/grotte_dessin.gdshader" id="sdessin"]
[ext_resource type="Shader" path="res://shaders/flore.gdshader" id="sflore"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
'''+''.join(RES_.values())+'''
'''+''.join(f'[sub_resource type="ShaderMaterial" id="m{n}"]\nshader = ExtResource("sdessin")\nshader_parameter/grain = ExtResource("grain")\n'+''.join(f'shader_parameter/{a} = {b if isinstance(b,(int,float,str)) else v3(b)}\n' for a,b in MATIERES[n].items())+'\n' for n in cles)+''.join(f'\n[sub_resource type="CylinderShape3D" id="geant{i+1}"]\nheight = {g[3]*.86:.2f}\nradius = {g[3]*.17:.2f}\n' for i,g in enumerate(GEANTS))+'''

[sub_resource type="ShaderMaterial" id="mflore"]
shader = ExtResource("sflore")

[sub_resource type="ShaderMaterial" id="mflore1"]
shader = ExtResource("sflore")
shader_parameter/seme = false
shader_parameter/lumiere = Vector3(0.75, 0.68, 0.6)

[sub_resource type="CapsuleShape3D" id="racine"]
radius = 0.5
height = 9.6

[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0.02, 0.05, 0.06, 1)
ambient_light_source = 2
ambient_light_color = Color(0.5, 0.72, 0.68, 1)
ambient_light_energy = 0.62
tonemap_mode = 3
tonemap_white = 5.0
glow_enabled = false
fog_enabled = true
fog_light_color = Color(0.07, 0.24, 0.22, 1)
fog_density = 0.008

[node name="Grottes" type="Node3D"]
script = ExtResource("region")

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="JourVerre" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.9, 0.38, -0.21, 0, 0.48, 0.877, 0.436, -0.789, 0.432, 0, 0, 0)
light_color = Color(0.86, 1, 0.74, 1)
light_energy = 0.75

'''
noms=re.findall(r'\[node name="([^"]+)".*? parent="([^"]+)"','\n'.join(O));double={n for n in noms if noms.count(n)>1};assert not double,double
open('scenes/region/grottes.tscn','w').write(ENT+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(322.5,-30,-160)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',sum(l.count('[node ') for l in O),'noeuds',round(time.time()-t0))
