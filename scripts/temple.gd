class_name Temple
extends Region
## Le temple oumé : du cellier, où débouche l'aqueduc, jusqu'à la grande porte des dunes.
## L'embuscade des pirates, le sanctuaire du Frein, les presses, le gardien, le grand hall, les fresques et le double de verre.

## Les salles voisines, si l'on ne sait pas mieux. Ce qu'on dessine vraiment vient de Vues (outils/vues.py).
const VISIBLES := {
	"t5": ["t5", "t4"], "t4": ["t4", "t5", "t0"], "t0": ["t0", "t4", "t3"], "t3": ["t3", "t0", "t11", "t12"], "t11": ["t11", "t3"],
	"t12": ["t12", "t3", "t1"], "t1": ["t1", "t12", "t6"], "t6": ["t6", "t1", "t7"], "t7": ["t7", "t6"],
}
## Brume, sa densité, et la lumière ambiante de chaque salle.
const AIRS := {
	"t5": [Color(0.13, 0.11, 0.10), 0.014, Color(0.80, 0.70, 0.60)], "t4": [Color(0.14, 0.16, 0.19), 0.010, Color(0.84, 0.82, 0.76)],
	"t0": [Color(0.10, 0.15, 0.19), 0.012, Color(0.70, 0.78, 0.80)], "t3": [Color(0.17, 0.12, 0.11), 0.011, Color(0.86, 0.74, 0.62)],
	"t11": [Color(0.13, 0.15, 0.19), 0.010, Color(0.82, 0.84, 0.84)], "t12": [Color(0.14, 0.13, 0.14), 0.011, Color(0.82, 0.76, 0.68)],
	"t1": [Color(0.20, 0.17, 0.15), 0.0065, Color(0.90, 0.82, 0.70)], "t6": [Color(0.12, 0.13, 0.18), 0.009, Color(0.84, 0.80, 0.74)],
	"t7": [Color(0.09, 0.14, 0.19), 0.012, Color(0.72, 0.84, 0.90)],
}
const PIECES := {"v1": "t5", "v2": "t1", "v3": "t3", "v4": "t4"}
const LAMPE := {"t1": 0.55, "t4": 0.55, "t11": 0.6, "t3": 0.75, "t12": 0.6, "t6": 0.5, "t7": 0.6, "t0": 0.7}
var _air := ""
var _env: Environment
var _roche: ShaderMaterial
var _pierre: ShaderMaterial
var _pierre_hall: ShaderMaterial
var _flore: ShaderMaterial
var _lampe: Lampe
var _sombre := 0.0
var _embuscade := 0                   # 0 : rien, 1 : dans le noir, 2 : la lumière est revenue
var _t_emb := 0.0
var _vague: Array = []
var _gardien: Gardien
var _jour := 0.0                      # part du jour qui entre par la grande porte
static var _mats: Array[ShaderMaterial] = []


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
	return load("res://scenes/region/temple/%s.res" % nom)


func _enter_tree() -> void:
	# les pièces mobiles se dessinent avant la région : on repart d'une liste vide
	_mats = _mats.filter(func(_m): return false)


func _ready() -> void:
	zone = "temple"
	_vues = Vues.charger("temple")
	_env = $Environnement.environment
	_roche = $Vues/t5/Roche/Dessin.material_override
	_pierre = $Vues/t5/Pierre/Dessin.material_override
	_pierre_hall = $Vues/t1/Pierre/Dessin.material_override
	for n in $Vues.find_children("*", "MultiMeshInstance3D", true, false):
		_flore = n.material_override
		break
	Sons.ambiance.stream = Sons.boucle("grotte")
	Sons.ambiance.volume_db = -15.0
	Sons.ambiance.play()
	var direct := essai
	if direct in ["temple", "gardien", "hall"]:
		essai = ""
		var e := {"bottes": true, "eclats_arme": true, "aimant": 13.0, "tympane": true, "montecharge": true, "eau": true, "frein": direct != "temple"}
		e.faits = [] if direct == "temple" else ["embuscade"] if direct == "gardien" else ["embuscade", "gardien", "coeur"]
		passage = {"etat": e, "sauvegarde": "", "entree": {"temple": "seuil", "gardien": "gardien", "hall": "escalier"}[direct], "energie": 100.0}
	super()
	if direct != "":
		hud.dire("Accès direct, pour l'essai : Soren a déjà son équipement%s." % ("" if direct == "temple" else ", et le Frein"), 4.0)
	_gardien = $T11_Gardien/Gardien
	_gardien.vaincu.connect(_gardien_vaincu)
	joueur.mort.connect(_soren_tombe)
	$T4_Sanctuaire/Frein.active.connect(_terminal)
	$T3_Presses/Socle.active.connect(_socle)
	$T1_Hall/Levier.active.connect(_ouvrir_grande_porte)
	_portes.call_deferred()
	_lampe = Lampe.creer(self, [_roche, _pierre, _pierre_hall])
	_air = ""
	_voir(piece(joueur.global_position), true)


