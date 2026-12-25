shader_type spatial;
// Sol d'Oumara : sable sur les dos des dunes, verre dans les creux et sur les falaises.
uniform vec3 sable : source_color = vec3(0.71, 0.51, 0.34);
uniform vec3 sable_clair : source_color = vec3(0.83, 0.65, 0.45);
uniform vec3 verre : source_color = vec3(0.20, 0.40, 0.41);
uniform vec3 verre_clair : source_color = vec3(0.38, 0.62, 0.57);
varying vec3 pm;
varying vec3 nm;

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float bruit(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y);
}
void vertex() { pm = VERTEX; nm = NORMAL; }
void fragment() {
	float n = bruit(pm.xz * 0.11) * 0.6 + bruit(pm.xz * 0.45) * 0.4;
	float pente = 1.0 - clamp(normalize(nm).y, 0.0, 1.0);
	float v = clamp(smoothstep(0.62, 0.8, bruit(pm.xz * 0.055 + 7.0) * 0.8 + n * 0.3) + smoothstep(0.12, 0.34, pente), 0.0, 1.0);
	float rides = sin(pm.x * 2.1 + pm.z * 1.2 + n * 9.0) * 0.5 + 0.5;
	vec3 s = mix(sable, sable_clair, clamp(n + rides * 0.16, 0.0, 1.0));
	float bande = smoothstep(0.44, 0.5, abs(fract(pm.y * 0.16 + n * 0.35) - 0.5));
	vec3 g = mix(verre, verre_clair, clamp(n * 0.75 + bande * 0.35, 0.0, 1.0));
	// coulée de verre (UV.x) : lisse, brillante, avec des filets dans le sens de la pente (UV.y : distance au milieu)
	float coulee = smoothstep(0.35, 0.65, UV.x);
	float ly = UV.y + (bruit(pm.xz * 0.16) - 0.5) * 3.4 + (bruit(pm.xz * 0.5) - 0.5) * 0.9;
	float filet = smoothstep(0.62, 0.98, bruit(vec2(ly * 1.9, 3.0))) * 0.55 + smoothstep(0.5, 0.9, bruit(vec2(ly * 0.6 + 20.0, 5.0))) * 0.4;
	g = mix(g, mix(vec3(0.10, 0.34, 0.37), vec3(0.50, 0.90, 0.82), clamp(filet + n * 0.22, 0.0, 1.0)), coulee);
	// un liseré clair là où le verre commence : on voit de loin où ça glisse
	float lisere = smoothstep(0.30, 0.5, UV.x) * (1.0 - smoothstep(0.5, 0.72, UV.x));
	g = mix(g, vec3(0.80, 0.98, 0.92), lisere * 0.7);
	v = max(v, coulee);
	// grille discrète tous les 10 m : elle aide à juger les distances pendant les essais
	vec2 q = abs(fract(pm.xz / 10.0 - 0.5) - 0.5) / fwidth(pm.xz / 10.0);
	float l = 1.0 - min(min(q.x, q.y), 1.0);
	ALBEDO = mix(s, g, v) * (1.0 - l * 0.13);
	ROUGHNESS = mix(mix(0.95, 0.42, v), 0.24, coulee);
	EMISSION = g * coulee * 0.07;
}
