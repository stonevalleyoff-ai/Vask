shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform vec3 teinte = vec3(0.4, 0.8, 1.0);
uniform float lueur = 0.0;
varying float h;

void vertex() {
	h = VERTEX.y;
	NORMAL = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(NORMAL);
	float face = 0.45 + 0.35 * n.y + 0.25 * n.x;
	float rase = pow(1.0 - abs(dot(normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz), VIEW)), 2.0);
	float onde = 0.5 + 0.5 * sin(h * 9.0 - TIME * 14.0);
	ALBEDO = teinte * (0.10 + 0.30 * face * (0.4 + h) + 0.55 * rase + COLOR.a * 0.18) + (teinte * 0.8 + 0.25) * lueur * (0.9 + 0.7 * onde);
}