## L'état des portes au chargement, selon ce qui est déjà arrivé.
func _portes() -> void:
	for b in ["HerseSeuil", "HerseSanctuaire", "HerseGardien"]:
		_porte(b, true)
	if not fait("embuscade") and avec_pirates:
		_porte("HerseSanctuaire", false)
	if fait("gardien"):
		_gardien.deja_vaincu()
		if not "CoeurGardien" in _pris_noms and not fait("coeur"):
			_poser_coeur($T11_Gardien.global_position + Vector3(-93, -16, -143))
	if fait("coeur"):
		_porte("PorteEscalier", true)
	if fait("grande_porte"):
		$T1_Hall/Battants.ouvrir(true)
		_jour = 1.0
	else:
		$T1_Hall/VersDunes.set_physics_process(false)
	if fait("miroirs"):
		$T7_Miroirs/Reflet.queue_free()
		$T7_Miroirs/Vitre.ouvrir()
		$T7_Miroirs/Serrure.queue_free()


func _porte(n: String, ouverte: bool) -> void:
	var b: Bloc = get_node("Portes/" + n)
	if ouverte:
		b.ouvrir()
	else:
		b.fermer()


func _arriver(entree: String) -> void:
	var ou := {"seuil": "t5", "epreuve": "t4", "gardien": "t11", "escalier": "t12", "porte": "t1", "terrasse": "t1"}
	for s in _salles:
		if s.code == ou.get(entree, ""):
			joueur.global_position = s.depart
			joueur.orienter(s.lacet)
	if entree == "terrasse":
		joueur.global_position = Vector3(-158.6, 0.1, -112)
		joueur.orienter(-PI / 2.0)
	elif entree == "porte":
		joueur.global_position = Vector3(-126.4, 0.1, -112)
		joueur.orienter(PI / 2.0)
	elif entree == "epreuve":
		joueur.global_position = Vector3(-139.5, -69.9, -136.4)
		joueur.orienter(0.0)
		Sons.jouer("energie", -3.0, 0.8)
		(func(): hud.dire("Le Frein est à toi. Il ralentit tout ce qu'il touche, et il vide ton canon.", 6.0)).call_deferred()
	joueur.reset_physics_interpolation()


# --- l'embuscade ----------------------------------------------------------------
func _entrer(s: Salle) -> void:
	super(s)
	_voir(PIECES.get(s.code, s.code))


func _physics_process(dt: float) -> void:
	super(dt)
	if en_route:
		return
	var p := joueur.global_position
	if _embuscade == 0 and avec_pirates and salle and salle.code == "t5" and not fait("embuscade") and p.x < -136.5 and p.x > -161.0 and joueur.actif:
		_tendre()
	elif _embuscade > 0:
		_mener(dt)
	if _gardien.etat == Gardien.Etat.DORT and salle and salle.code == "t11" and Vector2(p.x + 93.0, p.z + 143.0).length() < 10.5 and joueur.actif:
		_porte("HerseGardien", false)
		Sons.jouer("porte", -4.0, 0.8)
		_gardien.reveiller()
		hud.objectif("La statue en panne n'est pas en panne")
	elif _gardien.attend and salle and salle.code == "t11" and Vector2(p.x + 93.0, p.z + 143.0).length() < 10.5 and joueur.actif:
		_porte("HerseGardien", false)
		Sons.jouer("porte", -4.0, 0.8)
		_gardien.reprendre()
	if not fait("miroirs") and $T7_Miroirs/Serrure.ouverte:
		faire("miroirs")
		$T7_Miroirs/Reflet.partir()
		Sons.jouer("fige", 0.0, 0.8)
		Etincelles.creer(self, Vector3(-111, 12.5, -157), Color("bfe4ff"), 70, 8.0, 0.2)
		hud.dire("Le miroir se brise en silence. Ton double te salue, en retard d'un battement.", 5.0)


func _tendre() -> void:
	_embuscade = 1
	_t_emb = 0.0
	_porte("HerseSeuil", false)
	_porte("HerseSanctuaire", false)
	Sons.jouer("coupure", 0.0, 0.8)
	Sons.jouer("verrou", -2.0, 0.6)
	_lampe.hoqueter(1.7)
	create_tween().tween_method(assombrir, 0.0, 1.0, 0.18)
	hud.objectif("")
	get_tree().create_timer(0.35).timeout.connect(func():
		hud.dire("« Il est là. Éteins. — J'ai éteint. — L'autre aussi. — Quelle autre ? »", 3.6))
	_vague = []
	for a in $Pirates.get_children():
		if a is Apparition and a.salle == "noir":
			_vague.append(_embusquer(a))


