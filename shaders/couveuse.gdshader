shader_type spatial;
render_mode unshaded, shadows_disabled;
// La bête qui couve dans la braise. Une peau de roche sombre en grandes plaques, le feu entre elles, un dos de basalte. Elle respire, et elle ouvre l'œil.
// COLOR.rgb : la couleur ; COLOR.a : combien le feu se voit entre les plaques ; UV2.x : combien ce point bouge quand elle respire ; UV2.y : 1 sur l'œil.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float braise_y = -36.0;
uniform float ouvert = 0.0;           // l'œil : 0 fermé, 1 grand ouvert
uniform float souffle = 0.0;          // où elle en est de sa respiration, de -1 à 1
uniform float colere = 0.0;           // le feu sous la peau monte
uniform float petit = 1.0;            // pour ses petits : le dessin de la peau est autant de fois plus fin
uniform float gel = 0.0;              // pris par le Frein
// CUSTOM0 : ce qui suit la tête, la mâchoire, la patte droite, la gauche.
uniform vec2 tete = vec2(0.0);        // vers où elle la tourne : de côté, puis vers le haut
uniform float gueule = 0.0;           // de combien elle l'ouvre, en radians
uniform vec2 pattes = vec2(0.0);      // de combien elle lève la droite et la gauche
varying vec3 pm;
varying vec3 nm;
varying vec3 pl;
varying vec3 nl;

void tourner_x(inout vec3 v, inout vec3 n, vec3 c, float a) {
	vec3 d = v - c;
	float s = sin(a);
	float k = cos(a);
	v = c + vec3(d.x, d.y * k - d.z * s, d.y * s + d.z * k);
	n = vec3(n.x, n.y * k - n.z * s, n.y * s + n.z * k);
}

