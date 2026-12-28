shader_type spatial;
render_mode specular_schlick_ggx;
// Tout ce qui est construit à la surface : épaves, camp, temple. Une seule matière, la couleur est dans les points.
// COLOR.rgb : peinture ; COLOR.a : sorte (0 mat, 1 métal peint, 2 métal nu, 3 obsidienne, 4 pierre oumée, 5 lumière), sur 5.
// UV : place sur la plaque, en mètres ; UV2 : ses demi-côtés. C'est ce qui dit où sont les bords, donc où la peinture s'écaille.
#include "res://shaders/surface.gdshaderinc"
uniform bool uni = false;           // vrai : une couleur et une sorte pour tout l'objet
uniform vec3 couleur : source_color = vec3(0.5);
uniform int sorte = 1;
uniform float fissures = 1.0;        // force des fissures de la pierre oumée
uniform float pouls = 0.0;           // 1 : des éclairs lents courent le long des lignes de lumière (salles d'épreuve)
varying vec3 pl;
varying vec3 nl;
varying vec3 pm;
varying vec3 nm;
varying float tremble;
varying float brillant;

void vertex() {
	// objets répétés (caissettes, bidons, amphores) : leurs points gris prennent la couleur propre à chacun
	if (INSTANCE_CUSTOM.a > 0.5 && abs(COLOR.r - COLOR.g) + abs(COLOR.g - COLOR.b) < 0.004) {
		COLOR.rgb = min(vec3(1.0), INSTANCE_CUSTOM.rgb * COLOR.r * 1.25);
	}
	pl = VERTEX;
	nl = NORMAL;
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	int k = uni ? sorte : int(COLOR.a * 5.0 + 0.5);
	vec3 c = uni ? couleur : COLOR.rgb;   // le moteur compte directement dans les couleurs de l'écran
	vec3 a = abs(nl);
	vec2 uv = a.y > a.x && a.y > a.z ? pl.xz : (a.x > a.z ? pl.zy : pl.xy);
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	vec3 n = normalize(nm);
	brillant = 0.0;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	if (k == 3) {
		vec3 nb = n;
		tremble = 0.0;
		vec3 o = obsidienne(pl, n, v, UV2.x > 0.0 ? UV2.x : 1.7, 0.75, nb);   // UV2.x : finesse des éclats, pour les très grands rochers
		ALBEDO = c * 0.25;
		EMISSION = o + c * 0.05;
		NORMAL = normalize((VIEW_MATRIX * vec4(nb, 0.0)).xyz);
	} else if (k == 5) {
		tremble = 0.0;
		ALBEDO = vec3(0.0);
		EMISSION = c * 1.9;
		if (pouls > 0.0) {
			float s = fract((pm.x + pm.z * 1.3 + pm.y * 0.8) * 0.045 - TIME * 0.22);
			EMISSION += (c * 1.4 + 0.20) * pouls * smoothstep(0.93, 0.995, s) * step(s, 0.995);
		}
	} else {
		float t1 = tache(uv * 0.42);
		vec3 t2 = texture(grain, uv * 0.23).rgb;
		tremble = (t1 - 0.5) * 0.35;
		c *= mix(vec3(0.84, 0.86, 0.96), vec3(1.07, 1.05, 1.0), smoothstep(0.49, 0.51, t1));
		float e = UV2.x > 0.0 ? min(UV2.x - abs(UV.x), UV2.y - abs(UV.y)) : 9.0;
		if (k == 1) {
			// l'oxydation : elle naît sous les joints, coule vers le bas, et ne prend que certains endroits
			float mur = 1.0 - smoothstep(0.45, 0.7, abs(n.y));
			float zone = smoothstep(0.53, 0.70, tache(uv * 0.115 + 21.0)) * 0.85 + smoothstep(0.60, 0.72, tache(uv.yx * 0.31 + 5.0)) * 0.35;
			float r = -1.0;
			if (UV2.x > 0.0) {
				// une plaque sur deux a mieux tenu que l'autre
				vec2 q = floor(UV2 * 60.0 + 0.5);
				zone *= mix(0.12, 1.0, smoothstep(0.42, 0.75, fract(sin(dot(q, vec2(12.9898, 78.233))) * 437.585)));
				float x = uv.x + 0.05 * sin(uv.y * 2.3 + uv.x);
				float f1 = 0.5 + 0.25 * (sin(x * 3.1 + 1.7) + sin(x * 7.3 + sin(x * 1.9) * 2.0));
				float f2 = 0.5 + 0.5 * sin(x * 17.0 + 3.0 * sin(x * 4.7));
				float coule = (0.05 + 1.30 * f1 * f1 * (0.55 + 0.45 * f2)) * zone - 0.05;
				r = mix(-1.0, coule - (UV2.y - UV.y), mur);                          // depuis le joint du haut
				r = max(r, mix(-1.0, (0.05 + 0.26 * f1 * (0.7 + 0.3 * f2)) * zone - 0.07 - (UV2.y + UV.y) * 0.8, mur));   // et rongé en bas
				r = max(r, 0.15 * zone - 0.085 - e * 0.6);
			}
			r += (t2.r - 0.5) * 0.14 * zone;
			float halo = smoothstep(-0.050, -0.035, r) * step(0.02, zone);
			float coeur = smoothstep(0.055, 0.070, r) * step(0.02, zone);
			c = mix(c, mix(c, vec3(0.560, 0.330, 0.200), 0.78), halo);
			c = mix(c, vec3(0.390, 0.205, 0.140), coeur * 0.85);
			brillant = 0.20 * (1.0 - halo);
			c *= 1.0 + 0.20 * (1.0 - smoothstep(0.025, 0.045, e)) * (1.0 - 0.7 * halo);
		} else if (k == 2) {
			brillant = 0.75;
			vec3 r = reflet_ciel(reflect(-v, n), (t1 - 0.5) * 0.2);
			EMISSION = r * (0.05 + 0.30 * pow(1.0 - max(dot(n, v), 0.0), 3.0)) * (0.5 + c);
		} else if (k == 4) {
			// pierre oumée : lisse, quelques fissures épaisses, des arêtes claires
			float ici = smoothstep(0.55, 0.72, tache(uv * 0.21 + 7.0));
			float f = texture(grain, uv * 0.055 + 0.3).b;
			c *= 1.0 - 0.55 * fissures * (1.0 - smoothstep(0.0, 0.015 + 0.075 * ici, f)) * smoothstep(0.05, 0.4, ici);
			c *= 1.0 + 0.16 * (1.0 - smoothstep(0.05, 0.08, e));
			brillant = 0.06;
		}
		ALBEDO = c;
	}
}

void light() {
	DIFFUSE_LIGHT += toon(dot(NORMAL, LIGHT), tremble) * ATTENUATION * LIGHT_COLOR / PI;
	float r = max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0);
	SPECULAR_LIGHT += brillant * (0.35 * smoothstep(0.955, 0.965, r) + 0.45 * smoothstep(0.988, 0.992, r)) * ATTENUATION * LIGHT_COLOR / PI;
}
