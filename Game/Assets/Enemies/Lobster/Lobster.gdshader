shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// The lobster boss: his own baked picture under the wharf's stepped light, with a furnace and windows that glow on their own knobs.
uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D mask_map : hint_default_black, filter_linear_mipmap_anisotropic; // R windows, G furnace.
uniform vec3 lift : source_color = vec3(1.0); // Paint over everything. White leaves the picture alone.
uniform float brightness = 1.6; // The picture is near black; this keeps his plates readable in shade.
uniform float rust : hint_range(0.0, 1.0) = 0.4; // Takes the blue out of his red shell, which would turn pink in sun.
uniform float bumps : hint_range(0.0, 2.0) = 1.0;
uniform float furnace_glow : hint_range(0.0, 4.0) = 1.0;
uniform float window_glow : hint_range(0.0, 4.0) = 1.0;
uniform vec3 furnace_color : source_color = vec3(1.0, 0.42, 0.07);
uniform vec3 window_color : source_color = vec3(1.0, 0.72, 0.30);

void fragment() {
	vec3 picture = texture(color_map, UV).rgb;
	float shell = smoothstep(0.08, 0.35, (picture.r - max(picture.g, picture.b)) / max(picture.r, 0.004));
	picture.gb *= mix(vec2(1.0), vec2(0.88, 0.55), shell * rust);
	const vec3 eye = vec3(0.3, 0.59, 0.11);
	// Local light and dark in the picture drag the border of the shade around, like brush marks.
	float detail = dot(picture, eye) / max(dot(textureLod(color_map, UV, 5.0).rgb, eye), 0.004);
	stroke_tone = 0.65 + clamp(detail - 1.0, -0.6, 0.6) * 0.35;
	vec2 mask = texture(mask_map, UV).rg;
	ALBEDO = picture * lift * brightness;
	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = bumps;
	float shape = clamp(detail, 0.55, 1.5);
	EMISSION = ALBEDO * shade_tint * 0.10 + window_color * mask.r * shape * window_glow + furnace_color * mask.g * shape * furnace_glow;
	ALBEDO *= 1.0 - 0.7 * max(mask.r * min(window_glow, 1.0), mask.g * min(furnace_glow, 1.0));
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
}
