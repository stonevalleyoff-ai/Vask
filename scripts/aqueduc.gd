class_name Aqueduc
extends Region
## L'aqueduc oumé, entre les grottes et la dune du temple. Il est à sec tant que la pompe des pirates tourne.
## Ensuite, le partiteur envoie l'eau vers la citerne, la roue ou le puits (eau_vers : 0, 1, 2).

## Les salles voisines, si l'on ne sait pas mieux. Ce qu'on dessine vraiment vient de Vues (outils/vues.py).
const VISIBLES := {
	"q1": ["q1", "q2"], "q2": ["q2", "q1", "q3", "q8"], "q3": ["q3", "q2", "q4"], "q4": ["q4", "q3", "q6"], "q5": ["q5", "q6", "q10"],
	"q6": ["q6", "q4", "q5", "q7", "q9"], "q7": ["q7", "q6", "q8"], "q8": ["q8", "q7", "q2"], "q9": ["q9", "q6"], "q10": ["q10", "q5"],
}
const AIRS := {
	"q1": [Color(0.17, 0.17, 0.14), 0.010, Color(0.86, 0.76, 0.60)], "q2": [Color(0.14, 0.23, 0.24), 0.0085, Color(0.80, 0.82, 0.74)],
	"q3": [Color(0.17, 0.19, 0.17), 0.011, Color(0.84, 0.80, 0.68)], "q4": [Color(0.09, 0.16, 0.17), 0.013, Color(0.66, 0.74, 0.70)],
	"q5": [Color(0.07, 0.20, 0.20), 0.0105, Color(0.66, 0.86, 0.80)], "q6": [Color(0.15, 0.20, 0.19), 0.010, Color(0.82, 0.80, 0.68)],
	"q7": [Color(0.15, 0.19, 0.18), 0.011, Color(0.82, 0.80, 0.68)], "q8": [Color(0.12, 0.19, 0.18), 0.011, Color(0.76, 0.82, 0.72)],
	"q9": [Color(0.15, 0.22, 0.23), 0.009, Color(0.78, 0.84, 0.80)], "q10": [Color(0.16, 0.15, 0.12), 0.012, Color(0.86, 0.76, 0.60)],
}
const PIECES := {"r1": "q1", "r2": "q2", "r3": "q7", "r4": "q5", "r5": "q9", "r6": "q3", "r7": "q5"}
const NOYADE := [Color(0.02, 0.17, 0.19), 0.055]
## Longueur de chaque ruban d'eau, en mètres : l'eau y avance, puis s'en retire.
const FLOTS := ["station", "canal", "haut", "pont", "partiteur", "citerne", "roue", "puits"]
const SORTIES := ["citerne", "roue", "puits"]
var _air := ""
var _env: Environment
var _roche: ShaderMaterial
var _pierre: ShaderMaterial
var _flore: ShaderMaterial
var _flots := {}
var _biefs: Array = []
var _sous := false
var _lampe: Lampe
## Force de la lampe de Soren : douce sous les puits de jour, pleine dans les galeries.
const LAMPE := {"q2": 0.8, "q3": 0.75, "q5": 0.85, "q8": 0.85}
var _grave: AudioEffectLowPassFilter
static var _mats: Array[ShaderMaterial] = []


