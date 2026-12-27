shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled, depth_draw_opaque;
// Ce qui n'existe que dans le passé : une forme de lumière dorée, plus claire sur ses bords, traversée de fines lignes qui montent.
uniform vec3 teinte = vec3(1.0, 0.86, 0.48);
uniform float force = 1.0;
uniform float plein = 0.34;
varying vec3 pm;
varying vec3 nm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

void fragment() {
	float b = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	float s = fract(pm.y * 1.4 - TIME * 0.35);
	float l = smoothstep(0.90, 0.96, s) * step(abs(nm.y), 0.7);
	vec2 g = abs(fract(pm.xz * 0.5) - 0.5);
	l += smoothstep(0.475, 0.49, max(g.x, g.y)) * step(0.7, abs(nm.y));
	float bord = smoothstep(0.35, 0.95, b);
	ALBEDO = mix(teinte, vec3(1.0), 0.25 * bord + 0.35 * l);
	ALPHA = clamp(plein + 0.45 * bord + 0.40 * l, 0.0, 0.95) * force;
}
