shader_type canvas_item;
render_mode unshaded;
// Ce qui se pose sur le verre du casque : la buée du souffle, l'eau quand la tête passe dessous, les gouttes après.
// Dessiné, comme le reste : des nappes à bord net, pas de grain.
uniform sampler2D bruit : repeat_enable, filter_linear;
uniform float ratio = 1.78;
uniform float temps = 0.0;
uniform float buee = 0.0;           // 0 : verre net ; 1 : hors d'haleine
uniform float bouffee = 0.0;        // le souffle qui sort, à cet instant
uniform float ligne = -2.0;         // la surface de l'eau sur le verre : -1 en bas, 1 en haut ; au-delà, tout dehors ou tout dessous
uniform float mouille = 0.0;        // 1 à la sortie de l'eau, puis les gouttes sèchent
uniform float age = 0.0;            // secondes depuis la sortie de l'eau

float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void sur(inout vec3 c, inout float a, vec3 c2, float a2) {
	float t = a2 + a * (1.0 - a2);
	c = (c2 * a2 + c * a * (1.0 - a2)) / max(t, 0.0001);
	a = t;
}

// une couche de gouttes : la plupart restent où elles sont et sèchent, quelques-unes ruissellent en laissant un filet
void gouttes(vec2 q, float e, float graine, float part, inout vec3 c, inout float a) {
	vec2 g = q * e;
	float col = floor(g.x);
	float coule = step(0.74, h21(vec2(col, graine + 2.0)));
	g.y += age * coule * (0.25 + 0.9 * h21(vec2(col, graine))) * (0.6 + 0.4 * sin(age * 1.7 + col));
	vec2 id = vec2(col, floor(g.y));
	vec2 f = fract(g) - 0.5;
	if (h21(id + graine) > part) {
		return;
	}
	float vie = 0.25 + 0.75 * h21(id + graine + 3.1);
	float reste = clamp((mouille - (1.0 - vie)) / vie * 1.5, 0.0, 1.0);
	if (reste <= 0.0) {
		return;
	}
	vec2 o = (vec2(h21(id + graine + 7.3), h21(id + graine + 11.0)) - 0.5) * 0.36;
	float r = (0.09 + 0.15 * h21(id + graine + 5.0)) * (0.5 + 0.5 * reste);
	float etire = 1.0 + 0.8 * h21(id + graine + 13.0) + 0.9 * coule;
	vec2 d = f - o;
	// le filet que laisse une goutte qui coule
	float filet = coule * (1.0 - smoothstep(0.012, 0.03, abs(d.x))) * step(0.0, d.y) * (1.0 - smoothstep(0.1, 0.5, d.y));
	sur(c, a, vec3(0.80, 0.93, 0.95), filet * 0.16 * reste);
	d.y /= d.y > 0.0 ? etire : 1.0;                 // étirée vers le haut : elle pend
	float l = length(d);
	float corps = 1.0 - smoothstep(r - 0.025, r, l);
	if (corps <= 0.0) {
		return;
	}
	// un corps clair et léger, le bas plus sombre, un point de lumière en haut à gauche
	vec3 k = mix(vec3(0.80, 0.93, 0.95), vec3(0.24, 0.50, 0.60), smoothstep(0.25, 0.9, -d.y / r));
	float al = 0.30 + 0.34 * smoothstep(0.25, 0.9, -d.y / r);
	float eclat = 1.0 - smoothstep(0.16 * r, 0.26 * r, length(d - vec2(-0.30, 0.32) * r));
	sur(c, a, mix(k, vec3(1.0), eclat), corps * max(al, eclat * 0.9) * (0.6 + 0.4 * reste));
}

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	vec2 q = p * vec2(ratio, 1.0);
	vec3 c = vec3(0.86, 0.93, 0.95);
	float a = 0.0;
	// --- la buée : elle part de la bouche, en bas du verre, et gagne vers le haut ; chaque souffle la regonfle
	if (buee > 0.01) {
		float n1 = texture(bruit, q * 0.33 + vec2(temps * 0.010, -temps * 0.022)).r - 0.5;
		float n2 = texture(bruit, q * 0.95 + vec2(-temps * 0.02, temps * 0.013)).r - 0.5;
		float d = length((q - vec2(0.0, -1.08)) * vec2(0.58, 1.0)) + n1 * 0.34 + n2 * 0.10;
		float R = 0.24 + 0.56 * buee + 0.12 * bouffee;
		float nappe = 0.19 * (1.0 - smoothstep(R - 0.035, R, d)) + 0.15 * (1.0 - smoothstep(R * 0.66 - 0.035, R * 0.66, d)) + 0.14 * (1.0 - smoothstep(0.0, R, d));
		float frais = bouffee * 0.20 * (1.0 - smoothstep(0.10, 0.34 + 0.30 * buee, d));
		a = clamp((nappe * (0.70 + 0.30 * buee) + frais) * smoothstep(0.01, 0.12, buee), 0.0, 0.58);
	}
	// --- les gouttes, sur le dehors du verre
	float vague = 0.030 * sin(q.x * 5.0 + temps * 3.0) + 0.018 * sin(q.x * 11.0 - temps * 4.3);
	float dessous = 1.0 - smoothstep(ligne - 0.012, ligne + 0.012, p.y + vague);
	if (mouille > 0.0 && dessous < 1.0) {
		vec3 cg = c;
		float ag = a;
		gouttes(q, 3.0, 1.0, 0.15, cg, ag);
		gouttes(q + vec2(0.37, 0.11), 5.5, 2.0, 0.12, cg, ag);
		gouttes(q + vec2(0.71, 0.53), 9.0, 3.0, 0.07, cg, ag);
		c = mix(cg, c, dessous);
		a = mix(ag, a, dessous);
	}
	// --- sous la surface : un voile turquoise, de grands reflets qui glissent ; et la ligne d'eau, claire
	if (ligne > -1.2) {
		float s = texture(bruit, vec2(q.x * 0.22 + temps * 0.02, q.y * 0.40 - temps * 0.03)).r;
		vec3 eau = mix(vec3(0.04, 0.30, 0.38), vec3(0.14, 0.56, 0.60), smoothstep(-1.0, 1.0, p.y)) + vec3(0.06, 0.11, 0.10) * smoothstep(0.52, 0.58, s);
		float r2 = dot(p, p);
		sur(c, a, eau, dessous * (0.44 + 0.16 * r2));
		float trait = (1.0 - smoothstep(0.0, 0.022, abs(p.y + vague - ligne))) * step(abs(ligne), 1.15);
		sur(c, a, vec3(0.86, 0.97, 0.96), trait * 0.85);
	}
	COLOR = vec4(c, a);
}
