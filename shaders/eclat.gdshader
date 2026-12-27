shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Éclats de lumière sur un carré. genre 0 : étoile de tir, 1 : onde, 2 : halo, 3 : braise laissée sur un mur, 4 : langue de feu.
uniform int genre = 0;
uniform bool face = true;
uniform vec3 teinte = vec3(1.0, 0.76, 0.30);
uniform float age : hint_range(0.0, 1.0) = 0.0;
uniform float force = 1.0;
uniform float graine = 0.0;
// Une lueur posée contre un mur serait coupée net par lui : on l'avance vers l'œil, sans changer sa taille à l'écran.
uniform float avance = 0.0;

float al(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
float br(vec2 q) {
	vec2 i = floor(q); vec2 f = fract(q); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(al(i), al(i + vec2(1, 0)), f.x), mix(al(i + vec2(0, 1)), al(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	if (face) {
		float e = length(MODEL_MATRIX[0].xyz);
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * e, INV_VIEW_MATRIX[1] * e, INV_VIEW_MATRIX[2] * e, MODEL_MATRIX[3]);
		float l = length(MODELVIEW_MATRIX[3].xyz);
		float k = 1.0 - min(e * avance, l * 0.6) / max(l, 0.01);
		MODELVIEW_MATRIX = mat4(vec4(k, 0.0, 0.0, 0.0), vec4(0.0, k, 0.0, 0.0), vec4(0.0, 0.0, k, 0.0), vec4(0.0, 0.0, 0.0, 1.0)) * MODELVIEW_MATRIX;
	}
}

void fragment() {
	vec2 u = UV * 2.0 - 1.0;
	float r = length(u);
	// jamais rien dans les coins du carré, quoi que calcule le téléphone
	if (r > 0.99) {
		discard;
	}
	float bord = clamp((0.99 - r) * 4.0, 0.0, 1.0);
	float a = atan(u.y, u.x);
	float v = 0.0;
	vec3 c = teinte;
	if (genre == 0) {
		// branches inégales, tirées au sort à chaque tir
		float k = br(vec2(a * 2.2 + graine * 7.0, graine)) * 0.7 + pow(abs(sin(a * 3.0 + graine * 5.0)), 5.0) * 0.6;
		float l = (0.26 + 0.74 * k) * (0.55 + 0.45 * (1.0 - age));
		v = pow(clamp(1.0 - r / max(l, 0.05), 0.0001, 1.0), 1.5) * 1.6;
		float co = pow(clamp(1.0 - r * 2.6, 0.0001, 1.0), 1.4);
		v = (v * 1.1 + co * co * 1.7) * (1.0 - age);
		c = mix(teinte, vec3(1.0), clamp(co * co * 1.1, 0.0, 0.85));
	} else if (genre == 1) {
		float R = 0.20 + 0.76 * sqrt(age);
		float e = 0.17 * (1.0 - age) + 0.012;
		v = clamp(1.0 - abs(r - R) / e, 0.0, 1.0) * (1.0 - age) * (0.7 + 0.5 * br(vec2(a * 5.0, graine * 9.0)));
	} else if (genre == 2) {
		v = pow(clamp(1.0 - r, 0.0001, 1.0), 2.4) * (1.0 - age);
	} else if (genre == 3) {
		// la marque blanchit, rougeoie puis s'éteint par plaques
		float n = br(u * 4.0 + graine * 13.0) * 0.6 + br(u * 9.0 + graine * 3.0) * 0.4;
		float m = (1.0 - smoothstep(0.25, 1.0, r + (n - 0.5) * 0.55));
		float ch = clamp(m * 1.5 - age * 1.35 - (1.0 - n) * 0.35 * age, 0.0, 1.0);
		c = mix(vec3(0.75, 0.10, 0.02), mix(teinte, vec3(1.0, 0.95, 0.8), 0.5), ch);
		v = ch * 1.25;
	}
	ALBEDO = max(c * v * force * bord, vec3(0.0));
}
