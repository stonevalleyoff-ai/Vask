shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Ce qu'on voit dans un Seuil ouvert : une autre lumière, et des tours muettes, en silhouettes. Elles glissent un peu quand on bouge la tête.
uniform float ouvert = 1.0;
uniform vec3 clair = vec3(0.62, 0.90, 0.88);
uniform vec3 profond = vec3(0.10, 0.20, 0.34);
varying vec3 vl;

float h1(float n) { return fract(sin(n * 91.7) * 43758.5); }

void vertex() {
	vec3 c = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	vl = VERTEX - c;
}

float tours(vec2 p, float pas, float graine) {
	float i = floor(p.x / pas);
	float f = fract(p.x / pas) - 0.5;
	float h = 0.15 + 0.55 * h1(i + graine);
	float l = 0.28 + 0.18 * h1(i * 1.7 + graine);
	float t = step(abs(f), l) * step(p.y, h);
	// un dôme au sommet
	return max(t, step(length(vec2(f / l, (p.y - h) / 0.22)), 1.0));
}

void fragment() {
	vec2 u = vec2(UV.x - 0.5, 0.5 - UV.y) * 2.0;
	vec2 d = vl.xy / max(abs(vl.z), 0.2);
	float r = length(u);
	vec3 c = mix(clair, profond, smoothstep(-0.7, 0.9, u.y + 0.15 * sin(TIME * 0.4)));
	c = mix(c, clair * 1.12, 1.0 - smoothstep(0.28, 0.30, length(u - vec2(0.25, 0.32))));
	c = mix(c, mix(clair, profond, 0.45), tours(vec2(u.x + d.x * 0.35 + 3.0, u.y - d.y * 0.10 + 0.15), 0.36, 3.0) * 0.8);
	c = mix(c, mix(clair, profond, 0.80), tours(vec2(u.x + d.x * 0.22 + 7.0, u.y - d.y * 0.06 + 0.42), 0.55, 11.0));
	c = mix(c, profond * 0.55, tours(vec2(u.x + d.x * 0.10 + 1.0, u.y - d.y * 0.03 + 0.85), 0.9, 29.0));
	float onde = smoothstep(0.96, 1.0, sin(r * 14.0 - TIME * 1.6));
	c += clair * 0.12 * onde + clair * 0.35 * smoothstep(0.86, 1.0, r);
	ALBEDO = c * mix(0.25, 1.0, ouvert);
}
