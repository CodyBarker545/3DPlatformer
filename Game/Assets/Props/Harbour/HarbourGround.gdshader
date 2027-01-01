shader_type spatial;
// The harbour's land: turf, a worn road with set stones, bare rock on the steep places and a pebbled shore. The shape itself is in the mesh.
// Vertex color is not used. ground_map: R trodden, G how open to the sky, B dry, A bare rock. Drawn by Tools/art/harbour_land_v2_scatter.py.
#include "res://Assets/Props/Harbour/HarbourPaint.gdshaderinc"
uniform sampler2D ground_map : filter_linear, repeat_disable;
uniform sampler2D dirt_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D slab : filter_linear_mipmap_anisotropic, repeat_enable; // R G slope, B shade, A tone.
uniform sampler2D sand : filter_linear_mipmap_anisotropic, repeat_enable; // R G slope, B shade, A pebbles.
uniform sampler2D slope_map : filter_linear, repeat_disable; // Which way the ground faces, every 25 cm: brinks and feet of banks stay crisp on any mesh. R east, G south, B up.
uniform vec3 dirt_a : source_color = vec3(0.47, 0.315, 0.205);
uniform vec3 dirt_b : source_color = vec3(0.66, 0.485, 0.325);
uniform vec3 pressed_stone : source_color = vec3(0.60, 0.44, 0.385);
uniform vec3 rock_a : source_color = vec3(0.43, 0.235, 0.225);
uniform vec3 rock_b : source_color = vec3(0.67, 0.43, 0.355);
uniform vec3 sand_a : source_color = vec3(0.66, 0.54, 0.40);
uniform vec3 pebble : source_color = vec3(0.55, 0.42, 0.40);
uniform float tile = 4.0;
uniform float melt_from = 3.0; // Metres from the camera. Beyond this the small detail fades, so a far floor cannot shimmer.
uniform float melt_to = 13.0;
varying vec3 land_at;
varying vec3 land_up;

void vertex() {
	land_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	land_up = NORMAL;
}
void fragment() {
	vec2 uv = land_at.xz / tile;
	float done = finished_at(land_at.xz) * harbour_finished;
	vec4 m = texture(ground_map, (land_at.xz - map_corner) / map_size);
	float far = smoothstep(melt_from, melt_to, length(VERTEX)) * 0.92;
	vec4 s = texture(surface, uv);
	vec4 plate = texture(slab, uv * 0.8);
	vec4 beach = texture(sand, uv * 1.15);
	float blade = mix(s.g, 0.5, far);
	float broad = soft_noise(vec3(land_at.xz / 2.3, 2.0));
	// Grass reaches in between the stones: the higher of the two shows, not a fade.
	float road = smoothstep(0.40, 0.60, m.r + ((s.a * 0.9 - s.g) * 0.34 + (broad - 0.5) * 0.22) * smoothstep(0.03, 0.3, m.r) * (1.0 - smoothstep(0.75, 1.0, m.r)));
	float bare = smoothstep(0.42, 0.62, m.a + ((plate.b - s.g) * 0.5 + (broad - 0.5) * 0.35) * smoothstep(0.03, 0.3, m.a));
	float beachy = (1.0 - smoothstep(0.7, 1.6, land_at.y + (broad - 0.5) * 0.8));
	vec3 turf = turf_paint(land_at, blade, m.b);
	turf = mix(turf, turf_straw * (0.7 + 0.4 * blade), smoothstep(0.1, 0.35, m.r) * (1.0 - road) * 0.35); // Worn short beside the road.
	float worn = smoothstep(0.55, 1.0, m.r);
	vec3 dirt = mix(dirt_a, dirt_b, clamp(0.25 + 0.45 * worn + (broad - 0.5) * 0.7 + (soft_noise(vec3(land_at.xz / 0.9, 6.0)) - 0.5) * 0.35, 0.0, 1.0));
	dirt = mix(dirt, pressed_stone * (0.85 + 0.3 * plate.a), s.a * mix(0.85, 0.45, far));
	dirt *= mix(0.86 + 0.2 * s.b, 1.0, far);
	vec3 rock = mix(rock_a, rock_b, clamp(mix(plate.a, 0.5, far * 0.5) * 0.7 + broad * 0.45, 0.0, 1.0)) * mix(plate.b * 0.5 + 0.55, 1.0, far);
	vec3 shore = mix(sand_a, pebble * (0.8 + 0.4 * beach.a), smoothstep(0.1, 0.4, beach.a) * (1.0 - far * 0.5)) * mix(vec3(0.62, 0.64, 0.70), vec3(1.0), smoothstep(-0.1, 0.45, land_at.y));
	vec3 paint = mix(turf, rock, bare);
	paint = mix(paint, dirt, road);
	paint = mix(paint, shore, beachy);
	float open = m.g * mix(mix(s.r, 0.9, far), 1.0, max(road, bare) * 0.6);
	paint *= mix(corner_shade, vec3(1.0), smoothstep(0.0, 0.9, open));
	ALBEDO = mix(grey * (0.55 + 0.45 * m.g), paint, done);
	AO = mix(m.g, open, done);
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = 0.92;
	SPECULAR = 0.2;
	vec2 a = (texture(turf_normal, uv).xy * 2.0 - 1.0) * 0.5;
	vec2 b = (texture(dirt_normal, uv).xy * 2.0 - 1.0) * 0.42;
	vec2 bend = mix(mix(a, (plate.rg * 2.0 - 1.0) * 0.9, bare), b, road) * (1.0 - far) * done;
	vec3 face = texture(slope_map, (land_at.xz - map_corner) / map_size).rgb;
	vec3 wide = normalize(vec3(face.r * 2.0 - 1.0, max(face.b, 0.05), face.g * 2.0 - 1.0)); // Near, the mesh has the sharper edges. The map takes over before the lighter mesh does.
	vec3 n = normalize(mix(normalize(land_up), wide, smoothstep(12.0, 27.0, length(VERTEX))) + vec3(bend.x, 0.0, -bend.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
