class_name Digicode
extends Console
## Serrure à quatre chiffres de l'armurerie. Le code est dans un message de la salle radio.

@export var bloc := ""
var _saisie: Array = []
var _cases: Label
var _aide: Label


func _utile() -> bool:
	return not bloc in region._ouverts


func _construire() -> void:
	_saisie.clear()
	texte("ARMURERIE", 34, Color("f4e26a"))
	_cases = texte("_  _  _  _", 56, Color("8fe9ff"))
	_aide = texte("Quatre chiffres. Un mot est griffonné à côté : « Dans l'ordre où ils les disent. »", 21, Color("bfd9d9"))
	if region.radio:
		texte("Message gardé par la visière : « ...il me faut sept hommes... tu en as déjà perdu deux... laisse-moi neuf jours... tu en as quatre... »", 21, Color("f4e26a"))
	var g := GridContainer.new()
	g.columns = 5
	g.add_theme_constant_override("h_separation", 12)
	g.add_theme_constant_override("v_separation", 12)
	g.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_panneau.add_child(g)
	for c in [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]:
		bouton(str(c), g, taper.bind(c), Vector2(110, 84))
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 12)
	_panneau.add_child(h)
	bouton("Effacer", h, func(): _saisie.clear(); _montrer(), Vector2(220, 70))
	bouton("Quitter", h, fermer, Vector2(220, 70))


func _montrer() -> void:
	var t: Array[String] = []
	for i in 4:
		t.append(str(_saisie[i]) if i < _saisie.size() else "_")
	_cases.text = "  ".join(t)


func taper(c: int) -> void:
	if _saisie.size() >= 4:
		return
	_saisie.append(c)
	_montrer()
	Sons.jouer("scan", -14.0, 1.0 + c * 0.06)
	if _saisie.size() < 4:
		return
	if _saisie == PosteRadio.CODE:
		Sons.jouer("porte", -3.0)
		region.ouvrir_raccourci(bloc)
		fermer()
		region.hud.dire("L'armurerie est ouverte.", 3.0)
	else:
		Sons.jouer("ricoche", -8.0, 0.6)
		_aide.text = "Refusé." if region.radio else "Refusé. Quelqu'un doit bien donner ce code quelque part."
		await get_tree().create_timer(0.7).timeout
		if ouverte:
			_saisie.clear()
			_montrer()
