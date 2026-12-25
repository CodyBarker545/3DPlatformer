shader_type spatial;
render_mode depth_draw_always, specular_schlick_ggx;

// The wharf's ordinary water: smooth, see-through at the edges, mirroring the sky. No painted strokes or torn crests.
// The waves are the same four as HarbourWater.gdshader, so nothing floats differently.
uniform vec3 deep : source_color = vec3(0.05, 0.20, 0.23);
uniform vec3 shallow : source_color = vec3(0.12, 0.39, 0.36);
uniform vec3 crest : source_color = vec3(0.32, 0.57, 0.48);
uniform vec3 foam : source_color = vec3(0.88, 0.92, 0.86);
uniform vec3 sky_low : source_color = vec3(0.55, 0.60, 0.68); // Mirrored near the horizon.
uniform vec3 sky_high : source_color = vec3(0.35, 0.50, 0.55); // Mirrored from above.
uniform float height_scale = 1.0;
uniform vec4 wave_a = vec4(1.0, 0.3, 0.34, 21.0); // direction x, z, height, length
uniform vec4 wave_b = vec4(0.4, 1.0, 0.20, 12.0);
uniform vec4 wave_c = vec4(-0.7, 0.6, 0.08, 7.0);
uniform vec4 wave_d = vec4(0.9, -0.5, 0.05, 4.6);
uniform float depth_fade = 5.0;
uniform float foam_width = 0.9;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
varying vec3 world;

void wave(vec4 w, vec2 at, inout float height, inout vec2 slope) {
	vec2 way = normalize(w.xy);
	float k = TAU / w.w;
	float phase = k * dot(way, at) - sqrt(9.8 * k) * TIME * 0.7;
	height += w.z * height_scale * sin(phase);
	slope += way * k * w.z * height_scale * cos(phase);
}

void swell(vec2 at, out float height, out vec2 slope) {
	height = 0.0;
	slope = vec2(0.0);
	wave(wave_a, at, height, slope);
	wave(wave_b, at, height, slope);
	wave(wave_c, at, height, slope);
	wave(wave_d, at, height, slope);
}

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
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float height;
	vec2 slope;
	swell(world.xz, height, slope);
	VERTEX.y += height;
	world.y += height;
}

vec2 ripple_slope(vec2 at) {
	const float e = 0.12;
	float here = noise(at);
	return vec2(noise(at + vec2(e, 0.0)) - here, noise(at + vec2(0.0, e)) - here) / e;
}

void fragment() {
	float height;
	vec2 slope;
	swell(world.xz, height, slope);
	float away = -VERTEX.z;
	float near = 1.0 - smoothstep(10.0, 90.0, away); // Small ripples fade out far off, or they sparkle.
	vec2 ripple = ripple_slope(world.xz * 0.55 + vec2(TIME * 0.35, TIME * 0.12)) * 0.10;
	ripple += ripple_slope(world.zx * 1.3 - vec2(TIME * 0.42, -TIME * 0.2)) * 0.06;
	slope = slope * mix(0.25, 1.0, 1.0 - smoothstep(25.0, 130.0, away)) + ripple * mix(0.12, 1.0, near);
	vec3 normal = normalize(vec3(-slope.x, 1.0, -slope.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);

	float raw = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	float through = max(VERTEX.z - behind.z / behind.w, 0.0);
	float shore = 1.0 - clamp(through / depth_fade, 0.0, 1.0);
	float lap = noise(world.xz * 0.8 + TIME * 0.2);
	float edge = (1.0 - smoothstep(0.0, foam_width * (0.35 + lap * 0.6), through)) * 0.55;

	float mirror = 0.03 + 0.72 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	vec3 up = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	vec3 mirrored = mix(sky_low, sky_high, smoothstep(0.02, 0.55, up.y));
	vec3 color = mix(deep, shallow, clamp(shore * 0.8 + 0.18 + height * 0.25, 0.0, 1.0));
	ALBEDO = mix(color * (1.0 - mirror), foam, edge);
	EMISSION = mirrored * mirror * (1.0 - edge) * 0.8;
	ALPHA = clamp(0.62 + through / depth_fade * 0.38 + mirror * 0.4 + edge, 0.0, 1.0);
	ROUGHNESS = mix(0.32, 0.22, near);
	SPECULAR = 0.45;
}
