shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// Le rond d'une goutte qui vient de toucher le sol : il s'élargit et s'efface (scripts/solitude.gd).
uniform float t = 0.0;

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float a = (1.0 - smoothstep(0.0, 0.10, abs(r - 0.15 - 0.8 * t))) * (1.0 - t) * (1.0 - t);
	ALBEDO = vec3(0.50, 0.72, 0.90);
	ALPHA = a * 0.75;
}
