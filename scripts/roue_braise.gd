extends Node3D
## La roue à braise des Forges : elle trempe dans le lac et monte le feu. Un tour en une minute et demie, par à-coups, comme une vieille horloge.
@export var tour := 90.0
var _a := 0.0
var _v := 0.0


func _process(dt: float) -> void:
	# elle peine, puis elle lâche
	var t := Time.get_ticks_msec() * 0.001
	_v = lerpf(_v, TAU / tour * (0.35 + 1.3 * smoothstep(-0.2, 0.8, sin(t * 0.9))), minf(1.0, dt * 2.0))
	_a = fmod(_a + _v * dt, TAU)
	rotation.z = _a
