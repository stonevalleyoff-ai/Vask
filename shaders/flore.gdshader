shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Plantes des grottes : lumière du lieu dans INSTANCE_CUSTOM (rgb, sur 3 ; a : décalage), brillance dans COLOR.a.
// uv.x : souplesse. uv.y : la fleur se referme quand Soren approche ; négatif : pierre, os ou bois, éclairés en deux tons.
#include "res://shaders/sous_sol.gdshaderinc"
uniform vec3 joueur = vec3(0.0, -999.0, 0.0);
uniform vec4 lueur = vec4(0.0, -999.0, 0.0, 0.0);
uniform vec3 lueur_teinte = vec3(1.0);
uniform float souffle = 1.0;
uniform float seul = 0.0;           // essai de solitude : plus froid, un peu éteint (les lueurs gardent leur couleur)
uniform float sombre : hint_range(0.0, 1.0) = 0.0;
uniform bool seme = true;
uniform vec3 lumiere = vec3(0.35, 0.45, 0.42);
varying vec3 lum;
varying float phase;
varying float vif;
varying float dur;

void vertex() {
	dur = step(UV.y, -0.5);
	float ferme = max(0.0, UV.y);
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	lum = seme ? INSTANCE_CUSTOM.rgb * 3.0 : lumiere;
	lum *= 1.0 - 0.95 * sombre;
	float al = max(0.0, 1.0 - distance(o, lueur.xyz) / 11.0);
	lum += lueur_teinte * lueur.w * al * al * 1.4;
	vec3 ici = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	lum += feux(ici, normalize(feu_a.xyz - ici + 0.001)) * 0.9 + vec3(1.0, 0.92, 0.78) * faisceau(ici) * mix(0.30, 0.62, dur);
	// jamais noir, jamais brûlé : ce qui est dur reste dans sa couleur
	lum = max(lum, mix(vec3(0.17, 0.20, 0.28), vec3(0.26, 0.29, 0.40), dur) * (1.0 - 0.9 * sombre) * (1.0 - 0.35 * seul));
	lum = mix(lum, 1.35 * lum / (1.0 + 0.85 * max(lum.r, max(lum.g, lum.b))), dur);
	vif = 1.0 + 0.32 * respire(ici) + 1.15 * eveil(ici) + 1.6 * anneau(ici);
	phase = (seme ? INSTANCE_CUSTOM.a : fract(o.x * 0.13 + o.z * 0.17)) * 6.283;
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float pres = 1.0 - smoothstep(0.6, 3.6, distance(o, joueur));
	// la fleur se referme
	VERTEX.xz *= 1.0 - ferme * pres * 0.78;
	VERTEX.y += ferme * pres * 0.10;
	p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 vent = vec2(sin(TIME * 0.9 + phase + p.x * 0.35), cos(TIME * 0.7 + phase * 1.7 + p.z * 0.3)) * 0.07 * souffle;
	vec2 ecart = p.xz - joueur.xz;
	float l = length(ecart);
	float pousse = (1.0 - smoothstep(0.25, 1.5, l)) * (1.0 - smoothstep(1.0, 2.6, abs(p.y - joueur.y - 0.6)));
	vent += ecart / max(l, 0.05) * pousse * 0.55;
	// le décalage est calculé dans le monde, puis ramené dans le repère de la plante
	vec3 d = vec3(vent.x, -pousse * 0.25, vent.y) * UV.x;
	mat3 m = mat3(MODEL_MATRIX);
	VERTEX += (transpose(m) * d) / dot(m[0], m[0]);
	NORMAL = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(NORMAL) * (FRONT_FACING ? 1.0 : -1.0);
	// deux tons francs sur ce qui est dur : le dessus à la lumière, le dessous dans une ombre bleutée
	float net = smoothstep(-0.02, 0.10, n.y * 0.85 + n.x * 0.30);
	vec3 demi = mix(vec3(0.62 + 0.38 * n.y), mix(vec3(0.46, 0.50, 0.66), vec3(1.05), net), dur);
	float bat = 0.90 + 0.10 * sin(TIME * 1.3 + phase * 3.0);
	vec3 mat_ = COLOR.rgb * lum * demi * 1.25;
	mat_ = mix(vec3(dot(mat_, vec3(0.30, 0.55, 0.15))), mat_, 1.0 - 0.24 * seul) * mix(vec3(1.0), vec3(0.80, 0.94, 1.15), seul);
	ALBEDO = mat_ + COLOR.rgb * COLOR.a * 1.05 * bat * vif * (1.0 - 0.45 * sombre);
}
