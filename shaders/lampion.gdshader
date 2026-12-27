shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_opaque, shadows_disabled;
// Cloche translucide qui bat, filaments qui traînent. uv.x : souplesse des filaments.
uniform vec3 teinte = vec3(0.4, 1.0, 0.8);

void vertex() {
	float ph = MODEL_MATRIX[3].x * 0.0 + float(INSTANCE_ID) + length(MODEL_MATRIX[0].xyz) * 40.0;
	float b = sin(TIME * 1.7 + ph);
	float cloche = 1.0 - UV.x;
	VERTEX.xz *= 1.0 + b * 0.16 * cloche * (1.0 - smoothstep(0.0, 0.5, VERTEX.y));
	VERTEX.x += sin(TIME * 1.5 + VERTEX.y * 3.0 + ph) * 0.13 * UV.x;
	VERTEX.z += cos(TIME * 1.3 + VERTEX.y * 2.6 + ph * 1.3) * 0.13 * UV.x;
	NORMAL = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float f = pow(1.0 - abs(dot(normalize((VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz), VIEW)), 1.6);
	f = 0.10 + 0.34 * smoothstep(0.20, 0.25, f) + 0.52 * smoothstep(0.55, 0.61, f);      // par paliers, comme le reste du décor
	ALBEDO = teinte * (0.24 + 0.62 * f + COLOR.a * 1.1) + COLOR.rgb * 0.08;
	ALPHA = clamp(0.30 + 0.65 * f + COLOR.a, 0.0, 1.0);
}
