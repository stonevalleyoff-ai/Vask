shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// Le fil du Grappin : deux brins d'or tressés, l'un clair, l'autre plus sombre.
uniform float longueur = 10.0;

void fragment() {
	float s = fract(UV.y * longueur * 3.2 + UV.x * 2.0);
	vec3 c = mix(vec3(0.66, 0.40, 0.12), vec3(1.0, 0.80, 0.36), smoothstep(0.10, 0.16, s) - smoothstep(0.62, 0.68, s));
	c = mix(c, vec3(1.0, 0.95, 0.72), smoothstep(0.28, 0.32, s) - smoothstep(0.40, 0.44, s));
	ALBEDO = c;
}
