shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, fog_disabled;
uniform vec3 teinte : source_color = vec3(0.56, 0.91, 1.0);
uniform float force = 0.6;
void fragment() {
	float r = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.5);
	vec2 g = abs(fract(UV * vec2(28.0, 14.0)) - 0.5);
	float t = smoothstep(0.46, 0.5, max(g.x, g.y));
	ALBEDO = teinte * (r * 0.9 + t * 0.35 + 0.03) * force;
}
