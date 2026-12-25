shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// Our own simple props: the paint is in the vertex colors, and UV is metres with the grain running along V.
varying vec3 world_way;

void vertex() {
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	ALBEDO = form(brushed(COLOR.rgb * 0.8, UV, 7.0, 0.5, length(VERTEX)), normalize(world_way), 1.0);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
