shader_type spatial;
render_mode unshaded, shadows_disabled;
// Tout ce qui est bâti dans les Forges : basalte en orgues, pierre oumée noircie, tôles de la Main Noire.
// COLOR.rgb : la couleur ; COLOR.a : la sorte, sur 5 (0 mat, 1 métal peint, 2 métal nu, 4 pierre oumée, 5 lumière). UV, UV2 : place sur la plaque et ses demi-côtés.
// CUSTOM0.rgb : la lumière de la braise, calculée d'avance (racine, sur 4). mobile : ce qui bouge n'a pas de lumière rangée, on la devine.
#include "res://shaders/roche.gdshaderinc"
uniform bool mobile = false;
uniform float braise_y = -36.0;
uniform float maree = -9999.0;       // le niveau d'une braise qui monte
uniform float chauffe = 0.0;          // 1 : le métal sort du four
varying vec3 pm;
varying vec3 nm;
varying vec3 pl;
varying vec3 nl;
varying vec3 recu;
const float PALIERS = 0.95;

void vertex() {
	pl = VERTEX;
	nl = NORMAL;
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	recu = CUSTOM0.rgb;
}

float tache(vec2 p) {
	p += 1.1 * vec2(sin(p.y * 0.83 + 1.3), sin(p.x * 0.71 + 4.1));
	return 0.5 + 0.154 * (sin(p.x + p.y * 0.62) + sin(p.y * 1.27 - p.x * 0.45 + 2.0) + 0.6 * sin(p.x * 2.13 - p.y * 0.9 + 0.7) + 0.45 * sin(p.y * 2.9 + p.x * 1.7 + 5.0));
}

