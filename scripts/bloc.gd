@tool
class_name Bloc
extends StaticBody3D
## Brique de niveau : la collision, et un dessin simple aux arêtes taillées.
## À la surface, les blocs qui ne bougent pas sont « nus » : leur dessin, bien plus riche, est fabriqué par outils/habillage.py.

enum Matiere { ROCHE, PALE, DORE, SOMBRE, COQUE, ROUILLE, VERRE, FERME }
## Couleur, deuxième couleur (éclats et débris), sorte de matière (voir shaders/decor.gdshader).
const COULEURS := {
	Matiere.ROCHE: [Color("2b3a44"), Color("5f8f96"), 3],
	Matiere.PALE: [Color("d2b799"), Color("a08a63"), 4],
	Matiere.DORE: [Color("c4803a"), Color("9c7122"), 4],
	Matiere.SOMBRE: [Color("3c4048"), Color("24272d"), 1],
	Matiere.COQUE: [Color("52627a"), Color("39465a"), 1],
	Matiere.ROUILLE: [Color("a4583a"), Color("6b3423"), 1],
	Matiere.VERRE: [Color("35535c"), Color("8fd0cb"), 3],
	Matiere.FERME: [Color("a32f28"), Color("ff7a59"), 1],
}
static var _materiaux := {}
static var _peint: ShaderMaterial

@export var taille := Vector3(4, 1, 4):
	set(v):
		taille = v
		_refaire()
@export var matiere := Matiere.ROCHE:
	set(v):
		matiere = v
		_refaire()
## Vrai : le bloc n'a que sa collision, son dessin est dans l'habillage de la salle.
@export var nu := false

var _dessin: MeshInstance3D
var _forme: CollisionShape3D


func _ready() -> void:
	_refaire()


static func _base(s: ShaderMaterial) -> ShaderMaterial:
	s.shader = load("res://shaders/decor.gdshader")
	s.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	s.set_shader_parameter("facettes", load("res://modeles/facettes.png"))
	return s


## Matière d'une seule couleur, pour n'importe quelle forme.
static func materiau(m: Matiere) -> ShaderMaterial:
	if not _materiaux.has(m):
		var c: Array = COULEURS[m]
		var s := _base(ShaderMaterial.new())
		s.set_shader_parameter("uni", true)
		s.set_shader_parameter("couleur", c[0])
		s.set_shader_parameter("sorte", c[2])
		_materiaux[m] = s
	return _materiaux[m]


## Matière qui lit sa couleur dans les points : habillages et boîtes taillées.
static func peint() -> ShaderMaterial:
	if _peint == null:
		_peint = _base(ShaderMaterial.new())
	return _peint


## Une boîte aux arêtes taillées, découpée en grandes plaques, avec des bandes claires si c'est une porte fermée.
static func boite(t: Vector3, m: Matiere) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := RandomNumberGenerator.new()
	r.seed = hash(t)
	var c: Color = COULEURS[m][0]
	var sorte: float = COULEURS[m][2] / 5.0
	var ch := clampf(minf(t.x, minf(t.y, t.z)) * 0.18, 0.02, 0.09)
	for axe in 3:
		for sens in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[axe] = sens
			var u := Vector3.ZERO
			u[(axe + 1) % 3 if axe != 0 else 2] = 1.0
			var v := Vector3.ZERO
			v[(axe + 2) % 3 if axe != 0 else 1] = 1.0
			var du := absf(t.dot(u))
			var dv := absf(t.dot(v))
			var nu_ := maxi(1, roundi(du / 2.6))
			var nv := maxi(1, roundi(dv / 2.6))
			for i in nu_:
				for j in nv:
					var o := n * (absf(t[axe]) * 0.5 - ch) + u * (du * ((i + 0.5) / nu_ - 0.5)) + v * (dv * ((j + 0.5) / nv - 0.5))
					var w := du / nu_ * 0.5
					var h := dv / nv * 0.5
					var col := c * r.randf_range(0.90, 1.08)
					if m == Matiere.FERME and (i + j) % 2 == 1:
						col = Color("d9c9a3")
					col.a = sorte
					_plaque(st, o, u, v, n, w, h, ch, col)
	return st.commit()


static func _plaque(st: SurfaceTool, o: Vector3, u: Vector3, v: Vector3, n: Vector3, w: float, h: float, ch: float, c: Color) -> void:
	var a := [Vector2(-w, -h), Vector2(w, -h), Vector2(w, h), Vector2(-w, h)]
	var b := [Vector2(-w + ch, -h + ch), Vector2(w - ch, -h + ch), Vector2(w - ch, h - ch), Vector2(-w + ch, h - ch)]
	var droit := u.cross(v).dot(n) > 0.0
	var clair := c.lightened(0.12)
	clair.a = c.a
	var tris := []
	tris.append([n, [b[0], b[1], b[2], b[3]], ch, ch, c])
	for i in 4:
		var k := (i + 1) % 4
		var bord: Vector2 = [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)][i]
		tris.append([(n + u * bord.x + v * bord.y).normalized(), [a[i], a[k], b[k], b[i]], 0.0, ch, clair])
	for q in tris:
		var p: Array[Vector3] = []
		for i in 4:
			var e: Vector2 = q[1][i]
			p.append(o + u * e.x + v * e.y + n * (q[2] if i < 2 else q[3]))
		for i in ([0, 2, 1, 0, 3, 2] if droit else [0, 1, 2, 0, 2, 3]):
			st.set_normal(q[0])
			st.set_color(q[4])
			st.set_uv(q[1][i])
			st.set_uv2(Vector2(w, h))
			st.add_vertex(p[i])


func _refaire() -> void:
	if not is_inside_tree():
		return
	if _forme == null:
		_forme = CollisionShape3D.new()
		_forme.shape = BoxShape3D.new()
		add_child(_forme)
	(_forme.shape as BoxShape3D).size = taille
	if nu and not Engine.is_editor_hint():
		return
	if _dessin == null:
		_dessin = MeshInstance3D.new()
		add_child(_dessin)
	_dessin.mesh = boite(taille, matiere)
	_dessin.material_override = peint()
	# les petits blocs ne se dessinent que de près
	var l := taille.length()
	_dessin.visibility_range_end = 24.0 + l * 16.0 if l < 5.0 else 0.0


## Fait disparaître le bloc (portes).
func ouvrir() -> void:
	visible = false
	_forme.set_deferred("disabled", true)


func fermer() -> void:
	visible = true
	_forme.set_deferred("disabled", false)
