class_name SouffleGorge
extends Node3D
## La gorge : la bête respire au bout. Elle aspire (le vent s'inverse, le fond rougit), puis le feu remonte la galerie d'un trait.
## Les creux dans la paroi protègent. chemin : du sceau, en haut, jusqu'au four, en bas.

@export var chemin := PackedVector3Array()
@export var periode := 7.6
@export var vitesse := 17.0
@export var degats := 15.0
@export var large := 2.75             # au-delà, on est dans un creux
var actif := false
var _t := 0.0
var _s := -1.0                        # où en est le feu, en mètres depuis le bas ; -1 : rien
var _long := 0.0
var _cumul: Array[float] = []
var _pose := 0.0
var _touche := false
var _lum: OmniLight3D
var _dit := false


func _ready() -> void:
	_cumul = [0.0]
	for i in range(1, chemin.size()):
		_cumul.append(_cumul[-1] + chemin[i].distance_to(chemin[i - 1]))
	_long = _cumul[-1]
	_lum = OmniLight3D.new()
	_lum.light_color = Color(1.0, 0.50, 0.16)
	_lum.omni_range = 13.0
	_lum.light_energy = 0.0
	add_child(_lum)


## Un point de la galerie, compté depuis le bas.
func point(s: float) -> Vector3:
	var d := clampf(_long - s, 0.0, _long)
	for i in range(1, chemin.size()):
		if _cumul[i] >= d:
			return chemin[i - 1].lerp(chemin[i], (d - _cumul[i - 1]) / maxf(0.01, _cumul[i] - _cumul[i - 1]))
	return chemin[-1]


## Où est Soren dans la galerie : [mètres depuis le bas, écart au milieu].
func situer(p: Vector3) -> Vector2:
	var mieux := Vector2(-1, 99)
	for i in range(1, chemin.size()):
		var a := chemin[i - 1]
		var b := chemin[i]
		var ab := b - a
		var u := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
		var q := a + ab * u
		if absf(q.y - p.y) > 4.0:
			continue
		var e := Vector2(p.x - q.x, p.z - q.z).length()
		if e < mieux.y:
			mieux = Vector2(_long - (_cumul[i - 1] + ab.length() * u), e)
	return mieux


func _physics_process(dt: float) -> void:
	if not actif:
		_lum.light_energy = move_toward(_lum.light_energy, 0.0, dt * 3.0)
		return
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var ici := situer(j.global_position - global_position)
	if ici.y > 7.0 and _s < 0.0:
		_t = 0.0
		return
	_t += dt
	if _s < 0.0:
		# elle aspire : tout file vers le bas
		var u := clampf((_t - (periode - 1.5)) / 1.5, 0.0, 1.0)
		if u > 0.0 and _t - dt <= periode - 1.5:
			Sons.jouer("aspire", -4.0, 0.55)
			if not _dit:
				_dit = true
				j.message.emit("Elle aspire. Le feu va remonter : mets-toi dans un creux.", 3.5)
		_lum.position = point(maxf(0.0, ici.x - 16.0)) + Vector3(0, 2.0, 0)
		_lum.light_energy = 3.0 * u
		if u > 0.0 and ici.y < 6.0:
			var v := point(maxf(0.0, ici.x - 1.5)) - point(ici.x)
			j.velocity += v.normalized() * 5.0 * u * dt
			if fmod(_t, 0.12) < dt:
				Etincelles.creer(get_parent(), j.camera.global_position + v.normalized() * 2.5 + Vector3(randf_range(-1, 1), randf_range(-1, 0.6), randf_range(-1, 1)), Color("ffb44a"), 2, 1.5, 0.06)
		if _t >= periode:
			_t = 0.0
			_s = maxf(0.0, ici.x - 34.0)
			_pose = _s
			_touche = false
			Sons.jouer("tym_souffle", 0.0, 0.5)
			Sons.jouer("explose", -7.0, 0.4)
		return
	# le feu remonte
	var avant := _s
	_s += vitesse * dt
	while _pose < _s:
		_pose += 2.1
		var q := point(_pose) + Vector3(randf_range(-0.8, 0.8), 1.9 + randf_range(-0.4, 0.5), randf_range(-0.8, 0.8))
		if q.distance_to(j.global_position) < 40.0:
			if (global_position + q).distance_to(j.camera.global_position) > 3.4:
				ExplosionFigee.souffler(get_parent(), global_position + q, 2.5)
			if int(_pose / 2.1) % 3 == 0:
				Etincelles.creer(get_parent(), global_position + q, Color("ffb44a"), 6, 7.0, 0.13)
		for b: BulleVerre in get_tree().get_nodes_in_group("bulles"):
			if not b.eclatee and b.global_position.distance_to(global_position + q) < 3.2:
				b.exploser(0.05)
	_lum.position = point(_s) + Vector3(0, 2.2, 0)
	_lum.light_energy = 5.0
	if not _touche and ici.x > avant - 1.0 and ici.x < _s + 1.6 and ici.y < large:
		_touche = true
		if j.invulnerable <= 0.0:
			var v := point(ici.x + 2.0) - point(ici.x)
			j.blesser(degats, global_position + point(ici.x - 2.0) + Vector3.UP, global_position + point(ici.x - 2.0) + Vector3.UP)
			j.pousser(v.normalized() * 10.0 + Vector3(0, 3.5, 0))
	if absf(ici.x - _s) < 6.0:
		j.secouer(0.35)
	if _s > _long or _s > ici.x + 26.0:
		_s = -1.0
		_t = 0.0
		_lum.light_energy = 0.0
