# aperçu rapide sous Cycles : python essai_rendu.py
sc.render.engine='CYCLES';sc.cycles.samples=int(sys.argv[2]) if len(sys.argv)>2 else 24;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=int(sys.argv[3]) if len(sys.argv)>3 else 960,int(sys.argv[4]) if len(sys.argv)>4 else 540;sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
for o in sc.objects:
    if o.type=='LIGHT':o.hide_render=o['lum']!='jour'
    if o.type=='MESH':
        for m in list(o.modifiers):
            if m.type=='BEVEL':m.segments=1
            elif m.type=='WEIGHTED_NORMAL':o.modifiers.remove(m)
sc.view_settings.view_transform='AgX'
ca=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',ca);sc.collection.objects.link(co);sc.camera=co;ca.angle=rad(78);ca.clip_start=.02
for n_,p,q in VUES:
    co.location=g(*p);co.rotation_euler=(g(*q)-g(*p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'/tmp/b_{n_}.jpg';sc.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
