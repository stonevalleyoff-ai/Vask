class_name Bouclier
extends Area3D
## Bouclier de tôle, tenu devant soi : il renvoie les tirs. Un tir chargé l'écarte un instant ; le Percuteur le casse en deux.
## Celui des pirates s'écarte aussi quand le porteur tire, frappe ou tombe : c'est là qu'on le touche. On peut aussi passer derrière.

signal casse

const TOLE := preload("res://scenes/region/pirates/bouclier.res")
var _fondu := 0
var porteur: Pirate
var _ouvert := 0.0                   # secondes pendant lesquelles il reste écarté
var _k := 0.0                        # 0 : devant, 1 : sur le côté
var _dessin: MeshInstance3D
var _secoue := 0.0
var _t := randf() * 9.0
static var _dit := 0


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	monitoring = false
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(0.98, 1.46, 0.16)
	add_child(f)
	_dessin = MeshInstance3D.new()
	_dessin.mesh = TOLE
	_dessin.material_override = Bloc.peint()
	add_child(_dessin)
	position = Vector3(0, 1.0, 0.62)


func _physics_process(dt: float) -> void:
	if porteur == null:
		return
	_ouvert -= dt
	_secoue = move_toward(_secoue, 0.0, dt * 3.0)
	_t += dt
	var a := porteur.acte
	var occupe := porteur.etat != Pirate.Etat.COMBAT and porteur.etat != Pirate.Etat.CHERCHE and porteur.etat != Pirate.Etat.POSTE
	var ecarte := occupe or _ouvert > 0.0 or porteur.viseur.visible or a in [Pirate.Acte.LAME, Pirate.Acte.GRENADE, Pirate.Acte.A_TERRE, Pirate.Acte.ESQUIVE]
	_k = move_toward(_k, 1.0 if ecarte else 0.0, dt * (5.0 if ecarte else 3.2))
	var k := smoothstep(0.0, 1.0, _k)
	var bas := -0.34 if porteur._bas else 0.0
	position = Vector3(0.02, 1.0 + bas, 0.62).lerp(Vector3(0.74, 0.88 + bas, 0.12), k) + Vector3(0, sin(_t * 5.0) * 0.012, -0.12 * _secoue)
	rotation = Vector3(-0.05 - 0.25 * _secoue, 0.0, 0.0).lerp(Vector3(0.0, 1.25, 0.08), k)


## Rend la direction où le tir repart, ou zéro s'il s'arrête là.
func toucher_tir(genre: String, p: Vector3, dir: Vector3) -> Vector3:
	if porteur == null or porteur.mort:
		return Vector3.ZERO
	if genre.begins_with("percuteur"):
		_casser(p, dir)
		return Vector3.ZERO
	if genre.begins_with("fusion"):
		# la tôle coule : deux crachats, ou un gros
		_fondu += 1 if genre == "fusion" else 2
		if _fondu >= 2:
			_casser(p, dir)
		return Vector3.ZERO
	porteur.reperer()
	_secoue = 1.0
	Etincelles.creer(get_tree().current_scene, p, Color("fdf8dc"), 6, 8.0, 0.07)
	Sons.jouer("ricoche", -11.0, randf_range(0.6, 0.8))
	if genre == "charge":
		_ouvert = 1.3
		porteur.velocity += dir * Vector3(1, 0, 1) * 4.0
		Sons.jouer_ici("casse_tole1", p, -2.0, 0.8)
		return Vector3.ZERO
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	_dit += 1
	if j and _dit % 14 == 1:
		j.message.emit("Son bouclier renvoie les tirs. Un tir chargé l'écarte, le Percuteur le casse." if j.a_percuteur else "Son bouclier renvoie les tirs. Un tir chargé l'écarte un instant.", 3.0)
	return (Vector3.UP * 0.5 - dir).normalized()


func _casser(p: Vector3, dir: Vector3) -> void:
	var qui := porteur
	porteur = null
	_eclater(p, dir)
	casse.emit()
	qui.tole = null
	qui.vitesse /= 0.82
	qui.toucher(3.5, qui.centre() - dir * 0.4)
	if not qui.mort:
		qui.effrayer(0.45)
		qui._tomber_a_terre(dir)
	queue_free()


## Les deux moitiés partent chacune de leur côté.
func _eclater(p: Vector3, dir: Vector3) -> void:
	var e := Effets.ici(self)
	e.debris(p, -dir, Color("2f3e58"), 14, 8.0, 0.10)
	e.debris(p, -dir, Color("c8703a"), 12, 8.0, 0.09)
	e.gerbe(p, -dir, Color(1.0, 0.7, 0.35), 22, 12.0, 70.0, 0.06, 0.4)
	e.eclairer(p, Color(1.0, 0.6, 0.3), 3.0, 9.0)
	Sons.jouer_ici("casse_tole2", p, 4.0, 0.8)
	Sons.jouer_ici("crash", p, -2.0, 1.4)


## Le porteur est tombé : le bouclier glisse au sol à côté de lui, et s'efface avec le corps.
func tomber() -> void:
	porteur = null
	collision_layer = 0
	var q := global_transform
	top_level = true
	global_transform = q
	var sol := q.origin.y - 1.0 + 0.10
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q.origin, q.origin - Vector3(0, 6, 0), 1))
	if not r.is_empty():
		sol = r.position.y + 0.10
	var w := create_tween().set_parallel()
	w.tween_property(self, "global_position", Vector3(q.origin.x, sol, q.origin.z) + q.basis.z * 0.5, 0.55).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	w.tween_property(self, "rotation:x", -PI / 2.0 + 0.06, 0.55).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	w.chain().tween_callback(func(): Sons.jouer_ici("casse_tole1", global_position, 0.0, 0.7))
