class_name Grottes
extends Region
## Les grottes sous le verre : zone à part, presque sans combat. On y tombe par le forage, on en sort par le monte-charge.

## Les salles voisines, si l'on ne sait pas mieux. Ce qu'on dessine vraiment vient de Vues (outils/vues.py).
const VISIBLES := {
	"g1": ["g1", "g2", "g3"], "g2": ["g2", "g1", "g3", "g4"], "g3": ["g3", "g1", "g2"], "g4": ["g4", "g2", "g5", "g6"], "g5": ["g5", "g4"],
	"g6": ["g6", "g4", "g7", "g8", "g11"], "g7": ["g7", "g6"], "g8": ["g8", "g6"], "g9": ["g9", "g11", "g10"], "g10": ["g10", "g9"], "g11": ["g11", "g9"],
}
## Couleur du brouillard, sa densité, et la lumière ambiante des objets.
const AIRS := {
	"g1": [Color(0.16, 0.20, 0.13), 0.010, Color(0.66, 0.74, 0.52)], "g2": [Color(0.07, 0.24, 0.20), 0.0085, Color(0.50, 0.78, 0.66)],
	"g3": [Color(0.13, 0.10, 0.08), 0.018, Color(0.72, 0.60, 0.46)], "g4": [Color(0.09, 0.11, 0.17), 0.013, Color(0.62, 0.60, 0.66)],
	"g5": [Color(0.24, 0.17, 0.10), 0.018, Color(0.84, 0.68, 0.48)], "g6": [Color(0.10, 0.17, 0.19), 0.0085, Color(0.52, 0.66, 0.66)],
	"g7": [Color(0.10, 0.13, 0.17), 0.014, Color(0.58, 0.64, 0.72)], "g8": [Color(0.20, 0.14, 0.09), 0.018, Color(0.80, 0.66, 0.48)],
	"g9": [Color(0.12, 0.08, 0.20), 0.013, Color(0.62, 0.54, 0.84)], "g10": [Color(0.13, 0.10, 0.09), 0.014, Color(0.80, 0.68, 0.50)],
	"g11": [Color(0.08, 0.13, 0.21), 0.012, Color(0.78, 0.80, 0.94)],
}
## Essai de solitude, côté image. Le monde tire vers le froid, le noir gagne entre deux lumières, le lointain se fond
## dans une brume bleue, presque plus rien ne bouge. Ce qui est chaud, c'est Soren : sa lampe, son canon, les filons d'or.
const BRUME := Color(0.08, 0.14, 0.27)
const FROID := Color(0.50, 0.60, 0.86)
const CLARTE := 0.42               # lumière ambiante des objets ; 0,62 avant l'essai
var _flore: ShaderMaterial
var _roches: Array[ShaderMaterial] = []
var _sombre := 0.0
var _tombe := false
## Force de la lampe de Soren : douce sous le verre, pleine dans les galeries.
const LAMPE := {"g1": 0.75, "g2": 0.7, "g6": 0.75, "g7": 0.85, "g9": 0.85}


func _ready() -> void:
	zone = "grottes"
	_vues = Vues.charger("grottes")
	for n in $Vues.find_children("*", "MultiMeshInstance3D", true, false):
		_flore = n.material_override
		break
	for v in $Vues.get_children():
		if not v.get_node("Roche/Dessin").material_override in _roches:
			_roches.append(v.get_node("Roche/Dessin").material_override)
	var direct := essai in ["grottes", "tympane"]
	var devant := essai == "tympane"
	if direct:
		essai = ""
		passage = {"etat": {"bottes": true, "eclats_arme": true, "aimant": 13.0}, "sauvegarde": "", "entree": "antre" if devant else "chute", "energie": 100.0}
	super()
	if direct:
		hud.dire("Accès direct, pour l'essai : Soren a déjà les Semelles de verre et le Tir en éclats.", 4.0)
	_regler("energie", 1.0 if montecharge else 0.0)
	_lampe = Lampe.creer(self, _roches)
	_esseuler()
	if _tombe:
		_lampe.couper()
	_air = ""
	_voir(piece(joueur.global_position), true)


