shader_type sky;
// Le ciel de la salle d'épreuve : une nuit bleue, des cercles gravés dans la lumière, quelques points d'or.
void sky() {
	vec3 d = EYEDIR;
	float h = d.y;
	vec3 c = mix(vec3(0.110, 0.300, 0.360), vec3(0.060, 0.105, 0.220), smoothstep(0.0, 0.22, h));
	c = mix(c, vec3(0.040, 0.050, 0.130), smoothstep(0.20, 0.75, h));
	c = mix(c, vec3(0.035, 0.070, 0.150), smoothstep(0.0, -0.35, h));
	float a = atan(d.x, -d.z);
	// des cercles autour du zénith, interrompus, qui tournent lentement
	float z = acos(clamp(h, -1.0, 1.0));
	for (int i = 0; i < 5; i++) {
		float r = 0.35 + 0.22 * float(i);
		float k = float(i);
		float seg = smoothstep(0.0, 0.03, sin(a * (3.0 + k) + TIME * 0.05 * (mod(k, 2.0) * 2.0 - 1.0) + k * 1.7) + 0.35);
		c += mix(vec3(0.16, 0.42, 0.42), vec3(0.50, 0.36, 0.16), mod(k, 2.0)) * (1.0 - smoothstep(0.0022, 0.0045, abs(z - r))) * seg * 0.75;
	}
	COLOR = c;
}
