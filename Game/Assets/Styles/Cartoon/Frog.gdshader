shader_type spatial;
render_mode ambient_light_disabled;
#define CHARACTER
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// The hero, like a drawing on a clear sheet: flat strong color, one light tone, one shade tone, and the dark outline he has already.
// His shade is his own color, never the world's, so his hat is yellow on the boat and between the pots too.
uniform sampler2D color_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(1.0);
uniform float vertex_paint = 0.0;
uniform float frog_color = 0.9; // The menu's skin color slider.
uniform float wet = 0.0; // 1 on skin.
uniform float shade = 0.60; // How light his shade is, beside full sun.
varying vec3 world_way;

void vertex() {
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 color = texture(color_map, UV, 1.5).rgb * tint.rgb * mix(vec3(1.0), COLOR.rgb, vertex_paint);
	float light = gray(color);
	// Each family of color settles on one flat paint, so knit, spots and stitches go quiet and the shape shows.
	float green = smoothstep(0.02, 0.10, color.g - max(color.r, color.b));
	float red = smoothstep(0.0, 0.015, color.r * 0.28 - max(color.g, color.b));
	float yellow = smoothstep(0.03, 0.10, min(color.r, color.g) * 0.45 - color.b) * (1.0 - green) * (1.0 - red);
	color = mix(color, vec3(0.125, 0.430, 0.055) * mix(0.72, 1.18, smoothstep(0.05, 0.40, light)), green * 0.9);
	color = mix(color, vec3(0.235, 0.020, 0.032) * mix(0.62, 1.1, smoothstep(0.02, 0.10, light)), red * 0.85);
	color = mix(color, vec3(0.98, 0.62, 0.045) * mix(0.78, 1.05, smoothstep(0.20, 0.50, light)), yellow * 0.8);
	color = max(mix(vec3(gray(color)), color, 0.4 + frog_color * 0.68), vec3(0.0));
	ALBEDO = color;
	// A lamp of his own from the camera's upper left keeps two tones on him even in deep shade.
	float lamp = smoothstep(0.38, 0.46, dot(NORMAL, normalize(vec3(-0.45, 0.65, 0.62))));
	EMISSION = color * mix(vec3(0.90, 0.88, 1.0), vec3(1.12, 1.10, 1.04), lamp) * shade;
	vec3 mirrored = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	float streak = smoothstep(0.93, 0.945, dot(mirrored, normalize(vec3(-0.45, 0.80, 0.40))));
	EMISSION += vec3(0.80, 0.95, 0.70) * streak * wet * 0.35;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