func _ready() -> void:
	zone = "aqueduc"
	_vues = Vues.charger("aqueduc")
	_mats = _mats.filter(func(m): return false)
	_env = $Environnement.environment
	_roche = $Vues/q1/Roche/Dessin.material_override
	_pierre = $Vues/q1/Pierre/Dessin.material_override
	for n in $Vues.find_children("*", "MultiMeshInstance3D", true, false):
		_flore = n.material_override
		break
	for f in FLOTS:
		var m: MeshInstance3D = $Vues.find_child("Flot_" + f, true, false)
		var b := m.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV] as PackedVector2Array
		_flots[f] = {"mat": m.material_override, "long": b[b.size() - 1].x + 3.0, "front": 0.0, "v": 0.0, "fin": -10.0, "vf": 0.0}
	Sons.ambiance.stream = Sons.boucle("grotte")
	Sons.ambiance.volume_db = -13.0
	Sons.ambiance.play()
	var direct := essai
	if direct in ["aqueduc", "citerne"]:
		essai = ""
		passage = {"etat": {"bottes": true, "eclats_arme": true, "aimant": 13.0, "tympane": true, "montecharge": true, "eau": direct == "citerne"}, "sauvegarde": "", "entree": "porte" if direct == "aqueduc" else "partiteur", "energie": 100.0}
	super()
	if direct != "":
		hud.dire("Accès direct, pour l'essai : Soren a déjà les Semelles de verre et le Tir en éclats.", 4.0)
	for b in find_children("*", "Bief", true, false):
		_biefs.append(b)
	if eau:
		for f in ["station", "canal", "haut", "pont", "partiteur", SORTIES[eau_vers]]:
			_flots[f].front = _flots[f].long
	_pierre.set_shader_parameter("energie", 1.0 if eau else 0.0)
	_niveaux(true)
	if fait("seuil"):
		(func():
			$Q10_Seuil/Porte.ouvrir()
			$Q10_Seuil/Fente.ouvrir()).call_deferred()
	_lampe = Lampe.creer(self, [_roche, _pierre])
	_air = ""
	_voir(piece(joueur.global_position), true)


## Matière des pièces qui bougent : leur lumière est celle du lieu, donnée une fois pour toutes.
static func matiere(lumiere: Vector3) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/flore.gdshader")
	m.set_shader_parameter("seme", false)
	m.set_shader_parameter("souffle", 0.0)
	m.set_shader_parameter("lumiere", lumiere)
	_mats.append(m)
	return m


static func forme(nom: String) -> Mesh:
	return load("res://scenes/region/aqueduc/%s.res" % nom)


# --- l'eau ------------------------------------------------------------------------------------
## L'eau avance dans un ruban, à v mètres par seconde.
func couler(f: String, v := 14.0) -> void:
	var q: Dictionary = _flots[f]
	if q.vf > 0.0:
		q.front = 0.0
	q.fin = -10.0
	q.vf = 0.0
	q.v = v


func tarir(f: String, v := 16.0) -> void:
	if _flots[f].front > 0.0:
		_flots[f].vf = v


## Pendant la fuite : l'eau est exactement là.
func pousser_front(f: String, x: float) -> void:
	_flots[f].front = maxf(_flots[f].front, x)


## Le partiteur a tourné.
func envoyer(i: int) -> void:
	if i == eau_vers:
		return
	tarir(SORTIES[eau_vers])
	eau_vers = i
	couler(SORTIES[i])
	_niveaux()
	hud.dire(["L'eau part vers la citerne. Elle monte.", "L'eau part vers la grande roue. La citerne se vide.", "L'eau part vers le puits sec. La citerne se vide."][i], 4.0)
	_sauver()


func _niveaux(tout_de_suite := false) -> void:
	var h: float = $Q5_Citerne/Bief.haut if eau and eau_vers == 0 else $Q5_Citerne/Bief.bas if eau else -99.0
	$Q5_Citerne/Bief.viser(h, tout_de_suite)
	$Q3_Station/Bief.viser($Q3_Station/Bief.haut if eau else -99.0, tout_de_suite)
	$Q3_Station/Reservoir.viser($Q3_Station/Reservoir.bas if eau else $Q3_Station/Reservoir.haut, tout_de_suite)


