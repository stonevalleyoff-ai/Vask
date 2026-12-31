shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Une coulée de verre où l'on file : sombre et lisse, avec des filets clairs dans le sens de la pente. Même coulée que dans shaders/dune.gdshader.
// uv.x : en travers ; uv.y : le long.
varying vec3 pm;
varying vec3 nw;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	vec3 n = normalize(nw) * (FRONT_FACING ? 1.0 : -1.0);
	float nv = max(dot(n, v), 0.0);
	float s = sin(UV.x * 17.0 + sin(UV.y * 2.1) * 1.4) + 0.6 * sin(UV.x * 41.0 + UV.y * 1.3);
	vec3 c = mix(vec3(0.030, 0.085, 0.115), vec3(0.055, 0.170, 0.195), smoothstep(-0.05, 0.05, s));
	c = mix(c, vec3(0.200, 0.520, 0.510), smoothstep(0.95, 1.05, s) * 0.9);
	c += vec3(0.20, 0.34, 0.36) * pow(1.0 - nv, 3.0);
	ALBEDO = c * (0.85 + 0.25 * n.y);
}
