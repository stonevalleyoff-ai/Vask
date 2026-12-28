class_name Ouie
extends RefCounted
## Les bruits qui comptent. Ceux qui chassent à l'oreille sont dans le groupe « oreilles » et reçoivent entendre(p, force).
## Les pirates en font partie : ils vont voir l'endroit du bruit. force x 46 : à combien de mètres ils l'entendent, moins derrière un mur.
## Ordre de force : pas 0.3, tir 0.5, tir chargé 0.75, pierre lancée 0.9, cristal qui sonne 1.0.


static func faire(n: Node, p: Vector3, force: float) -> void:
	if n.is_inside_tree():
		n.get_tree().call_group("oreilles", "entendre", p, force)
