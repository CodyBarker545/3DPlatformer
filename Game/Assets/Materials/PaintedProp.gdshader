shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Repaints a Meshy prop. Its own blurry picture only says which part is which (trim, timber, painted wall);
// the brushwork comes from a sharp tiling mask laid on in the model's own metres.
uniform sampler2D parts : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 timber : source_color = vec3(0.42, 0.33, 0.35);
uniform vec3 timber_worn : source_color = vec3(0.60, 0.46, 0.41);
uniform vec3 trim : source_color = vec3(0.86, 0.82, 0.72);
uniform vec3 trim_worn : source_color = vec3(0.55, 0.47, 0.45);
uniform vec3 wall : source_color = vec3(0.55, 0.14, 0.13);
uniform float metres = 5.0;
varying vec3 place;
varying vec3 way;

void vertex() {
	place = VERTEX;
	way = NORMAL;
}

void fragment() {
	vec3 part = texture(parts, UV).rgb;
	float high = max(part.r, max(part.g, part.b));
	float low = min(part.r, min(part.g, part.b));
	float is_wall = smoothstep(1.7, 1.9, part.r / max(part.g, 0.001));
	// Indoors is bare timber. The model's picture has stray red smears there.
	if (abs(place.x) < 9.7 && place.z > -13.8 && place.z < 6.9) {
		is_wall = 0.0;
	}
	float is_trim = smoothstep(0.24, 0.28, high) * (1.0 - smoothstep(0.42, 0.5, (high - low) / max(high, 0.001))) * (1.0 - is_wall);
	vec3 side = abs(way);
	vec3 paint;
	if (side.y > side.x && side.y > side.z) {
		paint = texture(mask, place.xz / metres).rgb;
	} else if (side.x > side.z) {
		paint = texture(mask, vec2(place.z, place.y) / metres).rgb;
	} else {
		paint = texture(mask, vec2(place.x, place.y) / metres + 0.37).rgb;
	}
	stroke_tone = paint.r;
	vec3 color = mix(timber, timber_worn, max(paint.g, smoothstep(0.66, 0.72, paint.r)) * 0.6);
	color = mix(color, mix(trim, trim_worn, paint.g), is_trim);
	color = mix(color, wall, is_wall);
	color *= 0.62 + 0.55 * paint.r;
	float groove = 1.0 - smoothstep(0.008, 0.03, high); // The model's own dark seams become ink.
	ALBEDO = mix(color, ink_color, max(paint.b, groove) * 0.9);
	EMISSION = ALBEDO * shade_tint * 0.10;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
