shader_type sky;

// A gouache storm: big slanting swells of cloud in a few flat greens, torn cream edges, and one warm
// break near the sun. Matches Docs/LevelConcepts/wharf.png. No texture needed.
uniform vec3 dark : source_color = vec3(0.13, 0.24, 0.24);
uniform vec3 middle : source_color = vec3(0.23, 0.36, 0.33);
uniform vec3 light : source_color = vec3(0.38, 0.50, 0.44);
uniform vec3 cream : source_color = vec3(0.70, 0.76, 0.66);
uniform vec3 far : source_color = vec3(0.49, 0.49, 0.61);
uniform vec3 warm : source_color = vec3(1.0, 0.72, 0.42);
uniform float drift = 0.006;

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
float band(float edge, float v) {
	return smoothstep(edge - 0.012, edge + 0.012, v);
}

void sky() {
	float up = max(EYEDIR.y, 0.0);
	float sun = LIGHT0_ENABLED ? max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0) : 0.0;
	vec2 flat_at = EYEDIR.xz / (up + 0.42);
	// Everything leans one way, as if the wind had combed it.
	vec2 at = vec2(flat_at.x * 0.80 + flat_at.y * 0.60, -flat_at.x * 0.60 + flat_at.y * 0.80) * 1.7 + 50.0;
	at.x += TIME * drift * 4.0;
	vec2 bend = vec2(noise(at * vec2(0.55, 0.9)), noise(at * vec2(0.6, 1.0) + 31.0)) - 0.5;
	vec2 curl = at + bend * vec2(1.6, 0.85);
	float bristle = noise(curl * vec2(2.2, 26.0)) - 0.5;
	float fine = noise(curl * vec2(5.0, 60.0) + 9.0) - 0.5;
	float swell = noise(curl * vec2(0.55, 2.3)) * 0.58 + noise(curl * vec2(1.3, 6.5) + 17.0) * 0.42;
	float v = swell + bristle * 0.13 + fine * 0.05;

	vec3 color = mix(dark, middle, band(0.36, v));
	color = mix(color, mix(middle, light, 0.55), band(0.49, v));
	color = mix(color, light, band(0.60, v));
	// A torn pale crest where a dark swell rolls over a light one.
	float crest = band(0.60, v) * (1.0 - band(0.655, v)) + band(0.74, v) * 0.7;
	color = mix(color, cream, crest * smoothstep(0.30, 0.62, noise(curl * vec2(1.3, 3.0) + 71.0) + bristle * 0.5) * 0.85);
	color *= 1.0 + fine * 0.14;

	float glow = pow(sun, 7.0);
	color = mix(color, warm * (0.72 + 0.4 * v), clamp(glow * 0.85, 0.0, 0.85));
	// The storm melts into the lilac distance.
	color = mix(mix(far, warm, glow * 0.6), color, smoothstep(0.0, 0.26, up + bristle * 0.05));
	COLOR = mix(far * 0.75, color, smoothstep(-0.12, 0.01, EYEDIR.y));
}
