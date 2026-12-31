shader_type spatial;
render_mode ambient_light_disabled, shadows_disabled, cull_disabled;
// L'eau des canaux : noire, presque arrêtée. Les lanternes y laissent de longues traînées d'or, coupées par la ride.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform sampler2D lumiere : repeat_disable, filter_linear;
uniform vec4 cadre = vec4(0.0);
varying vec3 pm;
void vertex() { pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 v = normalize(pm - CAMERA_POSITION_WORLD);
	vec2 p = pm.xz;
	float r1 = texture(grain, p * vec2(0.05, 0.05) + TIME * vec2(0.0016, 0.0008)).r;
	float r2 = texture(grain, p * 0.16 - TIME * vec2(0.001, 0.0022)).g;
	float ride = (r1 - 0.5) + (r2 - 0.5) * 0.6;
	float ra = pow(1.0 - clamp(-v.y, 0.0, 1.0), 2.5);
	vec3 c = mix(vec3(0.018, 0.034, 0.085), vec3(0.095, 0.130, 0.270), ra);
	c = mix(c, c * 1.7 + vec3(0.01, 0.015, 0.03), smoothstep(0.12, 0.14, ride));
	// les lanternes des quais y laissent des flaques d'or, serrées contre les murs et coupées par la ride
	vec2 q = (p + vec2(r1 - 0.5, r2 - 0.5) * 5.0 - cadre.xy) * cadre.zw;
	float f = texture(lumiere, q).r;
	float br = texture(grain, p * vec2(0.11, 0.11) + TIME * vec2(-0.0012, 0.0016)).b - 0.5;
	f = (smoothstep(0.52, 0.54, f + br * 0.35) * 0.35 + smoothstep(0.66, 0.68, f + br * 0.5) * 0.65) * step(0.000001, cadre.z);
	c = mix(c, vec3(0.62, 0.35, 0.15), f * (0.35 + 0.65 * ra));
	// la lune, en éclats
	c = mix(c, vec3(0.20, 0.30, 0.52), smoothstep(0.24, 0.25, ride) * (1.0 - f) * 0.45);
	ALBEDO = vec3(0.02, 0.03, 0.05);
	EMISSION = c;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
