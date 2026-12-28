class_name Escouade
extends Node
## Une bande de pirates qui se bat ensemble. Elle partage ce qu'elle voit, se répartit les rôles, se parle à la radio,
## règle le rythme (qui tire, qui bouge) et tient le compte du courage de chacun.

const MOTS := {
	"contact": ["Là ! C'est lui, le chasseur !", "Contact ! À couvert !", "Il est là ! Dispersez-vous !"],
	"contact_seul": ["Hé ! Qui est là ?", "Oh non. Pas lui.", "Intrus ! J'ai un intrus !"],
	"surpris": ["Derrière nous !", "D'où il sort ?!", "On nous tire dessus !"],
	"deborder": ["%s, prends-le par le côté !", "%s, contourne ! On l'occupe !", "Fixez-le ! %s passe derrière !"],
	"flanc": ["J'y vais, couvrez-moi !", "Je contourne.", "Je passe par le côté."],
	"flanc_pret": ["Je l'ai de dos !", "Je suis sur son côté !"],
	"appui": ["Je te couvre !", "Tirez, tirez, tirez !", "Gardez-lui la tête baissée !"],
	"bonds": ["On avance ! Un par un !", "Gagnez du terrain !", "Avancez, je couvre !"],
	"deloger": ["Il se cache. Sors-le de là, %s !", "Grenade, %s !", "Fais-le bouger, %s !"],
	"grenade": ["Attrape ça !", "Grenade !", "Cadeau !"],
	"grenade_fuite": ["Grenade ! Bougez !", "Il nous la renvoie !", "À terre !"],
	"assaut": ["Maintenant ! Chargez !", "Tous ensemble ! Allez !", "On lui rentre dedans !"],
	"faible": ["Il faiblit ! Tous dessus !", "Il tient plus debout ! Chargez !", "On le termine !"],
	"repli": ["Reculez ! On se regroupe !", "Repli ! Repli !", "On tient plus, en arrière !"],
	"recharge": ["Je recharge !", "Chargeur vide, couvrez-moi !", "Deux secondes, je recharge !"],
	"mort": ["%s est tombé !", "Il a eu %s !", "%s ! Non..."],
	"mort_chef": ["Le chef est mort !", "Il a eu %s ! On fait quoi ?!"],
	"rallie": ["Debout, %s ! Avec moi !", "Tiens bon, %s !", "Reprends-toi, %s !"],
	"peur": ["Je veux pas mourir ici !", "On peut pas le battre !", "J'arrête, j'arrête !"],
	"fuite": ["Je me tire !", "Chacun pour soi !", "Courez !"],
	"rend": ["Tire pas ! Je me rends !", "C'est bon ! J'arrête !", "Pitié ! J'ai plus rien !"],
	"don": ["Prends ma réserve. Laisse-moi partir.", "Tiens, prends ça ! Je t'ai pas vu !"],
	"traitre": ["Tu m'as cru ?", "Jamais tourner le dos !"],
	"touche": ["Aïe ! Il m'a eu !", "Je suis touché !"],
	"touche_lui": ["Je l'ai touché !", "Ha ! Prends ça !", "Il saigne ! Continuez !"],
	"charge_tir": ["Il charge son canon ! Baissez-vous !", "Gros tir ! Planquez-vous !"],
	"objet": ["Il a ramassé un truc, attention !", "Il va le lancer !"],
	"mur": ["Il court sur les murs !", "Il est en l'air, visez !"],
	"perdue": ["Vous le voyez ?", "Où il est passé ?", "Silence. Écoutez."],
	"cherche": ["Fouillez-moi ça. Deux par deux.", "Regardez derrière les caisses !", "Il se cache. Il est pas loin."],
	"abandon": ["Il est parti. Reprenez vos postes.", "Plus rien. On reste sur nos gardes."],
	"doute": ["T'as entendu ?", "C'était quoi, ça ?", "Y a quelqu'un ?"],
	"appel": ["%s, viens voir avec moi.", "%s ! Amène-toi, j'ai vu bouger.", "%s, avec moi. Y a quelque chose."],
	"j_arrive": ["J'arrive.", "Je te suis.", "Je prends l'autre côté."],
	"va_voir_seul": ["Je vais voir.", "Bouge pas, je t'ai entendu.", "Montre-toi..."],
	"vide": ["Rien ici.", "Personne derrière.", "C'est vide."],
	"rien": ["Rien. Sûrement un coyote.", "C'est le vent. Je déteste ce coin."],
	"prevenir": ["Tiens-le ! Je vais prévenir les autres !", "Je cours chercher du monde !"],
	"embuscade": ["Il arrive. Tout le monde en place.", "Planquez-vous. On l'attend."],
	"seul": ["Il reste que moi...", "Les gars ? ... Les gars ?!"],
	"rage": ["Pour eux ! Viens te battre !", "Je vais te saigner !"],
	"fou": ["Ha ha ! Enfin !", "Viens danser, chasseur !"],
	"gros": ["Restez derrière moi.", "J'avance. Suivez."],
}

