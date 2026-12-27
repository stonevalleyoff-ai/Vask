class_name Blessure
extends Control
## Les coups reçus, vus de l'intérieur du casque : un éclat rouge du côté d'où vient le tir, le verre qui se fêle,
## les bords qui se ferment et battent comme un cœur. Moins Soren a de vie, plus tout est marqué.

## Part de vie sous laquelle le verre se fêle une fois de plus.
const SEUILS := [0.72, 0.50, 0.32, 0.17]
## Part de vie où les bords commencent à rougir, et celle où le cœur s'entend battre dans l'image.
const ROUGE := 0.68
const COEUR := 0.38

static var _grain: ImageTexture

var joueur: Joueur
var visiere: Control
var _fond := ColorRect.new()
var _m := ShaderMaterial.new()
var _coup := 0.0
var _manque := 0.0
var _phase := 0.0
var _temps := 0.0
var _hoquet := 4.0
var _heurt := 0.0
var _felures: Array = []            # {seuil, traits, age, a}


func _ready() -> void:
	if _grain == null:
		var b := FastNoiseLite.new()
		b.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		b.frequency = 0.045
		b.fractal_octaves = 3
		_grain = ImageTexture.create_from_image(b.get_seamless_image(128, 128))
	_m.shader = load("res://shaders/degats.gdshader")
	_m.set_shader_parameter("bruit", _grain)
	_fond.material = _m
	_fond.show_behind_parent = true
	_fond.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fond.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fond.visible = false
	add_child(_fond)


func suivre(j: Joueur, v: Control) -> void:
	joueur = j
	visiere = v
	_manque = _creux()
	j.touche.connect(_touche)
	j.mort.connect(func():
		_coup = 0.0
		_felures.clear()
		queue_redraw())


func _part() -> float:
	return clampf(joueur.energie / joueur.energie_max, 0.0, 1.0)


func _creux() -> float:
	return clampf((ROUGE - _part()) / (ROUGE - 0.06), 0.0, 1.0)


## force : la part de vie qui vient de partir. ou : x à droite, y derrière lui.
func _touche(force: float, ou: Vector2) -> void:
	var m := _creux()
	_coup = clampf(maxf(_coup, 0.34 + force * 2.2 + m * 0.42), 0.0, 1.25)
	_heurt = clampf(0.10 + force * 0.9 + m * 0.12, 0.1, 0.4)
	_m.set_shader_parameter("cote", ou.normalized() if ou != Vector2.ZERO else Vector2.ZERO)
	_m.set_shader_parameter("tour", 1.0 if ou == Vector2.ZERO else clampf(-ou.y, 0.0, 1.0) * 0.75)
	if force > 0.14 or m > 0.45:
		visiere.hoquet = 0.07 + 0.16 * m
	for s in SEUILS:
		if _part() <= s and not _felures.any(func(f): return f.seuil == s and f.tient):
			_feler(s, ou)
			break


