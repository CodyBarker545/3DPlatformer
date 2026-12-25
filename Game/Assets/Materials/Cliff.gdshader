shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Newfoundland cliffs in paint: slanting lilac strokes down the face, rough grass where the ground is flat enough to hold it.
uniform sampler2D strokes : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 grass : source_color = vec3(0.42, 0.50, 0.32);
uniform vec3 grass_shade : source_color = vec3(0.26, 0.36, 0.28);
uniform float metres = 41.0;
uniform float grass_from = 0.62;
uniform float wet_line = -2.6; // Dark and wet below this height.
varying vec3 world;
varying vec3 up_normal;

// The same strokes at three sizes, one flipped, chosen by a slow drift, so no patch of paint is seen twice in a row.
vec3 brushed(vec2 at) {
	vec3 near = texture(strokes, at).rgb;
	vec3 wide = texture(strokes, vec2(-at.x, at.y) * 0.43 + vec2(0.31, 0.17)).rgb;
	float drift = textureLod(strokes, at * vec2(0.19, 0.11) + 0.4, 4.0).g;
	return mix(near, wide, smoothstep(0.40, 0.47, drift + (near.g - 0.45) * 0.25));
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 n = normalize(up_normal);
	vec3 side = pow(abs(n), vec3(4.0));
	side /= side.x + side.y + side.z;
	vec3 at = world / metres;
	vec3 paint = brushed(at.zy) * side.x + brushed(at.xz) * side.y + brushed(at.xy) * side.z;
	float tone = dot(paint, vec3(0.33));
	// Kept quiet, close to the concept's greyed lilac, so the shed and the frog are the bright things.
	paint = mix(vec3(0.44, 0.42, 0.52), mix(vec3(tone), paint, 0.62), 0.62) * vec3(0.76, 0.84, 0.90);
	float turf = smoothstep(grass_from - 0.03, grass_from + 0.03, n.y + (tone - 0.45) * 0.5);
	vec3 green = mix(grass_shade, grass, smoothstep(0.34, 0.5, tone));
	vec3 color = mix(paint, green, turf);
	color *= mix(0.45, 1.0, smoothstep(wet_line - 0.6, wet_line + 1.2 + tone, world.y));
	stroke_tone = 0.35 + 0.6 * tone;
	ALBEDO = color;
	EMISSION = color * shade_tint * 0.08;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
