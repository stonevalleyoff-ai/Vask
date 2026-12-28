shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Le socle oumé d'où monte l'hologramme : des cercles gravés dans la lumière, qui tournent lentement.
uniform vec3 teinte = vec3(0.3, 0.9, 0.85);
uniform float force = 1.0;

float cercle(float r, float a, float e) {
	return 1.0 - smoothstep(e, e + max(fwidth(r), 0.0005) * 1.5, abs(r - a));
}

void fragment() {
	vec2 q = (UV - 0.5) * 2.0;
	float r = length(q);
	float a = atan(q.y, q.x);
	float c = cercle(r, 0.97, 0.002) + 0.8 * cercle(r, 0.90, 0.001);
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float seg = smoothstep(0.0, 0.05, sin(a * (3.0 + 2.0 * k) + TIME * (0.12 - 0.09 * k) + k) + 0.25);
		c += 0.7 * cercle(r, 0.80 - 0.17 * k, 0.0025) * seg;
	}
	// une graduation tout autour
	c += 0.55 * step(0.905, r) * step(r, 0.945) * smoothstep(0.90, 0.97, cos(a * 72.0));
	c += 0.05 * (1.0 - smoothstep(0.0, 1.0, r));
	ALBEDO = teinte * c * force;
}
