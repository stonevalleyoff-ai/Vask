shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// La carte : le sol quadrillé d'une salle, et ses murs de lumière qui s'éteignent vers le haut.
uniform vec3 teinte = vec3(0.3, 0.9, 0.85);
uniform float force = 1.0;           // 1 salle de la zone, bien moins pour les autres
uniform float bas = 0.0;
uniform float haut = 5.0;
uniform float monte = 1.0;           // la salle se construit de bas en haut
uniform float choisie = 0.0;
varying vec3 p;

void vertex() {
	p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float grille(vec2 q, float pas) {
	vec2 u = q / pas;
	vec2 l = fwidth(u);
	vec2 d = abs(fract(u - 0.5) - 0.5) / max(l, vec2(0.0001));
	return (1.0 - clamp(min(d.x, d.y), 0.0, 1.0)) * (1.0 - smoothstep(0.25, 0.6, max(l.x, l.y)));
}

void fragment() {
	float h = (p.y - bas) / max(0.1, haut - bas);
	float front = monte * 1.12 - 0.06;
	if (h > front) {
		discard;
	}
	float c;
	if (COLOR.r < 0.5) {
		c = 0.115 + 0.13 * grille(p.xz, 4.0) + 0.16 * choisie;
	} else {
		float v = COLOR.g;
		c = 0.34 * pow(1.0 - v, 2.2) + 0.045;
		c *= 0.86 + 0.14 * step(0.5, fract(p.y * 0.9 - TIME * 0.25));
		c += 0.10 * choisie * (1.0 - v);
	}
	// la nappe de lumière qui balaie l'hologramme
	c += 0.10 * exp(-pow((fract(TIME * 0.09) * 1.6 - 0.3 - fract(p.y * 0.004 + 0.5)) * 26.0, 2.0));
	c += step(monte, 0.995) * 0.9 * smoothstep(front - 0.10, front, h);
	ALBEDO = teinte * c * force;
}
