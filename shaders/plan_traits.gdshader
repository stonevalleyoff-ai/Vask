shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// La carte : les arêtes de lumière. Leur épaisseur est celle de l'écran, quelle que soit la distance.
uniform vec3 teinte = vec3(0.3, 0.9, 0.85);
uniform float force = 1.0;
uniform float bas = 0.0;
uniform float haut = 5.0;
uniform float monte = 1.0;
uniform float choisie = 0.0;
uniform float epais = 2.2;           // en points de l'écran
varying float y;
varying float cote;

void vertex() {
	mat4 m = PROJECTION_MATRIX * MODELVIEW_MATRIX;
	vec4 a = m * vec4(VERTEX, 1.0);
	vec4 b = m * vec4(CUSTOM0.xyz, 1.0);
	y = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	cote = UV.x * 2.0 - 1.0;
	vec2 e = VIEWPORT_SIZE;
	float wa = max(a.w, 0.05);
	float wb = max(b.w, 0.05);
	vec2 d = (b.xy / wb - a.xy / wa) * e;
	d = length(d) > 0.001 ? normalize(d) : vec2(1.0, 0.0);
	d *= 1.0 - 2.0 * UV.y;           // vu de l'autre bout, le sens s'inverse
	vec2 n = vec2(-d.y, d.x);
	float l = (epais * (0.55 + 0.6 * COLOR.r) + 1.5 * choisie) * 0.5 + 0.7;
	a.xy += (n * cote * l - d * (1.0 - 2.0 * UV.y) * 0.4) * 2.0 / e * a.w;
	POSITION = a;
}

void fragment() {
	float h = (y - bas) / max(0.1, haut - bas);
	float front = monte * 1.12 - 0.06;
	if (h > front) {
		discard;
	}
	float c = COLOR.r * (1.0 - smoothstep(0.45, 1.0, abs(cote)));
	c += step(monte, 0.995) * 0.8 * smoothstep(front - 0.08, front, h);
	ALBEDO = (teinte * 0.85 + vec3(0.12) * COLOR.r) * c * force;
}
