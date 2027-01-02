class_name SemellesAimant
extends Node
## Les Semelles magnétiques des forgerons oumés. En sautant sous une plaque de fer (groupe « aimant »), Soren s'y colle et marche la tête en bas.
## Le corps ne se retourne pas : c'est la pesanteur, le regard et le joystick qui s'inversent. L'origine du corps reste donc en bas de la capsule, du côté de sa tête.
## Il saute comme au sol, et la plaque le rattrape. Se baisser, sortir d'une plaque ou marcher sur autre chose que du fer : il retombe.
## Joueur l'appelle : chercher() quand il est en l'air, marcher() tant qu'il tient.

## Jusqu'où, au-dessus de la tête, une plaque l'attire quand il est en l'air.
const PORTEE := 2.5
## Combien de temps l'aimant le tient encore, en l'air, sans rien au-dessus : de quoi sauter d'une plaque à l'autre.
const GARDE := 1.0
## Et s'il reste du fer plus loin au-dessus (il a sauté d'une rampe, d'un toit) : l'aimant ne lâche pas.
const RETIENT := 7.0
## Hors du fer, il dérape un instant avant de tomber.
const DERAPE := 0.28
## Les rebords plus bas que ça se passent en marchant.
const REBORD := 0.34
## Durée du demi-tour de la tête.
const DEMI_TOUR := 0.42
var j: Joueur
var envers := false
var _k := 0.0                     # 0 : debout ; 1 : la tête en bas
var _sens := 1.0
var _refus := 0.0
var _air := 0.0
var _sans := 0.0
var _pas := 0.0
var _dit := false
var _sonde := PhysicsShapeQueryParameters3D.new()
var _arme := false                # elles ne prennent qu'après avoir touché terre une première fois


func _ready() -> void:
	j = get_parent()
	var f := CylinderShape3D.new()
	f.radius = 0.30
	f.height = 1.30
	_sonde.shape = f
	_sonde.collision_mask = j.collision_mask
	_sonde.exclude = [j.get_rid()]


func tient() -> bool:
	return envers


## De 0 (debout) à 1 (retourné), adouci : pour la caméra.
func vue() -> float:
	return smoothstep(0.0, 1.0, _k)


func roulis() -> float:
	return PI * vue() * _sens


## Ce que voit Soren est-il retourné ? Le doigt et le joystick suivent ce qu'on voit.
func retourne() -> bool:
	return _k > 0.5


func _process(dt: float) -> void:
	_k = move_toward(_k, 1.0 if envers else 0.0, dt / DEMI_TOUR)


## La plaque au-dessus de sa tête, à moins de « haut » mètres ; rien s'il y a autre chose avant.
## Un rayon, puis quatre autour : le premier peut passer entre deux tôles.
func _plaque(haut: float) -> Dictionary:
	for d: Vector3 in [Vector3.ZERO, Vector3(0.24, 0, 0.1), Vector3(-0.24, 0, -0.1), Vector3(0.1, 0, -0.24), Vector3(-0.1, 0, 0.24)]:
		var p := j.global_position + d
		var r := j._rayon(p + Vector3(0, Joueur.DEBOUT - 0.4, 0), p + Vector3(0, Joueur.DEBOUT + haut, 0))
		if not r.is_empty() and r.normal.y < -0.6 and r.collider.is_in_group("aimant"):
			return r
	return {}


## Marche-t-il sur du fer ? Ce qui est posé dessus et reste mince (un seuil, une dalle, une table) laisse passer l'aimant.
func _fer() -> bool:
	_sonde.transform.origin = j.global_position + Vector3(0, Joueur.DEBOUT + 0.40, 0)
	for r in j.get_world_3d().direct_space_state.intersect_shape(_sonde, 16):
		if r.collider.is_in_group("aimant"):
			return true
	return false


## En l'air, debout : une plaque assez près l'attire.
func chercher(dt: float) -> void:
	_refus -= dt
	_arme = _arme or j._au_sol
	if not _arme or envers or _refus > 0.0 or j._au_sol or not j.actif or j.paralysie > 0.0 or j.velocity.y < -16.0 or j.prise:
		return
	if not _plaque(PORTEE).is_empty():
		coller()


func coller() -> void:
	envers = true
	_air = 0.0
	_sans = 0.0
	var v := Input.get_vector("gauche", "droite", "avancer", "reculer") + j.tactile
	_sens = -1.0 if v.x < -0.2 else 1.0
	j._mur = Vector3.ZERO
	j._escalade = {}
	j._surf = false
	j._glisse = 0.0
	j._piste = 0.0
	j._tampon = 0.0
	j._coyote = 0.0
	j._demande_glisse = 0.0
	j.bas = false
	j.accroupi = false
	j._hauteur(Joueur.DEBOUT)
	j.velocity.y = maxf(j.velocity.y, 4.0)
	_sol(true)
	Sons.jouer("verrou", -8.0, 1.5)


func lacher(attente := 0.55) -> void:
	if not envers:
		return
	envers = false
	_refus = attente
	j._au_sol = false
	j._coyote = 0.0
	j._tampon = 0.0
	j._dernier_mur = Vector3.ZERO
	j._accroches = 0
	j._rebonds = 0
	j._impulse = false
	j.velocity.y = minf(j.velocity.y, 0.0)
	_sol(false)
	Sons.jouer("verrou", -12.0, 0.9)


