# ======== le vaisseau « Créancier » : repère Godot (x droite, y haut, z arrière ; l'avant est vers -z)
import numpy as np,time
M['hull']=mat('hull',(.46,.44,.38),metal=.12,rough=.48,wear=1,wcol=(.17,.15,.13),wmetal=.6,dirt=.9)
M['graph']=mat('graph',(.085,.095,.105),metal=.30,rough=.5,wear=.42,wcol=(.36,.35,.33),dirt=.6)
M['or']=mat('or',(.80,.47,.05),metal=.2,rough=.45,wear=.9,wcol=(.2,.17,.13),dirt=.7)
M['navy']=mat('navy',(.030,.165,.190),rough=.6,wear=.6,wcol=(.34,.33,.30),wmetal=.5,dirt=.7)
M['sol']=mat('sol',(.125,.120,.112),metal=.5,rough=.55,wear=1,wcol=(.34,.31,.27),dirt=.9)
M['bois']=mat('bois',(.24,.115,.045),rough=.6,wear=.7,wcol=(.42,.26,.13),wmetal=0,dirt=.7,bump=.2,bscale=30)
M['rouge']=mat('rouge',(.45,.055,.030),rough=.9,bump=.5,fabric=True,dirt=.5)
M['drap']=mat('drap',(.50,.45,.36),rough=.95,bump=.5,fabric=True,dirt=.4)
M['cafe_']=mat('cafe_',(.045,.018,.007),rough=.12,dirt=0);M['vert']=mat('vert',(.10,.26,.09),rough=.7,dirt=.5)
M['lampe']=mat('lampe',(1,.72,.40),emit=6);M['lampef']=mat('lampef',(.62,.90,1),emit=5);M['secours']=mat('secours',(1,.06,.02),emit=.25);M['cy']=mat('cy',(.10,.75,1),emit=2);M['ambre']=mat('ambre',(1,.42,.05),emit=2)
GLOW=('lampe','lampef','secours','cy','ambre','eye','glow')
def g(x,y,z):return V((x,-z,y))
GR='fixe'
def tag(i0):
    for o in ROOT[i0:]:o['grp']=GR
def b(p,s,mt,r=None,bev=.012,taper=1):
    """pavé ; r = rotations (autour de x, de z, de y) en degrés"""
    i=len(ROOT);o=box(g(*p),(s[0],s[2],s[1]),mt,r=None if r is None else (r[0],-r[1],r[2]),bev=bev,taper=taper);tag(i);return o
def c(p,q,r,mt,r2=None,n=16,bev=.004):i=len(ROOT);o=cyl(g(*p),g(*q),r,mt,r2=r2,n=n,bev=bev);tag(i);return o
def l(prof,mt,p,d=(0,1,0),n=24,bev=.004,**k):i=len(ROOT);o=lathe(prof,mt,g(*p),g(*d),n=n,bev=bev,**k);tag(i);return o
def t(ps,r,mt,n=8,k=5):i=len(ROOT);loft([(p,r,r) for p in spline([g(*q) for q in ps],k)],'tube',mt,n=n,sub=0);tag(i)
def h(ps,r,mt='rubber'):i=len(ROOT);hose([g(*q) for q in ps],r,mt,rib=False);tag(i)
def v_(p,d,r=.014,mt='steel'):i=len(ROOT);bolt(g(*p),g(*d),r,mt);tag(i)
def poly(vs,fs,mt,solid=0,bev=0):i=len(ROOT);o=add(mesh([g(*q) for q in vs],fs),'poly',mt,solid=solid,bev=bev,smooth=False);tag(i);return o
def lampe(p,e,col,taille=.3,typ='AREA',vers=(0,-1,0),grp='jour',ang=None):
    d=bpy.data.lights.new('l',typ);d.energy=e;d.color=col
    if typ=='AREA':d.size=taille
    elif typ=='SUN':d.angle=.03
    else:d.shadow_soft_size=taille
    if ang:d.spot_size=rad(ang);d.spot_blend=.5
    o=bpy.data.objects.new('l',d);sc.collection.objects.link(o);o.matrix_world=Matrix.Translation(g(*p))@g(*vers).to_track_quat('-Z','Y').to_matrix().to_4x4();o['lum']=grp;return o
