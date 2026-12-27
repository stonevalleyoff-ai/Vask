shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// La pierre taillée des Oumé. uv.x : filet d'or, qui s'allume avec l'eau. uv2.y : là où la mousse a le droit de pousser.
#define TAILLE
#include "res://shaders/dessin_sous_sol.gdshaderinc"
