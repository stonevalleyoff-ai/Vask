shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Peinture murale oumée : l'image, la lumière du lieu rangée dans les points, et la lampe de Soren.
#include "res://shaders/sous_sol.gdshaderinc"
uniform sampler2D image : source_color, filter_linear_mipmap;
uniform float sombre = 0.0;
uniform vec4 lueur = vec4(0.0, -999.0, 0.0, 0.0);
uniform vec3 lueur_teinte = vec3(1.0);
uniform vec3 joueur = vec3(0.0);
varying vec3 pm;
varying vec3 nm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = NORMAL;
}

void fragment() {
	vec3 c = texture(image, UV).rgb;
	vec3 l = COLOR.rgb * COLOR.rgb * 4.0 / 0.62;
	float f = dot(l, vec3(0.3, 0.5, 0.2));
	l = mix(l / max(f, 0.01), vec3(1.0), 0.55) * (0.95 * f / (1.0 + 0.95 * f));
	l = max(l, vec3(0.24, 0.26, 0.34));
	l += vec3(1.0, 0.92, 0.78) * faisceau(pm) * 0.42 + feux(pm, nm);
	vec3 v = lueur.xyz - pm;
	float a = max(0.0, 1.0 - length(v) / 11.0);
	l += lueur_teinte * lueur.w * a * a;
	ALBEDO = c * l * (1.0 - 0.9 * sombre);
}
