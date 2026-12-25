shader_type spatial;
#define STYLE_ACTOR // Their pictures are too busy for the comic's color levels.
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// The frog, the robots and small plain things in a test style.
// The frog is the cleanest, brightest thing on screen: pure color, creases, a warm edge.
// Robots are the opposite: cold metal in a few hard steps, black in every joint, one hard glint, glowing eyes.
uniform sampler2D color_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D bump_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D surface_map : hint_default_white, filter_linear_mipmap_anisotropic; // R shade in creases.
uniform vec4 tint : source_color = vec4(1.0);
uniform float vertex_paint = 0.0; // 1 when the color is on the points of the model, like the tongue.
uniform int who = 0; // 0 a thing, 1 the frog, 2 a robot.
uniform vec3 metal : source_color = vec3(0.7, 0.75, 0.8);
uniform float frog_color = 1.2; // His color strength.
uniform float smooth_paint = 0.0; // Blurs small marks out of the picture.
uniform float bumps = 0.0; // How much of the skin, knit and stitching the light finds.
uniform float own_light = 0.0; // Follows the camera, so living things never sink into the shade.
uniform float wet : hint_range(0.0, 1.0) = 0.0; // Crisp streaks of sky on frog skin.

void fragment() {
	ALBEDO = texture(color_map, UV, smooth_paint).rgb * tint.rgb * mix(vec3(1.0), COLOR.rgb, vertex_paint);
	stroke_tone = 0.65;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	NORMAL_MAP = texture(bump_map, UV).rgb;
	NORMAL_MAP_DEPTH = bumps;
	vec3 mirrored = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	float streak = smoothstep(0.90, 0.92, dot(mirrored, normalize(vec3(-0.45, 0.80, 0.40))));
	streak += smoothstep(0.94, 0.955, dot(mirrored, normalize(vec3(0.65, 0.60, -0.45)))) * 0.7;
	float open = mix(1.0, smoothstep(0.25, 0.85, texture(surface_map, UV).r), clamp(bumps, 0.0, 1.0));
	float edge = 1.0;
	vec3 place = vec3(UV * 5.0, 0.0);
	float lamp = own_light * smoothstep(0.42, 0.50, dot(NORMAL, normalize(vec3(-0.45, 0.65, 0.62))));
	ALBEDO = mix(ALBEDO, vec3(0.92, 0.97, 0.90), clamp(streak, 0.0, 1.0) * wet * 0.75);
	EMISSION = ALBEDO * shade_tint * 0.10;
	vec3 own = ALBEDO * lamp;
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float gray = dot(ALBEDO, vec3(0.3, 0.59, 0.11));
	if (who == 1) {
		ALBEDO = max(mix(vec3(gray), ALBEDO, frog_color), vec3(0.0)) * 1.12;
		open = mix(open, 1.0, 0.65); // Ink stays in his deepest creases only.
		own += ALBEDO * vec3(1.0, 0.86, 0.62) * smoothstep(0.62, 0.70, rim) * 0.55;
	} else if (who == 2) {
		float most = max(ALBEDO.r, max(ALBEDO.g, ALBEDO.b));
		float colorful = (most - min(ALBEDO.r, min(ALBEDO.g, ALBEDO.b))) / max(most, 0.02);
		float alive = smoothstep(0.55, 0.75, colorful) * smoothstep(0.25, 0.45, most); // Eyes, lamps, warning paint.
		float bright = sqrt(gray) * 1.35;
		bright = (floor(bright * 5.0) + smoothstep(0.35, 0.65, fract(bright * 5.0))) / 5.0;
		vec3 body = metal * bright * bright;
		float glint = smoothstep(0.80, 0.82, dot(mirrored, normalize(vec3(-0.45, 0.70, 0.50)))) * 0.8;
		body = mix(body, vec3(0.012, 0.010, 0.025), smoothstep(0.075, 0.045, gray));
		ALBEDO = mix(body + metal * glint * 0.6, ALBEDO * 1.3, alive);
		own = ALBEDO * lamp * 0.6 + ALBEDO * alive * 0.7;
	}
}
