class_name Projectile
extends Node3D
## Tir du canon-bras. Genres : normal, charge, frein.

const CHAMP := preload("res://scenes/champ_frein.tscn")
var genre := "normal"
var _v := Vector3.ZERO
var _vie := 1.3
var _approche := {}


func lancer(o: Vector3, dir: Vector3, g: String) -> void:
	genre = g
	_v = dir * {"normal": 78.0, "charge": 60.0, "frein": 52.0}[g]
	global_position = o
	look_at(o + dir, Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT)
	reset_physics_interpolation()
	scale = Vector3.ONE * {"normal": 1.0, "charge": 3.0, "frein": 2.6}[g]
	if g == "frein":
		$Dessin.material_override = $Dessin.material_override.duplicate()
		$Dessin.material_override.albedo_color = Color("8fe9ff")


func _physics_process(dt: float) -> void:
	_vie -= dt
	var a := global_position
	var b := a + _v * dt
	var q := PhysicsRayQueryParameters3D.create(a, b, 1 | 4)
	q.collide_with_areas = true
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if r.is_empty() and _vie > 0.0 and not (genre == "frein" and _frole(b)):
		global_position = b
		return
	var p: Vector3 = r.position if not r.is_empty() else b
	if not r.is_empty() and r.collider.has_method("toucher") and genre != "frein":
		r.collider.toucher(5.0 if genre == "charge" else 1.0, p)
	if genre == "frein":
		var c := CHAMP.instantiate()
		get_parent().add_child(c)
		c.ouvrir(p)
	Etincelles.creer(get_parent(), p, Color("8fe9ff") if genre == "frein" else Color("f4e26a"), 16 if genre == "charge" else 7)
	queue_free()


## Le tir de Frein éclate au plus près d'une cible qu'il frôle : pas besoin de toucher pile.
func _frole(p: Vector3) -> bool:
	for f in get_tree().get_nodes_in_group("freinable"):
		if f is Orbe:
			continue
		var d := p.distance_to(f.centre_proche(p) if f.has_method("centre_proche") else f.centre() if f.has_method("centre") else f.global_position)
		var marge = f.get("marge_frein")
		var avant: float = _approche.get(f, -1.0)
		if avant > 0.0 and d > avant and avant < 4.0 + (marge if marge != null else 0.0):
			return true
		if avant < 0.0 or d < avant:
			_approche[f] = d
	return false
