shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Places to land: the boxes' warm wood, bleached by the sun, so a top is lighter than the floor below it and has a clean lit rim.
// Drawn board by board: seams, split ends, two fat nails at each end, now and then a sheet of flaking teal. Dark side below the rim.
uniform float board_width = 1.3;
uniform float board_length = 8.0;
uniform bool in_world = true;
uniform vec3 wood : source_color = vec3(0.735, 0.690, 0.605);
uniform vec3 teal : source_color = vec3(0.205, 0.545, 0.505);
varying vec3 place;
varying vec3 way;
varying vec3 world_way;

float number(vec2 p) {
	uvec2 q = uvec2(ivec2(p));
	uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 16777215u) / 16777215.0;
}

void vertex() {
	place = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	way = in_world ? MODEL_NORMAL_MATRIX * NORMAL : NORMAL;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	bool top = side.y > max(side.x, side.z);
	vec2 at = top ? place.xz : (side.x > side.z ? place.zy : place.xy); // x along the board, y across.
	float away = length(VERTEX);
	float row = floor(at.y / board_width);
	float along = at.x + number(vec2(row + 90.0, 3.0)) * board_length;
	float piece = floor(along / board_length);
	vec2 id = vec2(row + 90.0, piece + 50.0);
	vec2 local = vec2(along - piece * board_length, at.y - row * board_width);
	float soft = max(max(fwidth(at.x), fwidth(at.y)), 0.004);
	vec2 mark = vec2(local.y + number(id) * 4.0, along + number(id + 7.0) * 4.0);
	vec3 color = wood * mix(0.90, 1.08, number(id + 3.0));
	color = mix(color, color * vec3(0.96, 1.0, 1.10), step(0.6, number(id + 5.0)));
	color = grained(color, mark, top ? 0.49 : 0.7, away);
	if (top) {
		vec2 flake = surface == 1 ? vec2(step(0.88, number(id + 11.0)), 0.0) : flaked(mark / 5.0, 0.44 * step(0.76, number(id + 11.0)) + 0.04);
		color = mix(color, color * vec3(0.50, 0.40, 0.42), flake.y * 0.9);
		color = mix(color, grained(teal * mix(0.94, 1.06, number(id)), mark * 1.7, 0.4, away), flake.x);
		float across = min(local.y, board_width - local.y);
		float ends = min(local.x, board_length - local.x);
		float split = surface > 0 ? 0.0 : texture(marks, vec2(local.y * 0.9 + number(id) * 3.0, 0.3)).r; // Short cracks run in from the ends.
		float seam = max(1.0 - smoothstep(0.022, 0.022 + soft, min(across, ends)), split * (1.0 - smoothstep(0.25, 0.75, ends)));
		color = mix(color, pale(color), chipped(across, vec2(along, row), 0.030) * 0.65);
		vec3 crack = mix(color * vec3(0.44, 0.35, 0.37), inky(color), comic * 0.6 * (1.0 - smoothstep(8.0, 25.0, away)));
		color = mix(color, crack, seam * clamp(0.07 / soft, 0.0, 1.0));
		vec2 spot = vec2(ends - 0.24, abs(local.y - board_width * 0.5) - board_width * 0.27);
		float head = (1.0 - smoothstep(0.045, 0.045 + soft, length(spot))) * clamp(0.10 / soft, 0.0, 1.0);
		color = mix(color, wood * vec3(0.36, 0.28, 0.30), surface == 1 ? 0.0 : head);
	}
	color = form(color, normalize(world_way), 1.0);
	ALBEDO = top ? color : color * mix(vec3(0.52, 0.43, 0.43), vec3(0.40, 0.31, 0.36), comic);
	found = lay(at.yx, 0.0, float(top) * 0.8, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, mark, 1.0, 0);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
