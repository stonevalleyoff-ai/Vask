shader_type sky;
// Le ciel de la Cité muette : la nuit du Grand départ, arrêtée. Une grande lune à anneau, des étoiles qui ne scintillent pas, une étoile filante figée.
uniform float soir = 0.0;                             // le rayon de la bulle de passé (voir Ville._gonfler)
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 lune = vec3(-0.46, 0.60, 0.654);
uniform vec3 filante_a = vec3(0.62, 0.46, -0.64);
uniform vec3 filante_b = vec3(0.30, 0.62, -0.72);

float h3(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }

void sky() {
	vec3 d = EYEDIR;
	float h = d.y;
	float az = atan(d.x, -d.z) * 0.1591549;
	float w = textureLod(grain, vec2(az * 3.0, h * 0.9), 1.5).r - 0.5;
	float t = clamp(max(h, 0.0) + w * 0.06, 0.0, 1.0) * 7.0;
	t = (floor(t) + smoothstep(0.3, 0.7, fract(t))) / 7.0;
	vec3 c = mix(vec3(0.225, 0.235, 0.400), vec3(0.090, 0.130, 0.300), smoothstep(0.0, 0.26, t));
	c = mix(c, vec3(0.036, 0.058, 0.165), smoothstep(0.20, 0.85, t));
	// une traînée de lait, en grandes touches
	vec3 ax = normalize(vec3(0.55, 0.42, 0.72));
	float b = abs(dot(d, ax));
	float n1 = textureLod(grain, vec2(az * 2.0 + 0.1, h * 1.6), 1.0).r;
	float n2 = textureLod(grain, vec2(az * 6.0, h * 4.0 + 0.3), 0.0).g;
	float lait = (1.0 - smoothstep(0.05, 0.30, b)) + (n1 - 0.5) * 1.1 + (n2 - 0.5) * 0.45;
	c = mix(c, c * 1.22 + vec3(0.012, 0.018, 0.034), smoothstep(0.50, 0.54, lait) * smoothstep(0.05, 0.25, h));
	c = mix(c, c * 1.18 + vec3(0.030, 0.024, 0.040), smoothstep(0.86, 0.90, lait) * smoothstep(0.10, 0.30, h));
	// les étoiles : deux tailles, fixes
	for (int i = 0; i < 2; i++) {
		float e = i == 0 ? 95.0 : 46.0;
		vec3 q = d * e;
		vec3 ce = floor(q);
		float s = h3(ce + float(i) * 7.0);
		float r = length(fract(q) - 0.5);
		float o = step(i == 0 ? 0.982 : 0.990, s) * (1.0 - smoothstep(0.10, i == 0 ? 0.30 : 0.24, r));
		c += o * smoothstep(0.03, 0.22, h) * mix(vec3(0.62, 0.76, 1.0), vec3(1.0, 0.86, 0.62), step(0.5, h3(ce.zxy)));
	}
	// la lune, son halo, ses mers, son anneau
	float al = acos(clamp(dot(d, lune), -1.0, 1.0));
	c = mix(c, vec3(0.50, 0.62, 0.86), 0.10 * (1.0 - smoothstep(0.300, 0.306, al + w * 0.01)) + 0.13 * (1.0 - smoothstep(0.205, 0.210, al + w * 0.01)));
	vec3 lx = normalize(cross(vec3(0.0, 1.0, 0.0), lune));
	vec3 ly = cross(lune, lx);
	vec2 m = vec2(dot(d, lx), dot(d, ly)) / 0.105;
	float r = length(m);
	float devant = step(0.0, dot(d, lune));
	vec2 an = vec2(m.x * 0.94 + m.y * 0.34, (m.y * 0.94 - m.x * 0.34) * 4.6);
	float ra = length(an);
	float anneau = (smoothstep(1.42, 1.45, ra) - smoothstep(1.62, 1.65, ra)) + 0.55 * (smoothstep(1.72, 1.74, ra) - smoothstep(1.86, 1.88, ra));
	float disque = 1.0 - smoothstep(0.985, 1.015, r);
	float mers = textureLod(grain, m * 0.17 + 0.42, 0.0).r + 0.3 * (textureLod(grain, m * 0.45 + 0.1, 0.0).r - 0.5);
	vec3 cl = mix(vec3(0.93, 0.95, 0.94), vec3(0.70, 0.78, 0.86), smoothstep(0.52, 0.54, mers));
	cl = mix(cl, vec3(0.36, 0.45, 0.66), smoothstep(0.30, 0.34, length(m - vec2(-0.55, 0.45)) - 0.98));
	c = mix(c, cl, disque * devant);
	c = mix(c, vec3(0.78, 0.80, 0.80), anneau * devant * (1.0 - disque * step(0.0, an.y)) * 0.85);
	// l'étoile filante, arrêtée en plein ciel
	vec3 fa = normalize(filante_a);
	vec3 fb = normalize(filante_b);
	float s = clamp(dot(d - fa, fb - fa) / dot(fb - fa, fb - fa), 0.0, 1.0);
	float df = length(d - normalize(mix(fa, fb, s)));
	c = mix(c, vec3(1.0, 0.93, 0.76), (1.0 - smoothstep(0.0, 0.0006 + 0.0070 * s * s, df)) * smoothstep(0.0, 0.5, s));
	c = mix(c, vec3(1.0), 1.0 - smoothstep(0.007, 0.011, length(d - fb)));
	// des bancs de nuages, couchés, bordés par la lune
	float u1 = textureLod(grain, vec2(az * 2.0 + 0.6, h * 5.0), 1.0).r;
	float u2 = textureLod(grain, vec2(az * 6.0, h * 13.0 + 0.7), 1.0).r;
	float nu = u1 * 0.7 + u2 * 0.3;
	float ou = smoothstep(-0.02, 0.05, h) * (1.0 - smoothstep(0.20, 0.42, h));
	c = mix(c, vec3(0.150, 0.180, 0.330), smoothstep(0.560, 0.572, nu) * ou * 0.9);
	c = mix(c, vec3(0.270, 0.320, 0.500), smoothstep(0.600, 0.610, nu) * ou * 0.8);
	// sous l'horizon : la mer de nuages
	c = mix(c, mix(vec3(0.165, 0.190, 0.340), vec3(0.110, 0.130, 0.260), smoothstep(-0.02, -0.4, h)), 1.0 - smoothstep(-0.03, 0.0, h + w * 0.02));
	// la Mémoire ouverte : le ciel du dernier soir
	float so = smoothstep(8.0, 70.0, soir);
	vec3 cs = mix(vec3(1.02, 0.56, 0.26), vec3(0.42, 0.30, 0.42), smoothstep(0.0, 0.34, t));
	cs = mix(cs, vec3(0.16, 0.17, 0.34), smoothstep(0.30, 0.95, t));
	COLOR = mix(c, max(cs, c * 0.75), so);
}
