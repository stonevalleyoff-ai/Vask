"""Fabrique une bête dans le style dessiné : sculpture, peau, squelette, texture et .glb.
Usage : python3 outils/blender/atelier.py nom [dossier]      (nom : coyote, raie, colosse, tympane, ouramble, filambule, drefenain, agrippe, souffleuse)
Le résultat va dans dossier/glb/ ; copier ensuite nom.glb (et colosse_plaques.json) dans modeles/."""
import sys,os,json
ICI=os.path.dirname(os.path.abspath(__file__));n=sys.argv[1];D=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else 'atelier');os.makedirs(D+'/glb',exist_ok=True);os.chdir(D)
CFGS=dict(souffleuse=dict(tris=18000,tex=1024,min=.012,glow=1.5),agrippe=dict(tris=17000,tex=1024,min=.012,glow=1.5,fondu=.07),coyote=dict(tris=7600,tex=1024,min=.006,glow=1.6),raie=dict(tris=8200,tex=1024,min=.01,glow=2.),colosse=dict(budget=dict(peau=9500,cristal=18000,poil=12500,corne=1600),tex=2048,min=.01),
 tympane=dict(tris=24000,tex=1024,min=.01,glow=1.),ouramble=dict(tris=9500,tex=1024,min=.01,glow=1.),filambule=dict(tris=14500,tex=1024,min=.006,glow=1.),drefenain=dict(tris=5600,tex=1024,min=.004,glow=1.))
g=open(f'{ICI}/g_{n}.py' if os.path.exists(f'{ICI}/g_{n}.py') else f'{ICI}/g_tympane.py').read()      # une bête sans fichier à elle prend l'établi de la Tympane
c=open(f'{ICI}/{n}_body.py').read().strip();vieux=g.find('# ======== export jeu');avant=g[:g.find('\n# ======== ',g.find('def touche('))]
suite=g[vieux:]
# la texture : l'ombre des creux devient un ton franc, et un filtre qui respecte les bords efface tout ce qui ressemble à du grain
a="sv(col*(.62+.38*ao),f'{DIR}/glb/{OUT}_c.jpg',90)";assert a in suite,'export inattendu'
suite=suite.replace(a,"""import cv2
_k=cv2.GaussianBlur(ao[:,:,0].astype('f4'),(0,0),2.2);_k=np.clip((_k-.40)/.12,0,1)[:,:,None];col=np.ascontiguousarray(col.astype('f4'))
if OUT in('raie','tympane'):_k=_k*0+1
for _ in range(2):col=cv2.bilateralFilter(col,7,.10,3.)
_q=np.clip(col,0,1)**(1/2.2) if col.max()<=1.001 and 0 else np.clip(col,0,1);col=cv2.pyrMeanShiftFiltering((_q*255).astype('uint8'),7,16).astype('f4')/255
sv(col*(np.array((.74,.73,.90))*(1-_k)+_k),f'{DIR}/glb/{OUT}_c.jpg',92)""")
# dépliage : la peau prend la place, les mèches et les éclats, qui n'ont que deux ou trois tons, se contentent de peu
if n!='colosse':
    a="island_margin=.0015,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')";assert a in suite
    suite=suite.replace(a,a+"""
_uv=me.uv_layers['jeu'].data;_ech=dict(poil=.42,cristal=.55,corne=.5)
for p in me.polygons:
    k=_ech.get(ob.material_slots[p.material_index].material.name.split('.')[0],1.)
    if k<1:
        for i in p.loop_indices:_uv[i].uv=_uv[i].uv*k
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,margin=.0022,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')""")
sys.argv=['x',D,n,json.dumps(CFGS[n])]
exec(compile(avant+f'\nOUT_={n!r}\n'+open(f'{ICI}/dessin.py').read()+'\n'+c+'\n'+suite,n,'exec'),{'__name__':'__main__'})