# ======== export : objets groupés, une seule planche de textures, deux éclairages calculés
def exporter(nom,TX,TL,sp_col=4,sp_lum=140,origine={}):
    T0=time.time();dg=None
    for o in ROOT:
        for m in list(o.modifiers):
            if m.type=='BEVEL':
                if max(o.dimensions)<.12:o.modifiers.remove(m)
                else:m.segments=1
            elif m.type=='WEIGHTED_NORMAL':o.modifiers.remove(m)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();gr={}
    for o in ROOT:
        ev=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,depsgraph=dg);me.transform(o.matrix_world)
        if len(me.vertices)==0:continue
        q=bpy.data.objects.new('q',me);sc.collection.objects.link(q);gr.setdefault(o['grp'],[]).append(q)
    for o in ROOT:o.hide_render=True;o.hide_set(True)
    OB=[]
    for k,L in gr.items():
        bpy.ops.object.select_all(action='DESELECT')
        for q in L:q.select_set(True)
        bpy.context.view_layer.objects.active=L[0]
        if len(L)>1:bpy.ops.object.join()
        ob=bpy.context.view_layer.objects.active;ob.name=k;m=ob.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
        me=ob.data;me.shade_smooth();me.set_sharp_from_angle(angle=rad(38));me.uv_layers.new(name='jeu');me.uv_layers.active=me.uv_layers['jeu'];me.uv_layers['jeu'].active_render=True;OB.append(ob);print(k,len(me.polygons),'tris',flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in OB:ob.select_set(True)
    bpy.context.view_layer.objects.active=OB[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(66),island_margin=.0012,area_weight=.2);bpy.ops.object.mode_set(mode='OBJECT');print('uv %.0fs'%(time.time()-T0),flush=True)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.world=sc.world or bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
    allm=set(s.material for ob in OB for s in ob.material_slots if s.material)
    def cible(img):
        for m in allm:
            N_=m.node_tree.nodes;tn=N_.get('cuit') or N_.new('ShaderNodeTexImage');tn.name='cuit';tn.image=img
            for x in N_:x.select=False
            tn.select=True;N_.active=tn
    def passe(sock,nm,sam,tx,cs):
        img=bpy.data.images.new(nm,tx,tx);img.colorspace_settings.name=cs;R=[]
        for m in allm:
            nt=m.node_tree;N_=nt.nodes;p=N_['Principled BSDF'];out=[n for n in N_ if n.type=='OUTPUT_MATERIAL'][0];em=N_.new('ShaderNodeEmission');s=p.inputs[sock]
            if s.links:nt.links.new(s.links[0].from_socket,em.inputs[0])
            else:v=s.default_value;em.inputs[0].default_value=tuple(v) if sock=='Base Color' else (v,v,v,1)
            nt.links.new(em.outputs[0],out.inputs[0]);R.append((nt,p,out,em))
        cible(img);sc.cycles.samples=sam;sc.render.bake.margin=6;bpy.ops.object.bake(type='EMIT')
        for nt,p,out,em in R:nt.links.new(p.outputs[0],out.inputs[0]);nt.nodes.remove(em)
        return np.array(img.pixels[:],dtype='f4').reshape(tx,tx,4)[:,:,:3]
    sv=lambda a,f,q:Image.fromarray((np.clip(a,0,1)[::-1]*255).astype('uint8')).save(f,quality=q)
    col=passe('Base Color','a',sp_col,TX,'sRGB');sv(col,f'glb/{nom}_c.jpg',91);print('couleur %.0fs'%(time.time()-T0),flush=True)
    ro=passe('Roughness','b',2,TX//2,'Non-Color');me_=passe('Metallic','c',2,TX//2,'Non-Color');sv(np.concatenate([np.ones_like(ro[:,:,:1]),np.clip(ro[:,:,:1],.2,1),me_[:,:,:1]*.6],2),f'glb/{nom}_orm.jpg',86);print('orm %.0fs'%(time.time()-T0),flush=True)
    # pour la lumière, des matières toutes simples qui portent la couleur déjà calculée : bien plus rapide
    im=bpy.data.images.new('couleur',TX,TX);z=np.ones((TX,TX,4),'f4');z[:,:,:3]=col;im.pixels.foreach_set(z.ravel());im.update()
    def simple(nm):
        m=bpy.data.materials.new(nm);m.use_nodes=True;nt=m.node_tree;q=nt.nodes.new('ShaderNodeTexImage');q.image=im;uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='jeu';nt.links.new(uv.outputs[0],q.inputs[0]);d=nt.nodes.new('ShaderNodeBsdfDiffuse');nt.links.new(q.outputs[0],d.inputs[0]);nt.links.new(d.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]);return m
    base=simple('mat_base');allm={base};SL={}
    for ob in OB:
        for q in range(len(ob.material_slots)):SL[(ob.name,q)]=ob.material_slots[q].material;ob.material_slots[q].material=base
    LU=[o for o in sc.objects if o.type=='LIGHT']
    for e in sorted(set(o['lum'] for o in LU)):
        for o in LU:o.hide_render=o['lum']!=e
        img=bpy.data.images.new(e,TL,TL,float_buffer=True);img.colorspace_settings.name='Non-Color';cible(img);sc.cycles.samples=sp_lum;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=4;sc.cycles.sample_clamp_indirect=4;sc.render.bake.margin=10
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});a=np.array(img.pixels[:],dtype='f4').reshape(TL,TL,4)[:,:,:3]
        import cv2
        a=np.clip(a,0,4)/4;q=np.sqrt(a).astype('f4');q=cv2.bilateralFilter(cv2.medianBlur(q,3),7,.07,2.2);sv(q,f'glb/{nom}_{e}.jpg',92);print('lumière',e,'%.2f'%a.mean(),'%.0fs'%(time.time()-T0),flush=True)   # racine carrée, échelle 4
    for ob in OB:
        for q in range(len(ob.material_slots)):ob.material_slots[q].material=SL[(ob.name,q)]
    mt=bpy.data.materials.new(nom);mg=bpy.data.materials.new(nom+'_lum')
    for ob in OB:
        gl=[1 if s.material and s.material.name.split('.')[0] in GLOW else 0 for s in ob.material_slots];ix=[gl[p.material_index] for p in ob.data.polygons];ob.data.materials.clear();ob.data.materials.append(mt);ob.data.materials.append(mg);ob.data.polygons.foreach_set('material_index',ix)
        for u in [u for u in ob.data.uv_layers if u.name!='jeu']:ob.data.uv_layers.remove(u)
        o=origine.get(ob.name,(0,0,0));ob.data.transform(Matrix.Translation(-g(*o)));ob.select_set(True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in OB:ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'glb/{nom}.glb',export_format='GLB',use_selection=True,export_animations=False,export_image_format='NONE',export_yup=True,export_materials='EXPORT')
    print('GLB',nom,sum(len(o.data.polygons) for o in OB),'tris %.0fs'%(time.time()-T0),flush=True)
