class_name LieuMemoire
extends Node3D
## Un endroit qui se souvient : un anneau d'or au sol, à peine visible. Quand Soren a la Mémoire et se tient dedans, le bouton du second pouvoir devient le sien.
## L'origine est au sol.

@export var rayon := 12.0
## Dit une fois, quand Soren a la Mémoire et s'approche.
@export var phrase := ""
## La Mémoire tient plus longtemps ici, si ce n'est pas zéro.
@export var duree := 0.0
var _region: Region
var _dit := false
var _avant := false
var _anneau: MeshInstance3D
var _m: StandardMaterial3D
var _t := 0.0


func _ready() -> void:
	add_to_group("lieux_memoire")
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_m = StandardMaterial3D.new()
	_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_m.vertex_color_use_as_albedo = true
	_anneau = MeshInstance3D.new()
	_anneau.mesh = _dessin(minf(rayon * 0.5, 3.6))
	_anneau.material_override = _m
	_anneau.position.y = 0.06
	_anneau.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_anneau)


## Douze arcs d'or et trois signes : un cadran sans aiguilles.
static func _dessin(r: float) -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var trait_ := func(r0: float, r1: float, a0: float, a1: float, c: Color) -> void:
		var n := maxi(1, int((a1 - a0) * 8.0))
		for i in n:
			var a := lerpf(a0, a1, float(i) / n)
			var e := lerpf(a0, a1, float(i + 1) / n)
			for q: Vector2 in [Vector2(r0, a), Vector2(r1, a), Vector2(r1, e), Vector2(r0, a), Vector2(r1, e), Vector2(r0, e)]:
				s.set_color(c)
				s.add_vertex(Vector3(cos(q.y) * q.x, 0, sin(q.y) * q.x))
	var or_ := Color("ffd27a")
	for i in 12:
		trait_.call(r - 0.07, r, TAU * i / 12.0 + 0.05, TAU * (i + 1) / 12.0 - 0.05, or_)
		trait_.call(r * 0.80, r * 0.92, TAU * i / 12.0 - 0.02, TAU * i / 12.0 + 0.02, or_)
	trait_.call(r * 0.55, r * 0.55 + 0.05, 0.0, TAU, or_)
	return s.commit()


func centre() -> Vector3:
	return global_position + Vector3(0, 0.4, 0)


func fiche() -> Array:
	return ["lieu_memoire", "Un endroit qui se souvient", "Le temps s'est usé ici : il laisse voir ce qu'il y avait avant. " + ("La Mémoire peut le rejouer." if _region and _region.memoire else "Il te manque de quoi regarder.")]


func contient(p: Vector3) -> bool:
	var d := p - global_position
	return Vector2(d.x, d.z).length() < rayon and d.y > -6.0 and d.y < 60.0


func _physics_process(dt: float) -> void:
	_t += dt
	var j := _region.joueur
	var d := j.global_position.distance_to(global_position)
	if d > 70.0:
		return
	var la := contient(j.global_position)
	var f := (0.75 + 0.2 * sin(_t * 2.0)) if _region.memoire and la else (0.42 if _region.memoire else 0.20 + 0.05 * sin(_t))
	_m.albedo_color = Color(1, 1, 1, f)
	_anneau.rotation.y += dt * (0.35 if _region.memoire and la else 0.05)
	if la and not _dit and d < minf(rayon, 7.0):
		_dit = true
		if not _region.memoire:
			_region.hud.dire("Un anneau pâle, au sol. L'air tremble un peu au-dessus, comme s'il hésitait entre deux heures.", 4.5)
		elif phrase != "":
			_region.hud.dire(phrase, 4.5)
