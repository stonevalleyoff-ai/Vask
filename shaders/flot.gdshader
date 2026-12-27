shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
// Eau qui court. uv.x : mètres le long du courant, uv.y : en travers. COLOR : lumière du lieu (sur 3), a : raideur, 1 pour une chute.
// front : jusqu'où l'eau est arrivée. fin : d'où elle s'est retirée.
#include "res://shaders/sous_sol.gdshaderinc"
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float front = 0.0;
uniform float fin = -10.0;
uniform float sens = 1.0;

varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float v = 0.30 + 0.35 * COLOR.a;
	float a = texture(grain, vec2(UV.x * 0.055 - TIME * v * 0.55, UV.y * 0.30)).r;
	float b = texture(grain, vec2(UV.x * 0.055 - TIME * v * 0.8, UV.y * 0.75 + a * 0.10)).b;
	float c = texture(grain, vec2(UV.x * 0.260 - TIME * v * 1.7, UV.y * 1.6)).g;
	float bord = pow(abs(UV.y * 2.0 - 1.0), 5.0);
	float tete = smoothstep(front - 3.0, front, UV.x);
	float ecume = clamp(smoothstep(0.66, 1.0, 1.0 - b) * 0.55 + bord * 0.5 + tete + COLOR.a * (0.25 + 0.9 * smoothstep(0.35, 0.75, c)), 0.0, 1.0);
	vec3 l = COLOR.rgb * 3.0 + 0.06 + vec3(1.0, 0.92, 0.78) * faisceau(pm) * 0.16;
	ALBEDO = l * (vec3(0.035, 0.20, 0.22) + vec3(0.12, 0.26, 0.24) * a + vec3(0.72, 0.95, 0.90) * ecume * 0.85);
	ALPHA = clamp(0.66 + 0.34 * ecume - bord * 0.35, 0.0, 1.0) * smoothstep(front, front - 0.8, UV.x) * smoothstep(fin, fin + 1.5, UV.x);
}