func _embusquer(a: Apparition) -> Pirate:
	var e: Pirate = _creer(a)
	YeuxRouges.poser(e)
	get_tree().create_timer(1.5 + randf() * 0.5).timeout.connect(func():
		if is_instance_valid(e) and not e.mort and _embuscade > 0:
			e.reperer(true))
	return e


func _mener(dt: float) -> void:
	_t_emb += dt
	var debout := _vague.filter(func(e): return is_instance_valid(e) and not e.mort and e.se_bat()).size()
	if _embuscade == 1 and (debout <= 1 and _t_emb > 2.5 or _t_emb > 24.0):
		# le groupe électrogène repart, et le reste de la bande sort du trou
		_embuscade = 2
		_t_emb = 0.0
		Sons.jouer("reacteur", -10.0, 1.4)
		create_tween().tween_method(assombrir, 1.0, 0.0, 1.1)
		for y in get_children():
			if y is YeuxRouges:
				y.eteindre()
		hud.dire("« Qui a rallumé ? — C'est la machine à café, chef. Elle est sur la même prise. »", 4.0)
		for a in $Pirates.get_children():
			if a is Apparition and a.salle == "breche":
				var e: Pirate = _creer(a)
				_vague.append(e)
				get_tree().create_timer(0.8).timeout.connect(func():
					if is_instance_valid(e) and not e.mort and _embuscade > 0:
						e.reperer(true))
	elif _embuscade == 2 and _t_emb > 2.0 and debout == 0:
		_embuscade = 0
		_porte("HerseSeuil", true)
		_porte("HerseSanctuaire", true)
		Sons.jouer("porte", -3.0)
		hud.objectif("La voie est libre. Continue vers le nord")
		faire("embuscade")


## Soren est tombé. Les pirates rangent leurs lampes, et l'attendent encore.
func _soren_tombe() -> void:
	if _embuscade > 0:
		_embuscade = 0
		assombrir(0.0)
		for e in _vague:
			if is_instance_valid(e):
				e.queue_free()
		for y in get_children():
			if y is YeuxRouges or y is Escouade:
				y.queue_free()
		_vague = []
		_porte("HerseSeuil", true)
	if _gardien.en_combat():
		_porte("HerseGardien", true)
		_gardien.souffler()


func assombrir(k: float) -> void:
	_sombre = k
	_env.ambient_light_energy = lerpf(0.62, 0.08, k)
	var c: Color = AIRS[_air if _air != "" else "t5"][0]
	_env.fog_light_color = c.darkened(0.9 * k)
	_env.background_color = c.darkened(0.35 + 0.6 * k)
	$Jour.light_energy = lerpf(0.7, 0.02, k)
	$Habits/grand_ampoules.visible = k < 0.5
	for m: ShaderMaterial in [_roche, _pierre, _pierre_hall, _flore] + _mats:
		m.set_shader_parameter("sombre", k)


# --- le Frein --------------------------------------------------------------------
func _terminal() -> void:
	if joueur.a_frein:
		hud.dire("Le Frein est déjà à toi. Le terminal te regarde comme un élève en retard.", 4.0)
		return
	if en_route:
		return
	en_route = true
	var d := _etat()
	d.salle = "t4"
	if sauvegarde != "":
		_ecrire(d)
	Epreuve.retour = {"zone": "temple", "etat": d, "sauvegarde": sauvegarde, "entree": "epreuve", "energie": joueur.energie_max, "don": "frein"}
	Sons.jouer("scan", -4.0, 0.7)
	joueur.secouer(0.3)
	hud.dire("Le sol s'efface. Le reste aussi.", 2.0)
	hud.noir = true
	await get_tree().create_timer(1.0).timeout
	get_tree().change_scene_to_file(Epreuve.scene("frein"))


# --- le gardien et le grand hall --------------------------------------------------
func _gardien_vaincu(p: Vector3) -> void:
	faire("gardien")
	_porte("HerseGardien", true)
	Sons.jouer("porte", -4.0)
	_poser_coeur(p)
	var o: Objet = OBJET.instantiate()
	o.name = "ReserveGardien"
	o.genre = Objet.Genre.RESERVE
	o.texte = "Réserve d'énergie du gardien : 20 points de plus, pour toujours."
	o.position = Vector3(-93, -16, -143) + Vector3(3.0, 0, 0).rotated(Vector3.UP, 0.8)
	o.pris.connect(_pris)
	$Objets.add_child(o)
	hud.objectif("Le gardien est redevenu une statue\nRamasse son cœur")


