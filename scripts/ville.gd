class_name Ville
extends Canyon
## Une zone de la Cité muette. La nuit y est arrêtée depuis le Grand départ : les lanternes brûlent encore, la lune ne bouge pas.
## Le décor vient de outils/ville_plan.py (le plan de toute la ville), ville_bati.py (les maisons) et du fichier de la zone.

## Depuis l'écran de départ : le nom d'un repère du groupe Reprises.
static var lieu := ""
## La matière du décor, éclairée par les lanternes : pour ce qui bouge et doit prendre la même lumière.
static var matiere: ShaderMaterial
const HORLOGES := ["horloge_a", "horloge_b", "horloge_c"]
## Au nord de cette ligne, il n'y a plus que le vide du ravin : pas d'eau où tomber.
@export var ravin := true
## Au-dessus de cette hauteur, on voit la ville entière (groupe vue_haute) et plus le dedans (groupe vue_basse).
@export var haut_de_vue := 21.0
var _hauts: Array = []
var _en_haut := false


func _enter_tree() -> void:
	super()
	var v := get_node_or_null("Ville")
	if v:
		for m in v.get_children():
			if m is MeshInstance3D and not m.name.begins_with("eau"):
				matiere = m.material_override
				break


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	if direct:
		joueur.bottes = true
		donner_ancre()
		donner_portail()
		joueur.donner_grappin()
		if lieu != "" and has_node("Reprises/" + lieu):
			var m: Marker3D = $Reprises.get_node(lieu)
			joueur.global_position = m.global_position
			joueur.reprise = m.global_position
			joueur.orienter(float(m.get_meta("lacet", 0.0)))
			joueur.reset_physics_interpolation()
		if nom_zone == "marche" and lieu == "Terrasse" or nom_zone in ["jardins", "conservatoire", "memoire", "cadran", "archives", "grande_porte"]:
			joueur.donner_ricochet()
		if nom_zone == "memoire" or nom_zone == "jardins" and lieu in ["Temple", "Place", "Jardins", "Serre"]:
			langue = true
		if nom_zone == "memoire" and not lieu in ["", "Entree", "Rotonde", "Ouest", "Relique"] or nom_zone == "jardins" and lieu in ["Place", "Jardins", "Serre"]:
			donner_memoire()
		if nom_zone in ["cadran", "archives", "grande_porte"]:
			langue = true
			donner_memoire()
			joueur.a_impulsion = true
		if nom_zone == "cadran" and lieu == "Duel":
			faire("vol")
		if nom_zone == "grande_porte":
			for i in 3:
				_pris_noms.append("CleCoeur%d" % (i + 1))
		if nom_zone == "jardins" and lieu == "Cadran":
			joueur.a_impulsion = true
	lieu = ""
	_battre()
	_hauts = get_tree().get_nodes_in_group("vue_haute")
	_trier_vue(true)


## Ce qu'on ne voit que d'en haut n'est dessiné que quand Soren y est.
func _trier_vue(tout_de_suite := false) -> void:
	if _hauts.is_empty():
		return
	var h := joueur.global_position.y > haut_de_vue
	if h != _en_haut or tout_de_suite:
		_en_haut = h
		for n in _hauts:
			(n as Node3D).visible = h
		for n in get_tree().get_nodes_in_group("vue_basse"):
			(n as Node3D).visible = not h


func _physics_process(dt: float) -> void:
	super(dt)
	_trier_vue()


## Combien d'horloges sonnent de nouveau.
func horloges() -> int:
	var n := 0
	for h in HORLOGES:
		if fait(h):
			n += 1
	return n


## La ville respire un peu plus fort à chaque horloge.
func _battre() -> void:
	if matiere:
		matiere.set_shader_parameter("reveil", horloges() / 3.0)


func reveiller_horloge(cle: String) -> void:
	faire(cle)
	_battre()
	var n := horloges()
	if n < 3:
		hud.dire(["", "Une horloge sur trois. Très loin, du côté du ravin, un verrou a répondu.", "Deux sur trois. Il en manque une."][n], 5.0)
	else:
		hud.dire("Les trois sonnent ensemble. Au bord du ravin, le pont du marché s'est ouvert.", 6.0)


func _fond() -> Array:
	return ["vent", vent]


## Dans le ravin, il n'y a pas d'eau : seulement les canaux.
func niveau(p: Vector3) -> float:
	if ravin and p.z < bord_ravin(p.x):
		return -999.0
	return super(p)


## Le bord sud du ravin (la même courbe que dans outils/ville_plan.py).
static func bord_ravin(x: float) -> float:
	return 146.0 + 26.0 * sin(x / 95.0 + 0.4) + 0.04 * x + 14.0


## Un maillage dessiné par une fonction, pris dans la lumière de la ville.
static func piece(chemin: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = load(chemin)
	m.material_override = matiere
	m.layers = 2
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


## La Mémoire : une bulle de passé s'ouvre autour de Soren, jusqu'au bout de la ville. La couleur du dernier soir est dans shaders/ville.gdshader.
var _bulle := Vector4.ZERO
var _tb: Tween


func epoque(passe: bool, ou: Vector3) -> void:
	if not passe and _bulle.w <= 0.0:
		return
	if passe:
		_bulle = Vector4(ou.x, ou.y, ou.z, 1.0)
	if _tb:
		_tb.kill()
	_tb = create_tween()
	_tb.tween_method(_gonfler, _bulle.w, 190.0 if passe else 0.0, 1.7 if passe else 0.6).set_ease(Tween.EASE_IN if passe else Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)


func _gonfler(r: float) -> void:
	_bulle.w = r
	RenderingServer.global_shader_parameter_set("souvenir", _bulle)
	var e := get_node_or_null("Environnement") as WorldEnvironment
	if e and e.environment.sky:
		e.environment.sky.sky_material.set_shader_parameter("soir", r)


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set("souvenir", Vector4.ZERO)


## La troisième clé : Maar n'attendait que celle-là.
func _pris(o: Objet) -> void:
	super(o)
	if String(o.name) != "CleCoeur3":
		return
	for l in [[6.5, "Maar : « Trois. C'est la bonne. Enfin, c'est la dernière. »", 4.2], [4.8, "Maar : « La Grande Porte est tout en haut de la ville. Ne t'attarde pas, Soren. Il n'y a rien à voir. »", 5.4]]:
		await get_tree().create_timer(l[0]).timeout
		if not is_inside_tree():
			return
		Sons.jouer("scan", -14.0, 0.6)
		hud.dire(l[1], l[2])
