shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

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
	// Broad planes with hard borders, stretched down the face, then a few long cracks.
	vec2 at = side.x > max(side.y, side.z) ? world.zy : (side.z > side.y ? world.xy + 7.0 : world.xz);
	vec3 m = texture(marks, at / vec2(46.0, 80.0)).rgb;
	vec3 crack = texture(marks, at / 34.0 + 0.3).rgb;
	float soft = clamp(fwidth(m.b), 0.01, 0.2);
	vec3 stone = mix(rock * vec3(0.84, 0.83, 0.92), rock, smoothstep(0.36 - soft, 0.36 + soft, m.b));
	stone = mix(stone, pale(rock), smoothstep(0.74 - soft, 0.74 + soft, m.b) * 0.55);
	stone = mix(stone, rock * vec3(0.66, 0.65, 0.80), crack.g * 0.55);
	stone = mix(stone, pale(rock), crack.r * 0.35);
	if (surface > 0) {
		stone = rock * vec3(0.945, 0.94, 0.965);
		if (surface == 2) { // Two big planes, and no cracks.
			stone *= mix(0.88, 1.12, smoothstep(0.5 - soft, 0.5 + soft, texture(marks, at / vec2(70.0, 120.0)).b));
		} else if (surface == 3) {
			stone *= 1.0 + (texture(rough_marks, at / 60.0).g - 0.5) * 0.75 + (texture(rough_marks, at / 17.0).g - 0.5) * 0.45;
		}
		m.b = surface == 3 ? texture(grain_marks, at / 40.0).b : 0.5;
	}
	vec3 color = mix(stone, grass * mix(0.92, 1.08, m.b), smoothstep(0.58, 0.64, way.y + (m.b - 0.5) * 0.12));
	color *= mix(vec3(0.60, 0.62, 0.72), vec3(1.0), smoothstep(wet_line - 0.2, wet_line + 0.4, world.y + m.b));
	ALBEDO = color;
	found = lay(at / 6.0, 0.0, 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, at / 5.0, 1.0, 4);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
