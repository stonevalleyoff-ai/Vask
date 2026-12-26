shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 teinte = vec3(0.92, 0.66, 0.40);
uniform float decal = 0.0;
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float a = texture(grain, vec2(pm.x * 0.16 + decal, pm.y * 0.022 + TIME * 0.55)).r;
	float b = texture(grain, vec2(pm.x * 0.55 - decal, pm.y * 0.060 + TIME * 1.25)).g;
	float d = a * 0.65 + b * 0.55;
	float bord = smoothstep(0.0, 0.10, UV.x) * smoothstep(0.0, 0.10, 1.0 - UV.x);
	ALBEDO = teinte * (0.30 + 0.75 * d) * (0.75 + 0.35 * (1.0 - UV.y));
	ALPHA = smoothstep(0.34, 0.86, d) * 0.92 * bord * smoothstep(0.2, 1.4, -VERTEX.z);
}
