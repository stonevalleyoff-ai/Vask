"""Briques communes aux zones : relief, blocs, panneaux, salles et en-tête de scène.
Chaque zone a son script (region_dunes.py, arene.py...) qui importe celui-ci."""
import math, re, numpy as np
R=np.random.default_rng(11)
# ---------------------------------------------------------------- relief
def boite(x,z,cx,cz,dx,dz,r=6.):
    a=np.abs(x-cx)-(dx-r);b=np.abs(z-cz)-(dz-r);return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def capsule(x,z,x0,z0,x1,z1,r):
    dx,dz=x1-x0,z1-z0;t=np.clip(((x-x0)*dx+(z-z0)*dz)/(dx*dx+dz*dz),0,1);return np.hypot(x-x0-t*dx,z-z0-t*dz)-r
def lisse(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
G=R.random((64,64))
def bruit(x,z):
    i=np.floor(x).astype(int);j=np.floor(z).astype(int);u=x-i;v=z-j;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:G[a%64,b%64]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
sol=None                                     # fonction hauteur(x,z) de la zone, posée par son script
def h1(x,z):return float(sol(np.array([float(x)]),np.array([float(z)]))[0])
def grille(xs,zs,f):
    X,Z=np.meshgrid(xs,zs);return X,Z,f(X,Z)
V=[];N=[];F=[]
def ajoute(xs,zs,f,trou=None):
    X,Z,H=grille(xs,zs,f);e=.6;nx=-(f(X+e,Z)-f(X-e,Z))/(2*e);nz=-(f(X,Z+e)-f(X,Z-e))/(2*e);l=np.sqrt(nx**2+nz**2+1);o=len(V);n=len(xs)
    V.extend(zip(X.ravel(),H.ravel(),Z.ravel()));N.extend(zip((nx/l).ravel(),(1/l).ravel(),(nz/l).ravel()))
    for j in range(len(zs)-1):
        for i in range(n-1):
            if trou and trou((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2):continue
            a=o+j*n+i+1;F.append((a,a+n,a+1));F.append((a+1,a+n,a+n+1))
def ecrire_relief(chemin):
    with open(chemin,'w') as f:
        f.write('o Desert\n'+''.join('v %.2f %.2f %.2f\n'%v for v in V)+''.join('vn %.3f %.3f %.3f\n'%n for n in N)+'s 1\n'+''.join('f %d//%d %d//%d %d//%d\n'%(a,a,b,b,c,c) for a,b,c in F))
    print('relief',len(V),'points',len(F),'triangles')
# ---------------------------------------------------------------- scène
ROCHE,PALE,DORE,SOMBRE,COQUE,ROUILLE,VERRE,FERME=range(8)
O=[];vus={}
def tr(x,y,z,yaw=0,e=1,tan=0):
    c,s=math.cos(yaw),math.sin(yaw);ct,st=math.cos(tan),math.sin(tan)
    m=[c,s*st,s*ct,0,ct,-st,-s,c*st,c*ct];return 'Transform3D(%s, %.3f, %.3f, %.3f)'%(', '.join('%.4g'%(v*e) for v in m),x,y,z)
def nom(n,p):
    k=(p,n);vus[k]=vus.get(k,0)+1;return n if vus[k]==1 else f'{n}{vus[k]}'
def groupe(n):O.append(f'[node name="{n}" type="Node3D" parent="."]\n');return n
def B(p,n,x,y,z,m,yaw=0):
    O.append(f'[node name="{nom(n,p)}" type="StaticBody3D" parent="{p}"]\ntransform = {tr(sum(x)/2,sum(y)/2,sum(z)/2,yaw)}\nscript = ExtResource("bloc")\ntaille = Vector3({x[1]-x[0]:.4g}, {y[1]-y[0]:.4g}, {z[1]-z[0]:.4g})\nmatiere = {m}\n')
def P(p,n,x,z,haut,l,prof,m=ROCHE,ep=1.):B(p,n,(x-l/2,x+l/2),(haut-ep,haut),(z-prof/2,z+prof/2),m)
def aig(p,x,z,h,r,y=None):O.append(f'[node name="{nom("Aiguille",p)}" type="StaticBody3D" parent="{p}"]\ntransform = {tr(x,(h1(x,z) if y is None else y)-.6,z,R.random()*6)}\nscript = ExtResource("aiguille")\nhauteur = {h:.4g}\nrayon = {r:.4g}\n')
def inst(p,n,res,x,y,z,yaw=0,e=1,tan=0):O.append(f'[node name="{nom(n,p)}" parent="{p}" instance=ExtResource("{res}")]\ntransform = {tr(x,y,z,yaw,e,tan)}\n')
def barricade(p,x,z,l=2.4,travers=False,y=0.):
    """Muret de récup, à hauteur de poitrine : on s'accroupit derrière, on tire par-dessus, on saute par-dessus."""
    a,b=(.42,l) if travers else (l,.42)
    B(p,'Barricade',(x-a/2,x+a/2),(y,y+1.08),(z-b/2,z+b/2),ROUILLE);e=l/2-.12
    for s in(-1,1):
        u,v=(x,z+s*e) if travers else (x+s*e,z);B(p,'Montant',(u-.27,u+.27),(y,y+1.2),(v-.27,v+.27),SOMBRE)
def panneau(p,x,y,z,t,r=5):O.append(f'[node name="{nom("Panneau",p)}" type="Marker3D" parent="{p}"]\ntransform = {tr(x,y,z)}\nscript = ExtResource("panneau")\ntexte = "{t}"\nrayon = {r:.4g}\n')
def porte(p,x0,x1,y0,y1,z0,z1,m,ox=None,oz=None,oy=None):
    """mur percé d'une ouverture : ox ou oz = (début, fin), oy = (bas, haut)"""
    a,b=(ox or oz);k=(x0,x1) if ox else (z0,z1);oy=oy or (y0,y0+5)
    q=lambda u,v,h0,h1_:B(p,'Mur',(u,v) if ox else (x0,x1),(h0,h1_),(z0,z1) if ox else (u,v),m) if v-u>.05 and h1_-h0>.05 else None
    q(k[0],a,y0,y1);q(b,k[1],y0,y1);q(a,b,oy[1],y1);q(a,b,y0,oy[0])
def salle(c,n,x,y,z,depart,lacet,fond,conseil='',secret=False):
    O.append(f'[node name="{c.upper()}" type="Marker3D" parent="Salles"]\ntransform = {tr(sum(x)/2,sum(y)/2,sum(z)/2)}\nscript = ExtResource("salle")\ncode = "{c}"\nnom = "{n}"\ntaille = Vector3({x[1]-x[0]:.4g}, {y[1]-y[0]:.4g}, {z[1]-z[0]:.4g})\ndepart = Vector3({depart[0]}, {depart[1]:.3f}, {depart[2]})\nlacet = {lacet}\nfond = {fond}\nconseil = "{conseil}"\n'+("secret = true\n" if secret else ""))
def objet(n,x,y,z,genre,texte):O.append(f'[node name="{n}" parent="Objets" instance=ExtResource("objet")]\ntransform = {tr(x,y,z)}\ngenre = {genre}\ntexte = "{texte}"\n')
T='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/@SCRIPT" id="region"]
[ext_resource type="Script" path="res://scripts/bloc.gd" id="bloc"]
[ext_resource type="Script" path="res://scripts/aiguille.gd" id="aiguille"]
[ext_resource type="Script" path="res://scripts/panneau.gd" id="panneau"]
[ext_resource type="Script" path="res://scripts/salle.gd" id="salle"]
[ext_resource type="Script" path="res://scripts/apparition.gd" id="apparition"]
[ext_resource type="Script" path="res://scripts/terrain.gd" id="terrain"]
[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="PackedScene" path="res://scenes/presse.tscn" id="presse"]
[ext_resource type="PackedScene" path="res://modeles/d_aile.glb" id="aile"]
[ext_resource type="PackedScene" path="res://modeles/d_reacteur.glb" id="reacteur"]
[ext_resource type="PackedScene" path="res://scenes/grande_caisse.tscn" id="caisse"]
[ext_resource type="PackedScene" path="res://modeles/d_tole.glb" id="tole"]
[ext_resource type="PackedScene" path="res://modeles/raider.glb" id="raider"]
@RES[ext_resource type="ArrayMesh" path="res://scenes/region/@RELIEF" id="desert"]
[ext_resource type="Shader" path="res://shaders/ciel.gdshader" id="ciel"]
[ext_resource type="Shader" path="res://shaders/dune.gdshader" id="dune"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
[ext_resource type="Texture2D" path="res://modeles/facettes.png" id="facettes"]

[sub_resource type="ShaderMaterial" id="mciel"]
shader = ExtResource("ciel")
shader_parameter/grain = ExtResource("grain")

[sub_resource type="Sky" id="sky"]
sky_material = SubResource("mciel")
radiance_size = 2

[sub_resource type="Environment" id="env"]
background_mode = 2
sky = SubResource("sky")
ambient_light_source = 2
ambient_light_color = Color(0.56, 0.58, 0.74, 1)
ambient_light_energy = 0.62
tonemap_mode = 0
fog_enabled = true
fog_light_color = Color(0.56, 0.40, 0.40, 1)
fog_density = 0.0015
fog_sky_affect = 0.0

[sub_resource type="ShaderMaterial" id="mdune"]
shader = ExtResource("dune")
shader_parameter/grain = ExtResource("grain")
shader_parameter/facettes = ExtResource("facettes")

[node name="@NOM" type="Node3D"]
script = ExtResource("region")

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Etoile" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.809017, 0.415627, -0.415627, 0, 0.707107, 0.707107, 0.587785, -0.572061, 0.572061, 0, 40, 0)
light_color = Color(1, 0.90, 0.74, 1)
light_energy = 0.95
shadow_enabled = true
shadow_bias = 0.06
directional_shadow_mode = 1
directional_shadow_pancake_size = 60.0
directional_shadow_max_distance = 80.0

[node name="Contrejour" type="DirectionalLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 0.819152, 0.573576, 0, -0.573576, 0.819152, 0, 40, 0)
light_color = Color(0.62, 0.86, 0.9, 1)
light_energy = 0.22

[node name="Desert" type="StaticBody3D" parent="."]
script = ExtResource("terrain")

[node name="Dessin" type="MeshInstance3D" parent="Desert"]
cast_shadow = 0
mesh = ExtResource("desert")
material_override = SubResource("mdune")

'''
def ecrire_scene(chemin,nom_,script,relief,depart,ressources='',lacet=0.):
    noms=re.findall(r'\[node name="([^"]+)".*? parent="([^"]+)"','\n'.join(O));double={n for n in noms if noms.count(n)>1}
    assert not double,('noms en double : Godot en perdrait un',double)
    t=T.replace('@SCRIPT',script).replace('@RELIEF',relief).replace('@NOM',nom_).replace('@RES',ressources)
    open(chemin,'w').write(t+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(*depart)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''')
    print('scène',sum(l.count('[node ') for l in O),'noeuds')
