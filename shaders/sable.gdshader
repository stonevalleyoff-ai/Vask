shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 teinte = vec3(0.92, 0.66, 0.40);
uniform float decal = 0.0;
uniform float horloge = 0.0;        // le temps du sable : il s'arrête quand l'Ancre le tient
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float a = texture(grain, vec2(pm.x * 0.11 + decal, pm.y * 0.0080 + horloge * 0.42)).r;
	float b = texture(grain, vec2(pm.x * 0.38 - decal, pm.y * 0.020 + horloge * 0.95)).g;
	float d = a * 0.65 + b * 0.55;
	// de longues coulées à bord net : trois tons de sable, et des trous francs entre elles
	float bord = smoothstep(0.0, 0.10, UV.x) * smoothstep(0.0, 0.10, 1.0 - UV.x);
	vec3 c = mix(teinte * vec3(0.66, 0.62, 0.62), teinte * 0.82, smoothstep(0.50, 0.53, d));
	c = mix(c, teinte * 0.98, smoothstep(0.64, 0.67, d));
	ALBEDO = c * (0.78 + 0.30 * (1.0 - UV.y));
	ALPHA = smoothstep(0.36, 0.41, d) * 0.94 * smoothstep(0.15, 0.45, bord) * smoothstep(0.2, 1.4, -VERTEX.z);
}
