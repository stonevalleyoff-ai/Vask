shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_opaque, cull_back, shadows_disabled;
// Une bulle de verre toute fraîche : le bord est franc, le milieu laisse voir la braise. chaud monte à 1 juste avant qu'elle éclate ; fige : l'Ancre la tient.
instance uniform float chaud = 0.0;
instance uniform float fige = 0.0;
varying vec3 pm;
varying vec3 nw;

void vertex() {
	// elle n'est pas tout à fait ronde, et elle tremble
	vec3 o = MODEL_MATRIX[3].xyz;
	float t = TIME * (1.6 + 9.0 * chaud) * (1.0 - fige);
	VERTEX *= 1.0 + (0.035 + 0.05 * chaud) * sin(VERTEX.y * 3.0 + t + o.x) + 0.025 * sin(VERTEX.x * 4.0 - t * 0.8 + o.z);
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	vec3 n = normalize(nw);
	float r = 1.0 - clamp(dot(n, v), 0.0, 1.0);
	vec3 bord = mix(vec3(0.62, 0.95, 0.80), vec3(0.56, 0.91, 1.0), fige);
	vec3 fond = mix(vec3(0.10, 0.34, 0.28), vec3(0.95, 0.40, 0.10), chaud * 0.8);
	vec3 c = mix(fond, bord, smoothstep(0.62, 0.67, r));
	float a = mix(0.20 + 0.45 * chaud, 0.92, smoothstep(0.60, 0.66, r));
	// le reflet : une virgule claire, en haut à gauche
	vec3 d = normalize(cross(v, vec3(0.0, 1.0, 0.0)));
	vec2 q = vec2(dot(n, d) + 0.42, n.y - 0.46);
	float g = 1.0 - smoothstep(0.17, 0.19, length(q * vec2(1.5, 0.9)));
	c = mix(c, vec3(1.0), g);
	a = max(a, g * 0.95);
	ALBEDO = c;
	ALPHA = a;
}
