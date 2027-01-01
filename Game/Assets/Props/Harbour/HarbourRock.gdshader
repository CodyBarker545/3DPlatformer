shader_type spatial;
// The cliffs and loose rock. The form is modeled; paint only helps it: one color to a bed, plum in the cracks, pale worn edges, ochre lichen and moss on top.
// Vertex color: R how open it is, G worn edge, B the bed's own tone, A 1 on a turf cap.
#include "res://Assets/Props/Harbour/HarbourPaint.gdshaderinc"
uniform sampler2D bedding_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D minerals : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 rose : source_color = vec3(0.565, 0.345, 0.315);
uniform vec3 rust : source_color = vec3(0.435, 0.235, 0.215);
uniform vec3 plum : source_color = vec3(0.325, 0.205, 0.265);
uniform vec3 sandy : source_color = vec3(0.655, 0.480, 0.400);
uniform vec3 worn : source_color = vec3(0.745, 0.605, 0.530);
uniform vec3 lichen : source_color = vec3(0.590, 0.515, 0.290);
uniform vec3 moss : source_color = vec3(0.335, 0.420, 0.150);
uniform vec3 dip = vec3(0.27, 1.0, 0.06); // The tilt of the beds, as in harbour_land_v2.py.
varying vec3 rock_at;
varying vec3 rock_up;

void vertex() {
	rock_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	rock_up = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 n = normalize(rock_up);
	float done = finished_at(rock_at.xz) * harbour_finished;
	float far = smoothstep(4.0, 22.0, length(VERTEX));
	float open = COLOR.r;
	// Three directions, so that no face is stretched. Turned to lie along the beds.
	float b = dot(rock_at, dip) + 0.55 * sin(rock_at.x * 0.06 - rock_at.z * 0.05);
	vec3 w = pow(abs(n), vec3(5.0));
	w /= w.x + w.y + w.z;
	vec2 side_x = vec2(rock_at.z, b) * 0.2, side_y = rock_at.xz * 0.2, side_z = vec2(rock_at.x, b) * 0.2;
	vec3 grain = texture(minerals, side_x).rgb * w.x + texture(minerals, side_y).rgb * w.y + texture(minerals, side_z).rgb * w.z - 0.5;
	float patchy = soft_noise(rock_at * vec3(0.33, 0.5, 0.33) + 7.0);
	float close = 1.0 - smoothstep(3.0, 16.0, length(VERTEX));
	vec3 chip = texture(minerals, side_x * 3.7 + 0.37).rgb * w.x + texture(minerals, side_y * 3.7).rgb * w.y + texture(minerals, side_z * 3.7 + 0.61).rgb * w.z - 0.5;
	float fine_bed = soft_noise(vec3(b * 2.6 + patchy * 0.5, 4.0, rock_at.x * 0.04)); // Thin color bands inside a bed.
	float tone = clamp(COLOR.b * 0.72 + (fine_bed - 0.5) * 0.5 + (patchy - 0.5) * 0.55 + dot(grain, vec3(0.5, 0.35, 0.2)) * (1.0 - 0.6 * far) + dot(chip, vec3(0.5, 0.3, 0.2)) * 0.9 * close + 0.1, 0.0, 1.0);
	vec3 stone = mix(rust, rose, smoothstep(0.15, 0.6, tone));
	stone = mix(stone, sandy, smoothstep(0.58, 0.95, tone) * 0.85);
	stone = mix(stone, plum, smoothstep(0.55, 0.2, COLOR.b) * 0.55);
	stone = mix(stone, plum * 1.05, smoothstep(0.58, 0.82, soft_noise(rock_at * vec3(0.9, 0.12, 0.9) + 19.0)) * 0.35 * (1.0 - abs(n.y))); // Damp streaks.
	// Hairline breaks along the beds and a few across them. They stop and start, and fade before they could shimmer.
	float line = abs(fract(b * 1.7 + patchy * 0.9 + grain.r * 0.5) - 0.5);
	float seam = (1.0 - smoothstep(0.012, 0.05, line)) * smoothstep(0.5, 0.62, soft_noise(rock_at * vec3(0.8, 2.2, 0.8) + 51.0)) * (1.0 - abs(n.y));
	stone *= 1.0 - 0.5 * seam * (1.0 - far);
	stone = mix(stone, worn, smoothstep(0.34, 0.72, COLOR.g + grain.r * 0.25) * 0.62);
	float crust = smoothstep(0.60, 0.74, soft_noise(rock_at * vec3(0.7, 0.9, 0.7) + 31.0) + grain.g * 0.3) * smoothstep(-0.2, 0.5, n.y) * open;
	stone = mix(stone, lichen, crust * 0.6);
	stone *= mix(vec3(0.60, 0.62, 0.70), vec3(1.0), smoothstep(-0.1, 0.7, rock_at.y)); // Wet foot.
	float soft_top = soft_noise(rock_at * vec3(0.55, 0.3, 0.55) + 43.0);
	float green = smoothstep(0.80, 0.93, n.y + (soft_top - 0.5) * 0.35 + grain.b * 0.25) * smoothstep(1.0, 2.0, rock_at.y);
	vec3 s = texture(surface, rock_at.xz / 4.0).rga;
	float blade = mix(s.g, 0.5, smoothstep(3.0, 13.0, length(VERTEX)));
	stone = mix(stone, mix(moss, turf_low, soft_top) * (0.75 + 0.4 * blade), green * 0.85);
	// The turf cap: green on top, its cut edge peaty below.
	float cap = step(0.5, COLOR.a);
	vec3 turf = turf_paint(rock_at, blade, soft_top);
	vec3 peat = mix(vec3(0.17, 0.095, 0.055), vec3(0.30, 0.185, 0.10), soft_noise(rock_at * 2.3));
	turf = mix(peat, turf, smoothstep(-0.25, 0.25, n.y + (soft_noise(rock_at * vec3(3.0, 1.4, 3.0)) - 0.5) * 0.7));
	turf = mix(turf, turf_high * 1.12, smoothstep(0.15, 0.45, COLOR.g) * smoothstep(0.1, 0.6, n.y) * 0.5);
	vec3 paint = mix(stone, turf, cap) * mix(corner_shade, vec3(1.0), smoothstep(0.0, 0.85, open));
	ALBEDO = mix(grey * mix(0.97, 1.03, cap) * (0.5 + 0.5 * open), paint, done);
	AO = open;
	AO_LIGHT_AFFECT = 0.3;
	ROUGHNESS = 0.88;
	SPECULAR = 0.22;
	vec2 nx = texture(bedding_normal, side_x).xy * 2.0 - 1.0, ny = texture(bedding_normal, side_y).xy * 2.0 - 1.0, nz = texture(bedding_normal, side_z).xy * 2.0 - 1.0;
	nx += (texture(bedding_normal, side_x * 3.3).xy * 2.0 - 1.0) * 0.8 * close; ny += (texture(bedding_normal, side_y * 3.3).xy * 2.0 - 1.0) * 0.8 * close; nz += (texture(bedding_normal, side_z * 3.3).xy * 2.0 - 1.0) * 0.8 * close;
	vec3 bump = vec3(0.0, nx.y, nx.x) * w.x + vec3(ny.x, 0.0, ny.y) * w.y + vec3(nz.x, nz.y, 0.0) * w.z;
	n = normalize(n + bump * (1.0 - far * 0.85) * mix(0.7, 0.2, max(cap, green)) * done);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
