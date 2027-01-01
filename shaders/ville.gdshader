shader_type spatial;
render_mode ambient_light_disabled, cull_back, shadows_disabled;
// La Cité muette, la nuit. La nuit y est arrêtée depuis le Grand départ : la lune ne bouge pas, les lanternes non plus. Tout est donc calculé d'avance.
// COLOR.rgb : peinture ; COLOR.a : sorte, sur 5 (0 mat, 1 façade vue de loin, 2 métal, 3 fenêtre ou porte, 4 pierre, 5 lumière).
// Sorte 1 : UV = travée, hauteur en mètres ; UV2 = largeur d'une travée, graine. Sorte 3 : UV = mètres depuis le milieu du seuil ; UV2.x = ce que c'est, UV2.y = graine.
// lumiere : les lanternes vues d'en haut (r force, gb d'où elle vient, a hauteur de la source) ; ombre : jusqu'à quelle hauteur la lune est cachée.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform sampler2D lumiere : repeat_disable, filter_linear;
uniform sampler2D ombre : repeat_disable, filter_linear;
uniform vec4 cadre = vec4(0.0, 0.0, 0.0, 0.0);        // coin et inverse de la taille de la carte ; zéro : pas de carte
uniform vec3 lune = vec3(-0.46, 0.60, 0.654);         // vers la lune
uniform vec4 echelle = vec4(-8.0, 48.0, -8.0, 64.0);   // dans les cartes : le bas et l'étendue des hauteurs (lanternes, puis ombres)
uniform float interieur = 0.0;                        // 1 : une grande salle, la nuit n'y entre que par les verrières
uniform float reveil = 0.0;                            // 1 : les horloges sont reparties, la ville respire un peu plus fort
// la Mémoire : une bulle de passé (centre, rayon) où la ville est encore habitée, au dernier soir
global uniform vec4 souvenir;
varying vec3 pm;
varying vec3 nm;
varying float eclat;
const vec3 CIEL = vec3(0.165, 0.235, 0.450);
const vec3 LUNE = vec3(0.235, 0.345, 0.550);
uniform vec3 feu_lampe = vec3(1.55, 0.94, 0.42);       // la couleur des lanternes

