shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// The wharf floor, and the barrels. The floor is the quietest thing on screen: boards nearly one color, a few long soft
// strokes, and gaps that are only a darker brown, and come and go.
uniform sampler2D boards : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float fade_from = 10.0; // The barrels ask for 900: they are too small to need it.
uniform vec3 floor_color : source_color = vec3(0.535, 0.490, 0.450);
varying vec3 world;
varying vec3 world_way;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	float away = length(VERTEX);
	vec3 paint = texture(boards, UV).rgb;
	vec3 tint = COLOR.rgb * COLOR.rgb * 8.0;
	vec3 way = normalize(world_way);
	if (fade_from > 500.0) {
		vec3 color = mix(paint, vec3(COLOR.a), 0.45) * tint;
		ALBEDO = form(color, way, 1.0) * vec3(0.62, 0.55, 0.60);
	} else {
		float board = gray(tint) * COLOR.a / 0.17; // About 1 for a board, 0.4 for a gap.
		float gap = 1.0 - smoothstep(0.55, 0.85, board);
		if (UV.x > 0.2995 && UV.x < 0.3105 && way.y > 0.9) {
			gap = 0.0; // Nails. Nobody misses them.
			board = 1.0;
		}
		vec3 color = floor_color * mix(1.0, clamp(board, 0.8, 1.2), 0.45);
		color *= mix(vec3(1.0), clamp(tint / max(gray(tint), 0.001), 0.9, 1.1), 0.5);
		color *= mix(1.0, clamp(gray(paint) / COLOR.a, 0.7, 1.3), 0.22 * (1.0 - smoothstep(10.0, 40.0, away)));
		color = brushed(color, world.zx, 17.0, 0.28, away);
		vec3 seam = floor_color * mix(vec3(0.42, 0.37, 0.44), vec3(0.72, 0.68, 0.72), smoothstep(0.35, 0.65, texture(marks, world.xz / 21.0).b));
		if (way.y < 0.4) {
			gap = world.y > -0.09 ? 1.0 : 0.0; // The sides of the boards, seen down in the gap. Below them is the beam along the edge.
		}
		float far = smoothstep(10.0, 40.0, away);
		color = mix(color, mix(seam, floor_color * 0.86, far), gap);
		ALBEDO = way.y > 0.4 || gap > 0.99 ? color : form(color, way, 1.0) * vec3(0.62, 0.55, 0.60);
		EMISSION = color * gap * mix(0.12, 0.20, far); // The sun never reaches down there, and black lines tire the eyes.
	}
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
