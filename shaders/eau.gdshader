shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
// Bassin : reflet du plafond, éclats qui bougent, bord qui se perd dans le sol.
#include "res://shaders/sous_sol.gdshaderinc"
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 fond = vec3(0.02, 0.16, 0.20);
uniform vec3 reflet = vec3(0.45, 1.0, 0.85);
uniform bool rond = true;
uniform bool dessin = false;
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 u = pm.xz * 0.11;
	float a = texture(grain, u + vec2(TIME * 0.012, TIME * 0.009)).r;
	float b = texture(grain, u * 1.7 - vec2(TIME * 0.010, TIME * 0.015) + a * 0.12).b;
	float rase = pow(1.0 - clamp(abs((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).y), 0.0, 1.0), 2.5);
	float r = length(UV - 0.5) * 2.0;
	ALBEDO = fond + reflet * (rase * 0.42 + smoothstep(0.82, 1.0, 1.0 - b) * 0.55 + (a - 0.5) * 0.12);
	// la lampe accroche les rides, et l'eau s'éclaire quand un tir passe au ras
	float f = faisceau(pm);
	ALBEDO += vec3(1.0, 0.92, 0.78) * f * (0.010 + 0.16 * smoothstep(0.70, 1.0, 1.0 - b) * (0.3 + a)) + fond * feux(pm, vec3(0.0, 1.0, 0.0)) * 2.0;
	ALPHA = (0.62 + 0.3 * rase) * (rond ? 1.0 - smoothstep(0.90, 1.0, r) : 1.0);
	if (dessin && !rond) {
		// grand bassin : deux bleus par larges nappes, des reflets qui glissent, un trait clair le long des murs
		float n1 = texture(grain, pm.xz * 0.021 + vec2(TIME * 0.004, TIME * 0.003) + a * 0.02).r;
		float n2 = texture(grain, pm.xz * 0.050 + vec2(-TIME * 0.007, TIME * 0.005) + a * 0.03).b;
		vec3 c = mix(fond, reflet * 0.62, smoothstep(0.46, 0.49, n1) * 0.55 + smoothstep(0.58, 0.61, n1) * 0.35);
		c += vec3(0.18, 0.30, 0.34) * (1.0 - smoothstep(0.03, 0.08, n2)) * smoothstep(0.45, 0.55, a);
		c += vec3(0.08, 0.17, 0.21) * smoothstep(0.35, 0.40, rase);
		ALBEDO = c + vec3(1.0, 0.92, 0.78) * f * 0.045 + reflet * feux(pm, vec3(0.0, 1.0, 0.0)) * 0.8;
		ALPHA = 0.84 + 0.12 * rase;
	} else if (dessin) {
		// clair au bord, profond au milieu, par paliers ; de larges reflets qui glissent
		float bord = r + (a - 0.5) * 0.10;
		vec3 c = mix(reflet, fond, 1.0 - smoothstep(0.50, 0.56, bord) * 0.5 - smoothstep(0.76, 0.81, bord) * 0.5);
		float large = texture(grain, pm.xz * 0.055 + vec2(TIME * 0.006, -TIME * 0.004) + a * 0.03).b;
		c += vec3(0.20, 0.34, 0.38) * (1.0 - smoothstep(0.03, 0.09, large)) * (0.35 + 0.65 * smoothstep(0.45, 0.60, a));
		c += vec3(0.10, 0.20, 0.24) * rase;
		c = mix(c, vec3(0.72, 0.90, 0.92), smoothstep(0.925, 0.94, bord) * 0.8);
		ALBEDO = c + vec3(1.0, 0.92, 0.78) * f * 0.05 + reflet * feux(pm, vec3(0.0, 1.0, 0.0)) * 0.8;
		ALPHA = (0.90 + 0.08 * rase) * (1.0 - smoothstep(0.965, 0.985, bord));
	}
}
