shader_type spatial;
render_mode depth_draw_always, specular_schlick_ggx;

// The harbour's copy of the village sea (VillageSea.gdshader), with clear shallows and foam that wraps every rock.
// The village sea: turquoise shallows, darker channels, foam that comes in and draws back, broken sun glints and mirrored houses.
// ShoreFine holds the root of the distance to land or rock (white is 32 m), every 25 cm over 300 m around the origin. Drawn by Tools/art/harbour_surface_maps.py.
// The waves are the same four as RegularWater.gdshader, so boats and floats still sit on them (VillageLife.cs).
group_uniforms color;
uniform vec3 deep : source_color = vec3(0.012, 0.17, 0.29);
uniform vec3 middle : source_color = vec3(0.03, 0.31, 0.43);
uniform vec3 shallow : source_color = vec3(0.10, 0.60, 0.60);
uniform vec3 foam : source_color = vec3(0.94, 0.98, 0.98);
uniform vec3 sky_low : source_color = vec3(0.62, 0.74, 0.90); // Mirrored near the horizon.
uniform vec3 sky_high : source_color = vec3(0.26, 0.48, 0.78); // Mirrored from above.
group_uniforms waves;
uniform float height_scale = 0.55;
uniform vec4 wave_a = vec4(1.0, 0.3, 0.34, 21.0); // direction x, z, height, length
uniform vec4 wave_b = vec4(0.4, 1.0, 0.20, 12.0);
uniform vec4 wave_c = vec4(-0.7, 0.6, 0.08, 7.0);
uniform vec4 wave_d = vec4(0.9, -0.5, 0.05, 4.6);
group_uniforms shore;
uniform sampler2D shore_map : filter_linear, repeat_disable, hint_default_white;
uniform sampler2D web : filter_linear_mipmap_anisotropic, repeat_enable; // R light lines, G soft clouds.
uniform float shallows = 13.0; // Metres of turquoise from land.
uniform float foam_reach = 1.05; // Metres.
uniform float lap_speed = 0.45;
uniform float light_lines : hint_range(0.0, 1.0) = 0.20;
uniform vec3 swallowed = vec3(0.95, 0.24, 0.20); // How fast each colour is lost in a metre of water. Red goes first.
uniform float murk : hint_range(0.0, 3.0) = 0.42; // How fast the water's own colour takes over, per metre.
uniform float bend : hint_range(0.0, 0.2) = 0.05; // How far the ripples shift the stones below.
group_uniforms light;
uniform vec3 to_sun = vec3(0.787, 0.454, 0.418);
uniform vec3 sun_color : source_color = vec3(1.0, 0.95, 0.84);
uniform float glint : hint_range(0.0, 3.0) = 0.55;
uniform float mirror_houses : hint_range(0.0, 1.0) = 0.75;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;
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

