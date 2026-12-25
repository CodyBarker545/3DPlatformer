shader_type spatial;
render_mode depth_draw_always, specular_schlick_ggx;

// Stylized harbour water. The same four waves can be added up in C# later, so boats, buoys and
// swimming agree with the picture; keep it a plain sum and leave the detail to colour.
uniform vec3 deep : source_color = vec3(0.05, 0.20, 0.23);
uniform vec3 shallow : source_color = vec3(0.12, 0.39, 0.36);
uniform vec3 crest : source_color = vec3(0.32, 0.57, 0.48);
uniform vec3 foam : source_color = vec3(0.88, 0.92, 0.86);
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
	height += w.z * sin(phase);
	slope += way * k * w.z * cos(phase);
}

void swell(vec2 at, out float height, out vec2 slope) {
	height = 0.0;
	slope = vec2(0.0);
	wave(wave_a, at, height, slope);
	wave(wave_b, at, height, slope);
	wave(wave_c, at, height, slope);
	wave(wave_d, at, height, slope);
}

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

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float height;
	vec2 slope;
	swell(world.xz, height, slope);
	VERTEX.y += height;
	world.y += height;
}

void fragment() {
	float height;
	vec2 slope;
	swell(world.xz, height, slope);
	vec2 ripple = vec2(noise(world.xz * 1.1 + TIME * 0.5), noise(world.zx * 1.1 - TIME * 0.4)) - 0.5;
	float calm = 1.0 - 0.85 * smoothstep(25.0, 130.0, -VERTEX.z); // Far waves are colour only, or they line up into a grid.
	vec3 normal = normalize(vec3(-slope.x * calm - ripple.x * 0.16, 1.0, -slope.y * calm - ripple.y * 0.16));
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);

	float raw = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	float through = max(VERTEX.z - behind.z / behind.w, 0.0);

	// Painted, not shiny: flat greens that follow the swell, brushed along the wave, with torn white crests.
	vec2 way = normalize(wave_a.xy);
	vec2 along = vec2(dot(world.xz, way), dot(world.xz, vec2(-way.y, way.x)));
	float brush = noise(along * vec2(2.4, 0.42) + vec2(-TIME * 0.35, 0.0)) * 0.6 + noise(along * vec2(5.5, 0.9) + 40.0) * 0.4 - 0.5;
	float patchy = noise(world.xz * 0.045 + TIME * 0.02) * 0.6 + noise(world.zx * 0.13 + 7.0 - TIME * 0.03) * 0.4;
	float churn = noise(world.xz * 0.9 + vec2(TIME * 0.25, -TIME * 0.18)) * 0.6 + noise(world.xz * 2.7 - TIME * 0.3) * 0.4;
	float edge = 1.0 - smoothstep(foam_width * churn * 1.9, foam_width * churn * 1.9 + 0.06, through);
	float far = smoothstep(30.0, 160.0, -VERTEX.z);
	float v = height * mix(1.0, 0.12, far) + brush * 0.42 + (patchy - 0.5) * 0.5;
	vec3 color = mix(deep, shallow, smoothstep(-0.16, -0.08, v));
	color = mix(color, crest, smoothstep(0.20, 0.27, v) * 0.75);
	color = mix(color, crest, (1.0 - clamp(through / depth_fade, 0.0, 1.0)) * 0.45);
	// Whitecaps sit on the highest crests, in patches, and thin out into streaks behind them.
	float high = height * mix(1.0, 0.2, far) + (patchy - 0.56) * 0.9;
	float caps = smoothstep(0.40, 0.44, high + brush * 0.30);
	float streaks = smoothstep(0.17, 0.20, brush) * smoothstep(0.10, 0.35, high) * 0.6;
	float white = clamp(edge + max(caps, streaks) * mix(1.0, 0.6, far), 0.0, 1.0);
	ALBEDO = mix(color, foam * (0.86 + brush * 0.3), white);
	ALPHA = clamp(0.86 + through / depth_fade * 0.14 + edge, 0.0, 1.0);
	ROUGHNESS = mix(0.5, 1.0, white);
	SPECULAR = mix(0.28, 0.05, white);
}
