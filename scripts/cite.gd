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
var _brouillard: Environment
var _h := 99.0


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	_brouillard = ($Environnement as WorldEnvironment).environment
	if direct:
		joueur.bottes = true
		joueur.orienter(PI / 2.0)
		for s in $Salles.get_children():
			if lieu != "" and s.code == lieu:
				joueur.global_position = s.depart
				joueur.reprise = s.depart
				joueur.orienter(s.lacet)
				joueur.reset_physics_interpolation()
	lieu = ""
	_trier.call_deferred()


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
	# l'Ancre en main, la trappe du puits s'ouvre : c'est le raccourci vers la cascade
	if ancre and has_node("CI16_Puits/Trappe"):
		$CI16_Puits/Trappe.queue_free()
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
