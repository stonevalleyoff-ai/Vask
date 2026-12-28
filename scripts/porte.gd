class_name Porte
extends Node3D
## Porte coulissante entre deux zones. Chaque zone a la sienne, au même endroit : une seule est réveillée à la fois.
## Fermée, elle cache le chargement de la zone d'à côté (Voisinage) ; ouverte, on voit l'autre côté et on y entre en marchant.
## Oumée : un scan, et elle se souvient de Soren. Pirate : on arrache son boîtier, ou on le fait sauter. Ensuite elle s'ouvre toute seule,
## et se referme derrière lui. x traverse la porte, z suit les vantaux.

enum Etat { FERMEE, FORCE, OUVRE, OUVERTE, FERME }
const ROUGE := Color(1.0, 0.24, 0.13)
const DORE := Color(1.0, 0.80, 0.38)
const ETEINT := Color(0.24, 0.13, 0.11)
## Demi-largeur et hauteur du passage, course d'un vantail, secondes pour s'ouvrir, distance où elle réagit, demi-épaisseur du cadre et du vantail,
## demi-largeur et hauteur du cadre, hauteur du disque.
const MESURES := {
	"oume": {"demi": 2.3, "haut": 5.0, "course": 3.16, "temps": 0.9, "portee": 5.0, "cadre": 0.9, "ep": 0.28, "bord": 4.75, "sommet": 7.9, "disque": 2.55},
	"pirate": {"demi": 2.3, "haut": 5.0, "course": 2.42, "temps": 1.0, "portee": 5.0, "cadre": 0.9, "ep": 0.30, "bord": 4.75, "sommet": 7.9, "disque": 2.55},
	"grande": {"demi": 5.7, "haut": 11.6, "course": 7.6, "temps": 2.8, "portee": 11.0, "cadre": 1.28, "ep": 0.42, "bord": 7.0, "sommet": 13.0, "disque": 6.2},
}
const BOITIER := Vector3(1.04, 1.4, -2.95)     # sur le montant, du côté où il faut la forcer

@export_enum("oume", "pirate", "grande") var genre := "oume"
## La même clé des deux côtés : c'est elle que la partie retient.
@export var cle := ""
@export var vers := "aqueduc"
@export var code := "q1"
@export var entree := ""
## De quel côté de la porte se trouve cette zone : 1 vers les x positifs, -1 vers les négatifs.
@export var cote := 1.0
## Lumière du lieu, donnée une fois pour toutes à la pierre.
@export var lumiere := Vector3(0.95, 0.88, 0.76)
## Ce qu'il faut d'abord (une variable de la région), et ce qu'on lit en attendant.
@export var besoin := ""
@export_multiline var refus := ""

var etat := Etat.FERMEE
var k := 0.0                          # 0 fermée, 1 ouverte
var dort := false
var m: Dictionary
var _region: Region
var _vantaux: Array[AnimatableBody3D] = []
var _formes: Array[CollisionShape3D] = []
var _disque: Node3D
var _coeur: StandardMaterial3D
var _filets: StandardMaterial3D
var _boitier: ObjetLibre
var _force := 0.0
var _tour := 0.0                      # le disque tourne pendant qu'elle reconnaît Soren
var _dit := 0.0
var _attend := false                  # elle vient de se refermer devant lui : elle ne se rouvre pas aussitôt
var _repos := 0.0
var _connue := false
var _lente := 1.0
var _t := 0.0
var repos_scan := 5.0
var _veilleuse: Porte                 # quand celle-ci dort, sa jumelle, dans la zone active


func _ready() -> void:
	m = MESURES[genre]
	add_to_group("portes")
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_batir()


# --- ce qu'on voit ------------------------------------------------------------------
static func piece(nom: String) -> Mesh:
	return load("res://scenes/region/portes/%s.res" % nom)


func _poser(ou: Node3D, nom: String, mat: Material) -> MeshInstance3D:
	var q := MeshInstance3D.new()
	q.mesh = piece(nom)
	q.material_override = mat
	ou.add_child(q)
	return q


