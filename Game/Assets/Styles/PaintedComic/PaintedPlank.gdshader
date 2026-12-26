shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// The wharf floor, and the barrels. The floor is old grey wood: few strokes, low contrast, but every board has its own tone,
// grain, a chipped edge and nails. Its gaps are a darker brown and stay so at any ink, because black lines sweeping past tire the eyes.
uniform sampler2D boards : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float fade_from = 10.0; // The barrels ask for 900: they are too small to need it.
uniform vec3 floor_color : source_color = vec3(0.462, 0.458, 0.438);
uniform vec3 barrel_color : source_color = vec3(0.490, 0.400, 0.310);
varying vec3 world;
varying vec3 world_way;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	float away = length(VERTEX);
	bool iron = false;
	vec2 floor_at = world.zx;
	vec3 tint = COLOR.rgb * COLOR.rgb * 8.0;
	vec3 way = normalize(world_way);
	float strip = floor(UV.y * 6.0);
	float across = clamp((UV.y * 768.0 - strip * 128.0 - 24.0) / 88.0, 0.0, 1.0);
	float edge = min(across, 1.0 - across);
	vec3 own = fract(tint * vec3(91.7, 63.1, 77.3)); // Each board has its own tint, so it has its own numbers.
	if (fade_from > 500.0) {
		own = fract(strip * vec3(0.37, 0.61, 0.73) + 0.2); // A stave has only its strip of the picture.
	}
	if (fade_from > 500.0) {
		float shade = gray(tint) * COLOR.a / 0.17;
		iron = tint.b > tint.r * 1.05;
		vec3 color = (iron ? vec3(0.110, 0.135, 0.190) : barrel_color) * mix(0.55, 1.15, clamp(shade, 0.0, 1.0)) * mix(0.82, 1.14, own.z);
		vec2 at = vec2(across * 0.30 + own.x * 3.0, UV.x * 3.6 + own.y * 4.0);
		color = surface > 0 ? surfaced(grain_average(color, iron ? 0.3 : 0.9), at, 0.9, iron ? 1 : 0) : grained(color, at, iron ? 0.3 : 0.9, away);
		color = mix(color, pale(color), chipped(edge * 0.30, vec2(at.y, own.x), 0.012) * 0.7);
		ALBEDO = form(color, way, 1.0);
	} else {
		float board = gray(tint) * COLOR.a / 0.17; // About 1 for a board, 0.4 for a gap.
		bool nail = UV.x > 0.2995 && UV.x < 0.3105 && way.y > 0.9 && fwidth(UV.x) < 0.00001; // All of a nail sits on one spot of the picture. A long board only passes it.
		float gap = nail ? 0.0 : 1.0 - smoothstep(0.55, 0.85, board);
		float far = smoothstep(4.0, 18.0, away);
		vec3 color = floor_color * mix(1.0, clamp(board, 0.88, 1.10), 0.6);
		color *= mix(vec3(1.0), clamp(tint / max(gray(tint), 0.001), 0.9, 1.12), 0.6);
		color = mix(color, color * vec3(1.03, 0.97, 0.90), step(0.6, own.z)); // Some boards are newer and warmer.
		vec2 at = world.zx + own.xy * 4.0;
		floor_at = at;
		color = patchy(color, at, 9.0, 0.05);
		// The floor is where the surfaces differ most from far off: nothing, a few big curves, or grain all the way.
		color = surface > 0 ? surfaced(grain_average(color, 0.2), at, surface == 3 ? 0.42 : 0.5, 0) : grained(color, at, mix(0.36, 0.12, smoothstep(4.0, 13.0, away)), away);
		color = mix(color, pale(color), chipped(edge * 1.05, vec2(at.y, own.x * 7.0), 0.022) * 0.25 * (1.0 - far));
		vec3 seam = floor_color * mix(vec3(0.64, 0.57, 0.59), vec3(0.72, 0.66, 0.67), smoothstep(0.35, 0.65, texture(marks, world.xz / 21.0).b));
		if (nail && surface != 1) {
			color = floor_color * mix(vec3(0.50, 0.41, 0.42), vec3(0.85), smoothstep(5.0, 14.0, away));
		}
		if (way.y < 0.4) {
			gap = world.y > -0.09 ? 1.0 : 0.0; // The sides of the boards, seen down in the gap. Below them is the beam along the edge.
		}
		if (way.y < 0.4 && gap < 0.5) {
			vec2 run = vec2(world.y, world.x + world.z);
			color = grained(patchy(floor_color * vec3(0.62, 0.54, 0.52), run, 7.0, 0.14), run * 0.8, 0.8, away);
		}
		color = mix(color, mix(seam, floor_color * 0.84, far), gap);
		ALBEDO = way.y > 0.4 || gap > 0.99 ? color : form(color, way, 1.0);
		EMISSION = color * gap * mix(0.22, 0.45, far); // The sun never reaches down there.
	}
	found = lay(fade_from > 500.0 ? vec2(UV.y * 2.0, UV.x * 3.6) : world.zx, 0.0, fade_from > 500.0 ? 0.0 : step(0.4, way.y), NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, fade_from > 500.0 ? vec2(UV.y * 1.8, UV.x * 3.6) : floor_at, fade_from > 500.0 ? 1.0 : 0.6, fade_from > 500.0 && iron ? 1 : 0);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
