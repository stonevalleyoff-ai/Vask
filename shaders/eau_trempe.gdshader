shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// L'eau de la trempe : la seule chose froide des Forges. Bleu franc en grandes taches, des rides claires qui partent du bord, et le reflet orange du four, cassé.
uniform vec3 centre = vec3(0.0, 0.0, 18.0);
varying vec3 pm;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float doux(vec2 p) {
	p += 1.1 * vec2(sin(p.y * 0.83 + 1.3), sin(p.x * 0.71 + 4.1));
	return 0.5 + 0.17 * (sin(p.x + p.y * 0.62) + sin(p.y * 1.27 - p.x * 0.45 + 2.0) + 0.6 * sin(p.x * 2.13 - p.y * 0.9 + 0.7));
}

void fragment() {
	vec2 p = pm.xz;
	vec2 q = p - centre.xy;
	float l = length(q);
	float n = doux(p * 0.42 + TIME * vec2(0.10, 0.06));
	float m = doux(p * 1.15 - TIME * vec2(0.16, 0.11));
	float e = 0.015 + fwidth(n);
	vec3 c = mix(vec3(0.035, 0.155, 0.235), vec3(0.060, 0.285, 0.375), smoothstep(0.48 - e, 0.48 + e, n));
	c = mix(c, vec3(0.120, 0.480, 0.560), smoothstep(0.70 - e, 0.70 + e, n * 0.6 + m * 0.4));
	// des ronds réguliers, poussés par les plaques qui plongent
	float r = fract(l * 0.42 - TIME * 0.35 + 0.25 * m);
	c = mix(c, vec3(0.42, 0.78, 0.82), (1.0 - smoothstep(0.05, 0.05 + 2.0 * e, abs(r - 0.5))) * smoothstep(0.52, 0.60, n) * 0.55);
	// le bord
	c = mix(c, vec3(0.62, 0.86, 0.88), smoothstep(12.75, 12.80, l + 0.35 * (m - 0.5)) * 0.75);
	// le four se reflète au nord
	float f = smoothstep(0.52, 0.56, m) * smoothstep(3.5, 9.0, -q.y) * (1.0 - smoothstep(3.0, 6.0, abs(q.x)));
	c = mix(c, vec3(0.95, 0.42, 0.10), f * 0.8);
	ALBEDO = c;
}
