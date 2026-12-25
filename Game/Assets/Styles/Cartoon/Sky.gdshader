shader_type sky;

// A cartoon's painted sky: strong blue above, pale turquoise lower down, a thin warm band on the horizon,
// and a few big clouds in two flat tones. It takes the same colors as RegularSky.gdshader.
uniform vec3 dark : source_color; // Straight up.
uniform vec3 middle : source_color; // Halfway.
uniform vec3 light : source_color; // The shaded underside of clouds.
uniform vec3 cream : source_color; // The lit side of clouds.
uniform vec3 far : source_color; // Horizon.
uniform vec3 warm : source_color; // Sun.
uniform float drift = 0.006;
uniform float cloudy : hint_range(0.0, 1.0) = 0.45;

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
// Two sizes of puff and no more, so a cloud is a shape and not a texture.
float puffs(vec2 p) {
	return noise(p) * 0.62 + noise(mat2(vec2(1.7, 1.3), vec2(-1.3, 1.7)) * p + 11.0) * 0.27 + noise(p * 5.1 + 31.0) * 0.11;
}

void sky() {
	float up = max(EYEDIR.y, 0.0);
	vec3 low = mix(middle, vec3(1.0), 0.45);
	vec3 color = mix(far, low, smoothstep(0.005, 0.10, up));
	color = mix(color, middle, smoothstep(0.08, 0.34, up));
	color = mix(color, dark, smoothstep(0.28, 0.95, up));
	float sun = LIGHT0_ENABLED ? max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0) : 0.0;
	color += warm * (pow(sun, 24.0) * 0.14 + smoothstep(0.9990, 0.9994, sun) * 1.5);
	vec2 at = EYEDIR.xz / (up + 0.20) * 0.95 + 23.0 + vec2(TIME * drift, 0.0);
	float thick = puffs(at);
	float edge = mix(0.78, 0.44, cloudy);
	float cover = smoothstep(edge, edge + 0.025, thick);
	vec2 way = LIGHT0_ENABLED ? normalize(LIGHT0_DIRECTION.xz + vec2(0.001)) : vec2(1.0, 0.0);
	float lit = smoothstep(-0.015, 0.015, thick - puffs(at + way * 0.16) + 0.035);
	vec3 cloud = mix(light, cream, mix(lit, 1.0, 0.25));
	color = mix(color, mix(low, cloud, smoothstep(0.03, 0.18, up)), cover * smoothstep(0.03, 0.10, up));
	COLOR = mix(far * 0.8, color, smoothstep(-0.10, 0.0, EYEDIR.y));
}