## Ces phrases n'ont de sens que si quelqu'un est là pour répondre.
const A_PLUSIEURS := ["recharge", "appui", "flanc", "flanc_pret", "cherche", "perdue", "repli", "assaut", "faible", "touche_lui", "grenade_fuite", "abandon", "vide", "charge_tir", "objet", "mur", "gros"]

## Secondes sans voir Soren avant d'abandonner la recherche.
const PATIENCE := 32.0
## Les coins déjà fouillés, partagés par tous : [endroit, instant]. On y revient au bout d'une demi-minute.
static var _fouilles: Array = []

var nom := ""
var membres: Array[Pirate] = []
var contact := false
var embuscade := false
## Dernière position connue de Soren, et depuis quand on ne le voit plus.
var vu := Vector3.ZERO
var sans_voir := 0.0
var manoeuvre := ""
var pertes := 0
var effectif := 0

var _t := 0.0
var _t_man := 0.0
var _t_parole := 0.0
var _t_grenade := 9.0
var _t_lame := 0.0
var _t_pause := 0.0
var _tireurs := {}
var _immobile := 0.0
var _ancien := Vector3.ZERO
var _bond := 0
var _dit := {}
var _seul := false


static func de(region: Node, code: String) -> Escouade:
	for e in region.get_children():
		if e is Escouade and e.nom == code:
			return e
	var n := Escouade.new()
	n.nom = code
	region.add_child(n)
	return n


func ajouter(p: Pirate) -> void:
	membres.append(p)
	effectif = membres.size()
	p.escouade = self
	if contact:
		for m in vaillants():
			m.rassurer(0.35)


static func noter(p: Vector3) -> void:
	_fouilles.append([p, Engine.get_physics_frames()])
	if _fouilles.size() > 60:
		_fouilles.pop_front()


static func deja_vu(p: Vector3) -> bool:
	for f in _fouilles:
		if Engine.get_physics_frames() - f[1] < 30 * Engine.physics_ticks_per_second and (f[0] as Vector3).distance_to(p) < 1.8:
			return true
	return false


## Un autre s'en occupe déjà.
func but_pris(p: Vector3, qui: Pirate) -> bool:
	for m in get_tree().get_nodes_in_group("pirates"):
		if m != qui and m.etat in [Pirate.Etat.DOUTE, Pirate.Etat.CHERCHE] and m._but != Vector3.INF and m._but.distance_to(p) < 2.2:
			return true
	return false


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


func vaillants() -> Array[Pirate]:
	return membres.filter(func(p): return is_instance_valid(p) and not p.mort and p.se_bat())


func vivants() -> Array[Pirate]:
	return membres.filter(func(p): return is_instance_valid(p) and not p.mort)


func meneur() -> Pirate:
	for p in vivants():
		if p.caractere == "meneur" and p.se_bat():
			return p
	return null


# --- parole ---------------------------------------------------------------------------------
## Un mot à la radio, que la visière de Soren capte. De vrais écarts entre deux phrases, sauf urgence.
func dire(p: Pirate, cle: String, urgent := false, qui: Pirate = null) -> void:
	if cle in A_PLUSIEURS and vivants().size() < 2:
		return
	if p == null or p.mort or (_t_parole > 0.0 and not urgent) or float(_dit.get(cle, -99.0)) > _t - (3.0 if urgent else 9.0):
		return
	var j := _joueur()
	if j == null or j.global_position.distance_to(p.global_position) > 45.0:
		return
	_dit[cle] = _t
	_t_parole = 1.7
	var l: Array = MOTS[cle]
	var t: String = l[randi() % l.size()]
	if "%s" in t:
		if qui == null:
			t = l[0] if not "%s" in l[0] else t.replace("%s", "toi")
		else:
			t = t.replace("%s", qui.prenom)
	p.parler(t)