void vertex() {
	pl = VERTEX;
	nl = NORMAL;
	VERTEX += NORMAL * UV2.x * souffle * 0.34 + vec3(0.0, UV2.x * souffle * 0.22, 0.0);
	vec4 q = CUSTOM0;
	if (q.r + q.g + q.b + q.a > 0.002 && petit < 1.5) {
		// la mâchoire tombe, le crâne se relève un peu
		tourner_x(VERTEX, NORMAL, vec3(0.0, 1.5, 10.0), gueule * q.g);
		tourner_x(VERTEX, NORMAL, vec3(0.0, 2.7, 6.5), -(tete.y + gueule * 0.28) * q.r);
		float a = tete.x * q.r;
		vec3 d = VERTEX - vec3(0.0, 0.0, 6.0);
		VERTEX.x = d.x * cos(a) + d.z * sin(a);
		VERTEX.z = 6.0 - d.x * sin(a) + d.z * cos(a);
		NORMAL = vec3(NORMAL.x * cos(a) + NORMAL.z * sin(a), NORMAL.y, -NORMAL.x * sin(a) + NORMAL.z * cos(a));
		tourner_x(VERTEX, NORMAL, vec3(0.0, 3.0, 3.6), -pattes.x * q.b - pattes.y * q.a);
	}
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec3 trois(vec3 a, float e, float o) {
	return texture(grain, pl.zy * e * petit + o).rgb * a.x + texture(grain, pl.xz * e * petit + o).rgb * a.y + texture(grain, pl.xy * e * petit + o).rgb * a.z;
}

void fragment() {
	vec3 a = pow(abs(nl), vec3(6.0));
	a /= a.x + a.y + a.z;
	vec3 g = trois(a, 0.040, 0.13);
	vec3 h = trois(a, 0.095, 0.47);
	vec3 n = normalize(nm);
	vec3 v = normalize(CAMERA_POSITION_WORLD - pm);
	vec3 c = COLOR.rgb;
	const vec3 ROUGE = vec3(0.72, 0.105, 0.035);
	const vec3 ORANGE = vec3(0.99, 0.40, 0.065);
	const vec3 JAUNE = vec3(1.0, 0.80, 0.36);
	if (UV2.y > 0.5) {
		// l'œil : une paupière de pierre, une fente de feu, et une pupille couchée qui suit
		float y = UV.y;
		float bord = 0.95 * ouvert * (1.0 - UV.x * UV.x * 0.9) - abs(y + 0.05);
		vec3 oeil = mix(ORANGE, JAUNE, smoothstep(0.10, 0.16, bord));
		oeil = mix(oeil, vec3(1.0, 0.95, 0.74), smoothstep(0.30, 0.36, bord));
		oeil = mix(oeil, vec3(0.11, 0.035, 0.045), smoothstep(-0.02, 0.02, 0.15 + 0.10 * ouvert - length(vec2(UV.x * 0.55, y * 1.6))));
		// fermée, la paupière a la couleur du cuir : deux plis au-dessus, et un fil de braise dans la fente
		vec3 paup = vec3(0.36, 0.29, 0.34) * mix(0.80, 1.10, step(y + 0.05, 0.0));
		float cils = y + 0.05 + 0.10 * UV.x * UV.x;
		paup *= 1.0 - 0.55 * (smoothstep(0.045, 0.02, abs(cils - 0.34)) + smoothstep(0.035, 0.015, abs(cils - 0.56))) * step(abs(UV.x), 0.9);
		paup = mix(paup, vec3(0.10, 0.05, 0.07), smoothstep(0.10, 0.06, abs(cils)));
		c = mix(paup, oeil, smoothstep(0.0, 0.05, bord));
		if (bord > 0.0) {
			ALBEDO = c;
		}
	}
	float ton = smoothstep(0.46, 0.53, h.r);
	c *= mix(vec3(0.80, 0.80, 1.0), vec3(1.14, 1.08, 1.0), ton);
	float pres = exp(-max(pm.y - braise_y, 0.0) * 0.05);
	vec3 lum = vec3(2.4, 0.70, 0.16) * smoothstep(-0.35, 1.05, -n.y + (g.r - 0.5) * 0.4) * pres + vec3(0.20, 0.16, 0.26);
	// la coulée tombe juste derrière elle : son échine et ses flancs en prennent la lumière
	lum += vec3(1.9, 0.66, 0.17) * max(0.0, dot(n, normalize(vec3(-0.55, 0.55, -0.85)))) * 0.75;
	float f = dot(lum, vec3(0.30, 0.50, 0.20));
	float l = log2(f + 0.02) * 0.95;
	l = floor(l) + smoothstep(0.35, 0.65, fract(l));
	lum *= (exp2(l / 0.95) - 0.02) / max(f, 0.001);
	vec3 p = c * lum * 1.35 + c * vec3(0.22, 0.20, 0.34);
	// le liseré de la fournaise, derrière elle : c'est lui qui la détache du lac
	float nv = clamp(dot(n, v), 0.0, 1.0);
	p += vec3(0.95, 0.30, 0.07) * (0.25 + c) * smoothstep(0.66, 0.72, 1.0 - nv + (h.r - 0.5) * 0.2) * 0.75 * step(0.02, COLOR.a);
	// de grosses plaques de peau, serrées : un creux sombre, une arête claire
	float pli = (1.0 - smoothstep(0.045, 0.075, h.b)) * step(0.02, COLOR.a);
	float arete = smoothstep(0.075, 0.10, h.b) * (1.0 - smoothstep(0.15, 0.19, h.b)) * step(0.02, COLOR.a);
	p *= 1.0 - 0.58 * pli + 0.34 * arete * smoothstep(-0.2, 0.5, n.y);
	// le feu entre les plaques
	float feu = COLOR.a * (1.0 + 0.55 * colere + 0.20 * souffle);
	float fente = 0.30 * feu - g.b;
	float px = clamp(fwidth(g.b), 0.008, 0.08);
	p = mix(p, p * 0.45, smoothstep(-px, px, fente + 0.055) * step(0.05, feu));
	p = mix(p, ROUGE, smoothstep(-px, px, fente) * step(0.05, feu));
	p = mix(p, ORANGE, smoothstep(-px, px, fente - 0.055));
	p = mix(p, JAUNE, smoothstep(-px, px, fente - 0.14));
	if (UV2.y > 0.5) {
		float bord = 0.95 * ouvert * (1.0 - UV.x * UV.x * 0.9) - abs(UV.y + 0.05);
		p = mix(p, ROUGE * 1.2, smoothstep(0.035, 0.015, abs(UV.y + 0.05 + 0.10 * UV.x * UV.x)) * (1.0 - smoothstep(0.0, 0.1, ouvert)) * step(abs(UV.x), 0.8));
		p = mix(p, ALBEDO, smoothstep(0.0, 0.03, bord));
	}
	p = mix(p, vec3(0.45, 0.80, 0.90) * (0.25 + dot(p, vec3(0.4))), gel * 0.55);
	ALBEDO = p;
}