## Posé d'un coup, sans demi-tour : après une chute, ou en sortant d'un portail.
func remettre(retourne_ := false) -> void:
	if envers != retourne_:
		if retourne_:
			coller()
		else:
			lacher()
	_k = 1.0 if envers else 0.0
	_air = 0.0
	_sans = -0.4


func _sol(plafond: bool) -> void:
	j.up_direction = Vector3.DOWN if plafond else Vector3.UP
	j.floor_snap_length = 0.35 if plafond else 0.1
	j.floor_max_angle = deg_to_rad(50.0 if plafond else 45.0)
	j.floor_stop_on_slope = true
	j.floor_block_on_wall = true


func marcher(dt: float, w: Vector3) -> void:
	var plat := Vector2(j.velocity.x, j.velocity.z)
	var vit := plat.length()
	j._elan(dt, w, vit)
	var maxi := (j.vitesse_base + j.elan * j.vitesse_elan) * (0.12 if j.paralysie > 0.0 else 1.0)
	if j._esquive <= 0.0 and (j._au_sol or w.length() > 0.05 and j._sourd <= 0.0):
		plat = plat.move_toward(Vector2(w.x, w.z) * maxi, (j.acceleration_sol if j._au_sol else j.acceleration_air) * dt)
		j.velocity.x = plat.x
		j.velocity.z = plat.y
	if j._demande_glisse > 0.0:
		j._demande_glisse = 0.0
		lacher()
		return
	if j._tampon > 0.0:
		if j._au_sol or j._coyote > 0.0:
			j.velocity.y = -j.force_saut
			j._au_sol = false
			j._coyote = 0.0
			j._tampon = 0.0
			Sons.jouer("saut", -12.0)
		elif j.a_impulsion and not j._impulse and j.paralysie <= 0.0:
			_impulser()
	if j._esquive <= 0.0:
		j.velocity.y += (j.gravite_saut_court if j.velocity.y < 0.0 and not j._saut_tenu else j.gravite) * dt
	j.velocity.y = minf(j.velocity.y, 30.0)
	var chute := j.velocity.y
	var etait := j._au_sol
	j.move_and_slide()
	j._au_sol = j.is_on_floor()
	if j._au_sol and j.is_on_wall() and w.length() > 0.2:
		_enjamber(Vector3(w.x, 0, w.z).normalized(), vit)
	if j._au_sol:
		j._coyote = 0.12
		j._impulse = false
		j._bondit = false
		_air = 0.0
		if not etait and chute > 3.0:
			j._affaisse = minf(0.30, chute * 0.018)
			Sons.jouer("atterrir", -11.0, 1.35)
			Sons.jouer("verrou", -17.0, 1.9)
			Effets.ici(j).gerbe(j.global_position + Vector3(0, Joueur.DEBOUT, 0), Vector3.DOWN, Color(1.0, 0.80, 0.40), 10, 3.5, 80.0, 0.04, 0.3)
		# la plaque est-elle encore du fer, et encore allumée ?
		_sans = 0.0 if _fer() else _sans + dt
		_pas -= dt * clampf(vit / 7.4, 0.0, 1.8)
		if _pas < 0.0 and vit > 1.0:
			_pas = 0.34
			Sons.jouer("pas_mur", -15.0, randf_range(1.25, 1.45))
		if _sans > DERAPE:
			lacher()
			if not _dit:
				_dit = true
				j.message.emit("Seul le fer le retient. La pierre, non.", 3.0)
	else:
		_air += dt
		if _air > GARDE and _plaque(RETIENT).is_empty():
			lacher()


## Entre deux tôles, un petit rebord : il passe par-dessus sans qu'on ait à sauter.
func _enjamber(cap: Vector3, vit: float) -> void:
	if cap.dot(j.get_wall_normal()) > -0.2:
		return
	var t := j.global_transform
	var haut := Vector3(0, -REBORD, 0)
	if j.test_move(t, haut) or j.test_move(t.translated(haut), cap * 0.14):
		return
	j.global_position += haut + cap * 0.14
	j.move_and_collide(-haut)
	j.velocity.x = cap.x * vit
	j.velocity.z = cap.z * vit


func _impulser() -> void:
	j._impulse = true
	j._tampon = 0.0
	j._sourd = 0.15
	j._saut_tenu = true
	_air = minf(_air, 0.25)
	j.velocity.y = -8.9
	var w := j._souhait()
	if w.length() > 0.2:
		var v := Vector2(j.velocity.x, j.velocity.z)
		v = v.lerp(Vector2(w.x, w.z).normalized() * maxf(v.length(), 8.5), 0.7)
		j.velocity.x = v.x
		j.velocity.z = v.y
	Sons.jouer("saut", -7.0, 1.45)
	Sons.jouer("dash", -12.0, 1.5)
	Effets.ici(j).gerbe(j.global_position + Vector3(0, Joueur.DEBOUT, 0), Vector3.UP, Color(0.62, 0.86, 1.0), 16, 5.5, 75.0, 0.06, 0.35)