## Morceau de décor où se trouve un point : la salle, ou celle dont dépend le recoin.
func piece(p: Vector3) -> String:
	var mieux := "g1"
	var dmin := INF
	for s in _salles:
		var k: String = PIECES.get(s.code, s.code)
		var d := ((p - s.global_position).abs() - s.taille / 2.0)
		var m := maxf(d.x, maxf(d.y, d.z)) - (2.0 if s.secret else 0.0)
		if m < dmin:
			dmin = m
			mieux = k
	return mieux


## Recoins : la salle dont ils font partie, pour l'affichage.
const PIECES := {"h1": "g1", "h2": "g2", "h3": "g2", "h4": "g4", "h5": "g5", "h6": "g6", "h7": "g7", "h8": "g8", "h9": "g9", "h10": "g10", "h11": "g6"}


func _voir(code: String, tout_de_suite := false) -> void:
	if code == _air:
		return
	_air = code
	_montrer(VISIBLES[code])
	if _lampe:
		_lampe.clarte = LAMPE.get(code, 1.0)
	_respirer(_air_de(code), 0.01 if tout_de_suite else 1.6)


## La harde ne marche que si on peut la voir.
func _montrees_changees() -> void:
	$G6_Caverne/Harde.process_mode = Node.PROCESS_MODE_INHERIT if voit("g6") else Node.PROCESS_MODE_DISABLED


func discret() -> bool:
	return true


## L'air d'une salle, vu par l'essai : la brume est plus bleue et plus épaisse, la lumière des objets plus froide.
func _air_de(code: String) -> Array:
	var a: Array = AIRS[code]
	return [(a[0] as Color).lerp(BRUME, 0.7), a[1] * 2.3, (a[2] as Color).lerp(FROID, 0.55)]


func _esseuler() -> void:
	_env.ambient_light_energy = CLARTE
	_sien.ambient_light_energy = CLARTE
	for r in _roches:
		# les matières sont partagées d'une visite à l'autre : on repart toujours de la valeur d'origine
		if not r.has_meta("penombre"):
			var v: Variant = r.get_shader_parameter("penombre")
			r.set_meta("penombre", 1.0 if v == null else float(v))
		r.set_shader_parameter("penombre", float(r.get_meta("penombre")) * 0.55)
		r.set_shader_parameter("seul", 1.0)
		r.set_shader_parameter("jour_vers", $JourVerre.global_basis.z)
	_flore.set_shader_parameter("seul", 1.0)
	_flore.set_shader_parameter("souffle", 0.3)
	Halte.poser(self, _flore)


func _fond() -> Array:
	return ["sol_fond", -18.0]


func _entrer(s: Salle) -> void:
	super(s)
	_voir(PIECES.get(s.code, s.code))


func _arriver(entree: String) -> void:
	if entree == "antre":
		for s in _salles:
			if s.code == "g11":
				joueur.global_position = s.depart
				joueur.orienter(s.lacet)
				joueur.reset_physics_interpolation()
	elif entree == "aqueduc":
		joueur.global_position = Vector3(1.2, -64.6, 5)
		joueur.orienter(-PI / 2.0)
		joueur.reset_physics_interpolation()
	elif entree == "chute":
		_tombe = true
		joueur.global_position = Vector3(322.5, -19, -158.5)
		joueur.velocity = Vector3(0, -16, 0)
		joueur.orienter(0.6, -0.9)
		joueur.reset_physics_interpolation()
		_atterrir()
	elif entree == "monte-charge":
		var m: MonteCharge = $G10_MonteCharge/MonteCharge
		(func():
			m.depuis_le_haut()
			joueur.global_position = m.global_position + Vector3(0, 0.45, 0)
			joueur.orienter(0.0)
			joueur.reset_physics_interpolation()).call_deferred()


