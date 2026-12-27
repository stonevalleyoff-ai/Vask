shader_type spatial;
// Oumara vue de l'espace : mers de verre, bandes de sable, et un fin halo d'air.
render_mode unshaded, fog_disabled;
uniform vec3 etoile = vec3(-0.36, 0.20, -0.86);
uniform bool halo = false;
varying vec3 pm;
varying vec3 nw;
varying vec3 pw;
float h3(vec3 p) { return fract(sin(dot(p, vec3(12.9, 78.2, 37.7))) * 43758.5); }
float bruit(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float champ(vec3 p) { return bruit(p) * 0.5 + bruit(p * 2.1) * 0.25 + bruit(p * 4.3) * 0.14 + bruit(p * 8.9) * 0.08; }
void vertex() {
	pm = normalize(VERTEX);
	nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	pw = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize(nw);
	vec3 v = normalize(CAMERA_POSITION_WORLD - pw);
	float jour = smoothstep(-0.55, 0.75, dot(n, normalize(vec3(-0.80, 0.58, 0.05))));
	float bord = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.4);
	if (halo) {
		// coquille d'air, vue par l'intérieur
		float k = pow(clamp(dot(-n, v), 0.0, 1.0), 2.6);
		ALBEDO = mix(vec3(0.95, 0.55, 0.38), vec3(0.98, 0.80, 0.62), k);
		ALPHA = k * 0.85 * (0.15 + 0.85 * jour);
	} else {
		vec3 q = pm * vec3(1.7, 4.6, 1.7);
		float c = champ(q + champ(q * 1.2 + 5.0) * 1.3);
		vec3 verre = mix(vec3(0.06, 0.24, 0.26), vec3(0.20, 0.50, 0.46), smoothstep(0.42, 0.45, c));
		vec3 sable = mix(vec3(0.62, 0.36, 0.22), vec3(0.94, 0.70, 0.46), smoothstep(0.50, 0.53, champ(q * 2.3 + 9.0)));
		vec3 s = mix(verre, sable, smoothstep(0.490, 0.505, c));
		float nuage = smoothstep(0.555, 0.580, champ(pm * vec3(3.0, 11.0, 3.0) + champ(pm * 5.0) * 1.2 + 21.0));
		s = mix(s, vec3(0.98, 0.86, 0.74), nuage * 0.62);
		// une lueur verte dans la nuit : les Dunes de verre
		float dune = (1.0 - smoothstep(0.0, 0.30, distance(pm, normalize(vec3(-0.25, 0.42, 0.86)))));
		ALBEDO = s * mix(vec3(0.05, 0.075, 0.10), vec3(1.0), jour) + vec3(0.12, 0.85, 0.62) * dune * (0.12 + 0.55 * (1.0 - jour)) + vec3(1.0, 0.62, 0.42) * bord * (0.15 + 0.85 * jour) * 0.9;
	}
}
