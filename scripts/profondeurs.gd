class_name Profondeurs
extends Canyon
## Les Profondeurs, sous la cascade de sable des grottes. Une bête y souffle le verre depuis toujours : la forêt est à elle.
## On remet la ligne de bulles bout à bout pour faire sauter le sceau, on descend la gorge entre deux souffles, et on la rencontre.
## Le décor vient de outils/profondeurs.py ; le plan commun est dans outils/profondeurs_plan.py.

## Depuis l'écran de départ : « foret », « gorge », « bete » ou « nid ».
static var lieu := ""
const FOUR := Vector3(5, -26, 1)
var _bete: Souffleuse
var _sceau: SceauVerre
var _gorge: SouffleGorge
var _porte_nid: VitreVerre
var _herse: VitreVerre
var _t := 0.0
var _souffle := 0.0
var _tic := 0.0
var _ou := ""
var _groupes := {}
var _sable: ShaderMaterial
## Ce qu'on voit de chaque endroit.
const VOIT := {
	"haut": ["haut", "gorge_haut", "gorge", "racines"],
	"gorge_haut": ["haut", "gorge_haut", "gorge"],
	"gorge": ["gorge", "gorge_haut", "four"],
	"four": ["four", "gorge", "nid"],
	"nid": ["four", "nid"],
	"cheminee": ["nid", "haut", "gorge_haut"],
	"racines": ["haut", "racines", "gorge_haut", "gorge"],
}


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	_bete = $PR4_Four/Souffleuse
	_sceau = $PR2_Foret/Sceau
	_gorge = $PR3_Gorge/Souffle
	_porte_nid = $PR4_Four/VitreNid
	_sceau.brise.connect(_sceau_brise)
	_bete.vaincue.connect(_bete_vaincue)
	joueur.mort.connect(func():
		_bete.souffler()
		_fermer(false))
	if direct:
		joueur.bottes = true
		donner_ancre()
		joueur.donner_grappin()
		if lieu != "" and lieu != "foret" and not fait("sceau"):
			faits.append("sceau")
		if lieu == "nid" and not fait("souffleuse"):
			faits.append("souffleuse")
		if lieu != "":
			_poser_a({"foret": "Balcon", "gorge": "Sceau", "bete": "Four", "nid": "Nid"}[lieu])
	lieu = ""
	if fait("lecon"):
		$PR1_Puits/Vitre.briser(true)
	$PR1_Puits/Vitre.brisee.connect(func(): faire("lecon"))
	if fait("sceau"):
		_sceau.ouvrir()
		_oublier_le_sceau()
		_gorge.actif = not fait("souffleuse")
	if fait("souffleuse"):
		_bete.deja_vaincue()
		_porte_nid.briser(true)
		$PR5_Nid/Couvercle.queue_free()
	_verser()
	for h in $Habits.find_children("*_verre*", "MeshInstance3D", true, false):
		h.material_override = ArbreVerre.matiere()
	_trier.call_deferred()


## Un peu de la cascade des grottes tombe encore jusqu'ici.
func _verser() -> void:
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/sable.gdshader")
	s.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	for k in 3:
		var m := MeshInstance3D.new()
		m.name = "FiletDeSable%d" % k
		m.mesh = PlaneMesh.new()
		m.mesh.size = Vector2(2.6, 17.0)
		m.mesh.orientation = PlaneMesh.FACE_Z
		m.material_override = s
		m.position = Vector3(0, 25.4, 39.0)
		m.rotation.y = k * PI / 3.0
		add_child(m)
	_sable = s
	var c := MeshInstance3D.new()
	c.name = "HautDuPuits"
	c.mesh = CylinderMesh.new()
	c.mesh.top_radius = 4.0
	c.mesh.bottom_radius = 4.0
	c.mesh.height = 0.1
	c.position = Vector3(0, 32.6, 39.0)
	c.material_override = AnimeOs.voile(Color(0.05, 0.03, 0.03, 1.0))
	add_child(c)


func _poser_a(n: String) -> void:
	var m: Marker3D = $Reprises.get_node(n)
	joueur.global_position = m.global_position
	joueur.reprise = m.global_position
	joueur.orienter(float(m.get_meta("lacet", 0.0)))
	joueur.reset_physics_interpolation()


func _physics_process(dt: float) -> void:
	super(dt)
	_t += dt
	_tic -= dt
	if _tic <= 0.0:
		_tic = 0.2
		_montrer_ici()
	_battre(dt)
	if _sable:
		_sable.set_shader_parameter("horloge", _t)
	var p := joueur.global_position - FOUR
	if _bete.etat == Souffleuse.Etat.DORT and joueur.actif and joueur.au_sol() and absf(p.y) < 2.0 and Vector2(p.x, p.z).length() < 13.0:
		_bete.reveiller()
		_gorge.actif = false
		_fermer(true)
		joueur.reprise = $Reprises/Four.global_position
		joueur.reprise_lacet = float($Reprises/Four.get_meta("lacet", 0.0))
		hud.objectif("La Souffleuse\nTire dans sa gorge quand elle gonfle")


