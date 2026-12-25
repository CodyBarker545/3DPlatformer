shader_type spatial;
render_mode blend_mix, depth_draw_never, shadows_disabled;

// Rain left on the boards: a damp dark rim, then still water that shows the painted sky, and now and then a drip.
// Made up, because our renderer has no screen reflections. Kept dark, since pale and shiny means "the tongue slips".
uniform vec3 sky_low : source_color = vec3(0.24, 0.27, 0.36);
uniform vec3 sky_high : source_color = vec3(0.13, 0.25, 0.25);
uniform vec3 streak : source_color = vec3(0.46, 0.55, 0.50);
varying vec3 world;
varying vec2 metres;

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
	metres = (UV - 0.5) * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
}

void fragment() {
	float wobble = noise(world.xz * 0.9 + 30.0) * 0.6 + noise(world.xz * 2.6) * 0.4;
	float inside = 1.0 - length(UV - 0.5) * 2.0 - (wobble - 0.35) * 0.75;
	float water = smoothstep(0.10, 0.125, inside);
	float damp = smoothstep(0.0, 0.05, inside) * 0.5;

	// One ring at a time, from a new spot each time.
	float beat = TIME * 0.45 + hash(floor(MODEL_MATRIX[3].xz)) * 9.0;
	vec2 drip = (vec2(hash(vec2(floor(beat), 1.0)), hash(vec2(floor(beat), 2.0))) - 0.5) * 1.6;
	vec2 away = metres - drip;
	float ring = length(away) - fract(beat) * 1.7;
	float ripple = exp(-ring * ring * 90.0) * (1.0 - fract(beat));
	vec3 normal = normalize(vec3(away.x, 0.0, away.y) * ripple * 0.35 + vec3(0.0, 1.0, 0.0));

	vec3 view = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	vec3 seen = reflect(-view, normal);
	vec2 sky_at = seen.xz / (max(seen.y, 0.0) + 0.42);
	float stroke = noise(vec2(sky_at.x * 0.8 + sky_at.y * 0.6, (sky_at.y * 0.8 - sky_at.x * 0.6) * 4.0) * 1.7);
	vec3 mirror = mix(sky_low, sky_high, smoothstep(0.05, 0.5, seen.y));
	mirror = mix(mirror, streak, smoothstep(0.62, 0.68, stroke) * 0.6);
	float facing = clamp(dot(view, normal), 0.0, 1.0);
	float strength = 0.22 + 0.6 * pow(1.0 - facing, 2.5);

	ALBEDO = vec3(0.03, 0.035, 0.05);
	EMISSION = mirror * strength * water + streak * ripple * water * 0.25;
	ALPHA = max(water * mix(0.55, 0.92, 1.0 - facing), damp);
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);
	ROUGHNESS = mix(0.8, 0.16, water);
	SPECULAR = 0.0; // The low sun flashed white off every puddle he ran past. The painted sky is the shine.
}
