shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Plain things that wear an ordinary material: ropes, spruces, gulls, signs, checkpoint mats, the pink tag.
uniform sampler2D color_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(1.0);
uniform float vertex_paint = 0.0;
varying vec3 world_way;

void vertex() {
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 color = texture(color_map, UV, 1.0).rgb * tint.rgb * mix(vec3(1.0), COLOR.rgb, vertex_paint);
	ALBEDO = color * mix(vec3(0.84, 0.82, 0.92), vec3(1.0), smoothstep(-0.2, 0.7, normalize(world_way).y));
	found = lay((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xy, 0.0, 1.0, NORMAL, VIEW, VERTEX);
	felt = vec4(NORMAL, 0.0);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
