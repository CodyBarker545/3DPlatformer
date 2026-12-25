shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// Places to land. Paler and warmer than the floor, with a much darker side, so the top reads as a clean shape from above.
// Two or three broad boards, seams that come and go, now and then one big patch of old teal. No line round the edge.
uniform float board_width = 1.3;
uniform bool in_world = true;
uniform vec3 wood : source_color = vec3(0.705, 0.625, 0.525);
uniform vec3 teal : source_color = vec3(0.27, 0.56, 0.52);
varying vec3 place;
varying vec3 way;
varying vec3 world_way;

float number(float n) {
	return fract(sin(n * 12.9898) * 43758.5453);
}

void vertex() {
	place = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	way = in_world ? MODEL_NORMAL_MATRIX * NORMAL : NORMAL;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	bool top = side.y > max(side.x, side.z);
	vec2 at = top ? place.xz : (side.x > side.z ? place.zy : place.xy);
	float away = length(VERTEX);
	float wide = board_width * 1.35;
	float row = floor(at.y / wide);
	float across = at.y - row * wide;
	vec3 color = wood * mix(0.93, 1.06, number(row + 7.0));
	if (top) {
		vec3 m = texture(marks, vec2(at.y, at.x) / 11.0 + number(row) * 0.7).rgb;
		color = mix(color, teal, smoothstep(0.35, 0.50, m.g) * step(0.55, number(row + 3.0)));
		float soft = max(fwidth(at.y), 0.01);
		float edge = min(across, wide - across);
		float seam = (1.0 - smoothstep(0.03, 0.03 + soft, edge)) * smoothstep(0.35, 0.60, texture(marks, vec2(at.x, row * 3.1) / 13.0).b);
		color = mix(color, color * vec3(0.58, 0.50, 0.54), seam * clamp(0.12 / soft, 0.0, 1.0));
	}
	color = brushed(color, at.yx, 8.0, 0.35, away);
	color = form(color, normalize(world_way), 1.0);
	ALBEDO = top ? color : color * vec3(0.62, 0.56, 0.60);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
