shader_type canvas_item;
render_mode unshaded;
// Ce que Soren encaisse, vu à travers le verre : l'éclat du coup, de son côté, et les bords qui se ferment quand la vie baisse.
uniform sampler2D bruit : repeat_enable, filter_linear;
uniform vec2 cote = vec2(0.0);      // d'où vient le coup, sur l'écran
uniform float tour = 1.0;           // 1 : de face, tout le tour s'allume
uniform float coup = 0.0;
uniform float manque = 0.0;         // 0 : il va bien ; 1 : au bord de la mort
uniform float pouls = 0.0;
uniform float ratio = 1.78;
uniform float temps = 0.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	vec2 q = abs(p);
	float r = pow(q.x * q.x * q.x + q.y * q.y * q.y, 0.3333);
	float ang = atan(p.y, p.x) / 6.2831853;
	float raies = texture(bruit, vec2(ang * 5.0, r * 0.16 - temps * 0.015)).r - 0.5;
	float nappe = texture(bruit, p * vec2(ratio, 1.0) * 0.32 + vec2(temps * 0.012, -temps * 0.009)).r - 0.5;
	// la vie qui baisse
	float bord = 1.0 - manque * 0.50 - pouls * (0.05 + 0.09 * manque);
	float a = smoothstep(bord, bord + 0.42, r + (nappe * 0.55 + raies * 0.40) * (0.35 + 0.5 * manque)) * smoothstep(0.0, 0.25, manque) * (0.62 + 0.30 * manque);
	vec3 c = mix(vec3(0.30, 0.0, 0.015), vec3(0.78, 0.05, 0.02), clamp(pouls * 0.65 + raies * 0.7, 0.0, 1.0));
	// le coup
	vec2 d = normalize(p * vec2(ratio, 1.0) + vec2(0.0001, 0.0));
	float w = mix(smoothstep(-0.10, 0.92, dot(d, cote)), 1.0, tour);
	float s = 0.92 - 0.62 * min(coup, 1.0);
	float b = min(1.0, coup * 1.35) * w * smoothstep(s, s + 0.62, r + raies * 0.55 + nappe * 0.18);
	vec3 e = mix(vec3(0.95, 0.10, 0.03), vec3(1.0, 0.52, 0.22), smoothstep(0.55, 1.0, b));
	float t = 1.0 - (1.0 - a) * (1.0 - b * 0.88);
	COLOR = vec4(mix(c, e, clamp(b / max(t, 0.001), 0.0, 1.0)), t);
}