func _batir() -> void:
	var pierre := ShaderMaterial.new()
	pierre.shader = load("res://shaders/flore.gdshader")
	pierre.set_shader_parameter("seme", false)
	pierre.set_shader_parameter("souffle", 0.0)
	pierre.set_shader_parameter("lumiere", lumiere)
	_coeur = StandardMaterial3D.new()
	_coeur.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_filets = _coeur.duplicate()
	var cadre := StaticBody3D.new()
	cadre.add_to_group("lisse")
	add_child(cadre)
	_poser(cadre, "grande_cadre" if genre == "grande" else "oume_cadre", pierre)
	if genre == "pirate":
		_poser(cadre, "pirate_cadre", Bloc.peint())
	var e: float = m.cadre
	for s in [-1.0, 1.0]:
		_boite(cadre, Vector3(e * 2.0, m.sommet + 0.6, m.bord - m.demi), Vector3(0, (m.sommet - 0.6) * 0.5, s * (m.bord + m.demi) * 0.5))
	_boite(cadre, Vector3(e * 2.0, m.sommet - m.haut, m.bord * 2.0), Vector3(0, (m.sommet + m.haut) * 0.5, 0))
	var seuil := CollisionShape3D.new()
	var f := ConvexPolygonShape3D.new()
	var pts := PackedVector3Array()
	for z in [-m.demi - 0.3, m.demi + 0.3]:
		for q in [[-e - 0.7, -0.3], [e + 0.7, -0.3], [-e - 0.7, -0.16], [e + 0.7, -0.16], [-e, 0.06], [e, 0.06]]:
			pts.append(Vector3(q[0], q[1], z))
	f.points = pts
	seuil.shape = f
	cadre.add_child(seuil)
	_formes.append(seuil)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		b.add_to_group("lisse")
		add_child(b)
		var c := "d" if i == 0 else "g"
		if genre == "pirate":
			_poser(b, "pirate_" + c, Bloc.peint())
		else:
			_poser(b, "%s_%s" % [genre, c], pierre)
			_poser(b, "%s_lueur_%s" % [genre, c], _filets)
		_boite(b, Vector3(m.ep * 2.0, m.haut + 0.35, m.demi + 0.42), Vector3(0, (m.haut + 0.35) * 0.5, s * (m.demi + 0.42) * 0.5))
		_vantaux.append(b)
	if genre == "pirate":
		for x in [-1.0, 1.0]:
			var l := MeshInstance3D.new()
			l.mesh = SphereMesh.new()
			l.mesh.radius = 0.15
			l.mesh.height = 0.30
			l.material_override = _coeur
			l.position = Vector3(x * 1.30, 5.62, 0)
			add_child(l)
	else:
		# le disque tient au vantail droit : il part avec lui
		_disque = Node3D.new()
		_disque.position.y = m.disque
		_vantaux[0].add_child(_disque)
		_poser(_disque, genre + "_disque", pierre)
		_poser(_disque, genre + "_coeur", _coeur)
	_placer()


func _boite(b: Node3D, t: Vector3, p: Vector3) -> void:
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = t
	f.position = p
	b.add_child(f)
	_formes.append(f)


## Un seul exemplaire de la porte est réveillé : l'autre, dans la zone d'à côté, n'est ni vu ni touché.
func dormir(oui: bool) -> void:
	dort = oui
	visible = not oui
	for f in _formes:
		f.set_deferred("disabled", oui)
	if _boitier and is_instance_valid(_boitier) and _boitier.fixe:
		_boitier.visible = not oui


func reveiller() -> void:
	dormir(false)
	k = 0.0
	etat = Etat.FERMEE
	_attend = true
	_repos = 0.4
	_lente = 1.0
	_placer()