## L'eau est revenue : fin de la fuite devant la vague.
func eau_revenue() -> void:
	eau = true
	eau_vers = 0
	for f in ["station", "canal", "haut", "pont", "partiteur", "citerne"]:
		couler(f, 18.0)
	_niveaux()
	create_tween().tween_method(func(v: float): _pierre.set_shader_parameter("energie", v), 0.0, 1.0, 4.0)
	hud.dire("L'eau est revenue dans l'aqueduc. Les filets dorés s'allument.", 5.0)
	hud.objectif("La citerne se remplit\nRemonte vers le partiteur, par l'escalier")
	_sauver()


func _physics_process(dt: float) -> void:
	super(dt)
	if en_route:
		return
	for f in _flots:
		var q: Dictionary = _flots[f]
		if q.v > 0.0:
			q.front = minf(q.long, q.front + q.v * dt)
			q.v = 0.0 if q.front >= q.long else q.v
		if q.vf > 0.0:
			q.fin += q.vf * dt
			if q.fin >= q.long + 2.0:
				q.front = 0.0
				q.fin = -10.0
				q.vf = 0.0
		q.mat.set_shader_parameter("front", q.front)
		q.mat.set_shader_parameter("fin", q.fin)
	var p := joueur.global_position
	var h := 0.0
	for b: Bief in _biefs:
		h = maxf(h, b.hauteur(p))
	if _seuil == 0 and eau and p.x < -109.5 and p.x > -117.0 and salle and salle.code == "q10" and not fait("seuil"):
		_ouvrir_seuil()
	var avant := joueur.immersion
	joueur.immersion = h
	if h > 0.15 or eau and salle and salle.code in ["q4", "q6"] and joueur.au_sol() and _dans_un_flot(p):
		joueur.puiser()
	if (avant <= 0.3) != (h <= 0.3) and absf(joueur.velocity.y) > 4.0:
		Sons.jouer("plouf", -3.0 if h > 0.3 else -12.0, 0.9)
		Etincelles.creer(self, Vector3(p.x, p.y + h, p.z), Color("bfeee6"), 26, 6.0, 0.13)


var _seuil := 0


## La porte scellée du temple s'ouvre toute seule. Il y a du monde derrière.
func _ouvrir_seuil() -> void:
	_seuil = 1
	for l in [["(derrière la porte) « Il arrive. »", 1.5], ["« Chut. — Je chuchote. — Tu chuchotes fort. »", 2.6], ["« Bon. On ouvre, et on fait comme si de rien n'était. »", 2.8]]:
		Sons.jouer("radio2", -16.0, 0.8)
		hud.dire(l[0], l[1])
		await get_tree().create_timer(l[1]).timeout
		if not is_inside_tree():
			return
	var b: Bloc = $Q10_Seuil/Porte
	$Q10_Seuil/Fente.ouvrir()
	Sons.jouer_ici("grince", b.global_position, 0.0, 0.5)
	Sons.jouer_ici("eboule", b.global_position, -8.0, 0.7)
	var t := create_tween()
	t.tween_property(b, "position:y", b.position.y - 7.3, 2.6).set_trans(Tween.TRANS_SINE)
	t.tween_callback(func():
		b.ouvrir()
		b.position.y += 7.3)
	faire("seuil")
	hud.dire("La porte s'ouvre toute seule. C'est rarement bon signe.", 4.0)
	hud.objectif("Entre dans le temple")


func _dans_un_flot(p: Vector3) -> bool:
	return salle.code == "q4" or Vector2(p.x + 60.0, p.z + 62.0).length() < 3.5


# --- ce qu'on voit ------------------------------------------------------------------------------
func piece(p: Vector3) -> String:
	var mieux := "q1"
	var dmin := INF
	for s in _salles:
		var d := ((p - s.global_position).abs() - s.taille / 2.0)
		var m := maxf(d.x, maxf(d.y, d.z)) - (2.0 if s.secret else 0.0)
		if m < dmin:
			dmin = m
			mieux = PIECES.get(s.code, s.code)
	return mieux


