# suite de aqueduc.py : écrit scenes/region/aqueduc.tscn
RES_={}
def res(n,t='ArrayMesh',ext='res'):
    k='x_'+n
    if k not in RES_:RES_[k]=f'[ext_resource type="{t}" path="res://scenes/region/aqueduc/{n}.{ext}" id="{k}"]\n'
    return k
def noeud(p,n,typ,x,y,z,script=None,plus='',yaw=0):O.append(f'[node name="{nom(n,p)}" type="{typ}" parent="{p}"]\ntransform = {tr(x,y,z,yaw)}\n'+(f'script = ExtResource("{script}")\n' if script else '')+(plus+'\n' if plus else ''))
v3=lambda a:'Vector3(%.3f, %.3f, %.3f)'%tuple(a)
def piece(x,y,z):return cles[int(np.argmin([max(abs(x-c[0])/r[0],abs(y-c[1])/r[1],abs(z-c[2])/r[2]) for c,r in SALLES3D.values()]))]
groupe('Vues')
for n in cles:
    O.append(f'[node name="{n}" type="Node3D" parent="Vues"]\n');p='Vues/'+n
    for nn,mm in(('Roche','roche_'),('Pierre','pierre_')):O.append(f'[node name="{nn}" type="StaticBody3D" parent="{p}"]\nscript = ExtResource("roche")\n');O.append(f'[node name="Dessin" type="MeshInstance3D" parent="{p}/{nn}"]\nmesh = ExtResource("{res(mm+n)}")\nmaterial_override = SubResource("mroche")\n')
O.append('[node name="Lit" type="StaticBody3D" parent="Vues/q4" groups=["verre", "piste"]]\nscript = ExtResource("roche")\n');O.append(f'[node name="Dessin" type="MeshInstance3D" parent="Vues/q4/Lit"]\nmesh = ExtResource("{res("lit_q4")}")\nmaterial_override = SubResource("mroche")\n')
for n,(pl,T_) in SE.items():
    c=T_[:,9:12].mean(0);O.append(f'[node name="{n}" type="MultiMeshInstance3D" parent="Vues/{piece(*c)}"]\nmultimesh = ExtResource("{res(n,"MultiMesh")}")\nmaterial_override = SubResource("mflore")\nvisibility_range_end = {dict(mousse=32,champi=50,fougere=58,roseau=70).get(pl,0)}.0\n')
exec(open('outils/aqueduc_jeu.py').read())
ENT='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/aqueduc.gd" id="region"]
'''+''.join(f'[ext_resource type="Script" path="res://scripts/{n}.gd" id="{n}"]\n' for n in SCRIPTS)+'''[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/grotte.gdshader" id="sroche"]
[ext_resource type="Shader" path="res://shaders/flore.gdshader" id="sflore"]
[ext_resource type="Shader" path="res://shaders/flot.gdshader" id="sflot"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
'''+''.join(RES_.values())+'''
[sub_resource type="ShaderMaterial" id="mroche"]
shader = ExtResource("sroche")
shader_parameter/grain = ExtResource("grain")

[sub_resource type="ShaderMaterial" id="mflore"]
shader = ExtResource("sflore")

'''+''.join(f'[sub_resource type="ShaderMaterial" id="m_{n}"]\nshader = ExtResource("sflot")\nshader_parameter/grain = ExtResource("grain")\n\n' for n in FLOTS)+'''[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0.04, 0.09, 0.10, 1)
ambient_light_source = 2
ambient_light_color = Color(0.72, 0.78, 0.74, 1)
ambient_light_energy = 0.62
tonemap_mode = 3
tonemap_white = 5.0
glow_enabled = false
fog_enabled = true
fog_light_color = Color(0.10, 0.20, 0.21, 1)
fog_density = 0.007

[node name="Aqueduc" type="Node3D"]
script = ExtResource("region")

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Jour" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.9, 0.38, -0.21, 0, 0.48, 0.877, 0.436, -0.789, 0.432, 0, 0, 0)
light_color = Color(1, 0.93, 0.78, 1)
light_energy = 0.8

'''
noms=re.findall(r'\[node name="([^"]+)".*? parent="([^"]+)"','\n'.join(O));double={n for n in noms if noms.count(n)>1};assert not double,double
open('scenes/region/aqueduc.tscn','w').write(ENT+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(-7,-64.8,5.1)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',sum(l.count('[node ') for l in O),'noeuds',round(time.time()-t0))