## Fin de la chute : un nuage de sable, et le silence.
func _atterrir() -> void:
	var t := 0.0
	while is_inside_tree() and not joueur.au_sol() and t < 5.0:
		t += get_process_delta_time()
		await get_tree().process_frame
	if not is_inside_tree():
		return
	joueur.secouer(0.9)
	Sons.jouer("atterrir", 2.0, 0.6)
	Sons.jouer("eboule", -8.0, 0.8)
	_lampe.reveiller(joueur.global_position, 1.3)
	_lampe.rallumer()
	joueur.indice("La lampe du casque s'allume. Le bouton Lampe la coupe, si tu préfères le noir.", 5.0)
	for i in 4:
		Etincelles.creer(self, joueur.global_position + Vector3(randf_range(-1.5, 1.5), 0.2, randf_range(-1.5, 1.5)), Color("d9b27c"), 34, 6.0, 0.2)


## La lumière de l'antre s'éteint (1) ou revient (0).
func assombrir(k: float) -> void:
	if k == _sombre:
		return
	if _sombre == 0.0 and k > 0.0:
		# son cri souffle aussi la lampe de Soren ; elle repart en hoquetant
		_lampe.hoqueter(3.4)
	_sombre = k
	_env.ambient_light_energy = lerpf(CLARTE, 0.10, k)
	_sien.ambient_light_energy = _env.ambient_light_energy
	_env.fog_light_color = (_air_de(_air)[0] as Color).darkened(0.9 * k)
	_env.background_color = (_air_de(_air)[0] as Color).darkened(0.35 + 0.6 * k)
	$JourVerre.light_energy = lerpf(0.75, 0.03, k)
	_regler("sombre", k)
	_flore.set_shader_parameter("sombre", k)


## La Tympane est morte : le passage s'ouvre, et le scan audio est à prendre.
func tympane_vaincue(p: Vector3) -> void:
	tympane_battue = true
	var o: Objet = OBJET.instantiate()
	o.name = "ScanAudio"
	o.genre = Objet.Genre.AUDIO
	o.texte = "Scan audio : la visière entend enfin la langue des Oumé. Passe en scan, et vise ce qui chante."
	o.position = p
	o.poser = true
	o.pris.connect(_pris)
	$Objets.add_child(o)
	hud.objectif("La Tympane est tombée\nRécupère ce qu'elle avait avalé")
	_sauver()


## Les veines dorées s'allument, de la grotte aux cristaux jusqu'au monte-charge.
func reparer_montecharge() -> void:
	super()
	Sons.jouer("eboule", -10.0, 0.5)
	Sons.jouer("energie", -2.0, 0.6)
	joueur.secouer(0.4)
	create_tween().tween_method(func(v: float): _regler("energie", v), 0.0, 1.0, 3.0)
	hud.dire("Les veines de la roche s'allument. Au sud, une machine oumée se réveille.", 6.0)
	hud.objectif("Le monte-charge fonctionne\nSuis les veines dorées, vers le sud")


## Toutes les matières de roche reçoivent les mêmes réglages.
func _regler(nom: String, v: Variant) -> void:
	for r in _roches:
		r.set_shader_parameter(nom, v)


func _process(_dt: float) -> void:
	var p := joueur.global_position
	_regler("lueur", Effets.lueur)
	_regler("pieds", Vector4(p.x, p.y, p.z, joueur.camera.global_basis.get_euler().y))
	_regler("lueur_teinte", Effets.lueur_teinte)
	for m: ShaderMaterial in [_flore] + Parasol._mats.values():
		m.set_shader_parameter("joueur", p)
		m.set_shader_parameter("lueur", Effets.lueur)
		m.set_shader_parameter("lueur_teinte", Effets.lueur_teinte)
