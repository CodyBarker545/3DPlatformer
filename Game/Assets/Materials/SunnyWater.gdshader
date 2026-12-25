shader_type spatial;
render_mode depth_draw_always, specular_schlick_ggx;

// Clear, sunny sea after the way Super Mario Sunshine drew its water: see-through close by, one wavy picture laid over itself
// moving two ways so the light glitters where they meet, and a brighter band far off. Needs Seabed.tscn under it.
// The waves are the same four as RegularWater.gdshader, so nothing floats differently.
uniform vec3 deep : source_color = vec3(0.02, 0.24, 0.50);
uniform vec3 shallow : source_color = vec3(0.09, 0.62, 0.66);
uniform vec3 foam : source_color = vec3(0.95, 0.99, 1.0);
uniform vec3 glint : source_color = vec3(0.70, 0.95, 0.98);
uniform vec3 sky_low : source_color = vec3(0.71, 0.80, 0.87);
uniform vec3 sky_high : source_color = vec3(0.33, 0.54, 0.77);
uniform sampler2D web : filter_linear_mipmap_anisotropic, repeat_enable; // R light lines, G soft clouds.
uniform float height_scale = 1.0;
uniform vec4 wave_a = vec4(1.0, 0.3, 0.34, 21.0); // direction x, z, height, length
uniform vec4 wave_b = vec4(0.4, 1.0, 0.20, 12.0);
uniform vec4 wave_c = vec4(-0.7, 0.6, 0.08, 7.0);
uniform vec4 wave_d = vec4(0.9, -0.5, 0.05, 4.6);
uniform float murk = 0.13; // How fast the bottom disappears, per metre of water looked through.
uniform float blue = 0.075; // How fast shallow color turns deep.
uniform float glitter : hint_range(0.0, 1.0) = 0.6;
uniform float foam_width = 0.55; // Metres.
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

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float height;
	vec2 slope;
	swell(world.xz, height, slope);
	VERTEX.y += height;
	world.y += height;
}

// The same picture twice, sliding different ways. Bright only where both are.
float lines(vec2 at, float size, float speed) {
	vec2 turned = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * at;
	float one = texture(web, at / size + vec2(0.021, 0.013) * TIME * speed).r;
	float two = texture(web, turned / (size * 0.79) - vec2(0.017, -0.019) * TIME * speed).r;
	return one * 0.5 + two * 0.5;
}

void fragment() {
	float height;
	vec2 slope;
	swell(world.xz, height, slope);
	float away = -VERTEX.z;
	vec3 normal = normalize(vec3(-slope.x, 1.0 + 0.6 * smoothstep(30.0, 140.0, away), -slope.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);

	float raw = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	vec3 bottom = behind.xyz / behind.w;
	float through = max(distance(VERTEX, bottom), 0.0);
	float under = max(world.y - (INV_VIEW_MATRIX * vec4(bottom, 1.0)).y, 0.0); // Metres of water straight down.

	float mirror = 0.02 + 0.55 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	vec3 up = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	vec3 mirrored = mix(sky_low, sky_high, smoothstep(0.02, 0.55, up.y));

	vec3 color = mix(deep, shallow, exp(-(under * 0.6 + through * 0.4) * blue));
	color = mix(color, shallow, clamp(height * 0.55, 0.0, 0.35)); // Light comes through the tops of the waves.

	// Three distances: faint lines at his feet, crisp ones further out, one broad bright band toward the horizon.
	float near = lines(world.xz + slope * 1.5, 11.0, 1.0);
	float cut = max(fwidth(near), 0.02);
	float crisp = smoothstep(0.66 - cut, 0.66 + cut, near) * smoothstep(3.0, 24.0, away) * (1.0 - smoothstep(55.0, 110.0, away));
	float far = lines(world.xz * vec2(1.0, 1.7), 58.0, 2.2);
	float broad = smoothstep(0.52, 0.68, far) * smoothstep(45.0, 120.0, away) * (1.0 - smoothstep(260.0, 420.0, away));
	float shine = (crisp * 0.55 + broad * 0.6) * glitter;

	// Foam: a solid ragged ring where something breaks the surface, and a thin broken one drifting off it.
	float ragged = texture(web, world.xz / 5.0 + vec2(0.02, -0.015) * TIME).g;
	float lap = 0.75 + 0.25 * sin(TIME * 1.3 + world.x * 0.4 + world.z * 0.3);
	float reach = min(under, through * 0.8);
	float rim = foam_width * lap * (0.35 + ragged);
	float soft = 0.03 + away * 0.002;
	float edge = 1.0 - smoothstep(rim, rim + soft, reach);
	float drift = foam_width * (1.6 + 0.9 * fract(TIME * 0.22 + ragged * 0.5));
	edge = max(edge, (1.0 - smoothstep(0.05, 0.05 + soft, abs(reach - drift))) * step(0.52, ragged) * (1.0 - fract(TIME * 0.22 + ragged * 0.5)) * 0.8);

	ALBEDO = mix(mix(color * (1.0 - mirror), glint, shine), foam, edge);
	EMISSION = mirrored * mirror * (1.0 - edge) * 0.8 + color * 0.10;
	float hide = 1.0 - exp(-through * murk);
	hide = max(hide, smoothstep(70.0, 130.0, away)); // The sea floor stops out there.
	ALPHA = clamp(max(max(hide, 0.22), max(edge, shine)) + mirror * 0.4, 0.0, 1.0);
	ROUGHNESS = 0.28;
	SPECULAR = 0.4;
}
