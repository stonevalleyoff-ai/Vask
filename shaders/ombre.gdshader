shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Double d'une bête ou d'un objet, vu seulement par l'œil de la lampe : il ne rend que sa distance.
#include "res://shaders/sous_sol.gdshaderinc"

void fragment() {
	ALBEDO = code_distance(length(VERTEX));
}