func _poser_coeur(p: Vector3) -> void:
	if $Objets.has_node("CoeurGardien"):
		return
	var o: Objet = OBJET.instantiate()
	o.name = "CoeurGardien"
	o.genre = Objet.Genre.CLE
	o.texte = "Cœur du gardien : encore tiède. Le socle de la salle des presses a un creux de cette taille."
	o.position = p
	o.pris.connect(_pris)
	$Objets.add_child(o)


func _socle() -> void:
	if fait("coeur"):
		return
	if not "CoeurGardien" in _pris_noms:
		hud.dire("Un creux rond, vide. De la taille d'un cœur de statue.", 4.0)
		return
	faire("coeur")
	$T3_Presses/Coeur.visible = true
	Sons.jouer("verrou", 0.0, 0.7)
	Sons.jouer("energie", -4.0, 0.7)
	await get_tree().create_timer(0.8).timeout
	_porte("PorteEscalier", true)
	Sons.jouer("porte", -2.0)
	Etincelles.creer(self, Vector3(-117.5, -13.5, -150.5), Color("ff7a59"), 30, 8.0, 0.2)
	hud.objectif("L'escalier est ouvert. Monte")


func _ouvrir_grande_porte() -> void:
	if fait("grande_porte"):
		return
	faire("grande_porte")
	$T1_Hall/Battants.ouvrir()
	joueur.secouer(0.25)
	create_tween().tween_property(self, "_jour", 1.0, 4.6).set_trans(Tween.TRANS_SINE)
	hud.dire("La grande porte n'avait pas été ouverte depuis mille ans. Elle s'en plaint.", 5.0)
	$T1_Hall/VersDunes.set_physics_process(true)
	hud.objectif("La grande porte est ouverte, vers les dunes\nEn face, un couloir mène à la terrasse")


# --- ce qu'on voit ------------------------------------------------------------------
func piece(p: Vector3) -> String:
	var mieux := "t5"
	var dmin := INF
	for s in _salles:
		var d := ((p - s.global_position).abs() - s.taille / 2.0)
		var m := maxf(d.x, maxf(d.y, d.z)) - (2.0 if s.secret else 0.0)
		if m < dmin:
			dmin = m
			mieux = PIECES.get(s.code, s.code)
	return mieux


func _montrees_changees() -> void:
	for g in [["T1_Hall/Astre", "t1"], ["T11_Gardien/Gardien", "t11"], ["T7_Miroirs", "t7"], ["T1_Hall/Battants", "t1"]]:
		get_node(g[0]).visible = voit(g[1])


func _voir(code: String, tout_de_suite := false) -> void:
	if code == _air:
		return
	_air = code
	if _lampe:
		_lampe.clarte = LAMPE.get(code, 1.0)
	_montrer(VISIBLES[code])
	var a: Array = AIRS[code]
	if _fondu:
		_fondu.kill()
	var d := 0.01 if tout_de_suite else 1.4
	_fondu = create_tween().set_parallel()
	_fondu.tween_property(_env, "fog_light_color", (a[0] as Color).darkened(0.9 * _sombre), d)
	_fondu.tween_property(_env, "background_color", (a[0] as Color).darkened(0.35 + 0.6 * _sombre), d)
	_fondu.tween_property(_env, "fog_density", a[1], d)
	_fondu.tween_property(_env, "ambient_light_color", a[2], d)


var _fondu: Tween


func _objectif() -> void:
	super()
	if salle == null or not _salle_neuve:
		return
	if salle.code == "t5" and _embuscade > 0:
		hud.objectif("")


func _exit_tree() -> void:
	Sons.ambiance.stream = Sons.boucle("ambiance")
	Sons.ambiance.volume_db = -19.0
	Sons.ambiance.play()


func _process(_dt: float) -> void:
	for m: ShaderMaterial in [_roche, _pierre, _pierre_hall]:
		m.set_shader_parameter("lueur", Effets.lueur)
		m.set_shader_parameter("lueur_teinte", Effets.lueur_teinte)
	_pierre_hall.set_shader_parameter("ouvert", lerpf(0.10, 1.0, _jour))
	$T1_Hall/Rai.visible = _jour > 0.05 and $Vues/t1.visible
	var e := 1.0 if joueur.a_frein else 0.25
	_pierre.set_shader_parameter("energie", e)
	_pierre_hall.set_shader_parameter("energie", e)
	for m: ShaderMaterial in [_flore] + _mats:
		m.set_shader_parameter("joueur", joueur.global_position)
		m.set_shader_parameter("lueur", Effets.lueur)
		m.set_shader_parameter("lueur_teinte", Effets.lueur_teinte)