vec3 seen(vec2 uv, float raw, mat4 back) {
	vec4 p = back * vec4(uv * 2.0 - 1.0, raw, 1.0);
	return p.xyz / p.w;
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

	vec3 behind = seen(SCREEN_UV, texture(depth_texture, SCREEN_UV).r, INV_PROJECTION_MATRIX);
	float through = max(VERTEX.z - behind.z, 0.0);
	float land = texture(shore_map, world.xz / 300.0 + 0.5).r; land *= land * 32.0;

	// Color: turquoise by the land, then a middle blue, then the deep, with wide darker channels.
	float broad = noise(world.xz * 0.035 + 7.0) * 0.65 + noise(world.xz * 0.09) * 0.35;
	float out_there = land + (broad - 0.5) * 11.0;
	vec3 color = mix(shallow, middle, smoothstep(1.0, shallows, out_there));
	color = mix(color, deep, smoothstep(shallows * 0.8, shallows * 2.1, out_there));
	color = mix(color, middle, clamp(height * 0.5, 0.0, 0.3)); // Light comes through the tops of the waves.

	// A net of light on the bottom, in the shallows only.
	vec2 drift = world.xz + slope * 1.5;
	float lines = texture(web, drift / 9.0 + vec2(0.021, 0.013) * TIME).r * 0.5 + texture(web, drift.yx / 7.1 - vec2(0.017, -0.019) * TIME).r * 0.5;
	color += shallow * smoothstep(0.58, 0.72, lines) * light_lines * (1.0 - smoothstep(3.0, 11.0, land)) * (1.0 - smoothstep(30.0, 70.0, away));

	// Foam comes in and draws back, not everywhere at once, and breaks into pieces.
	float where = noise(world.xz * 0.11) * TAU;
	float breath = 0.5 + 0.5 * sin(TIME * lap_speed + where);
	float torn = texture(web, world.xz / 5.0 + vec2(0.012, -0.009) * TIME).g * 0.6 + noise(world.xz * 1.3 + TIME * 0.12) * 0.4;
	float reach = foam_reach * (0.35 + 0.85 * breath);
	float soft = 0.05 + away * 0.0025;
	float edge = smoothstep(-soft, soft, torn - 0.27 - land / reach * 0.62) * (1.0 - smoothstep(reach, reach + 1.0, land));
	// One thin line left behind farther out, fading as it goes.
	float left = foam_reach * (1.3 + 1.6 * (1.0 - breath));
	edge = max(edge, (1.0 - smoothstep(0.12, 0.30 + soft, abs(land - left + (torn - 0.5) * 1.4))) * smoothstep(0.40, 0.52, torn) * breath * 0.75);
	// Posts, boats and rocks that are not on the map.
	float contact = foam_reach * 0.20 * (0.25 + torn) * (0.7 + 0.3 * breath);
	edge = max(edge, (1.0 - smoothstep(contact * 0.6, contact + soft, through)) * smoothstep(0.25, 0.45, torn));

	// The mirror: walk along the reflected ray and pick up what is already on the screen. Otherwise the sky.
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float mirror = 0.04 + 0.70 * pow(1.0 - facing, 3.5);
	vec3 calm = normalize((VIEW_MATRIX * vec4(normalize(vec3(-slope.x * 0.22, 1.0, -slope.y * 0.22)), 0.0)).xyz);
	vec3 ray = reflect(-VIEW, calm);
	vec3 up = (INV_VIEW_MATRIX * vec4(ray, 0.0)).xyz;
	vec3 mirrored = mix(sky_low, sky_high, smoothstep(0.02, 0.55, up.y));
	float found = 0.0;
	if (mirror_houses > 0.0 && away < 140.0) {
		float stride = 0.5 + away * 0.012;
		float gone = stride * 0.7;
		for (int i = 0; i < 14; i++) {
			vec3 at = VERTEX + ray * gone;
			vec4 clip = PROJECTION_MATRIX * vec4(at, 1.0);
			vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
			if (at.z > -0.1 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) break;
			float raw = textureLod(depth_texture, uv, 0.0).r;
			float gap = seen(uv, raw, INV_PROJECTION_MATRIX).z - at.z;
			if (raw > 0.0 && gap > 0.0 && gap < stride * 2.5) {
				vec2 rim = smoothstep(vec2(0.0), vec2(0.08), uv) * smoothstep(vec2(0.0), vec2(0.08), 1.0 - uv);
				found = rim.x * rim.y * (1.0 - smoothstep(90.0, 140.0, away));
				mirrored = mix(mirrored, textureLod(screen_texture, uv, 2.2).rgb, found * mirror_houses);
				break;
			}
			stride *= 1.28;
			gone += stride;
		}
	}
	mirror = min(mirror + found * 0.22, 0.8); // Houses mirror more strongly than the pale sky, or only their white trim would show.

	// Broken glints toward the sun.
	vec3 half_way = normalize(normalize(to_sun) + (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	vec3 rough = normalize(vec3(-slope.x * 1.6, 1.0, -slope.y * 1.6));
	float toward = pow(max(dot(rough, half_way), 0.0), 60.0);
	float bits = texture(web, world.xz / 3.4 + slope * 0.5 + vec2(0.05, 0.03) * TIME).r * texture(web, world.zx / 4.3 - vec2(0.04, -0.05) * TIME).r;
	float spark = smoothstep(0.22, 0.34, bits) * toward * glint * (1.0 - smoothstep(60.0, 130.0, away)) * smoothstep(2.0, 9.0, away);

	// The bottom, seen through the water and shifted by the ripples. Never anything that stands before the water.
	vec2 shifted = SCREEN_UV + slope * bend * clamp(through, 0.0, 1.0) / max(away * 0.25, 1.0);
	vec3 below = seen(shifted, texture(depth_texture, shifted).r, INV_PROJECTION_MATRIX);
	if (below.z > VERTEX.z) { shifted = SCREEN_UV; below = behind; }
	float long_way = distance(below, VERTEX);
	float clear = exp(-long_way * murk) * (1.0 - smoothstep(25.0, 90.0, away));
	vec3 bottom = textureLod(screen_texture, shifted, 0.0).rgb * exp(-swallowed * long_way);
	bottom += bottom * smoothstep(0.58, 0.72, lines) * 0.9 * (1.0 - smoothstep(30.0, 70.0, away)); // The net of light lies on the stones.
	edge = clamp(edge, 0.0, 1.0) * 0.92;
	ALBEDO = mix(color * (1.0 - mirror) * (1.0 - clear), foam, edge);
	EMISSION = (mirrored * mirror * 0.85 + sun_color * spark + bottom * clear * (1.0 - mirror)) * (1.0 - edge);
	ALPHA = smoothstep(0.0, 0.05, through + edge * 0.05); // No hard line where the water meets a stone.
	ROUGHNESS = 0.42;
	SPECULAR = 0.09; // The sun's broad shine stays low, or it blinds him and hides coins. The glints carry it.
}
