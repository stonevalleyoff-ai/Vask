shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Un rideau de braise qui tombe : des filets clairs, un cœur orange, des bords rouges. prise : l'Ancre le tient, il noircit et se casse en dents, en haut.
uniform float haut = 6.0;
uniform float prise = 0.0;
uniform float alerte = 0.0;
varying vec3 pl;

void vertex() {
	pl = VERTEX;
	VERTEX.z *= 0.75 + 0.25 * sin(VERTEX.x * 2.3 + TIME * 2.0 * (1.0 - prise));
}

float h1(float p) {
	return fract(sin(p * 127.1) * 43758.5);
}

float mou(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h1(i.x + i.y * 57.0), h1(i.x + 1.0 + i.y * 57.0), f.x), mix(h1(i.x + (i.y + 1.0) * 57.0), h1(i.x + 1.0 + (i.y + 1.0) * 57.0), f.x), f.y);
}

void fragment() {
	float x = pl.x + pl.z * 0.7;
	float y = haut * 0.5 - pl.y;                   // depuis le haut
	// figée, elle ne descend plus que par des dents inégales
	float dent = haut * mix(1.2, 0.20 + 0.17 * mou(vec2(x * 1.7, 3.0)) + 0.06 * mou(vec2(x * 5.0, 9.0)), prise);
	if (y > dent) {
		discard;
	}
	float t = TIME * 4.2;
	float a = mou(vec2(x * 1.9, y * 0.45 - t * 0.5)) * 0.6 + mou(vec2(x * 4.6, y * 0.9 - t)) * 0.4;
	float e = 0.02 + fwidth(a);
	vec3 c = mix(vec3(0.70, 0.105, 0.040), vec3(0.985, 0.365, 0.060), smoothstep(0.34 - e, 0.34 + e, a));
	c = mix(c, vec3(1.0, 0.775, 0.330), smoothstep(0.56 - e, 0.56 + e, a));
	vec3 froid = mix(vec3(0.13, 0.075, 0.09), vec3(0.20, 0.12, 0.13), step(0.5, mou(vec2(x * 1.6, y * 0.8))));
	float veine = abs(mou(vec2(x * 1.3, y * 0.9 + 5.0)) - 0.5);
	froid = mix(froid, vec3(0.99, 0.40, 0.065), 1.0 - smoothstep(0.02, 0.04, veine));
	froid = mix(froid, vec3(0.99, 0.40, 0.065), smoothstep(dent - 0.22, dent - 0.14, y));
	c = mix(c, froid, smoothstep(0.2, 0.8, prise));
	c = mix(c, vec3(1.0, 0.775, 0.330), alerte * 0.5);
	ALBEDO = c;
}
