shader_type spatial;
// The harbour's ground: short turf, wild meadow, moss, a dirt road with two ruts, earthy banks and a stony beach, laid over each other by height.
// place: R trodden, G how much sky, B dry, A bare earth. join: R close to rock, wall or house, G beach. facing: which way the land lies. All from Tools/art/harbour_surface_maps.py.
#include "res://Assets/Props/HarbourSurfaces/HarbourSurface.gdshaderinc"
uniform sampler2D place : filter_linear, repeat_disable;
uniform sampler2D join : filter_linear, repeat_disable;
uniform sampler2D facing : filter_linear, repeat_disable;
uniform vec2 map_corner = vec2(-84.0, -120.0);
uniform vec2 map_size = vec2(168.0, 144.0);
uniform vec3 earth_tint = vec3(1.0, 0.95, 0.88);
uniform vec3 bank_tint = vec3(1.45, 1.52, 1.60);
uniform float bump : hint_range(0.0, 2.0) = 0.95;
varying vec3 at;
varying vec3 up;

float road(float y) { return -13.0 + 4.6 * sin((y - 10.0) * 0.125) + 0.11 * (y - 15.0) - 1.7 * exp(-pow((y - 17.0) / 6.0, 2.0)); } // As in harbour_land_v2.py, y to the north.

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; up = NORMAL; }
void fragment() {
	vec3 ax = dFdx(at), ay = dFdy(at);
	vec2 g = at.xz, gx = ax.xz, gy = ay.xz, map_uv = (g - map_corner) / map_size;
	float away = length(VERTEX);
	vec4 m = texture(place, map_uv);
	vec2 j = texture(join, map_uv).rg;
	vec3 f = texture(facing, map_uv).rgb;
	vec3 wide_up = normalize(vec3(f.r * 2.0 - 1.0, max(f.b, 0.05), f.g * 2.0 - 1.0));
	vec3 n = normalize(mix(normalize(up), wide_up, mix(0.35, 1.0, smoothstep(12.0, 27.0, away))));
	float soft = soft2(g / 2.3, 2.0), fine = soft2(g / 0.55, 6.0), broad = soft2(g / 7.0, 9.0);
	// The road: two ruts worn clean, a low green strip between them, gravel washed to the sides.
	float off = g.x - road(-g.y) + (broad - 0.5) * 0.25, side = abs(off);
	float main_road = (1.0 - smoothstep(2.2, 2.7, side)) * smoothstep(4.0, -2.0, g.y) * smoothstep(0.4, 0.6, m.r);
	float rut = exp(-pow((side - 0.95 - (soft - 0.5) * 0.14) / 0.30, 2.0)) * main_road;
	float strip = exp(-pow(off / (0.36 + 0.5 * (soft - 0.5) + 0.25 * (fine - 0.5)), 2.0)) * main_road * smoothstep(0.25, 0.60, soft2(g / 2.6, 33.0) * 0.75 + fine * 0.35 - 0.06);
	float path = clamp(m.r + (fine - 0.5) * 0.34 * smoothstep(0.0, 0.3, m.r) * (1.0 - smoothstep(0.8, 1.0, m.r)), 0.0, 1.0) * (1.0 - 0.62 * strip);
	float beach = clamp(j.g + (soft - 0.5) * 0.35 * smoothstep(0.0, 0.2, j.g) * (1.0 - smoothstep(0.8, 1.0, j.g)), 0.0, 1.0);
	float bare = clamp(max(m.a, smoothstep(0.58, 0.42, n.y + (soft - 0.5) * 0.16)) + (fine - 0.5) * 0.4 * smoothstep(0.02, 0.25, m.a), 0.0, 1.0);
	// Grass: short by the road and where it is trodden, wild farther off, moss in damp corners by the rock.
	Layer all = lay(TURF, g, gx, gy);
	float wild = smoothstep(0.42, 0.62, broad * 0.6 + soft * 0.3 + m.b * 0.25 - m.r * 2.0 - j.r * 0.2);
	if (wild > 0.01) all = over(all, lay(MEADOW, g, gx, gy), wild, 0.5);
	all.color *= grass_tint(g, m.b);
	all.color = mix(all.color, all.color * vec3(1.02, 0.94, 1.25), smoothstep(0.08, 0.4, m.r) * 0.6); // Worn and dry beside the road.
	float moss = smoothstep(0.55, 0.85, j.r * 0.9 + (0.5 - m.b) * 0.9 + (soft - 0.5) * 0.7) * (1.0 - m.r);
	if (moss > 0.01) { Layer l = lay(MOSS, g, gx, gy); l.color *= 1.15; all = over(all, l, moss * 0.9, 0.6); }
	// Bare earth. On a bank it is seen from the side, so nothing is stretched.
	float worn = smoothstep(0.50, 0.75, fine * 0.5 + soft * 0.6 + m.b * 0.2 - 0.1 * j.r) * smoothstep(0.10, 0.35, m.a) * 0.6;
	bare = max(bare, worn * 0.7);
	if (bare > 0.01 && beach < 0.99) {
		Layer l;
		float level = smoothstep(0.72, 0.90, n.y); // Seen from above where it lies, from the side where it stands.
		if (abs(n.x) > abs(n.z)) l = lay(BANK, vec2(g.y, -at.y), vec2(ax.z, -ax.y), vec2(ay.z, -ay.y));
		else l = lay(BANK, vec2(g.x, -at.y), vec2(ax.x, -ax.y), vec2(ay.x, -ay.y));
		l.color *= bank_tint;
		if (level > 0.01) l = over(l, lay(DIRT, g, gx, gy), level, 0.6);
		all = over(all, l, bare, 0.55);
	}
	if (path > 0.01) {
		Layer l = lay(DIRT, g, gx, gy);
		float dry_top = smoothstep(0.3, 0.8, soft * 0.5 + broad * 0.5 + 0.12);
		l.color *= earth_tint * mix(0.84, 1.08, dry_top) * (1.0 - 0.17 * rut);
		l.tilt *= 1.0 - 0.45 * rut;
		float gravel = smoothstep(0.35, 0.7, exp(-pow((side - 1.9) / 0.42, 2.0)) * main_road * (1.5 * soft2(g / 3.1, 35.0) - 0.28)) * 0.8;
		if (gravel > 0.01) { Layer s = lay(SHINGLE, g, gx, gy); s.color *= vec3(1.18, 1.06, 0.94); l = over(l, s, gravel, 0.7); }
		all = over(all, l, path, 0.5);
	}
	float wet = wet_at(at) * smoothstep(0.1, 0.5, beach);
	if (beach > 0.01) {
		// Large stones thrown up at the back, fine ones below, and a few large ones again under the water.
		float big = smoothstep(0.38, 0.72, at.y * 0.75 + (soft - 0.5) * 0.8 + 0.06) + smoothstep(-0.2, -0.7, at.y + (soft - 0.5) * 0.5);
		Layer l;
		if (big > 0.99) l = lay(COBBLE, g, gx, gy);
		else {
			l = lay(SHINGLE, g, gx, gy);
			if (big > 0.01) l = over(l, lay(COBBLE, g, gx, gy), big, 0.8);
		}
		float weed = smoothstep(0.10, 0.02, abs(at.y - 0.46 - (soft2(g * 0.6, 51.0) - 0.5) * 0.2)) * smoothstep(0.38, 0.62, soft2(g * vec2(3.4, 3.1), 52.0) * 0.7 + fine * 0.3);
		l.color = mix(l.color, vec3(0.045, 0.040, 0.018) + l.color * 0.12, weed * 0.85 * (1.0 - smoothstep(0.5, 0.9, l.high)));
		l.color *= mix(vec3(1.0), vec3(0.36, 0.37, 0.40), wet);
		l.color *= mix(vec3(1.0), vec3(0.75, 0.95, 0.85), smoothstep(0.0, -1.0, at.y));
		all = over(all, l, beach, 0.45);
	}
	// Earth and small stones gather where something stands on the ground.
	all.color *= mix(1.0, 0.72, smoothstep(0.35, 1.0, j.r));
	float shade = mix(all.shade, 0.85, smoothstep(20.0, 70.0, away) * 0.6);
	ALBEDO = all.color * mix(0.55, 1.0, shade) * mix(corner_shade, vec3(1.0), smoothstep(0.0, 0.75, m.g));
	AO = m.g * mix(0.5, 1.0, shade);
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = mix(0.95, wet_rough, wet);
	SPECULAR = mix(0.15, wet_gloss, wet);
	vec3 bent = normalize(n + vec3(all.tilt.x, 0.0, -all.tilt.y) * bump * mix(1.0, 0.35, smoothstep(15.0, 60.0, away)));
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
}
