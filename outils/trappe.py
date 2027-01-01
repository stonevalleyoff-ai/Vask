"""Pose la sortie du Grand forage dans le camp des Dunes, sans refaire la scène : python3 outils/trappe.py
On peut le relancer autant de fois qu'on veut : il remplace ce qu'il avait posé. À relancer après outils/region_dunes.py."""
import os,re
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scenes','region','dunes_region.tscn');s=open(F,encoding='utf-8').read()
s=re.sub(r'\[ext_resource [^\n]*id="trappe_camp"\]\n','',s);s=re.sub(r'\n\[node name="TrappeForage"[^\[]*','\n',s)
i=s.index('[ext_resource');s=s[:i]+'[ext_resource type="Script" path="res://scripts/trappe_camp.gd" id="trappe_camp"]\n'+s[i:]
s=s.rstrip('\n')+'\n\n[node name="TrappeForage" type="Node3D" parent="."]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 308.6, 0, -161)\nscript = ExtResource("trappe_camp")\n'
open(F,'w',encoding='utf-8').write(s);print('trappe posée')
