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
	// trois bleus à bord net, et de longues traînées d'écume qui filent avec le courant
	float ecume = clamp(smoothstep(0.655, 0.675, texture(grain, vec2(UV.x * 0.030 - TIME * v * 0.62, UV.y * 0.85 + a * 0.06)).r) * 0.8 + smoothstep(0.55, 0.62, bord) * 0.8 + tete + COLOR.a * (0.25 + 0.9 * smoothstep(0.50, 0.56, c)), 0.0, 1.0);
	vec3 lc = COLOR.rgb * 3.0;
	vec3 l = mix(lc, vec3(dot(lc, vec3(0.30, 0.50, 0.20))), 0.65) + 0.06 + vec3(1.0, 0.92, 0.78) * faisceau(pm) * 0.16;
	ALBEDO = l * (mix(mix(vec3(0.05, 0.20, 0.36), vec3(0.09, 0.32, 0.48), smoothstep(0.44, 0.47, a)), vec3(0.18, 0.48, 0.62), smoothstep(0.60, 0.63, a)) + vec3(0.42, 0.52, 0.55) * smoothstep(0.30, 0.45, ecume) * (0.55 + 0.45 * ecume));
	ALPHA = clamp(0.86 + 0.14 * ecume, 0.0, 1.0) * smoothstep(front, front - 0.8, UV.x) * smoothstep(fin, fin + 1.5, UV.x);
}