float h1(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void vertex() {
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

// une fenêtre en arche : p en mètres depuis son milieu, d demi-largeur, b et h bas et haut
float arche(vec2 p, float d, float b, float h) {
	float y = max(p.y - (h - d), 0.0);
	return max(length(vec2(p.x, y)) - d, b - p.y);
}

void fragment() {
	int k = int(COLOR.a * 5.0 + 0.5);
	vec3 n = normalize(nm);
	vec3 a = abs(n);
	vec2 uv = a.y > 0.6 ? pm.xz : (a.x > a.z ? pm.zy : pm.xy);
	vec3 c = COLOR.rgb;
	vec3 g = texture(grain, uv * 0.045).rgb;
	float touche = (g.r - 0.5) * 0.9 + (texture(grain, uv * 0.017 + 0.37).r - 0.5) * 0.6;
	vec3 feu = vec3(0.0);
	float px = length(fwidth(uv));
	float net = 1.0 - smoothstep(0.03, 0.16, px);
	eclat = 0.0;
	if (k == 5) {
		ALBEDO = vec3(0.0);
		EMISSION = c * 1.35;
	} else {
		// deux tons par surface, bord net
		c *= mix(vec3(0.86, 0.87, 1.00), vec3(1.08, 1.05, 1.0), smoothstep(-0.03, 0.03, touche));
		if (k == 4) {
			// pierre taillée : des rangées de blocs, chacun d'un seul ton
			bool sol = a.y > 0.6;
			vec2 t = sol ? vec2(1.05, 0.72) : vec2(1.35, 0.62);
			vec2 q = (uv + (g.gb - 0.5) * 0.22) / t;
			float r = floor(q.y);
			q.x = q.x * (0.75 + 0.6 * h1(r + 3.0)) + h1(r) * 7.0;
			vec2 i = vec2(floor(q.x), r);
			vec2 f = abs(fract(q) - 0.5) * t;
			float bord = min(t.x * 0.5 - f.x, t.y * 0.5 - f.y);
			float creux = 1.0 - smoothstep(0.018, 0.045, bord);
			c *= mix(1.0, 0.86 + 0.26 * h2(i), net);
			c *= 1.0 - (sol ? 0.30 : 0.36) * creux * net;
			c *= 1.0 + 0.14 * net * (smoothstep(0.045, 0.06, bord) - smoothstep(0.085, 0.10, bord));
		} else if (k == 1) {
			// façade lointaine : les fenêtres sont peintes
			float et = floor(UV.y / 3.05);
			float tr = floor(UV.x);
			vec2 q = vec2((fract(UV.x) - 0.5) * UV2.x, UV.y - et * 3.05);
			float gr = floor(UV2.y * 499.0 + 0.5);
			float ha = h2(vec2(tr + gr, et + gr * 0.37));
			float la = 0.035 + px * 0.7;
			float d = arche(q, 0.46, 0.85, 2.25);
			float la_ = step(0.0, UV.y) * step(0.16, ha);
			float cadre_ = (1.0 - smoothstep(0.13 - la, 0.13 + la, d)) * la_;
			float vitre = (1.0 - smoothstep(-la, la, d)) * la_;
			c = mix(c, c * 1.45 + 0.03, cadre_ * (1.0 - vitre));
			c = mix(c, vec3(0.050, 0.075, 0.16), vitre);
			float al = step(0.70, ha);
			feu += vec3(1.0, 0.62, 0.24) * vitre * al * (0.75 + 0.45 * h1(ha * 57.0));
			float bande = smoothstep(2.86, 2.90, q.y) * net;
			c *= 1.0 + 0.30 * bande;
		} else if (k == 3) {
			float s = floor(UV2.y * 199.0 + 0.5) / 199.0;
			vec2 q = UV;
			if (UV2.x < 1.5) {
				// une fenêtre : cadre clair, croisée, et derrière, une lampe restée allumée ou la nuit
				float d = arche(q, 0.50, 0.0, 1.62);
				float la = 0.012 + px * 0.6;
				float vitre = 1.0 - smoothstep(-la, la, d);
				float croix = min(abs(q.x), abs(q.y - 0.92));
				float bois = (1.0 - smoothstep(0.035 - la, 0.035 + la, croix)) * net;
				c = mix(c * (1.0 - 0.35 * smoothstep(0.14, 0.20, d)), mix(vec3(0.055, 0.085, 0.18), vec3(0.16, 0.24, 0.42), smoothstep(0.02, 0.04, fract(q.x * 0.8 + q.y * 0.5 + s) - 0.72) * net), vitre);
				float al = clamp(UV2.x, 0.0, 1.0) * vitre;
				// dedans : un rideau d'un côté, un vase, la lampe
				float ri = smoothstep(0.0, 0.03, abs(q.x + 0.02 * sin(q.y * 9.0)) - (0.30 + 0.12 * h1(s * 71.0)));
				float vase = 1.0 - smoothstep(0.0, 0.03, length(vec2((q.x - 0.14 + 0.3 * h1(s * 13.0)) * 1.1, max(q.y - 0.16, 0.0) * 0.55)) - 0.10);
				vec3 l = mix(vec3(1.05, 0.70, 0.30), vec3(1.22, 0.96, 0.55), smoothstep(0.75, 0.70, length(q - vec2(0.1, 1.0))));
				l = mix(l, vec3(0.86, 0.38, 0.17), ri * net);
				l = mix(l, vec3(0.36, 0.17, 0.12), vase * net * step(0.4, h1(s * 29.0)));
				feu += l * al;
				c *= 1.0 - al;
				c *= 1.0 - 0.75 * bois * vitre;
				feu *= 1.0 - 0.80 * bois;
			} else {
				// une porte ronde : planches cintrées, anneau de métal, imposte allumée
				float d = arche(q, 0.72, -0.1, 2.15);
				float la = 0.012 + px * 0.6;
				float por = 1.0 - smoothstep(-la, la, d);
				float pl = smoothstep(0.02, 0.05, abs(fract(q.x * 3.4 + 0.5) - 0.5));
				vec3 b = mix(vec3(0.22, 0.30, 0.40), vec3(0.42, 0.24, 0.20), step(0.5, h1(s * 17.0))) * mix(1.0, 0.62 + 0.38 * pl, net);
				float an = abs(length(q - vec2(0.0, 1.12)) - 0.30);
				b = mix(b, vec3(0.74, 0.56, 0.26), (1.0 - smoothstep(0.03, 0.05, an)) * net);
				float im = smoothstep(1.62 - la, 1.62 + la, q.y);
				c = mix(c, mix(b, vec3(0.06, 0.09, 0.18), im), por);
				feu += vec3(1.1, 0.72, 0.32) * por * im * step(2.5, UV2.x);
			}
		} else if (k == 2) {
			eclat = 0.6;
		}
		// la nuit : le ciel par en dessus, la lune par paliers
		vec3 L = mix(CIEL * (0.62 + 0.38 * n.y), vec3(0.185, 0.185, 0.290) * (0.80 + 0.20 * n.y), interieur);
		float nl = dot(n, lune) + touche * 0.18;
		float jl = 0.55 * smoothstep(0.02, 0.07, nl) + 0.45 * smoothstep(0.52, 0.58, nl);
		float f = 0.0;
		vec2 u = (pm.xz + n.xz * 0.75 - cadre.xy) * cadre.zw;
		if (cadre.z > 0.0 && all(greaterThan(u, vec2(0.0))) && all(lessThan(u, vec2(1.0)))) {
			float hs = texture(ombre, (pm.xz + n.xz * 0.35 - cadre.xy) * cadre.zw).r * echelle.w + echelle.z;
			jl *= smoothstep(-0.22, 0.22, pm.y - hs + touche * 1.6);
			vec4 m = texture(lumiere, u);
			vec2 di = m.gb * 2.0 - 1.0;
			float dy = pm.y - (m.a * echelle.y + echelle.x);
			f = m.r * 2.0 * (dy < 0.0 ? 1.0 : exp(-dy * dy * 0.12));
			f *= mix(0.42 + 0.75 * max(dot(n.xz, di), 0.0), 1.0, smoothstep(0.3, 0.8, a.y));
			f *= n.y > 0.5 && dy > 0.4 ? 0.35 : 1.0;
		} else if (cadre.z >= 0.0) {
			// hors de la carte : la lumière des rues monte du pied des murs
			f = k == 1 ? 0.95 * exp(-max(UV.y, 0.0) * 0.34) * (0.45 + 0.9 * g.g) : 0.0;
		}
		// la lumière des lanternes, posée par paliers
		float e = log2(f + 0.02) * 1.15 + touche * 0.8;
		float q_ = floor(e) + smoothstep(0.34, 0.66, fract(e));
		f = max(0.0, exp2((q_ - touche * 0.8) / 1.15) - 0.022);
		f = 1.10 * f / (1.0 + 0.55 * f);
		L += LUNE * jl + feu_lampe * f;
		ALBEDO = c;
		EMISSION = c * L + feu * (1.0 + 0.10 * reveil * sin(TIME * 1.7 + pm.x * 0.2));
	}
	if (souvenir.w > 0.1) {
		float ds = length(pm - souvenir.xyz) + (texture(grain, uv * 0.05).r - 0.5) * 5.0;
		float sv = 1.0 - smoothstep(souvenir.w - 0.6, souvenir.w, ds);
		vec3 soir = ALBEDO * (vec3(0.94, 0.69, 0.45) * (0.62 + 0.38 * n.y) + vec3(0.60, 0.45, 0.25) * max(dot(n, normalize(vec3(0.6, 0.35, 0.5))), 0.0));
		EMISSION = mix(EMISSION, k == 5 ? EMISSION * vec3(1.1, 1.0, 0.85) : max(soir, EMISSION * vec3(1.05, 0.92, 0.72)), sv);
		EMISSION += vec3(1.3, 0.86, 0.36) * smoothstep(souvenir.w - 1.8, souvenir.w - 0.6, ds) * (1.0 - smoothstep(souvenir.w - 0.6, souvenir.w, ds)) * step(souvenir.w, 150.0);
	}
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

// ce qui bouge vraiment : la lampe de Soren, les tirs, le feu
void light() {
	float d = dot(NORMAL, LIGHT);
	float p = 0.45 * smoothstep(0.0, 0.06, d) + 0.55 * smoothstep(0.42, 0.50, d);
	DIFFUSE_LIGHT += p * ATTENUATION * LIGHT_COLOR / PI;
	SPECULAR_LIGHT += eclat * smoothstep(0.96, 0.97, max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0)) * 0.4 * ATTENUATION * LIGHT_COLOR / PI;
}
