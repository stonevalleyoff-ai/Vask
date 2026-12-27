// Ce que partagent les matières de roche : réglages, relief sous la lampe, ombres de la lampe.
#include "res://shaders/sous_sol.gdshaderinc"
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float energie : hint_range(0.0, 1.0) = 0.0;
uniform vec4 lueur = vec4(0.0, -999.0, 0.0, 0.0);
uniform vec3 lueur_teinte = vec3(1.0);
uniform float sombre : hint_range(0.0, 1.0) = 0.0;
uniform vec3 jour = vec3(1.0, 1.0, 0.66);
uniform sampler2D carte : filter_nearest, repeat_disable;     // ce que voit l'œil de la lampe
uniform float ombres : hint_range(0.0, 1.0) = 0.0;

// le grain de la roche accroche la lumière rasante
vec3 relief(vec3 p, vec3 n, float h) {
	vec3 px = dFdx(p);
	vec3 py = dFdy(p);
	vec3 a = cross(py, n);
	vec3 b = cross(n, px);
	float det = dot(px, a);
	return normalize(abs(det) * n - sign(det) * (dFdx(h) * a + dFdy(h) * b));
}

float ombre_portee(vec3 p, vec3 n, vec2 ecran) {
	vec3 v = p + n * 0.05 - lampe.xyz;
	float z = dot(v, lampe_z.xyz);
	vec2 u = vec2(dot(v, lampe_x), -dot(v, lampe_y)) / (max(z, 0.05) * OUVERTURE) * 0.5 + 0.5;
	float l = length(v);
	float seuil = l - 0.06 - l * 0.016;
	float t = 6.283 * fract(52.98 * fract(dot(ecran, vec2(0.0671, 0.00584))));
	vec2 r = vec2(cos(t), sin(t)) * 0.0024;
	vec2 q = vec2(-r.y, r.x) * 0.55;
	float s = step(seuil, lire_distance(textureLod(carte, u + r, 0.0))) + step(seuil, lire_distance(textureLod(carte, u - r, 0.0)));
	s += step(seuil, lire_distance(textureLod(carte, u + q, 0.0))) + step(seuil, lire_distance(textureLod(carte, u - q, 0.0)));
	return s * 0.25;
}
