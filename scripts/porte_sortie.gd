class_name PorteSortie
extends PortePont
## La porte du temple, vue du dedans. Elle laisse entrer, mais pas sortir avec un bocal : dès que Soren tient la Mémoire, elle se ferme, jusqu'à ce que la Doyenne soit d'accord.

const DITS := ["« Ah non. On ne sort pas avec ça. »", "« La Doyenne veut vous voir. En bas. Oui, le puits. »", "« J'ai tout mon temps. J'ai été faite pour ça. »"]
var _n := 0
var _ferme := false
var _adieu := false


func _ready() -> void:
	besoin = 0
	super()
	_k = 1.0
	_corps.get_child(0).disabled = true
	_tourner()


func _tourner() -> void:
	for i in 2:
		_battants[i].rotation.y = (1.0 if i == 0 else -1.0) * smoothstep(0.0, 1.0, _k) * 1.75


func _physics_process(dt: float) -> void:
	var veut := _region.memoire and not _region.fait("doyenne")
	if veut != _ferme:
		_ferme = veut
		Sons.jouer_ici("porte", global_position, 4.0, 0.55)
		_corps.get_child(0).set_deferred("disabled", not veut)
	_k = move_toward(_k, 0.0 if _ferme else 1.0, dt * 0.9)
	_tourner()
	for t in _lampes:
		t.albedo_color = Color("d0402f") if _ferme else Color("ffb84a")
	_dit -= dt
	var d := _region.joueur.global_position.distance_to(global_position)
	if d > 6.0 or _dit > 0.0:
		return
	if _ferme:
		_region.hud.dire(DITS[_n % DITS.size()], 3.6)
		Repetiteur.syllabes(self, "né-né-ti-sou-va", 0.7, 2.0)
		_n += 1
		_dit = 4.4
	elif _region.fait("doyenne") and not _adieu:
		_adieu = true
		_region.hud.dire("« … Elle a dit oui ? Bon. Bonne soirée. Essuyez vos pieds aussi en sortant. »", 4.5)
		Repetiteur.syllabes(self, "bon-ti-so-ra", 0.7, 2.0)