# --- ce qui arrive ------------------------------------------------------------------------------
func reperer(par: Pirate, surprise := false) -> void:
	var j := _joueur()
	if j:
		vu = j.global_position
	sans_voir = 0.0
	embuscade = false
	_fouilles.clear()
	if contact and par and manoeuvre == "recherche":
		# retrouvé : ils se remettent au combat, tous
		manoeuvre = "appui"
		_t_man = randf_range(0.5, 1.2)
		for m in vaillants():
			m.mission = "appui"
	if contact:
		return
	contact = true
	_t_man = 1.6
	_t_grenade = randf_range(7.0, 11.0)
	manoeuvre = "deploiement"
	# les autres entendent les tirs et les cris : ils arrivent les uns après les autres
	for m in vivants():
		if m != par:
			var d := m.global_position.distance_to(vu)
			if d < 48.0:
				get_tree().create_timer(randf_range(0.2, 0.6) + d * 0.045).timeout.connect(func():
					if is_instance_valid(m) and not m.mort:
						m.reperer(true))
	if par:
		dire(par, "surpris" if surprise else ("contact" if vivants().size() > 1 else "contact_seul"), true)


func mort_de(p: Pirate) -> void:
	pertes += 1
	membres.erase(p)
	var chef := p.caractere == "meneur"
	var temoin: Pirate = null
	for m in vivants():
		var d := m.global_position.distance_to(p.global_position)
		if d < 24.0:
			m.effrayer((0.42 if chef else 0.26) * (1.2 if p.ferrailleur else 1.0))
			if temoin == null or d < temoin.global_position.distance_to(p.global_position):
				temoin = m
	if temoin:
		dire(temoin, "mort_chef" if chef else "mort", true, p)
	_t_man = minf(_t_man, 1.2)
	# un souffle après une perte : ils se regardent, ils se replacent
	_t_pause = randf_range(0.4, 0.8)
	if vivants().size() == 1 and effectif > 1 and not _seul:
		_seul = true
		var s: Pirate = vivants()[0]
		get_tree().create_timer(1.6).timeout.connect(func():
			if is_instance_valid(s) and not s.mort:
				s.dernier_debout())


## Soren vient d'être touché : ça donne du cœur à tout le monde.
func il_saigne(p: Pirate) -> void:
	for m in vivants():
		m.rassurer(0.12)
	if randf() < 0.4:
		dire(p, "touche_lui")


func alerte_grenade(ou: Vector3, renvoyee := false) -> void:
	var premier: Pirate = null
	for m in vivants():
		if m.global_position.distance_to(ou) < 5.5:
			m.fuir_grenade(ou)
			if premier == null:
				premier = m
	if premier and renvoyee:
		dire(premier, "grenade_fuite", true)


# --- permissions --------------------------------------------------------------------------------
## Deux tireurs à la fois, trois dès qu'ils sont trois, quatre à partir de six : on sent la pression, on peut quand même esquiver.
func autoriser_tir(p: Pirate) -> bool:
	if _t_pause > 0.0:
		return false
	for q in _tireurs.keys():
		if not is_instance_valid(q) or q.mort or _tireurs[q] < _t:
			_tireurs.erase(q)
	if _tireurs.has(p) or _tireurs.size() < clampi(1 + vaillants().size() / 2 + int(vaillants().size() == 3), 2, 4):
		_tireurs[p] = _t + 1.6
		return true
	return false


func autoriser_lame(p: Pirate) -> bool:
	if _t < _t_lame:
		return false
	_t_lame = _t + (1.5 if p.caractere == "fou" else 2.6)
	return true


func abri_pris(a: Dictionary, p: Pirate) -> bool:
	for m in vivants():
		if m != p and ((m.abri.has("p") and m.abri.p.distance_to(a.p) < 1.5) or m.global_position.distance_to(a.p) < 1.2):
			return true
	return false


# --- commandement -----------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	_t += dt
	_t_parole -= dt
	_t_pause -= dt
	if not contact:
		return
	sans_voir += dt
	_t_man -= dt
	_t_grenade -= dt
	var j := _joueur()
	if j == null:
		return
	if j.global_position.distance_to(_ancien) > 3.5:
		_ancien = j.global_position
		_immobile = 0.0
	_immobile += dt
	if _t_man <= 0.0:
		_commander(j)


