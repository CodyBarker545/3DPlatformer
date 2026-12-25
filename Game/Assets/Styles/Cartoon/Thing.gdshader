shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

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
	// The checkpoint mats are the loudest thing in the game now. Here they are sand, so the frog on top of them wins.
	float gold = smoothstep(0.40, 0.70, 1.0 - color.b / max(min(color.r, color.g), 0.02)) * smoothstep(0.15, 0.30, color.g);
	color = mix(color, vec3(1.0, 0.86, 0.62) * gray(color) * 1.05, gold * 0.35);
	ALBEDO = color * mix(vec3(0.84, 0.82, 0.92), vec3(1.0), smoothstep(-0.2, 0.7, normalize(world_way).y));
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
