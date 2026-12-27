shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Rai de lumière : un cône léger, plus fort en haut, invisible sur ses bords et de tout près.
// Des lames de lumière, là où le verre est fêlé, et un peu de brume qui descend dedans.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 teinte = vec3(0.75, 1.0, 0.62);
uniform float force = 0.20;
uniform float hauteur = 30.0;
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float bord = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.7);
	float h = 1.0 - UV.y;
	float a = atan(pm.x - NODE_POSITION_WORLD.x, pm.z - NODE_POSITION_WORLD.z);
	float lames = texture(grain, vec2(a * 0.477, 0.31 + TIME * 0.0035 + NODE_POSITION_WORLD.x * 0.13)).b;
	lames = 0.30 + 1.15 * smoothstep(0.10, 0.62, lames);
	float brume = texture(grain, vec2(a * 0.159 + TIME * 0.006, pm.y * 0.021 + TIME * 0.013)).r;
	float loin = smoothstep(1.5, 9.0, -VERTEX.z);
	ALBEDO = teinte * bord * force * 1.25 * lames * (0.55 + 0.9 * brume) * loin * smoothstep(0.0, 0.55, h) * (0.45 + 0.55 * h);
}