void fragment() {
	int k = int(COLOR.a * 5.0 + 0.5);
	vec3 c = COLOR.rgb;
	vec3 n = normalize(nm);
	vec3 a = abs(nl);
	vec2 uv = a.y > a.x && a.y > a.z ? pl.xz : (a.x > a.z ? pl.zy : pl.xy);
	if (k == 5) {
		// de la braise dans un creuset : deux tons qui tournent
		float t = tache(uv * 2.3 + vec2(TIME * 0.12, sin(TIME * 0.2)));
		ALBEDO = mix(vec3(0.985, 0.365, 0.060), vec3(1.0, 0.775, 0.330), smoothstep(0.52, 0.56, t));
	} else if (k == 3) {
		// une lueur qui a sa propre couleur : l'eau derrière la pierre, le jour entre deux planches
		float t = tache(uv * 1.9 + vec2(sin(TIME * 0.3), TIME * 0.25));
		ALBEDO = c * mix(0.86, 1.22, smoothstep(0.52, 0.56, t));
	} else {
		float t1 = tache(uv * (k == 0 ? 0.55 : 0.42));
		c *= mix(vec3(0.84, 0.85, 0.98), vec3(1.08, 1.05, 1.0), smoothstep(0.49, 0.515, t1));
		float e = UV2.x > 0.0 ? min(UV2.x - abs(UV.x), UV2.y - abs(UV.y)) : 9.0;
		float mur = 1.0 - smoothstep(0.45, 0.7, abs(n.y));
		float pixel = clamp(length(fwidth(pm)), 0.004, 0.2);
		if (k == 0) {
			// le basalte : une arête claire, un creux sombre contre le prisme d'à côté, et de rares cassures en travers
			c *= 1.0 + 0.55 * smoothstep(-pixel, pixel, 0.075 - e) * step(0.14, UV2.x);
			float casse = fract(pl.y * 0.31 + 0.16 * tache(pl.xz * 1.3) + 0.37 * sin(floor(dot(nl.xz, vec2(2.0, 3.3))) * 5.1));
			c *= 1.0 - 0.45 * mur * (1.0 - smoothstep(0.010, 0.022 + pixel * 0.3, abs(casse - 0.5))) * step(0.14, UV2.x);
			// la cendre se pose sur le dessus
			c = mix(c, vec3(0.335, 0.292, 0.315) * (0.9 + 0.2 * step(0.5, t1)), smoothstep(0.62, 0.68, n.y + (t1 - 0.5) * 0.5) * step(0.001, UV2.x));
		} else if (k == 1) {
			// l'oxydation : elle naît sous les joints, coule vers le bas, et ne prend que certains endroits
			float zone = smoothstep(0.47, 0.64, tache(uv * 0.115 + 21.0)) * 0.95 + smoothstep(0.54, 0.66, tache(uv.yx * 0.31 + 5.0)) * 0.35;
			float r = -1.0;
			if (UV2.x > 0.0) {
				vec2 q = floor(UV2 * 60.0 + 0.5);
				zone *= mix(0.12, 1.0, smoothstep(0.35, 0.70, fract(sin(dot(q, vec2(12.9898, 78.233))) * 437.585)));
				float x = uv.x + 0.05 * sin(uv.y * 2.3 + uv.x);
				float f1 = 0.5 + 0.25 * (sin(x * 3.1 + 1.7) + sin(x * 7.3 + sin(x * 1.9) * 2.0));
				float f2 = 0.5 + 0.5 * sin(x * 17.0 + 3.0 * sin(x * 4.7));
				float coule = (0.05 + 1.30 * f1 * f1 * (0.55 + 0.45 * f2)) * zone - 0.05;
				r = mix(-1.0, coule - (UV2.y - UV.y), mur);
				r = max(r, mix(-1.0, (0.05 + 0.26 * f1 * (0.7 + 0.3 * f2)) * zone - 0.07 - (UV2.y + UV.y) * 0.8, mur));
				r = max(r, 0.15 * zone - 0.085 - e * 0.6);
			}
			float halo = smoothstep(-0.050, -0.035, r) * step(0.02, zone);
			float coeur = smoothstep(0.055, 0.070, r) * step(0.02, zone);
			c = mix(c, mix(c, vec3(0.560, 0.330, 0.200), 0.78), halo);
			c = mix(c, vec3(0.390, 0.205, 0.140), coeur * 0.85);
			c *= 1.0 + 0.24 * (1.0 - smoothstep(0.025, 0.045, e)) * (1.0 - 0.7 * halo);
		} else if (k == 4) {
			// pierre oumée : lisse, de rares fissures épaisses, des arêtes claires, et de la suie vers le bas
			float ici = smoothstep(0.50, 0.66, tache(uv * 0.21 + 7.0));
			float f = texture(grain, uv * 0.055 + 0.3).b;
			c *= 1.0 - 0.55 * (1.0 - smoothstep(0.0, 0.015 + 0.075 * ici, f)) * smoothstep(0.05, 0.4, ici);
			c *= 1.0 + 0.26 * (1.0 - smoothstep(0.05, 0.05 + pixel, e));
			c = mix(c, vec3(0.335, 0.292, 0.315), 0.55 * smoothstep(0.80, 0.86, n.y + (t1 - 0.5) * 0.7));
		} else {
			c *= 1.0 + 0.30 * (1.0 - smoothstep(0.025, 0.045, e));
		}
		// la lumière
		vec3 lum = recu * recu * 4.0;
		if (mobile) {
			float pres = exp(-max(pm.y - braise_y, 0.0) * 0.045);
			lum = vec3(2.3, 0.72, 0.17) * (0.10 + 0.90 * smoothstep(-0.75, 1.0, -n.y)) * pres + vec3(0.10, 0.085, 0.13);
		}
		if (maree > -9000.0) {
			lum += vec3(1.9, 0.56, 0.12) * exp(-max(pm.y - maree, 0.0) * 0.30) * (0.30 + 0.70 * smoothstep(-0.8, 0.9, -n.y));
		}
		float touche = (t1 - 0.5) * 0.8;
		float force = dot(lum, vec3(0.30, 0.50, 0.20));
		vec3 teinte = mix(lum / max(force, 0.001), vec3(1.0), 0.16);
		float l = log2(force + 0.02) * PALIERS + touche * 0.9;
		float q = floor(l) + smoothstep(0.32, 0.68, fract(l));
		force = max(0.0, exp2((q - touche * 0.9) / PALIERS) - 0.02);
		force = 1.12 * force / (1.0 + 0.95 * force);
		vec3 fond = c;
		c = c * teinte * force * 1.55 + c * vec3(0.27, 0.255, 0.43) * (0.62 + 0.38 * n.y);
		if (k == 2) {
			// le métal nu prend un reflet de la fournaise, à bord net
			vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
			float r = reflect(-v, n).y;
			c += fond * vec3(0.85, 0.27, 0.07) * smoothstep(0.18, 0.24, -r + (t1 - 0.5) * 0.3) * (0.25 + 0.75 * min(force, 1.0));
		}
		c = mix(vec3(dot(c, vec3(0.30, 0.55, 0.15))), c, 0.88);
		if (chauffe > 0.0) {
			float ch = tache(uv * 1.7 + 4.0) * 0.5 + chauffe * 1.25 - 0.62;
			c = mix(c, vec3(0.70, 0.105, 0.040), smoothstep(0.02, 0.06, ch));
			c = mix(c, vec3(0.985, 0.365, 0.060), smoothstep(0.25, 0.29, ch));
			c = mix(c, vec3(1.0, 0.775, 0.330), smoothstep(0.92, 0.96, ch));
		}
		vec3 vl = lueur.xyz - pm;
		float dl = length(vl);
		float al = max(0.0, 1.0 - dl / 11.0);
		c += fond * lueur_teinte * lueur.w * al * al * (0.35 + 0.65 * max(0.0, dot(n, vl / max(dl, 0.1))));
		c += fond * feux(pm, n) * 1.3;
		if (lampe.w > 0.0) {
			float fa = faisceau(pm);
			if (fa > 0.002) {
				vec3 w = normalize(lampe.xyz - pm);
				vec3 y = fond * 1.45 * (0.12 + 0.88 * max(0.0, dot(n, w))) * vec3(1.0, 0.90, 0.74) * fa * (0.05 + 0.95 * (ombres > 0.5 ? ombre_portee(pm, n, FRAGCOORD.xy) : 1.0));
				c += y / (1.0 + 0.75 * y.g + 1.6 * dot(c, vec3(0.3, 0.5, 0.2)));
			}
		}
		ALBEDO = c;
	}
}
