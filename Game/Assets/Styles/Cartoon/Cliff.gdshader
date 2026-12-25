shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// The far shore as a painted flat: pale lilac rock, a few huge strokes, one clean green top.
uniform vec3 rock : source_color = vec3(0.560, 0.580, 0.700);
uniform vec3 grass : source_color = vec3(0.440, 0.600, 0.330);
uniform float wet_line = -2.6;
varying vec3 world;
varying vec3 world_way;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 way = normalize(world_way);
	vec3 side = pow(abs(way), vec3(4.0));
	side /= side.x + side.y + side.z;
	vec3 m = texture(marks, world.zy / 52.0).rgb * side.x + texture(marks, world.xy / 52.0 + 0.4).rgb * side.z + texture(marks, world.xz / 52.0).rgb * side.y;
	vec3 stone = mix(rock, pale(rock), m.r * 0.55);
	stone = mix(stone, rock * vec3(0.74, 0.72, 0.84), m.g * 0.5);
	stone *= mix(0.92, 1.08, m.b);
	vec3 color = mix(stone, grass * mix(0.92, 1.08, m.b), smoothstep(0.58, 0.64, way.y + (m.b - 0.5) * 0.12));
	color *= mix(vec3(0.60, 0.62, 0.72), vec3(1.0), smoothstep(wet_line - 0.2, wet_line + 0.4, world.y + m.b));
	ALBEDO = color;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