## Ce qu'elle laisse entrer de lumière, de 0 à 1. Celle d'en face, si c'est elle qui veille.
func jour() -> float:
	return smoothstep(0.0, 1.0, _veilleuse.k if dort and is_instance_valid(_veilleuse) else k)


func region() -> Region:
	return _region


## D'où regarder quand l'œil est de l'autre côté : de l'embrasure même.
func regard(o: Vector3) -> Vector3:
	if profondeur(o) > 0.7:
		return o
	var g := global_position
	return Vector3(g.x + cote * 0.7, clampf(o.y, g.y + 0.5, g.y + float(m.haut) - 0.4), clampf(o.z, g.z - float(m.demi) + 0.3, g.z + float(m.demi) - 0.3))


func _placer() -> void:
	var tremble := 0.0
	if etat == Etat.FORCE:
		tremble = sin(_t * 61.0) * 0.011 + sin(_t * 37.0) * 0.008
	# les pirates ont monté ça à la main : ça accroche au milieu
	var d := k
	if genre == "pirate":
		d = k + 0.035 * sin(k * 19.0) * (1.0 - k) * k * 4.0
	else:
		d = smoothstep(0.0, 1.0, k)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		_vantaux[i].position = Vector3(0, absf(tremble) * 0.6, s * (d * float(m.course) + maxf(0.0, tremble)))
	if _disque:
		_disque.rotation.x = _tour


# --- la partie s'en souvient --------------------------------------------------------
func connue() -> bool:
	if _connue or _region == null:
		return _connue
	# une partie d'avant les portes : si l'autre côté a déjà été vu, elle le reconnaît
	_connue = _region.fait("grande_porte") if genre == "grande" else _region.fait("porte_" + cle) or code in _region._vues_ailleurs
	return _connue


func alimentee() -> bool:
	return besoin == "" or bool(_region.get(besoin))


func _apprendre() -> void:
	_connue = true
	_region.faire("grande_porte" if genre == "grande" else "porte_" + cle)


# --- le scan ------------------------------------------------------------------------
func centre() -> Vector3:
	return global_position + Vector3(0, m.disque, 0)


func fiche() -> Array:
	if dort or _region == null:
		return []
	match genre:
		"pirate":
			if connue():
				return ["porte_forcee", "Porte forcée", "Sans son boîtier, elle s'ouvre à n'importe qui. Les pirates appellent ça une porte ouverte."]
			return ["porte_pirate", "Porte rafistolée", "Des tôles de la Main Noire sur une porte oumée. Le boîtier, à côté, tient par la peinture : les pinces l'arrachent, un tir chargé aussi."]
		"grande":
			return ["grande_porte", "La grande porte", "Douze mètres d'or et de pierre. Elle s'est ouverte une fois en mille ans. Depuis, elle ne s'en lasse pas." if connue() else "Douze mètres d'or et de pierre. Elle ne se commande que de l'intérieur."]
	if not alimentee():
		return ["porte_eteinte", "Porte oumée, éteinte", refus]
	return ["porte_oumee", "Porte oumée", "Deux vantaux qui glissent dans le mur. Le disque retient les visages : il suffit de se présenter une fois."]


func scannee() -> void:
	if genre != "oume" or connue() or not alimentee():
		return
	_apprendre()
	_tour = 0.0
	Sons.jouer_ici("energie", centre(), -4.0, 1.2)
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN_OUT).tween_property(self, "_tour", TAU, 1.1)
	_repos = 0.9


# --- la forcer ----------------------------------------------------------------------
func _visser() -> void:
	_boitier = ObjetLibre.new()
	_boitier.genre = "boitier"
	_boitier.fixe = true
	_boitier.name = "Boitier_" + cle
	_boitier.position = global_position + Vector3(BOITIER.x * cote, BOITIER.y, BOITIER.z * cote)
	_boitier.rotation.y = PI / 2.0 * cote
	_boitier.arrache.connect(_arracher)
	_region.add_child(_boitier)
	_poser_fils()


