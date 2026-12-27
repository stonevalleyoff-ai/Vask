class_name ChampDalles
extends Node3D
## Un sol de dalles au-dessus du vide : une seule suite est solide, les autres s'effondrent sous le pied.
## Le chemin change à chaque visite. Le fantôme d'un Oumé le montre.

@export var colonnes := 5
@export var rangees := 7
@export var pas := 2.6
var sures := {}
var chemin: Array[Vector2i] = []
var _dalles := {}
var _chute := {}


func _ready() -> void:
	add_to_group("remise")
	var c := randi() % colonnes
	for r in rangees:
		chemin.append(Vector2i(c, r))
		if r < rangees - 1 and r > 0:
			# un pas de côté de temps en temps, jamais deux de suite
			var s: int = [-1, 0, 1][randi() % 3]
			if s != 0 and c + s >= 0 and c + s < colonnes:
				c += s
				chemin.append(Vector2i(c, r))
	for q in chemin:
		sures[q] = true
	for r in rangees:
		for i in colonnes:
			var d := AnimatableBody3D.new()
			d.sync_to_physics = false
			var f := CollisionShape3D.new()
			f.shape = BoxShape3D.new()
			f.shape.size = Vector3(pas - 0.12, 0.5, pas - 0.12)
			d.add_child(f)
			d.position = place(Vector2i(i, r)) - Vector3(0, 0.25, 0)
			add_child(d)
			d.set_meta("filets", Lisere.habiller(d, f.shape.size, Bloc.Matiere.COQUE))
			_dalles[Vector2i(i, r)] = d
	var o := PetitOume.new()
	o.vitesse = 4.2
	o.boucle = false
	var l := PackedVector3Array([place(chemin[0]) + Vector3(0, 0, pas)])
	for q in chemin:
		l.append(place(q))
	l.append(place(chemin[-1]) - Vector3(0, 0, pas))
	o.chemin = l
	add_child(o)


func place(q: Vector2i) -> Vector3:
	return Vector3((q.x - (colonnes - 1) * 0.5) * pas, 0, -(q.y + 0.5) * pas)


func remise() -> void:
	for q in _dalles:
		var d: AnimatableBody3D = _dalles[q]
		d.position = place(q) - Vector3(0, 0.25, 0)
		d.collision_layer = 1
		d.visible = true
		(d.get_meta("filets") as StandardMaterial3D).albedo_color = Lisere.VIF
	_chute.clear()


func _physics_process(dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	if j.au_sol():
		var p := to_local(j.global_position)
		var q := Vector2i(roundi(p.x / pas + (colonnes - 1) * 0.5), floori(-p.z / pas))
		if _dalles.has(q) and absf(p.y) < 0.4 and not sures.has(q) and not _chute.has(q):
			_chute[q] = 0.0
			Sons.jouer("eboule", -8.0, 1.3)
		elif sures.has(q) and absf(p.y) < 0.4:
			(_dalles[q].get_meta("filets") as StandardMaterial3D).albedo_color = Lisere.FIGE
	for q in _chute:
		_chute[q] += dt
		var t: float = _chute[q]
		var d: AnimatableBody3D = _dalles[q]
		(d.get_meta("filets") as StandardMaterial3D).albedo_color = Lisere.DANGER
		if t > 0.16:
			d.collision_layer = 0
			d.position.y = -0.25 - 11.0 * (t - 0.16) * (t - 0.16)
			d.visible = t < 2.0
