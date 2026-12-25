shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// Posts, and the slick metal flume. Posts get broad strokes up the side. The flume is company-smooth: plain plates and white shines.
uniform vec3 color_a : source_color;
uniform vec3 color_b : source_color;
uniform vec3 color_c : source_color;
uniform float board_width = 1.0;
uniform bool in_world = true;
uniform bool upright = false;
uniform float shine = 0.0;
varying vec3 place;
varying vec3 way;
varying vec3 world_way;

void vertex() {
	place = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	way = in_world ? MODEL_NORMAL_MATRIX * NORMAL : NORMAL;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	bool top = side.y > max(side.x, side.z);
	vec2 at = top ? place.xz : (side.x > side.z ? place.zy : place.xy);
	if (upright && !top) {
		at = at.yx;
	}
	float away = length(VERTEX);
	vec3 color;
	float glint = 0.0;
	if (shine > 0.0) {
		color = mix(color_a, color_c, 0.5);
		vec2 blur = max(fwidth(at), vec2(0.01));
		float plate = board_width * 2.0;
		float end = (0.5 - abs(fract(at.y / plate) - 0.5)) * plate;
		color = mix(color, color * vec3(0.62, 0.70, 0.80), (1.0 - smoothstep(0.05, 0.05 + blur.y, end)) * clamp(0.2 / blur.y, 0.0, 1.0));
		glint = shines(at.yx, 3.0, 8.0) * (1.0 - smoothstep(20.0, 60.0, away));
	} else {
		color = brushed(mix(color_b, color_c, 0.5), at.yx, 7.0, 0.6, away);
	}
	color = form(color, normalize(world_way), 1.0);
	color *= upright ? mix(vec3(0.52, 0.50, 0.66), vec3(1.0), smoothstep(-4.0, 0.5, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).y)) : vec3(1.0);
	ALBEDO = mix(color, vec3(0.93, 0.98, 1.0), glint * shine);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