func _poser_fils() -> void:
	var q := _poser(self, "pirate_fils", Bloc.peint())
	q.position = Vector3((BOITIER.x - 0.12) * cote, BOITIER.y, BOITIER.z * cote)
	q.rotation.y = 0.0 if cote > 0.0 else PI


func _arracher() -> void:
	_boitier = null
	if connue():
		return
	_apprendre()
	var p := global_position + Vector3(BOITIER.x * cote, BOITIER.y, BOITIER.z * cote)
	Etincelles.creer(_region, p, Color("ffd08a"), 34, 7.0, 0.14)
	Sons.jouer_ici("coupure", p, 2.0, 1.1)
	Sons.jouer_ici("chaine", global_position, 0.0, 0.8)
	_region.hud.dire("Le boîtier vient avec trois fils et un bout de mur. La porte abandonne.", 4.0)
	_repos = 0.7


# --- la vie de la porte -------------------------------------------------------------
## De quel côté est ce point : positif dans cette zone, négatif de l'autre côté.
func profondeur(p: Vector3) -> float:
	return (p.x - global_position.x) * cote


func _distance(p: Vector3) -> float:
	var d := p - global_position
	if d.y < -4.0 or d.y > m.haut + 2.0:
		return 99.0
	return Vector2(d.x, maxf(0.0, absf(d.z) - m.demi)).length()


## Personne dans l'embrasure ? Sinon elle ne se referme pas.
func _libre() -> bool:
	var d := _region.joueur.global_position - global_position
	if absf(d.x) < m.cadre + 0.75 and absf(d.z) < m.demi + 0.5 and d.y > -1.5 and d.y < m.haut + 0.5:
		return false
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = BoxShape3D.new()
	q.shape.size = Vector3(m.ep * 2.0 + 0.5, m.haut - 0.4, m.demi * 2.0)
	q.transform.origin = global_position + Vector3(0, m.haut * 0.5 + 0.2, 0)
	q.collision_mask = 2 | 4 | ObjetLibre.COUCHE
	for r in get_world_3d().direct_space_state.intersect_shape(q, 4):
		if r.collider is ObjetLibre and not r.collider.freeze:
			# une caisse oubliée dans l'embrasure : la porte la pousse dehors
			r.collider.sleeping = false
			r.collider.linear_velocity = Vector3(4.0 if r.collider.global_position.x > global_position.x else -4.0, 1.2, 0)
			return false
		if r.collider is CharacterBody3D:
			return false
	return true


func _physics_process(dt: float) -> void:
	if dort or _region == null or _region.joueur == null or not _region.joueur.is_inside_tree():
		return
	_t += dt
	_dit -= dt
	_repos -= dt
	var j := _region.joueur
	var d := _distance(j.global_position)
	var ok := connue() and alimentee()
	if genre == "pirate" and not ok and _boitier == null and _connue == false:
		_visser()
	if _region.en_route:
		return
	var v := Voisinage.de(self)
	if d < 24.0 and (d < 8.0 or _vient(j) or etat == Etat.FORCE) and (ok or d < 10.0 and alimentee()):
		v.approcher(self)
	match etat:
		Etat.FERMEE:
			if _attend and (d > m.portee * 1.12 or d < m.portee * 0.55 and _vient(j)):
				_attend = false
			if ok and d < m.portee and not _attend and _repos <= 0.0 and j.actif:
				etat = Etat.FORCE
				_force = 0.0
				Sons.jouer_ici("verrou", centre(), -8.0, 0.8 if genre != "pirate" else 1.1)
			elif not ok and d < 5.5 and _dit <= 0.0:
				_dit = 14.0
				_expliquer()
		Etat.FORCE:
			_forcer(dt, d, v)
		Etat.OUVRE:
			k = minf(1.0, k + dt / (float(m.temps) * _lente))
			if k >= 1.0:
				etat = Etat.OUVERTE
				_lente = 1.0
				_repos = 0.6
				Sons.jouer_ici("presse", centre(), -14.0, 1.3)
		Etat.OUVERTE:
			var s := profondeur(j.global_position)
			if _repos <= 0.0 and (d > m.portee * 1.25 or s > m.cadre + 2.4 or _region.passe() and s < -m.cadre - 2.4) and _libre():
				etat = Etat.FERME
				Sons.jouer_ici("grince", centre(), -7.0, 0.8 if genre != "pirate" else 1.3)
		Etat.FERME:
			if not _libre():
				etat = Etat.OUVRE
			else:
				k = maxf(0.0, k - dt / float(m.temps))
				if k <= 0.0:
					etat = Etat.FERMEE
					_attend = d < m.portee * 1.12
					Sons.jouer_ici("presse", centre(), -5.0, 0.9)
					if genre == "grande" and d < 20.0:
						j.secouer(0.12)
					v.refermee(self)
	_placer()


