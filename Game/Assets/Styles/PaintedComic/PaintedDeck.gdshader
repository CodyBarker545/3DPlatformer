shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Posts, and the slick metal flume. Posts are drawn with grain. The flume is company-smooth: plain plates and white shines.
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
		glint = surface == 1 || surface == 3 ? 0.0 : shines(at.yx, 3.0, 8.0) * (1.0 - smoothstep(20.0, 60.0, away));
	} else {
		// A post is one trunk: long strokes up it and deep splits, grey-blue from the salt.
		vec3 trunk = mix(mix(color_b, color_c, 0.5), vec3(0.150, 0.170, 0.205), upright ? 0.80 : 0.0);
		color = patchy(trunk, at.yx, 6.0, 0.12);
		color = grained(color, at.yx, 0.85, away);
		color = surface > 0 ? grain_average(color, 0.55) : grained(color, at.yx * 0.45 + 1.3, 0.55, away);
	}
	color = form(color, normalize(world_way), 1.0);
	color *= upright ? mix(vec3(0.52, 0.50, 0.66), vec3(1.0), smoothstep(-4.0, 0.5, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).y)) : vec3(1.0);
	ALBEDO = mix(color, vec3(0.93, 0.98, 1.0), glint * shine);
	found = lay(at.yx, 0.0, 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, at.yx, 1.0, stuff);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
