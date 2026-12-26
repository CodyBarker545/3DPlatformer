shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Our own simple props: the paint is in the vertex colors, and UV is metres with the grain running along V.
varying vec3 world_way;

void vertex() {
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	ALBEDO = form(grained(COLOR.rgb * 0.85, UV, 0.7, length(VERTEX)), normalize(world_way), 1.0);
	found = lay(UV, 0.0, 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, UV, 1.0, stuff);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