## Une fêlure part du bord du verre, du côté du coup : quelques longues branches, des fourches, deux ou trois ronds brisés.
func _feler(seuil: float, ou: Vector2) -> void:
	var d := ou if ou != Vector2.ZERO else Vector2.from_angle(randf() * TAU)
	if d.y < -0.6:
		d = Vector2(signf(d.x + randf_range(-0.4, 0.4)), randf_range(-0.9, 0.3))
	d = d.normalized().rotated(randf_range(-0.35, 0.35))
	var k := minf(0.80 / maxf(0.01, absf(d.x)), 0.74 / maxf(0.01, absf(d.y)))
	var o := size * (Vector2(0.5, 0.5) + d * k * 0.5)
	var grand := size.y * (0.15 + 0.15 * (1.0 - seuil))
	var traits: Array = []
	var n := 7 + randi() % 4
	var a0 := randf() * TAU
	var bouts: Array = []
	for i in n:
		var a := a0 + TAU * i / n + randf_range(-0.25, 0.25)
		var l := grand * randf_range(0.45, 1.25)
		var pts := PackedVector2Array([o + Vector2.from_angle(a) * randf_range(2.0, 7.0)])
		var pas := 4 + randi() % 3
		for q in pas:
			a += randf_range(-0.28, 0.28)
			pts.append(pts[-1] + Vector2.from_angle(a) * l / pas)
			if q > 0 and randf() < 0.36:
				var b := a + (0.7 if randf() < 0.5 else -0.7) * randf_range(0.7, 1.3)
				var f := PackedVector2Array([pts[-1], pts[-1] + Vector2.from_angle(b) * l * randf_range(0.12, 0.24)])
				f.append(f[-1] + Vector2.from_angle(b + randf_range(-0.4, 0.4)) * l * 0.1)
				traits.append([f, 1.1])
		traits.append([pts, randf_range(1.5, 2.3)])
		bouts.append(pts)
	for c in 2 + int(seuil < 0.4):
		for i in n:
			if randf() < 0.62:
				var u: PackedVector2Array = bouts[i]
				var v: PackedVector2Array = bouts[(i + 1) % n]
				var g := mini(c + 1, mini(u.size(), v.size()) - 1)
				traits.append([PackedVector2Array([u[g], (u[g] + v[g]) * 0.5 + ((u[g] + v[g]) * 0.5 - o) * randf_range(0.02, 0.14), v[g]]), 1.2])
	_felures.append({"seuil": seuil, "traits": traits, "o": o, "age": 0.0, "a": 1.0, "tient": true})
	queue_redraw()


func _process(dt: float) -> void:
	if joueur == null:
		return
	_temps += dt
	var part := _part()
	_manque = lerpf(_manque, _creux(), 1.0 - exp(-4.0 * dt))
	_coup = maxf(0.0, _coup - dt * (1.5 - 0.7 * _manque))
	var pouls := 0.0
	if part < COEUR:
		# deux battements rapprochés, puis un silence ; plus vite quand la vie s'en va
		_phase = fmod(_phase + dt * lerpf(1.55, 0.95, part / COEUR), 1.0)
		pouls = exp(-pow((_phase - 0.12) / 0.07, 2.0)) + 0.6 * exp(-pow((_phase - 0.36) / 0.09, 2.0))
		_hoquet -= dt
		if part < 0.2 and _hoquet <= 0.0:
			_hoquet = randf_range(2.5, 6.0)
			visiere.hoquet = 0.09
	_fond.visible = _coup > 0.005 or _manque > 0.01
	if _fond.visible:
		_m.set_shader_parameter("coup", _coup)
		_m.set_shader_parameter("manque", _manque)
		_m.set_shader_parameter("pouls", pouls)
		_m.set_shader_parameter("ratio", size.x / maxf(1.0, size.y))
		_m.set_shader_parameter("temps", _temps)
	# le casque encaisse : ce qui est affiché dans la visière tressaute
	if _heurt > 0.0:
		_heurt -= dt
		visiere.position = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * maxf(0.0, _heurt) * 42.0 if joueur.secousses and _heurt > 0.0 else Vector2.ZERO
	for f in _felures.duplicate():
		if f.age < 0.2:
			f.age += dt
			queue_redraw()
		# l'armure se répare : la fêlure se referme
		if part > f.seuil + 0.05:
			f.tient = false
		if not f.tient:
			f.a -= dt * 1.2
			queue_redraw()
			if f.a <= 0.0:
				_felures.erase(f)


func _draw() -> void:
	for f in _felures:
		var k := clampf(f.age / 0.12, 0.15, 1.0)
		var flash := clampf(1.0 - f.age / 0.2, 0.0, 1.0)
		for t in f.traits:
			var pts := PackedVector2Array()
			for p in t[0]:
				pts.append(f.o + (p - f.o) * k)
			var om := PackedVector2Array()
			for p in pts:
				om.append(p + Vector2(1.4, 1.6))
			draw_polyline(om, Color(0.02, 0.03, 0.04, 0.42 * f.a), t[1] + 0.6, true)
			draw_polyline(pts, Color(0.86, 0.95, 1.0, (0.46 + 0.5 * flash) * f.a), t[1], true)
		draw_circle(f.o, 3.4, Color(0.92, 0.97, 1.0, (0.5 + 0.5 * flash) * f.a))
