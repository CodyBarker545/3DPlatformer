shader_type sky;

// Broad painted cloud bands over a warm break near the sun. No texture needed.
uniform vec3 high : source_color = vec3(0.1, 0.14, 0.22);
uniform vec3 low : source_color = vec3(0.42, 0.5, 0.54);
uniform vec3 cloud : source_color = vec3(0.13, 0.14, 0.2);
uniform vec3 warm : source_color = vec3(1.0, 0.66, 0.38);

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void sky() {
	float up = max(EYEDIR.y, 0.0);
	vec3 color = mix(low, high, smoothstep(0.0, 0.55, up));
	float sun = LIGHT0_ENABLED ? max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0) : 0.0;
	color = mix(color, warm, pow(sun, 5.0) * 0.75);
	vec2 at = EYEDIR.xz / (up + 0.22) * 1.3 + TIME * 0.006;
	float puff = noise(at + 40.0) * 0.5 + noise(at * 2.3 + 87.0) * 0.27 + noise(at * 5.1 + 140.0) * 0.15 + noise(at * 11.0 + 200.0) * 0.08;
	float cover = smoothstep(0.42, 0.56, puff) * smoothstep(0.02, 0.2, up);
	float rim = cover * (1.0 - smoothstep(0.5, 0.64, puff));
	color = mix(color, cloud, cover * 0.8);
	color += warm * rim * (0.03 + pow(sun, 4.0) * 0.6);
	COLOR = mix(low * 0.8, color, smoothstep(-0.15, 0.02, EYEDIR.y));
}
