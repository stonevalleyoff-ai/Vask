class_name Cite
extends Canyon
## La cité suspendue : un seul gouffre, quatre étages. L'air change avec la hauteur de Soren, sans aucune porte :
## en haut le soleil et le vent, au milieu la brume blanche, en bas l'ombre froide, et dessous, dans le sanctuaire, presque le silence.

## Pour chaque étage, du plus haut au plus bas : sa hauteur, la couleur et la densité de la brume, la lumière d'ambiance, sa force, le vent (dB).
const ETAGES := [
	[23.0, Color(0.70, 0.84, 0.92), 0.0026, Color(0.58, 0.66, 0.90), 0.56, -17.0],
	[5.0, Color(0.78, 0.87, 0.92), 0.0058, Color(0.58, 0.66, 0.84), 0.54, -25.0],
	[-14.0, Color(0.14, 0.26, 0.34), 0.0120, Color(0.34, 0.48, 0.66), 0.46, -38.0],
	[-32.0, Color(0.07, 0.15, 0.25), 0.0135, Color(0.40, 0.52, 0.78), 0.50, -46.0]]
## Sous cette hauteur, on est dans le sanctuaire : le gouffre au-dessus n'est plus dessiné, et l'inverse.
const PLAFOND := -22.6
## Depuis l'écran de départ : la salle où commencer (son code).
static var lieu := ""
var _dessus := []
var _dessous := []
var _sous := -1
var _bete: Agrippe
var _lampes := {}                    # les lampes du sanctuaire, et leur force
var _noirci := -1.0
var _brouillard: Environment
var _h := 99.0


func _ready() -> void:
	var direct := essai == nom_zone
	_dresser_seuil()
	super()
	_brouillard = ($Environnement as WorldEnvironment).environment
	_bete = $CI15_Sanctuaire/Agrippe
	var combat := direct and lieu == "agrippe"
	if combat:
		donner_ancre()
	if direct:
		joueur.bottes = true
		joueur.orienter(PI / 2.0)
		for s in $Salles.get_children():
			if lieu != "" and s.code == lieu:
				joueur.global_position = s.depart
				joueur.reprise = s.depart
				joueur.orienter(s.lacet)
				joueur.reset_physics_interpolation()
	if combat:
		_sur_l_ile()
	lieu = ""
	_trier.call_deferred()
	joueur.mort.connect(_bete.souffler)
	_bete.vaincue.connect(_agrippe_vaincue)
	if fait("agrippe"):
		_bete.deja_vaincue()
	for l in find_children("Lampe*", "OmniLight3D", false, false):
		if l.position.y < PLAFOND:
			_lampes[l] = l.light_energy
	_ranger_l_ile.call_deferred()


## Le Seuil du sanctuaire, contre la paroi : il répond à celui de l'Observatoire des Dunes (voir GrandSeuil). Il dort tant que Soren n'a pas le Passage.
func _dresser_seuil() -> void:
	var a := deg_to_rad(335.5)
	var d := Vector3(cos(a), 0, -sin(a))
	var s := GrandSeuil.new()
	s.name = "SeuilSanctuaire"
	s.vers = "gare"
	s.code = "ga1"
	s.entree = "cite"
	s.scale = Vector3.ONE * 0.64                     # la voûte est basse : celui-ci est plus petit
	s.position = d * 18.9 + Vector3(0, -34.36, 0)
	s.rotation.y = atan2(-d.x, -d.z)
	add_child(s)
	var m := Marker3D.new()
	m.name = "Arrivee_seuil"
	m.position = d * 17.0 + Vector3(0, -36.5, 0)
	m.set_meta("lacet", atan2(d.x, d.z))
	add_child(m)


## Ce qui n'est que dans le sanctuaire d'un côté, tout le reste de l'autre. Ce qui passe la voûte (la cascade) reste toujours là.
func _trier() -> void:
	for n in find_children("*", "GeometryInstance3D", true, false):
		if joueur.is_ancestor_of(n) or not n.visible:
			continue
		var b: AABB = n.global_transform * n.get_aabb()
		if b.end.y < PLAFOND + 1.0:
			_dessous.append(n)
		elif b.position.y > PLAFOND + 1.6:
			_dessus.append(n)


## L'eau à cet endroit. Au milieu du bassin, dans la margelle, il n'y en a pas : c'est le puits du sanctuaire.
func niveau(p: Vector3) -> float:
	if p.y > -30.0 and Vector2(p.x, p.z).length() < 5.8:
		return niveau_eau
	return super(p)