func _commander(j: Joueur) -> void:
	var v := vaillants()
	_t_man = randf_range(5.0, 7.5)
	if v.is_empty():
		if vivants().is_empty():
			queue_free()
		return
	var chef := meneur()
	var voix: Pirate = chef if chef else v[0]
	var cran := 0.0
	for p in v:
		cran += p.assurance()
	cran /= v.size()
	for p in v:
		p.mission = "appui"
	if sans_voir > 6.0:
		_changer("recherche")
		dire(voix, "cherche" if v.size() > 1 else "perdue")
		for p in v:
			p.mission = "cherche"
		return
	# le courage flanche : on recule d'un cran, ensemble
	if cran < 0.34 and manoeuvre != "repli" and v.size() > 1:
		_changer("repli")
		dire(voix, "repli", true)
		for p in v:
			p.mission = "repli"
		return
	# un camarade craque : le meneur va le chercher
	if chef:
		for p in vivants():
			if p.panique() and p.global_position.distance_to(chef.global_position) < 16.0:
				chef.rallier(p)
				break
	var faible := j.energie < maxf(34.0, j.energie_max * 0.36)
	if (faible and cran > 0.45) or (cran > 0.78 and v.size() >= 3 and randf() < 0.35):
		_changer("assaut")
		dire(voix, "faible" if faible else "assaut", true)
		_trier(v, j)
		for i in v.size():
			v[i].mission = "assaut" if i < 2 or v[i].caractere == "fou" else "appui"
		_t_man = 6.0
		return
	var cache := sans_voir > 1.8 or _immobile > 5.0
	if cache and _t_grenade <= 0.0:
		var l := v.filter(func(p): return p.peut_lancer(vu))
		if not l.is_empty():
			var p: Pirate = l[randi() % l.size()]
			_changer("deloger")
			if voix != p:
				dire(voix, "deloger", true, p)
			p.mission = "grenade"
			_t_grenade = randf_range(8.0, 12.0)
			_t_man = 4.2
			_flanqueurs(v, j, 1, p)
			return
	if v.size() >= 2 and (manoeuvre != "deborder" or randf() < 0.4):
		_changer("deborder")
		var f := _flanqueurs(v, j, 1 if v.size() < 4 else 2, null)
		if f:
			dire(voix if voix != f else f, "deborder" if voix != f else "flanc", false, f)
		_t_man = randf_range(6.0, 8.5)
		return
	# avancer par bonds : une moitié court pendant que l'autre tire
	_changer("bonds")
	_bond += 1
	if v.size() > 1:
		dire(voix, "bonds")
	for i in v.size():
		v[i].mission = "avance" if (i + _bond) % 2 == 0 and v[i].assurance() > 0.4 else "appui"
	_t_man = randf_range(3.4, 5.0)


func _changer(m: String) -> void:
	manoeuvre = m


func _trier(v: Array[Pirate], j: Joueur) -> void:
	v.sort_custom(func(a, b): return a.global_position.distance_squared_to(j.global_position) * (1.6 - a.assurance()) < b.global_position.distance_squared_to(j.global_position) * (1.6 - b.assurance()))


## Les plus décidés passent par le côté, chacun le sien.
func _flanqueurs(v: Array[Pirate], j: Joueur, n: int, sauf: Pirate) -> Pirate:
	var l := v.filter(func(p): return p != sauf and not p.ferrailleur and not p.fixe and p.assurance() > 0.38)
	l.sort_custom(func(a, b): return a.assurance() > b.assurance())
	var premier: Pirate = null
	for i in mini(n, l.size()):
		var p: Pirate = l[i]
		p.mission = "flanc"
		var d := p.global_position - j.global_position
		var regard := -j.camera.global_basis.z
		p.cote = 1.0 if regard.cross(d).y > 0.0 else -1.0
		if i == 1:
			p.cote *= -1.0
		if premier == null:
			premier = p
	return premier


func fin_de_recherche(p: Pirate) -> void:
	if not contact:
		return
	contact = false
	_seul = false
	manoeuvre = ""
	dire(p, "abandon")
	for m in vivants():
		m.reprendre_poste()


## Un messager est arrivé : tout le monde se cache et attend.
func tendre_embuscade(p: Vector3, messager: Pirate) -> void:
	if contact:
		return
	embuscade = true
	vu = p
	var v := vivants()
	if v.is_empty():
		return
	var chef := meneur()
	dire(chef if chef else messager, "embuscade", true)
	# par où il va entrer : on suit le chemin jusqu'à lui, et on s'arrête à portée de tir
	var seuil := p
	var ici := v[0].global_position
	var reste := 13.0
	for q in Carte.chemin(v[0], ici, p):
		var d := ici.distance_to(q)
		if d >= reste:
			seuil = ici.lerp(q, reste / d)
			break
		reste -= d
		ici = q
	for m in v:
		m.se_poster(seuil)
