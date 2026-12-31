extends SceneTree
# Ce qui ne se voit de nulle part, salle par salle : la liste CACHES des scripts de région (prise.gd).
# -- zone [pas] : partout où l'on peut se tenir, un morceau caché par le jeu est-il en réalité en vue ? (lignes de vue, sans image)
var n;var f:=0;var P=[];var i:=0;var T={};var pires={};var pas:=1.5;var ign=["Joueur","Nuages"]
func sommets(x):
	if T.has(x):return T[x]
	var L=[];var G=[x] if x is GeometryInstance3D else [];G+=x.find_children("*","GeometryInstance3D",true,false)
	for g in G:
		if g is MeshInstance3D and g.mesh and g.mesh is ArrayMesh and g.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			var a=g.mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var no=a[Mesh.ARRAY_NORMAL];var q=maxi(1,v.size()/700)
			for k in range(0,v.size(),q):L.append([g.global_transform*v[k],(g.global_basis*no[k]).normalized() if no else Vector3.ZERO])
		elif g is MultiMeshInstance3D and g.multimesh:
			var q2=maxi(1,g.multimesh.instance_count/20)
			for k in range(0,g.multimesh.instance_count,q2):L.append([g.global_transform*g.multimesh.get_instance_transform(k).origin+Vector3(0,.4,0),Vector3.ZERO])
	T[x]=L;return L
func _initialize():
	var a=OS.get_cmdline_user_args();load("res://scripts/region.gd").essai=a[0];n=load(load("res://scripts/region.gd").SCENES[a[0]]).instantiate();n.avec_pirates=false;root.add_child(n);current_scene=n
	if a.size()>1:pas=float(a[1])
func points():
	var sp=n.get_world_3d().direct_space_state;var L=[]
	for s in n.get_node("Salles").get_children():
		L.append(s.depart);var A=AABB(s.global_position-s.taille/2.,s.taille) if not s.has_method("boite") else s.boite()
		var x=A.position.x+.5
		while x<A.end.x:
			var z=A.position.z+.5
			while z<A.end.z:
				var h=A.end.y
				for essai in 4:
					var r=sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,h,z),Vector3(x,A.position.y-1.,z),1))
					if r.is_empty():break
					if r.normal.y>.75:
						var q=PhysicsShapeQueryParameters3D.new();q.shape=CapsuleShape3D.new();q.shape.radius=.35;q.shape.height=1.6;q.transform.origin=r.position+Vector3(0,1.0,0);q.collision_mask=1
						if sp.intersect_shape(q,1).is_empty() and s.contient(r.position+Vector3(0,.5,0)):L.append(r.position+Vector3(0,.05,0))
					h=r.position.y-.6
				z+=pas
			x+=pas
	# ne garder que ce qui est à portée d'un endroit où l'on passe pour de vrai (départs, reprises, objets, trajets des robots)
	var W=[];for s in n.get_node("Salles").get_children():W.append(s.depart)
	for g in ["Objets","Reprises","Pirates"]:
		if n.has_node(g):
			for o in n.get_node(g).get_children():W.append(o.global_position)
	var ch="/tmp/%s_routes.json"%OS.get_cmdline_user_args()[0]
	if FileAccess.file_exists(ch):
		var R=JSON.parse_string(FileAccess.get_file_as_string(ch))
		for r in R:
			var der=Vector3(R[r][0][0],R[r][0][1],R[r][0][2]);W.append(der)
			for w in R[r][1]:
				var q=Vector3(w[0],w[1],w[2]);var l=int(der.distance_to(q)/2.5)
				for k in range(1,l+1):W.append(der.lerp(q,float(k)/(l+1)))
				W.append(q);der=q
	var M=W.filter(func(w):return true)
	for q in L:
		for w in W:
			if absf(q.y-w.y)<1.6 and Vector2(q.x-w.x,q.z-w.z).length()<6.0 and sp.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3(0,1.2,0),w+Vector3(0,1.2,0),1)).is_empty():M.append(q);break
	return M
func _physics_process(_d):
	f+=1
	if f<8:return false
	n.joueur.actif=false;P=points();print("points ",P.size());var sp=n.get_world_3d().direct_space_state;var N=[]
	for q in n.get_children():
		if q is Node3D and String(q.name).begins_with("Roche"):N.append([String(q.name),q])
	for q in ["PE3_Puits/Roue","PE3_Puits/Manege","PE6_Bouche/Noria"]:
		if n.has_node(q):N.append([q,n.get_node(q)])
	for q in n.get_node("Habits").get_children():
		if q is GeometryInstance3D and (String(q.name).begins_with("fixe_") or String(q.name).begins_with("grand_")):N.append(["Habits/"+String(q.name),q])
	N.append(["Flore",n.get_node("Flore")])
	var Vu={};var Nb={}
	for p in P:
		var c=[]
		for z in n.get_node("Salles").get_children():
			if z.contient(p+Vector3(0,.5,0),1.5):c.append(z.code)
		for s in c:
			if not Vu.has(s):Vu[s]={};Nb[s]=0
			Nb[s]+=1
		for h in [1.0,1.6,3.0,5.0]:
			var o=p+Vector3(0,h,0)
			if h>1.0 and not sp.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3(0,.8,0),o+Vector3(0,.15,0),1)).is_empty():continue
			for x in N:
				var tous=true
				for s in c:
					if not Vu[s].has(x[0]):tous=false
				if tous:continue
				for v in sommets(x[1]):
					var d=v[0]-o
					if v[1]!=Vector3.ZERO and v[1].dot(d)>0:continue
					if sp.intersect_ray(PhysicsRayQueryParameters3D.create(o,o+d-d.normalized()*minf(.5,d.length()*.5),1)).is_empty():
						for s in c:Vu[s][x[0]]=1
						break
	var C=Vu.keys();C.sort()
	for s in C:
		var l=[]
		for x in N:
			if not Vu[s].has(x[0]):l.append(x[0])
		print("= ",s," ",Nb[s]," ",JSON.stringify(l))
	return true
