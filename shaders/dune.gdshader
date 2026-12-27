shader_type spatial;
render_mode specular_disabled;
// Sol d'Oumara : le désert a fondu au soleil. Du verre noir à éclats, et ce qui reste de sable brûlé dans les creux.
// uv.x : coulée de verre où l'on glisse ; uv.y : distance au milieu de la coulée.
#include "res://shaders/surface.gdshaderinc"
uniform float sable = 1.0;          // part de sable : 1 dans les dunes, moins ailleurs
varying vec3 pm;
varying vec3 nm;
varying float tremble;

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(nm);
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	float g1 = tache(pm.xz * 0.050);
	float g2 = tache(pm.xz * 0.175 + 3.0);
	float g3 = texture(grain, pm.xz * 0.11).r;
	tremble = (g2 - 0.5) * 0.35;
	vec3 nb = n;
	vec3 verre = obsidienne(pm, n, v, 1.0, 1.0, nb);
	// le sable : là où c'est plat, en langues aux bords souples
	float m = (g1 * 0.70 + g2 * 0.30) - 0.54 + (sable - 1.0) * 0.12 - (1.0 - n.y) * 2.6;
	float s = smoothstep(0.0, 0.004, m);
	float ride = sin(pm.x * 1.25 + pm.z * 0.75 + g2 * 6.0) * 0.5 + 0.5;
	float trait = smoothstep(0.80, 0.90, ride) * smoothstep(0.42, 0.56, g3) * smoothstep(0.02, 0.05, m);
	vec3 c = mix(vec3(0.250, 0.172, 0.122), vec3(0.365, 0.262, 0.185), smoothstep(0.49, 0.51, g2));
	c *= 1.0 - 0.26 * trait;
	c = mix(c, vec3(0.46, 0.35, 0.26), smoothstep(0.0, 0.004, m) * (1.0 - smoothstep(0.008, 0.013, m)) * 0.6);
	verre *= 1.0 - 0.55 * smoothstep(-0.035, 0.0, m);
	// la coulée : lisse, avec des filets clairs dans le sens de la pente
	float coulee = smoothstep(0.45, 0.55, UV.x);
	if (UV.x > 0.02) {
		float ly = UV.y + (g2 - 0.5) * 4.0;
		float filet = smoothstep(0.56, 0.66, texture(grain, vec2(ly * 0.060, pm.x * 0.0035 + pm.z * 0.003)).r) + 0.6 * smoothstep(0.60, 0.68, texture(grain, vec2(ly * 0.15 + 0.4, pm.z * 0.005)).r);
		vec3 r = reflet_ciel(reflect(-v, n), 0.0);
		vec3 k = vec3(0.012, 0.050, 0.062) + r * (0.10 + 0.6 * pow(1.0 - max(dot(n, v), 0.0), 3.0)) + vec3(0.060, 0.260, 0.255) * min(filet, 1.2);
		verre = mix(verre, k, coulee);
		s *= 1.0 - coulee;
		float lisere = smoothstep(0.30, 0.42, UV.x) * (1.0 - smoothstep(0.52, 0.66, UV.x));
		verre += vec3(0.42, 0.62, 0.56) * lisere * 0.8;
	}
	ALBEDO = c * s;
	EMISSION = verre * (1.0 - s);
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(nb, normalize(n + vec3(0.18, 0.0, 0.11) * (ride - 0.5) * s), s), 0.0)).xyz);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += toon(dot(NORMAL, LIGHT), tremble) * ATTENUATION * LIGHT_COLOR / PI;
}
