class_name Cite
extends Canyon
## La cité suspendue : un seul gouffre, trois étages. L'air change avec la hauteur de Soren, sans aucune porte :
## en haut le soleil et le vent, au milieu la brume blanche, en bas l'ombre froide et presque le silence.

## Pour chaque étage, du plus haut au plus bas : sa hauteur, la couleur et la densité de la brume, la lumière d'ambiance, sa force, le vent (dB).
const ETAGES := [
	[23.0, Color(0.70, 0.84, 0.92), 0.0026, Color(0.58, 0.66, 0.90), 0.56, -17.0],
	[5.0, Color(0.78, 0.87, 0.92), 0.0058, Color(0.58, 0.66, 0.84), 0.54, -25.0],
	[-14.0, Color(0.14, 0.26, 0.34), 0.0120, Color(0.34, 0.48, 0.66), 0.46, -38.0]]
var _brouillard: Environment
var _h := 99.0


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	_brouillard = ($Environnement as WorldEnvironment).environment
	if direct:
		# l'essai donne aussi l'Ancre : une terrasse en hauteur ne s'atteint qu'avec elle
		donner_ancre()
		# au bout du tunnel, le gouffre : on arrive en le regardant
		joueur.orienter(PI / 2.0)


func _physics_process(dt: float) -> void:
	super(dt)
	var y := joueur.global_position.y
	_h = y if _h > 90.0 else lerpf(_h, y, 1.0 - exp(-dt * 1.6))
	var i := 0 if _h > ETAGES[1][0] else 1
	var a: Array = ETAGES[i]
	var b: Array = ETAGES[i + 1]
	var k := smoothstep(0.0, 1.0, clampf((a[0] - _h) / (a[0] - b[0]), 0.0, 1.0))
	_brouillard.fog_light_color = a[1].lerp(b[1], k)
	_brouillard.fog_density = lerpf(a[2], b[2], k)
	_brouillard.ambient_light_color = a[3].lerp(b[3], k)
	_brouillard.ambient_light_energy = lerpf(a[4], b[4], k)
	Sons.ambiance.volume_db = lerpf(Sons.ambiance.volume_db, lerpf(a[5], b[5], k), 1.0 - exp(-dt * 1.2))
