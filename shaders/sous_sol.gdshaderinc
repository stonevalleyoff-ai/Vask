// Lumière vivante des sous-sols, commune à la roche, à la pierre taillée, aux plantes et à l'eau.
// Tout est réglé par scripts/lampe.gd : une seule mise à jour par image, quel que soit le nombre de matières.
global uniform vec4 lampe;          // lampe frontale de Soren : place, puis force
global uniform vec4 lampe_z;        // vers où elle regarde, puis sa portée
global uniform vec3 lampe_x;
global uniform vec3 lampe_y;
global uniform vec4 soren;          // place de Soren
global uniform vec4 onde_vie;       // anneau de lumière qui court dans les plantes et les parois : centre, rayon
global uniform float onde_force;
global uniform vec4 feu_a;          // charge du canon ou tir qui passe : place, force
global uniform vec3 feu_a_teinte;
global uniform vec4 feu_b;
global uniform vec3 feu_b_teinte;

const float LOIN = 52.0;
const float OUVERTURE = 0.81;       // tangente du demi-angle de cet œil

// une distance rangée dans deux couleurs
vec3 code_distance(float l) {
	// les couleurs très sombres se perdent à l'écriture : on ne se sert que du haut de l'échelle
	float q = clamp(l / LOIN, 0.0, 0.9999) * 190.0;
	return vec3((floor(q) + 64.0) / 255.0, 0.26 + 0.74 * fract(q), 0.0);
}

float lire_distance(vec4 t) {
	return (floor(t.r * 255.0 + 0.5) - 64.0 + (t.g - 0.26) / 0.74) / 190.0 * LOIN;
}

// la lumière des êtres vivants bat lentement, et la vague traverse la grotte
float respire(vec3 p) {
	float a = dot(p, vec3(0.13, 0.10, 0.09));
	return 0.65 * sin(TIME * 1.05 - a) + 0.35 * sin(TIME * 0.43 + a * 0.6 + 1.7);
}

float anneau(vec3 p) {
	float a = (distance(p, onde_vie.xyz) - onde_vie.w) / (1.0 + onde_vie.w * 0.09);
	return onde_force * 1.9 * exp(-a * a);
}

// 0 loin de Soren, 1 à ses pieds
float eveil(vec3 p) {
	float d = distance(p, soren.xyz);
	float s = (1.0 - smoothstep(1.0, 8.5, d));
	return s * s * 0.75;
}

// faisceau : un cœur net, un bord doux, un halo faible autour
float faisceau(vec3 p) {
	vec3 v = p - lampe.xyz;
	float l = length(v);
	float c = dot(v, lampe_z.xyz) / max(l, 0.01);
	float t = clamp(1.0 - l / lampe_z.w, 0.0, 1.0);
	float forme = 0.50 * smoothstep(0.79, 0.90, c) + 0.62 * smoothstep(0.915, 0.975, c) + 0.05 * smoothstep(0.35, 0.85, c);
	return lampe.w * forme * t * (0.40 + 0.60 * t) * (0.40 + 0.60 * smoothstep(1.0, 7.0, l)) / (1.0 + l * l * 0.0018);
}

vec3 feux(vec3 p, vec3 n) {
	vec3 s = vec3(0.0);
	if (feu_a.w > 0.01) {
		vec3 v = feu_a.xyz - p;
		float l = length(v);
		float a = max(0.0, 1.0 - l / 9.0);
		s += feu_a_teinte * feu_a.w * a * a * (0.35 + 0.65 * max(0.0, dot(n, v / max(l, 0.1))));
	}
	if (feu_b.w > 0.01) {
		vec3 v = feu_b.xyz - p;
		float l = length(v);
		float a = max(0.0, 1.0 - l / 9.0);
		s += feu_b_teinte * feu_b.w * a * a * (0.35 + 0.65 * max(0.0, dot(n, v / max(l, 0.1))));
	}
	return s;
}
