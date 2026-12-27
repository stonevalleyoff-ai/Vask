"""Refait le dessin de la zone d'essai (scenes/dunes.tscn) dans le style de la surface : dunes en verre noir, pierre et récup habillées.
Les blocs, les terminaux et le parcours ne bougent pas. Usage : python3 outils/zone_essai.py   puis   godot --headless -s outils/habits.gd -- essai"""
import sys,os,re,math,numpy as np;sys.path.insert(0,os.path.dirname(__file__));os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import blocs,habillage as ha,mises_en_scene as mi
from formes import *
F='scenes/dunes.tscn';t=open(F).read();t=t.replace('gd" id="2"]','gd" id="bloc"]').replace('script = ExtResource("2")','script = ExtResource("bloc")');i=t.index('[node name="MerDeVerre"');tete,corps=t[:i],t[i:]
corps=re.sub(r'\n?\[node name="Habits"[^\n]*\n','\n',corps).replace('\nnu = true','')
N=['[node '+q for q in corps.split('[node ')[1:]];blocs.O[:]=N
def terre(x,z):q=z+120;return -19+math.sin(x*.045+q*.02)*5+math.sin(q*.06-x*.013)*4+abs(math.sin(x*.012))*max(0,abs(x)-60)*.12      # la même vague que scripts/dunes_verre.gd
ha.MOBILE=tuple(ha.MOBILE)+('Porte',)
def extra(ch):
    r=np.random.default_rng(12);g=lambda n:ha.MAILLES.setdefault('grand_'+n,M());pi=math.pi;S=lambda x,z,e=0:A([x,terre(x,z)+e,z],float)
    # de grandes formes, et du vide entre elles
    for x,z,c,L,H in((-46,-24,.3,34,15),(52,-60,pi+.2,38,17),(-58,-104,-.25,40,16),(60,-150,pi-.3,34,15),(-50,-196,.4,30,13),(40,26,pi+.5,28,12)):mi.vague(g('vague_%d'%x),S(x,z,-1.2),c,L,H,r)
    mi.cotes(g('cotes'),(34,terre(34,-100)+.4,-100),pi/2+.2,6,r,17.,4.2);mi.crane(g('crane'),S(38,-76,1.6),pi/2+.35,5.4,r);mi.anneau_geant(g('anneau'),(-38,terre(-38,-66)+14,-66),.5,17,r)
    for x,z,H in((-24,-38,15),(27,-30,12),(-26,-150,17),(24,-172,14),(-30,10,11),(30,-196,13)):mi.fulgurite(g('foudre'),S(x,z),H,r)
    for k in range(30):
        s=1 if k%2 else -1;x=s*r.uniform(34,150);z=r.uniform(-250,60);h=r.uniform(12,40);m=g('pics_%d'%(k%5))
        eclat(m,S(x,z,-2),A([r.uniform(-.25,.25),1,r.uniform(-.25,.25)]),h,h*r.uniform(.10,.17),'#33424c',r)
        for _ in range(3):a=r.uniform(0,6.3);q=h*.22;eclat(m,S(x+math.cos(a)*q,z+math.sin(a)*q,-1),A([math.cos(a)*.6,1,math.sin(a)*.6]),h*r.uniform(.15,.4),h*.05,'#3d4d58',r)
    for x,z,q in((-15.5,-2,2.4),(15.6,-12,2.2),(-9,-31,2.),(10,-46,2.2),(-20,-112,2.6),(20,-104,2.4)):mi.tas_eclats(g('eclats'),x,terre(x,z),z,q*1.6,r,16)
    # sur les plateaux : ce que les pirates ont laissé en repérant les lieux
    m=g('restes');mi.banniere(m,(-8.,16.6,-128.9),A([1.,0,0]),2.6,4.8,'#2f3e58',r);mi.banniere(m,(8.,16.6,-128.9),A([1.,0,0]),2.6,4.8,'#c8703a',r)
    mi.touret(m,-11,0,-17,.5,.7,.7,r);mi.touret(m,13.5,4.4,-98,1.2,.75,.7,r,'#5b6d86')
    for x,z,q in((-10.6,8,1.2),(11,9.4,1.3),(-11.4,-9.6,1.),(11.6,-20.4,1.1),(-15,-97,1.3),(15.4,-126,1.4),(-14.6,-124,1.2)):mi.tas_eclats(m,x,0 if z>-30 else 4.4,z,q,r,9)
ha.habiller('essai',terre,{'':dict(genre='epave',propre=1,morceau='essai',dens=.8)},extra)
blocs.O[-1]='\n[node name="Habits" parent="." instance=ExtResource("habits")]\n'
R=blocs.T
env=re.search(r'\[sub_resource type="Environment".*?(?=\n\[)',R,re.S)[0];tete=re.sub(r'\[sub_resource type="Environment" id="env"\].*?(?=\n\[)',lambda q:env,tete,flags=re.S)
lum=re.search(r'\[node name="Etoile".*?(?=\n\[node name="Desert")',R,re.S)[0];tete=re.sub(r'\[node name="Etoile".*',lambda q:lum+'\n\n',tete,flags=re.S)
if 'id="habits"' not in tete:
    tete=tete.replace('[ext_resource type="Script" path="res://scripts/terminal.gd" id="10"]\n','''[ext_resource type="Script" path="res://scripts/terminal.gd" id="10"]
[ext_resource type="PackedScene" path="res://scenes/region/essai_habits.scn" id="habits"]
[ext_resource type="Shader" path="res://shaders/dune.gdshader" id="dune"]
[ext_resource type="Texture2D" path="res://modeles/grain_grotte.png" id="grain"]
[ext_resource type="Texture2D" path="res://modeles/facettes.png" id="facettes"]
''').replace('[sub_resource type="ShaderMaterial" id="ciel"]\nshader = ExtResource("7")\n','[sub_resource type="ShaderMaterial" id="ciel"]\nshader = ExtResource("7")\nshader_parameter/grain = ExtResource("grain")\n')
    tete=re.sub(r'\[sub_resource type="ShaderMaterial" id="verre"\].*?(?=\n\[)',lambda q:'[sub_resource type="ShaderMaterial" id="verre"]\nshader = ExtResource("dune")\nshader_parameter/grain = ExtResource("grain")\nshader_parameter/facettes = ExtResource("facettes")\n',tete,flags=re.S)
open(F,'w').write(tete+''.join(q if q.endswith('\n') else q+'\n' for q in blocs.O).replace('\n\n\n','\n\n'));print('zone d\'essai écrite')
