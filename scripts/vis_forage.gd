class_name VisForage
extends AnimatableBody3D
## La Vis du Grand forage : une rampe qui tourne sans fin autour de son axe. On y marche, on saute ses trous, et on en descend quand elle passe devant un palier.
## Elle semble monter, mais elle ne monte pas Soren : elle tourne sous lui. Le Frein la ralentit. Le dessin est le nœud Dessin (outils/forage_bati.py).

## En radians par seconde.
@export var allure := 0.40
var marge_frein := 6.0
var _frein := 0.0
var _v := 0.0
var _bruit: AudioStreamPlayer3D


func _ready() -> void:
	sync_to_physics = false
	add_to_group("freinable")
	add_to_group("lisse")
	var f := ($Dessin as MeshInstance3D).mesh.create_trimesh_shape()
	f.backface_collision = true
	shape_owner_add_shape(create_shape_owner(self), f)
	_v = allure
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("fournaise")
	_bruit.pitch_scale = 0.6
	_bruit.volume_db = -6.0
	_bruit.unit_size = 8.0
	_bruit.max_distance = 45.0
	add_child(_bruit)
	_bruit.play.call_deferred()


func freiner(t: float) -> void:
	_frein = t + 1.0


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	var j: Node3D = get_tree().get_first_node_in_group("joueur")
	return Vector3(global_position.x, clampf(j.global_position.y + 1.0 if j else 0.0, -12.0, 17.0), global_position.z)


func _physics_process(dt: float) -> void:
	_frein -= dt
	_v = move_toward(_v, allure * (0.14 if ralentie() else 1.0), dt * 0.8)
	rotation.y = fposmod(rotation.y + _v * dt, TAU)
	_bruit.pitch_scale = 0.3 + 0.3 * _v / allure
