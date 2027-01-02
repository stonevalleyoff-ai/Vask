class_name Canyon
extends Region
## Une zone du canyon des Chutes suspendues : le Défilé de l'ouest, les Terrasses, les Bassins du bas... Le décor vient de outils/<zone>.py.
## Ici : le vent, l'écho du canyon, les mines des pirates qu'on entend de très loin, l'eau où l'on patauge (et son froid), et l'arrivée par une porte.

## Le nom de la zone, comme dans Region.SCENES.
@export var nom_zone := "chutes"
## Niveau de l'eau : plus bas, Soren a les pieds dedans.
@export var niveau_eau := -2.25
## Des bassins plus hauts que niveau_eau, en étages. Pour chacun, cinq nombres : x, z, rayon en x, rayon en z, niveau.
@export var bassins := PackedFloat32Array()
## Si ce n'est pas zéro : un bassin de la liste ne compte que jusqu'à cette profondeur sous son niveau (il y a des salles sèches en dessous).
@export var bassins_fond := 0.0
## Combien de secondes Soren tient sans doublure étanche, de l'eau à la poitrine. 0 : l'eau n'est pas froide.
## Plus c'est profond, plus ça va vite : au fond d'un grand bassin, il tient trois fois moins.
@export var froid := 0.0
## À partir de cette hauteur d'eau au-dessus des pieds, le froid compte.
const FROID_DEPUIS := 1.0
## Le vent, en décibels : plus bas sous terre.
@export var vent := -21.0
## Les mines des pirates : de combien elles sont plus fortes qu'au Défilé, et l'attente la plus longue entre deux.
@export var mines_plus := 0.0
@export var mines_attente := 120.0
var _mine := 0.0
var _gel := 0.0
var _gel_dit := false
var _ici: Marker3D                    # le dernier endroit sûr où Soren s'est tenu (groupe Reprises, s'il y en a un)


func _ready() -> void:
	zone = nom_zone
	# depuis l'écran de départ, ou lancée toute seule : un essai, sans toucher à la partie
	var direct := essai == nom_zone or passage.is_empty() and zone_reprise() != nom_zone
	essai = ""
	if direct:
		sauvegarde = ""
	super()
	Sons.resonner(true)
	_mine = randf_range(20.0, 45.0)
	# une seule nappe pour les bassins et la rivière : ses bords sont sous la berge
	if has_node("Eau"):
		($Eau as MeshInstance3D).material_override.set_shader_parameter("rond", false)
	if direct:
		# dans l'aventure, Soren n'arrive ici qu'avec le Frein
		joueur.a_frein = true
		hud.dire("Accès direct, pour l'essai : %s. Soren a déjà le Frein." % NOMS.get(nom_zone, nom_zone), 4.0)
	for t in find_children("*", "Node3D", true, false):
		if t is Terminal and t.epreuve != "":
			t.active.connect(_terminal.bind(t))


## On arrive par une porte : un repère « Arrivee_<d'où l'on vient> » dit où poser Soren, et vers où il regarde.
func _arriver(entree: String) -> void:
	var m := get_node_or_null("Arrivee_" + entree) as Node3D
	if m == null and entree == "seuil":
		m = get_node_or_null("Arrivee_epreuve") as Node3D
	if m:
		joueur.global_position = m.global_position
		joueur.reprise = joueur.global_position
		joueur.orienter(float(m.get_meta("lacet", 0.0)))
		joueur.reset_physics_interpolation()
	if entree == "epreuve" and ancre and nom_zone != "observatoire":
		Sons.jouer("energie", -3.0, 0.8)
		(func(): hud.dire("L'Ancre est à toi. Elle fige ce qui tombe, et elle vide ton canon.", 6.0)).call_deferred()


func _fond() -> Array:
	return ["vent", vent]