## Elle veut s'ouvrir, mais l'autre côté n'est pas prêt : le mécanisme peine, puis cède.
func _forcer(dt: float, d: float, v: Voisinage) -> void:
	_force += dt
	_region.joueur.patienter()
	if d > m.portee * 1.5:
		etat = Etat.FERMEE
		return
	if fmod(_force, 0.9) < dt and _force > 0.3:
		Sons.jouer_ici("grince", centre(), -12.0, 0.6 + 0.1 * fmod(_force, 3.0))
	if _force > 0.12 and v.pret(vers):
		v.ouvrir(self)
	elif v.perdu(vers):
		# secours : on ne reste jamais coincé devant une porte
		_region.aller(vers, code, entree)


## Soren avance vers elle.
func _vient(j: Joueur) -> bool:
	return j.velocity.x * signf(global_position.x - j.global_position.x) > 1.5


## La porte de l'autre zone prend la suite, exactement là où celle-ci en était.
func prendre(q: Porte) -> void:
	q._veilleuse = self
	k = q.k
	_t = q._t
	_tour = q._tour
	_coeur.albedo_color = q._coeur.albedo_color
	_filets.albedo_color = q._filets.albedo_color
	_lente = q._lente
	_connue = true
	_attend = false
	etat = Etat.OUVRE
	dormir(false)
	_placer()
	Sons.jouer_ici("grince", centre(), -3.0 if genre != "grande" else 3.0, {"oume": 0.75, "pirate": 1.25, "grande": 0.42}[genre])
	Sons.jouer_ici("eboule" if genre != "pirate" else "chaine", centre(), -12.0 if genre != "grande" else -3.0, 0.8)


## La première fois, de l'intérieur du temple : elle prend son temps.
func inaugurer() -> void:
	_connue = true
	_lente = 1.9


func _expliquer() -> void:
	var j := _region.joueur
	if not alimentee():
		j.indice(refus, 4.0)
	elif genre == "oume":
		j.indice("Une porte oumée, et un disque qui te regarde. Scanne-le : elle se souviendra de toi.", 4.5)
	elif genre == "pirate":
		j.indice("Porte rafistolée. Arrache le boîtier avec les pinces, ou fais-le sauter d'un tir chargé.", 4.5)


func _process(dt: float) -> void:
	if dort or _region == null:
		return
	var ok := connue() and alimentee()
	var but := DORE if ok else ROUGE if alimentee() else ETEINT
	var bat := 0.5 + 0.5 * sin(_t * (16.0 if etat == Etat.FORCE else 2.4))
	if etat == Etat.FORCE:
		but = DORE.lerp(ROUGE, bat * 0.5)
	_coeur.albedo_color = _coeur.albedo_color.lerp(but * (0.85 + 0.35 * bat if alimentee() else 1.0), 1.0 - exp(-9.0 * dt))
	_filets.albedo_color = _filets.albedo_color.lerp(but * (0.75 + 0.15 * bat if ok else 0.55), 1.0 - exp(-5.0 * dt))
	if _tour > 0.0 and etat == Etat.FERMEE:
		_placer()
