shader_type spatial;
render_mode ambient_light_disabled;
#define CHARACTER
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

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
	vec3 color = texture(color_map, UV).rgb * tint.rgb * mix(vec3(1.0), COLOR.rgb, vertex_paint);
	float light = gray(color);
	// What the picture draws on him, against the color around it: under 1 is a spot or a groove, over 1 is a lit rib.
	float around = gray(textureLod(color_map, UV, 5.0).rgb * tint.rgb) + 0.002;
	float drawn = light / around;
	float soft = clamp(fwidth(drawn), 0.03, 0.4);
	float spot = 1.0 - smoothstep(0.80 - soft, 0.80 + soft, drawn);
	float lit = smoothstep(1.12 - soft, 1.12 + soft, drawn);
	// Each family of color settles on one strong paint in a dark, a body and a light tone.
	float green = smoothstep(0.02, 0.10, color.g - max(color.r, color.b));
	float red = smoothstep(0.0, 0.015, color.r * 0.28 - max(color.g, color.b));
	float cream = smoothstep(0.16, 0.26, color.b) * (1.0 - red);
	float yellow = smoothstep(0.03, 0.10, min(color.r, color.g) * 0.45 - color.b) * (1.0 - green) * (1.0 - red) * (1.0 - cream);
	vec3 skin = mix(vec3(0.100, 0.232, 0.055), vec3(0.036, 0.122, 0.042), spot * 0.85);
	color = mix(color, mix(skin, vec3(0.200, 0.345, 0.092), lit * 0.7) * mix(0.80, 1.12, smoothstep(0.05, 0.35, light)), green * 0.88);
	vec3 wool = mix(vec3(0.245, 0.020, 0.030), vec3(0.105, 0.006, 0.020), spot);
	color = mix(color, mix(wool, vec3(0.400, 0.048, 0.050), lit) * mix(0.70, 1.08, smoothstep(0.02, 0.09, light)), red * 0.92);
	color = mix(color, vec3(0.98, 0.62, 0.045) * mix(0.70, 1.06, smoothstep(0.16, 0.50, light)) * mix(1.0, 0.72, spot), yellow * 0.8);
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
