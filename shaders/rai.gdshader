shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Rai de lumière : un cône très léger, plus fort en haut, invisible sur ses bords et de tout près.
uniform vec3 teinte = vec3(0.75, 1.0, 0.62);
uniform float force = 0.20;
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float bord = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.8);
	float h = 1.0 - UV.y;
	float raies = 0.72 + 0.28 * sin(atan(pm.x - NODE_POSITION_WORLD.x, pm.z - NODE_POSITION_WORLD.z) * 9.0 + TIME * 0.21);
	float loin = smoothstep(1.5, 9.0, -VERTEX.z);
	ALBEDO = teinte * bord * force * raies * loin * smoothstep(0.0, 0.55, h) * (0.45 + 0.55 * h);
}
