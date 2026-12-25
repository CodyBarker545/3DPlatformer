shader_type sky;

// The wharf's ordinary sky: a smooth fade from the horizon up, soft round clouds and a sun. No brush strokes.
// It takes the same colors as StormSky.gdshader, so any test sky can use it.
uniform vec3 dark : source_color; // Straight up.
uniform vec3 middle : source_color; // Halfway.
uniform vec3 light : source_color; // The shaded underside of clouds.
uniform vec3 cream : source_color; // The lit side of clouds.
uniform vec3 far : source_color; // Horizon.
uniform vec3 warm : source_color; // Sun.
uniform float drift = 0.006;
uniform float cloudy : hint_range(0.0, 1.0) = 0.45;

// Whole-number maths, because the usual fract() version can differ between neighboring cells and tear the pattern.
float hash(vec2 p) {
	uvec2 q = uvec2(ivec2(p));
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float puffs(vec2 p) {
	float sum = 0.0, part = 0.5;
	for (int i = 0; i < 6; i++) {
		sum += noise(p) * part;
		p = mat2(vec2(1.6, 1.2), vec2(-1.2, 1.6)) * p + 11.0;
		part *= 0.5;
	}
	return sum;
}

void sky() {
	float up = max(EYEDIR.y, 0.0);
	vec3 color = mix(far, middle, smoothstep(0.0, 0.28, up));
	color = mix(color, dark, smoothstep(0.22, 0.95, up));
	float sun = LIGHT0_ENABLED ? max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0) : 0.0;
	color += warm * (pow(sun, 24.0) * 0.18 + smoothstep(0.9994, 0.9997, sun) * 1.5);
	vec2 at = EYEDIR.xz / (up + 0.16) * 0.75 + 20.0 + vec2(TIME * drift, 0.0);
	float thick = puffs(at);
	float edge = mix(0.68, 0.30, cloudy);
	float cover = smoothstep(edge, edge + 0.13, thick);
	// A second look a little toward the sun says which side of each puff is lit.
	vec2 way = LIGHT0_ENABLED ? normalize(LIGHT0_DIRECTION.xz + vec2(0.001)) : vec2(1.0, 0.0);
	float lit = clamp(0.62 + (thick - puffs(at + way * 0.13)) * 3.2 - smoothstep(edge + 0.1, edge + 0.45, thick) * 0.35, 0.0, 1.0);
	vec3 cloud = mix(light, cream, lit) + warm * pow(sun, 10.0) * 0.10;
	color = mix(color, mix(far, cloud, smoothstep(0.02, 0.20, up)), cover * smoothstep(0.01, 0.10, up) * 0.95);
	COLOR = mix(far * 0.8, color, smoothstep(-0.10, 0.0, EYEDIR.y));
}
