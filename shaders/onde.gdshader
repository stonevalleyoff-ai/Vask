shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Une onde de temps, montée des profondeurs de la planète : une coquille de lumière, vive sur les bords.
void fragment() {
	float b = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 3.0);
	ALBEDO = mix(vec3(0.10, 0.75, 0.62), vec3(0.75, 1.0, 0.95), b);
	ALPHA = 0.05 + 0.85 * b;
}
