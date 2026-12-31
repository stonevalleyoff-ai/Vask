"""Écrit la scène d'une zone de la Cité muette : les maillages rangés, la nuit, la lune, puis les nœuds du jeu (blocs.O)."""
import re,math,numpy as np,blocs as BL,ville_zone as VZ
tr=BL.tr
def tr3(axes,p):x,y,z=axes;return 'Transform3D(%s)'%', '.join(f'{float(v):.6g}' for v in (x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2],*p))
def ecrire(zone,nom,depart,maillages,cadre,ext={},racine='',plus='',portee={},script='ville',lacet=0.,brume='Color(0.115, 0.150, 0.300, 1)',dens=.0024,mats={},ailleurs={},groupes={},amb=('Color(0.36, 0.44, 0.74, 1)',.42),lune_force=.34,habits=True,solides=(),globals_x='',matieres='',cartes=None):
    """maillages : nom -> dictionnaire ; portee : nom -> (début, fin) ; solides : les maillages qui ne servent qu'à la collision"""
    S=[];R=''.join(f'[ext_resource type="ArrayMesh" path="res://scenes/region/{zone}/{n}.res" id="x_{n}"]\n' for n in maillages if n not in ailleurs)+''.join(f'[ext_resource type="ArrayMesh" path="{q}" id="x_{n}"]\n' for n,q in ailleurs.items());x=''.join(f'[ext_resource type="Script" path="res://scripts/{f}.gd" id="{i}"]\n' for i,f in ext.items())
    S.append('[node name="Ville" type="Node3D" parent="."]\n')
    for n in maillages:
        if n in solides:
            S.append(f'[node name="{n}" type="StaticBody3D" parent="Ville"'+(' groups=["lisse"]' if 'lisse' in n else '')+f']\nscript = ExtResource("solide")\nchoc = ExtResource("x_{n}")\n');continue
        a,b=portee.get(n,(0,0));mat=next((k for p_,k in mats.items() if n.startswith(p_)),'meau' if n.startswith('eau') else 'mville');S.append(f'[node name="{n}" type="MeshInstance3D" parent="Ville"'+(f' groups=["{groupes[n]}"]' if n in groupes else '')+f']\nlayers = 2\ncast_shadow = 0\nmesh = ExtResource("x_{n}")\nmaterial_override = SubResource("{mat}")\n'+(f'visibility_range_begin = {a:.1f}\n' if a else '')+(f'visibility_range_end = {b:.1f}\n' if b else ''))
    l=VZ.LUNE;lx=np.cross([0,1.,0],l);lx/=np.linalg.norm(lx);ly=np.cross(l,lx)
    ENT=f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/{script}.gd" id="region"]
[ext_resource type="Script" path="res://scripts/bloc.gd" id="bloc"]
[ext_resource type="Script" path="res://scripts/panneau.gd" id="panneau"]
[ext_resource type="Script" path="res://scripts/salle.gd" id="salle"]
[ext_resource type="Script" path="res://scripts/apparition.gd" id="apparition"]
[ext_resource type="Script" path="res://scripts/passage.gd" id="passage"]
{x}[ext_resource type="PackedScene" path="res://scenes/region/objet.tscn" id="objet"]
{f'[ext_resource type="PackedScene" path="res://scenes/region/{zone}_habits.scn" id="habits"]' if habits else ''}
[ext_resource type="PackedScene" path="res://scenes/joueur.tscn" id="joueur"]
[ext_resource type="PackedScene" path="res://scenes/hud.tscn" id="hud"]
[ext_resource type="Shader" path="res://shaders/ville.gdshader" id="sville"]
[ext_resource type="Shader" path="res://shaders/eau_nuit.gdshader" id="seau"]
[ext_resource type="Shader" path="res://shaders/ciel_nuit.gdshader" id="sciel"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
[ext_resource type="Texture2D" path="res://scenes/region/{cartes or zone}/lumiere.res" id="lumiere"]
{globals_x}[ext_resource type="Texture2D" path="res://scenes/region/{cartes or zone}/ombre.res" id="ombre"]
{R}
[sub_resource type="ShaderMaterial" id="mville"]
shader = ExtResource("sville")
shader_parameter/grain = ExtResource("grain")
shader_parameter/lumiere = ExtResource("lumiere")
shader_parameter/ombre = ExtResource("ombre")
shader_parameter/cadre = {cadre}
shader_parameter/lune = Vector3({l[0]:.4f}, {l[1]:.4f}, {l[2]:.4f})

{matieres}[sub_resource type="ShaderMaterial" id="meau"]
shader = ExtResource("seau")
shader_parameter/grain = ExtResource("grain")
shader_parameter/lumiere = ExtResource("lumiere")
shader_parameter/cadre = {cadre}

[sub_resource type="ShaderMaterial" id="mciel"]
shader = ExtResource("sciel")
shader_parameter/grain = ExtResource("grain")
shader_parameter/lune = Vector3({l[0]:.4f}, {l[1]:.4f}, {l[2]:.4f})

[sub_resource type="Sky" id="sky"]
sky_material = SubResource("mciel")
radiance_size = 2

[sub_resource type="Environment" id="env"]
background_mode = 2
sky = SubResource("sky")
ambient_light_source = 2
ambient_light_color = {amb[0]}
ambient_light_energy = {amb[1]}
tonemap_mode = 0
fog_enabled = true
fog_light_color = {brume}
fog_density = {dens}
fog_sky_affect = 0.0

[node name="{nom}" type="Node3D"]
script = ExtResource("region")
nom_zone = "{zone}"{racine}

[node name="Environnement" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Lune" type="DirectionalLight3D" parent="."]
transform = {tr3((lx,ly,l),(0,80,0))}
light_color = Color(0.62, 0.76, 1, 1)
light_energy = {lune_force}
light_cull_mask = 4294967293

'''
    O=BL.O;noms=re.findall(r'\[node name="([^"]+)".*? parent="([^"]+)"','\n'.join(S+O));double={n for n in noms if noms.count(n)>1};assert not double,list(double)[:5]
    open(f'scenes/region/{zone}.tscn','w').write(ENT+'\n'.join(S)+'\n'+plus+'\n'.join(O)+f'''
[node name="Joueur" parent="." instance=ExtResource("joueur")]
transform = {tr(*depart,lacet)}

[node name="HUD" parent="." instance=ExtResource("hud")]
''');print('scène',zone,sum(t.count('[node ') for t in S+O),'nœuds')