func _montrees_changees() -> void:
	for g in get_tree().get_nodes_in_group("habitants_aqueduc"):
		g.process_mode = Node.PROCESS_MODE_INHERIT if voit("q5") else Node.PROCESS_MODE_DISABLED
		g.visible = voit("q5")


func _voir(code: String, tout_de_suite := false) -> void:
	if code == _air:
		return
	_air = code
	if _lampe:
		_lampe.clarte = LAMPE.get(code, 1.0)
	_montrer(VISIBLES[code])
	if not _sous:
		_brume(AIRS[code], 0.01 if tout_de_suite else 1.6)


var _fondu: Tween


func _brume(a: Array, d: float) -> void:
	if _fondu:
		_fondu.kill()
	_fondu = create_tween().set_parallel()
	_fondu.tween_property(_env, "fog_light_color", a[0], d)
	_fondu.tween_property(_env, "background_color", (a[0] as Color).darkened(0.35), d)
	_fondu.tween_property(_env, "fog_density", a[1], d)
	if a.size() > 2:
		_fondu.tween_property(_env, "ambient_light_color", a[2], d)


## La tête sous l'eau : tout devient vert, sourd et proche.
func _plonger(oui: bool) -> void:
	_sous = oui
	_brume(NOYADE if oui else AIRS[_air], 0.12)
	var bus := AudioServer.get_bus_index(&"Effets")
	if oui and _grave == null:
		_grave = AudioEffectLowPassFilter.new()
		_grave.cutoff_hz = 620.0
		AudioServer.add_bus_effect(bus, _grave)
	elif not oui and _grave:
		for i in range(AudioServer.get_bus_effect_count(bus) - 1, -1, -1):
			if AudioServer.get_bus_effect(bus, i) == _grave:
				AudioServer.remove_bus_effect(bus, i)
		_grave = null


func _exit_tree() -> void:
	_plonger(false)
	Sons.ambiance.stream = Sons.boucle("ambiance")
	Sons.ambiance.volume_db = -19.0
	Sons.ambiance.play()


func _entrer(s: Salle) -> void:
	super(s)
	_voir(PIECES.get(s.code, s.code))


func _reveiller(code: String) -> void:
	# la station n'a plus de pompe à garder
	if code == "q3" and eau:
		return
	super(code)


func _objectif() -> void:
	super()
	if salle and salle.code == "q3" and eau:
		hud.objectif("La station est noyée" + _compte(), 0.0 if _salle_neuve else 4.0)


func _arriver(entree: String) -> void:
	var ou := {"porte": "q1", "partiteur": "q6", "puits": "q9", "temple": "q10"}
	if entree == "temple":
		joueur.global_position = Vector3(-113.6, -72.6, -104)
		joueur.orienter(-PI / 2.0)
		joueur.reset_physics_interpolation()
		return
	for s in _salles:
		if s.code == ou.get(entree, ""):
			joueur.global_position = s.depart
			joueur.orienter(s.lacet)
			joueur.reset_physics_interpolation()
	if entree == "puits":
		(func():
			$Q9_Puits/Flotteur.depuis_le_haut()
			joueur.global_position = $Q9_Puits/Flotteur.global_position + Vector3(0, 0.4, 0)
			joueur.reset_physics_interpolation()).call_deferred()


func _process(_dt: float) -> void:
	var c := joueur.camera.global_position
	var noye := false
	for b: Bief in _biefs:
		noye = noye or b.hauteur(c) > 0.0
	if noye != _sous:
		_plonger(noye)
	for m: ShaderMaterial in [_roche, _pierre]:
		m.set_shader_parameter("lueur", Effets.lueur)
		m.set_shader_parameter("lueur_teinte", Effets.lueur_teinte)
	for m: ShaderMaterial in [_flore] + _mats:
		m.set_shader_parameter("joueur", joueur.global_position)
		m.set_shader_parameter("lueur", Effets.lueur)
		m.set_shader_parameter("lueur_teinte", Effets.lueur_teinte)
