shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Meshy props whose own colors are right already.
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform float glow = 0.0;
varying vec3 place;
varying vec3 way;
varying vec3 world_way;

void vertex() {
	place = VERTEX;
	way = NORMAL;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	vec2 at = side.y > max(side.x, side.z) ? place.xz : (side.x > side.z ? place.zy : place.xy + 1.7);
	vec4 color = texture(paint, UV);
	ALBEDO = form(grained(color.rgb, at, 0.35, length(VERTEX)), normalize(world_way), 1.0);
	EMISSION = ALBEDO * glow * (1.0 - color.a) / 0.7;
	found = lay(at, 0.0, 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, at, 1.0, stuff);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
