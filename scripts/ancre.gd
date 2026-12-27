class_name Ancre
extends Outil
## L'Ancre : elle fige en l'air ce qui tombe. Trois pierres au plus, dix-huit secondes chacune.

@export var maximum := 3
@export var duree := 18.0
const PORTEE := 48.0
var vue: BlocChute                    # la pierre dans le viseur
var _tenues: Array[BlocChute] = []
var _pause := 0.0


func _ready() -> void:
	nom = "Ancre"
	teinte = Lisere.FIGE
	super()


func utiliser() -> void:
	if _pause > 0.0:
		return
	_pause = 0.25
	if vue == null:
		Sons.jouer("pince", -8.0, 0.6)
		joueur.message.emit("Rien ne tombe dans le viseur.", 1.4)
		return
	if not vue.ancre and not joueur.depenser_charge("L'Ancre a"):
		return
	joueur.canon.tir("frein")
	trait_vers(vue.centre(), teinte)
	if vue.ancre:
		_tenues.erase(vue)
		vue.lacher()
		return
	if _tenues.size() >= maximum:
		# on lâche la plus ancienne, sauf si Soren est dessus
		var v := _tenues[0]
		if _dessus(v) and _tenues.size() > 1:
			v = _tenues[1]
		_tenues.erase(v)
		v.lacher()
	vue.ancrer(duree)
	_tenues.append(vue)


func utilisable() -> bool:
	return joueur != null and vue != null and (vue.ancre or joueur.armee)


func _dessus(b: BlocChute) -> bool:
	var d := joueur.global_position - b.global_position
	return absf(d.x) < b.taille.x * 0.5 + 0.4 and absf(d.z) < b.taille.z * 0.5 + 0.4 and d.y > 0.0 and d.y < 2.5


func remettre() -> void:
	_tenues.clear()


func _physics_process(dt: float) -> void:
	if joueur == null:
		return
	_pause -= dt
	for b in _tenues.duplicate():
		if not b.ancre:
			_tenues.erase(b)
	jauge = 1.0 - float(_tenues.size()) / maximum
	vue = null
	var o := joueur.camera.global_position
	var f := -joueur.camera.global_basis.z
	var mieux := 0.20 if DisplayServer.is_touchscreen_available() else 0.12
	for b: BlocChute in get_tree().get_nodes_in_group("ancrables"):
		var d := b.centre() - o
		var a := maxf(0.0, d.angle_to(f) - atan(b.rayon * 0.5 / maxf(d.length(), 0.5)))
		if b.ancre:
			a += 0.05                 # on vise plutôt ce qui tombe encore
		if a >= mieux or d.length() > PORTEE:
			continue
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, b.centre(), 1, [b.get_rid()]))
		if r.is_empty() or r.collider is BlocChute:
			mieux = a
			vue = b


func peindre(v: Control, bas: Vector2, _m: Vector2) -> void:
	for i in maximum:
		var q := bas + Vector2((i - (maximum - 1) * 0.5) * 30.0, 0)
		var tenue: BlocChute = _tenues[i] if i < _tenues.size() else null
		v.draw_arc(q, 9.0, 0, TAU, 24, Color(1, 0.97, 0.86, 0.35), 2.0, true)
		if tenue:
			v.draw_arc(q, 9.0, -PI / 2.0, -PI / 2.0 + TAU * clampf(tenue.reste / duree, 0.0, 1.0), 24, teinte, 4.0, true)
		else:
			v.draw_circle(q, 4.0, teinte)
	if vue and not joueur.camera.is_position_behind(vue.centre()):
		var p := joueur.camera.unproject_position(vue.centre()) * v.size / Vector2(v.get_viewport_rect().size)
		var r := clampf(vue.rayon / joueur.camera.global_position.distance_to(vue.centre()) * v.size.y * 0.75, 16.0, v.size.y * 0.3)
		for a in [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]:
			var q: Vector2 = p + a * r
			v.draw_polyline(PackedVector2Array([q - Vector2(a.x * r * 0.4, 0), q, q - Vector2(0, a.y * r * 0.4)]), teinte if not vue.ancre else Lisere.VIF, 3.0, true)