## Un terminal oumé qui fait essayer un pouvoir : on part dans sa salle d'épreuve, et on en revient avec.
func _terminal(t: Terminal) -> void:
	if t.epreuve == "ancre" and ancre:
		hud.dire("L'Ancre est déjà à toi. Le terminal reste tiède, sans plus.", 4.0)
		return
	if en_route:
		return
	en_route = true
	var d := _etat()
	if sauvegarde != "":
		_ecrire(d)
	Epreuve.retour = {"zone": nom_zone, "etat": d, "sauvegarde": sauvegarde, "entree": "epreuve", "energie": joueur.energie_max, "don": t.epreuve}
	Sons.jouer("scan", -4.0, 0.7)
	joueur.secouer(0.3)
	hud.dire("Le sol s'efface. Le reste aussi.", 2.0)
	hud.noir = true
	await get_tree().create_timer(1.0).timeout
	get_tree().change_scene_to_file(Epreuve.scene(t.epreuve))


func _physics_process(dt: float) -> void:
	super(dt)
	if has_node("Reprises"):
		_reprendre()
	# on patauge dans les bassins et la rivière ; là où c'est profond, la tête passe dessous
	var p := joueur.global_position
	joueur.immersion = clampf(niveau(p) - p.y, 0.0, 3.0)
	if froid > 0.0:
		_refroidir(dt)
	_mine -= dt
	if _mine < 0.0 and not fait("boutefeu"):
		# un coup de mine, très loin dans le canyon : sourd, grave, et le lieu le renvoie
		_mine = randf_range(mines_attente * 0.42, mines_attente)
		Sons.jouer("explose", randf_range(-33.0, -27.0) + mines_plus, randf_range(0.5, 0.65))


## Après une chute, on reprend au dernier endroit sûr où Soren s'est tenu, et pas au début de la salle.
func _reprendre() -> void:
	if joueur.au_sol():
		for m: Marker3D in $Reprises.get_children():
			var d := m.global_position - joueur.global_position
			if m != _ici and bool(m.get_meta("envers", false)) == joueur.a_l_envers() and absf(d.y) < 1.8 and Vector2(d.x, d.z).length() < float(m.get_meta("rayon", 5.0)):
				_ici = m
				break
	if _ici:
		joueur.reprise = _ici.global_position
		joueur.reprise_lacet = _ici.get_meta("lacet", 0.0)
		joueur.reprise_envers = _ici.get_meta("envers", false)


## Le niveau de l'eau à cet endroit : celui du bassin où l'on est, sinon celui de la zone.
func niveau(p: Vector3) -> float:
	var n := niveau_eau
	var i := 0
	while i + 4 < bassins.size():
		var dx := (p.x - bassins[i]) / bassins[i + 2]
		var dz := (p.z - bassins[i + 1]) / bassins[i + 3]
		if dx * dx + dz * dz < 1.0 and (bassins_fond <= 0.0 or p.y > bassins[i + 4] - bassins_fond):
			n = maxf(n, bassins[i + 4])
		i += 5
	return n


## L'eau glacée : sans la doublure étanche, Soren ne tient que quelques secondes là où c'est profond, puis il ressort.
func _refroidir(dt: float) -> void:
	if joueur.doublure or joueur.immersion < FROID_DEPUIS:
		_gel = maxf(0.0, _gel - dt * 2.0)
		if _gel <= 0.0:
			_gel_dit = false
		return
	_gel += dt * (1.0 + 1.2 * (joueur.immersion - FROID_DEPUIS))
	if not _gel_dit and _gel > froid * 0.4:
		_gel_dit = true
		hud.dire("L'eau est glacée. Soren n'y tiendra pas longtemps.", 3.0)
	if _gel >= froid:
		_gel = 0.0
		_gel_dit = false
		joueur.energie = maxf(1.0, joueur.energie - 8.0)
		joueur.reapparaitre("Trop froid. Il faudrait une protection pour rester dans cette eau.")


func _exit_tree() -> void:
	Sons.resonner(false)
	super()
