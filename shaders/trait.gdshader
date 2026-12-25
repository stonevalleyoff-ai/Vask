shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Poussière qui défile le long du vaisseau. INSTANCE_CUSTOM : x, y, départ, éclat.
uniform float avance = 0.0;
uniform float longueur = 1.4;
uniform vec3 teinte : source_color = vec3(1.0, 0.95, 0.82);
uniform vec2 centre = vec2(0.0);
varying float a;
void vertex() {
	float z = mod(INSTANCE_CUSTOM.z * 180.0 + avance * (0.8 + 0.4 * INSTANCE_CUSTOM.w), 180.0) - 172.0;
	vec2 p = (INSTANCE_CUSTOM.xy - 0.5) * vec2(110.0, 74.0);
	p = mod(p - centre + vec2(55.0, 37.0), vec2(110.0, 74.0)) - vec2(55.0, 37.0) + centre;
	VERTEX = vec3(p + VERTEX.xy * 0.06, z + VERTEX.z * longueur);
	a = (0.25 + 0.75 * INSTANCE_CUSTOM.w) * smoothstep(-172.0, -120.0, z);
}
void fragment() { ALBEDO = teinte * a; ALPHA = a; }
