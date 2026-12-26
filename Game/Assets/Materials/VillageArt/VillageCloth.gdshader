shader_type spatial;
render_mode cull_disabled, diffuse_burley;

// Washing on a line. The plane's top edge is pinned; the same wind that moves the grass (VillagePlant.gdshader) swings and folds the rest.
instance uniform vec3 cloth : source_color = vec3(0.86, 0.84, 0.78);
instance uniform int cut = 0;      // 0 sheet, 1 shirt, 2 trousers, 3 a towel with a stripe.
uniform vec2 wind_way = vec2(1.0, 0.45);
uniform float wind_speed = 0.8;
uniform float swing = 0.34;        // Metres at the foot.
varying float fold;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	float down = UV.y;
	float gust = 0.55 + 0.45 * sin(TIME * wind_speed * 1.3 - dot(root.xz, wind_way) * 0.25);
	float wave = sin(UV.x * 7.0 + root.x * 3.0 - TIME * 3.1 * wind_speed + down * 2.0);
	fold = wave * down * (0.4 + 0.6 * gust);
	vec3 way = normalize((vec4(wind_way.x, 0.0, wind_way.y, 0.0) * MODEL_MATRIX).xyz);
	VERTEX += way * (down * down * swing * gust + 0.05 * fold);
	VERTEX.z += 0.045 * fold + 0.02 * sin(UV.x * 16.0 + root.z) * down;
	VERTEX.y += down * down * 0.10 * gust;
	NORMAL = normalize(NORMAL + vec3(-cos(UV.x * 7.0 + root.x * 3.0 - TIME * 3.1 * wind_speed + down * 2.0) * 0.45 * down, 0.0, 0.0));
}

void fragment() {
	vec2 p = vec2(abs(UV.x - 0.5) * 2.0, UV.y);
	bool on = true;
	if (cut == 1) on = p.x < 0.56 || (p.y < 0.42 && p.x < 0.98 - p.y * 0.25);
	if (cut == 1 && p.y < 0.07 && p.x < 0.20) on = false;
	if (cut == 2) on = p.x < 0.72 && (p.y < 0.30 || p.x > 0.10 + 0.08 * p.y);
	if (cut == 3) on = p.x < 0.66 && p.y < 0.82;
	if (!on) discard;
	vec3 color = cloth * (0.90 + 0.12 * fold);
	if (cut == 3) color = mix(color, vec3(0.80, 0.77, 0.70), step(0.62, p.y) * step(p.y, 0.72));
	if (cut == 1) color *= 1.0 - 0.12 * step(p.x, 0.03);
	ALBEDO = color;
	BACKLIGHT = cloth * 0.35;
	ROUGHNESS = 0.95;
	SPECULAR = 0.15;
}
