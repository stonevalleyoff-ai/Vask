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
# --- décor sculpté, salle par salle
groupe('Vues')
for n in cles:
    O.append(f'[node name="{n}" type="Node3D" parent="Vues"]\n');p='Vues/'+n
    O.append(f'[node name="Roche" type="StaticBody3D" parent="{p}"]\nscript = ExtResource("roche")\n');O.append(f'[node name="Dessin" type="MeshInstance3D" parent="{p}/Roche"]\nmesh = ExtResource("{res("roche_"+n)}")\nmaterial_override = SubResource("{dict(g2="mdessin",g4="mgalerie").get(n,"mroche")}")\n')
def piece(x,y,z):return cles[int(np.argmin([max(abs(x-c[0])/r[0],abs(y-c[1])/r[1],abs(z-c[2])/r[2]) for c,r in SALLES3D.values()]))]
for n,(pl,T_) in SE.items():
    c=T_[:,9:12].mean(0);O.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Vues/{piece(*c)}"]\nmultimesh = ExtResource("{res(n,"MultiMesh")}")\nmaterial_override = SubResource("mflore")\nvisibility_range_end = {dict(mousse=32,champi=50,fougere=58,corolle=48,roseau=70).get(pl,0)}.0\n')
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
eau(240,-104,-68.35,12.5,10.5,(.03,.17,.34),(.10,.42,.56),'g2','\ndessin = true');eau(80,-31,-65.28,8,6.6,(.16,.10,.07),(1.,.78,.5),'g8')
exec(open('outils/grottes_jeu.py').read())
ENT='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/grottes.gd" id="region"]
'''+''.join(f'[ext_resource type="Script" path="res://scripts/{n}.gd" id="{n}"]\n' for n in SCRIPTS)+'''[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/grotte.gdshader" id="sroche"]
[ext_resource type="Shader" path="res://shaders/grotte_dessin.gdshader" id="sdessin"]
[ext_resource type="Shader" path="res://shaders/flore.gdshader" id="sflore"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
'''+''.join(RES_.values())+'''
[sub_resource type="ShaderMaterial" id="mroche"]
shader = ExtResource("sroche")
shader_parameter/grain = ExtResource("grain")

[sub_resource type="ShaderMaterial" id="mdessin"]
shader = ExtResource("sdessin")
shader_parameter/grain = ExtResource("grain")
shader_parameter/mare = Vector4(240, -68.35, -104, 14)

[sub_resource type="ShaderMaterial" id="mgalerie"]
shader = ExtResource("sdessin")
shader_parameter/grain = ExtResource("grain")
shader_parameter/penombre = 0.42
'''+''.join(f'\n[sub_resource type="CylinderShape3D" id="geant{i+1}"]\nheight = {g[3]*.86:.2f}\nradius = {g[3]*.17:.2f}\n' for i,g in enumerate(GEANTS))+'''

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