func _physics_process(dt: float) -> void:
	super(dt)
	var y := joueur.global_position.y
	# du puits, on voit les deux
	var puits := Vector2(joueur.global_position.x, joueur.global_position.z).length() < 6.5 and y > -36.0 and y < -12.0
	var sous := 2 if puits else (1 if y < PLAFOND else 0)
	if sous != _sous and not (_dessus.is_empty() and _dessous.is_empty()):
		_sous = sous
		for n in _dessus:
			if is_instance_valid(n):
				n.visible = sous != 1
		for n in _dessous:
			if is_instance_valid(n):
				n.visible = sous != 0
	# l'Ancre en main, sur l'île : la bête de la voûte se réveille
	if ancre and _bete.etat == Agrippe.Etat.DORT and not fait("agrippe") and joueur.actif and joueur.au_sol() and y < -43.0 and y > -46.5 and Vector2(joueur.global_position.x, joueur.global_position.z).length() < 9.0:
		_sur_l_ile(false)
		_ranger_l_ile()
		_bete.reveiller()
		hud.objectif("L'Agrippe\nFige-la quand elle se laisse tomber")
	_h = y if _h > 90.0 else lerpf(_h, y, 1.0 - exp(-dt * 1.6))
	var i := 0
	while i < ETAGES.size() - 2 and _h < ETAGES[i + 1][0]:
		i += 1
	var a: Array = ETAGES[i]
	var b: Array = ETAGES[i + 1]
	var k := smoothstep(0.0, 1.0, clampf((a[0] - _h) / (a[0] - b[0]), 0.0, 1.0))
	_brouillard.fog_light_color = a[1].lerp(b[1], k)
	_brouillard.fog_density = lerpf(a[2], b[2], k)
	_brouillard.ambient_light_color = a[3].lerp(b[3], k)
	_brouillard.ambient_light_energy = lerpf(a[4], b[4], k)
	Sons.ambiance.volume_db = lerpf(Sons.ambiance.volume_db, lerpf(a[5], b[5], k), 1.0 - exp(-dt * 1.2))
	_assombrir(_bete.sombre)


## Le point de reprise passe sur l'île, le temps du combat.
func _sur_l_ile(aller := true) -> void:
	var m: Marker3D = $Arrivee_epreuve
	joueur.reprise = m.global_position
	joueur.reprise_lacet = m.get_meta("lacet", 0.0)
	if aller:
		joueur.global_position = joueur.reprise
		joueur.orienter(joueur.reprise_lacet)
		joueur.reset_physics_interpolation()


## Le terminal s'efface pendant le combat. La toile rose et le puits ne s'ouvrent qu'après.
func _ranger_l_ile() -> void:
	var battue := fait("agrippe")
	_paraitre($CI15_Sanctuaire/TerminalAncre, battue or not ancre)
	_paraitre($CI5_ToilesRoses/RosePuits, battue)
	# les pierres du puits gêneraient la vue, et l'Ancre les viserait à la place de la bête
	for n in ["Pierre1", "Pierre2"]:
		var b: BlocChute = $CI15_Sanctuaire.get_node(n)
		_paraitre(b, battue or not ancre)
		if battue or not ancre:
			b.add_to_group("ancrables")
		else:
			b.remove_from_group("ancrables")
	for n in $CI15_Sanctuaire.get_children():
		if n.get("texte") is String and n.texte.begins_with("Une pierre figée"):
			_paraitre(n, battue)
	if battue and has_node("CI16_Puits/Trappe"):
		$CI16_Puits/Trappe.queue_free()


func _paraitre(n: Node3D, oui: bool) -> void:
	n.process_mode = Node.PROCESS_MODE_INHERIT if oui else Node.PROCESS_MODE_DISABLED
	for c in [n] + n.find_children("*", "CollisionObject3D", true, false):
		if c is CollisionObject3D:
			if not c.has_meta("couche"):
				c.set_meta("couche", c.collision_layer)
			c.collision_layer = c.get_meta("couche") if oui else 0
	for d in ([n] if n is GeometryInstance3D else []) + n.find_children("*", "VisualInstance3D", true, false):
		if oui:
			d.layers = d.get_meta("calque", d.layers)
		else:
			if d.layers != 0:
				d.set_meta("calque", d.layers)
			d.layers = 0


func _agrippe_vaincue(p: Vector3) -> void:
	faire("agrippe")
	Sons.jouer("porte", -4.0, 0.7)
	_ranger_l_ile()
	var o: Objet = OBJET.instantiate()
	o.name = "ReserveAgrippe"
	o.genre = Objet.Genre.RESERVE
	o.texte = "Réserve d'énergie du sanctuaire : 20 points de plus, pour toujours."
	o.position = Vector3(p.x, -44.5, p.z).normalized() * Vector3(1, 0, 1) * 3.4 + Vector3(0, -44.5, 0)
	o.pris.connect(_pris)
	$Objets.add_child(o)
	hud.objectif("Elle s'est rendormie. Le puits est ouvert\nFige une pierre, puis saute sur la toile rose")


## En fin de combat, l'Agrippe éteint la salle : la pierre, les lampes et l'air s'assombrissent ensemble.
func _assombrir(k: float) -> void:
	_brouillard.ambient_light_energy *= 1.0 - 0.72 * k
	_brouillard.fog_light_color = _brouillard.fog_light_color.lerp(Color(0.01, 0.02, 0.05), 0.8 * k)
	if absf(k - _noirci) < 0.004:
		return
	_noirci = k
	for l in _lampes:
		l.light_energy = _lampes[l] * (1.0 - k)
	var m: ShaderMaterial = $Roche_7/Dessin.material_override
	for n in ["ombre_froide", "ombre_chaude"]:
		if not m.has_meta(n):
			m.set_meta(n, m.get_shader_parameter(n))
		m.set_shader_parameter(n, m.get_meta(n) * (1.0 - 0.78 * k))
	var g := find_child("grand_lampes_7", true, false) as GeometryInstance3D
	if g:
		g.visible = k < 0.5
