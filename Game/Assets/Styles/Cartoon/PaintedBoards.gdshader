shader_type spatial;
render_mode cull_disabled;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// Clapboard and tin sheets on the sheds. The wall is one color first; a board shows only where it throws a little shade.
uniform vec3 color_a : source_color = vec3(0.61, 0.16, 0.13);
uniform vec3 color_b : source_color = vec3(0.52, 0.12, 0.12);
uniform vec3 color_c : source_color = vec3(0.70, 0.23, 0.17);
varying vec3 world;
varying vec3 world_way;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	float id = UV2.y;
	float away = length(VERTEX);
	vec3 middle = (color_a + color_b + color_c) / 3.0;
	vec3 color = mix(middle, id < 0.36 ? color_a : (id < 0.7 ? color_b : color_c), 0.35);
	color = brushed(color, vec2(UV.x + floor(id * 5.0) * 1.3, UV.y + id * 40.0), 10.0, 0.40, away);
	float side = min(UV.x, UV2.x - UV.x);
	float soft = max(fwidth(UV.x), 0.01);
	float few = smoothstep(0.38, 0.62, texture(marks, vec2(world.x + world.z, world.y * 1.7) / 19.0).b);
	color = mix(color, deep(color), (1.0 - smoothstep(0.05, 0.10 + soft, side)) * few * clamp(0.2 / soft, 0.0, 1.0) * 0.9);
	vec3 way = normalize(world_way) * (FRONT_FACING ? 1.0 : -1.0);
	ALBEDO = form(color, way, COLOR.r);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
