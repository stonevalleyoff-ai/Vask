shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Rayon de lumière dans la poussière. UV.y : 0 à la source, 1 au bout.
uniform vec3 teinte : source_color = vec3(1.0, 0.88, 0.70);
uniform float force = 0.16;
varying vec3 nv;
void fragment() {
	float b = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float l = pow(1.0 - UV.y, 1.3) * smoothstep(0.0, 0.05, UV.y);
	ALBEDO = teinte;
	ALPHA = force * l * smoothstep(0.05, 0.85, b);
}