## La forêt respire avec elle : toutes les dix secondes, la braise monte dans les troncs, puis redescend.
func _battre(dt: float) -> void:
	var u := 0.0
	if not fait("souffleuse") and _bete.etat == Souffleuse.Etat.DORT:
		var k := fmod(_t, 10.0)
		u = smoothstep(0.0, 1.2, k) * (1.0 - smoothstep(1.5, 3.4, k))
		if k < dt and joueur.global_position.y > -6.0:
			Sons.jouer("tym_souffle", -15.0, 0.4)
			joueur.secouer(0.06)
	elif _bete.en_combat():
		u = 0.35 + 0.30 * _bete._gonfle
	_souffle = lerpf(_souffle, u, 1.0 - exp(-5.0 * dt))
	ArbreVerre.matiere().set_shader_parameter("souffle", _souffle)


func _sceau_brise() -> void:
	faire("sceau")
	_oublier_le_sceau()
	hud.objectif("Le sceau a cédé\nQuelque chose respire, en bas")
	var g := _gorge
	get_tree().create_timer(5.0).timeout.connect(func():
		if is_instance_valid(g):
			g.actif = true)
	Sons.jouer("colosse2", -2.0, 0.45)


## Le panneau du sceau n'a plus rien à dire.
func _oublier_le_sceau() -> void:
	for n in $PR2_Foret.get_children():
		if n is Node3D and String(n.name).begins_with("Panneau") and (n as Node3D).global_position.z < -18.0:
			n.queue_free()


## Une vitre se forme en travers de l'entrée du four, le temps du combat.
func _fermer(oui: bool) -> void:
	if oui and _herse == null:
		_herse = VitreVerre.new()
		_herse.sourde = true
		_herse.refus = ""
		var m: Marker3D = $PR4_Four/Entree
		_herse.position = m.global_position
		_herse.rotation.y = m.rotation.y
		add_child(_herse)
		var q: Node3D = _herse.get_node("Dessin")
		q.scale = Vector3(1.0, 0.05, 1.0)
		_herse.create_tween().tween_property(q, "scale", Vector3(1.0, 1.05, 1.0), 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		Sons.jouer_ici("fige", m.global_position, 3.0, 0.5)
	elif not oui and _herse:
		_herse.briser()
		_herse = null


func _bete_vaincue() -> void:
	faire("souffleuse")
	_fermer(false)
	_gorge.actif = false
	Sons.jouer("chant", -8.0, 0.8)
	var t := get_tree().create_timer(1.6)
	t.timeout.connect(func():
		if is_instance_valid(_porte_nid):
			_porte_nid.briser()
		if has_node("PR5_Nid/Couvercle"):
			$PR5_Nid/Couvercle.queue_free())
	hud.objectif("Elle n'a plus d'air\nLa vitre, derrière elle, a cédé")


# --- on ne dessine que ce qu'on peut voir ---------------------------------------------
func _trier() -> void:
	for n in find_children("*", "Node3D", true, false):
		if not (n is MeshInstance3D or n is Light3D or n is Souffleuse or n is PetitSouffleur or n is BoucheVerre or n is BulleVerre):
			continue
		if joueur.is_ancestor_of(n) or n.get_parent() is BulleVerre or n.get_parent() is BoucheVerre or _bete.is_ancestor_of(n):
			continue
		var g := _a_qui(n)
		if g != "":
			_groupes[n] = g


func _a_qui(n: Node3D) -> String:
	var par := String(n.get_parent().name)
	if par.begins_with("Roche_"):
		return ["haut", "haut", "haut", "haut", "haut", "gorge", "four", "nid"][int(par.substr(6))]
	if n is Souffleuse:
		return "four"
	if par == "Habits" or n.get_parent().get_parent() and String(n.get_parent().get_parent().name) == "Habits":
		var nom := String(n.name) if par == "Habits" else par
		for q in [["foret", "haut"], ["puits", "haut"], ["balcon", "haut"], ["atelier", "haut"], ["gorge", "gorge"], ["four", "four"], ["nid", "nid"], ["cheminee", "nid"], ["racines", "racines"]]:
			if (q[0] as String) in nom:
				return q[1]
		return ""
	return _endroit(n.global_position)


func _endroit(p: Vector3) -> String:
	if p.y < -8.0 and Vector2(p.x - FOUR.x, p.z - FOUR.z).length() < 19.6:
		return "four"
	if p.x > 22.0 and p.y < -1.4 or Vector2(p.x - 25.6, p.z + 11.4).length() < 6.0 and p.y < 5.0:
		return "nid" if p.y < -16.0 and Vector2(p.x - 25.6, p.z + 11.4).length() > 3.6 else "cheminee"
	if p.y < -1.6 and p.y > -10.0 and p.x > 2.0 and p.x < 14.0 and p.z > -9.0:
		return "racines"
	if p.y < -3.4:
		return "gorge"
	if p.z < -23.6:
		return "gorge_haut"
	return "haut"


func _montrer_ici() -> void:
	var c := get_viewport().get_camera_3d()
	var o := _endroit(c.global_position - Vector3(0, 1.4, 0) if c else joueur.global_position)
	if o == _ou:
		return
	_ou = o
	var v: Array = VOIT[o]
	for n in _groupes:
		if is_instance_valid(n):
			var g: String = _groupes[n]
			n.visible = g in v or g == "cheminee" and "nid" in v
