shader_type spatial;
render_mode ambient_light_disabled;
#define CHARACTER
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// The hero with Cartoon's two clean tones and a shade of his own color, so he never fades. His spots, wrinkles and knit stay.
uniform sampler2D color_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D bump_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(1.0);
uniform float vertex_paint = 0.0;
uniform float frog_color = 0.9; // The menu's skin color slider.
uniform float bumps = 0.0;
uniform float wet = 0.0; // 1 on skin.
uniform float shade = 0.56; // How light his shade is, beside full sun.

void fragment() {
	vec3 color = texture(color_map, UV).rgb * tint.rgb * mix(vec3(1.0), COLOR.rgb, vertex_paint);
	color = max(mix(vec3(gray(color)), color, mix(1.0, frog_color, wet)), vec3(0.0));
	ALBEDO = color;
	vec3 bump = texture(bump_map, UV).xyz * 2.0 - 1.0;
	bump.z = sqrt(max(0.0, 1.0 - dot(bump.xy, bump.xy)));
	vec3 way = normalize(TANGENT * bump.x * bumps + BINORMAL * bump.y * bumps + NORMAL * bump.z);
	NORMAL = way;
	// A lamp of his own from the camera's upper left keeps two tones on him even in deep shade.
	float lamp = smoothstep(0.30, 0.50, dot(way, normalize(vec3(-0.45, 0.65, 0.62))));
	EMISSION = color * mix(vec3(0.84, 0.82, 0.98), vec3(1.14, 1.12, 1.05), lamp) * shade;
	vec3 mirrored = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, way), 0.0)).xyz;
	float streak = smoothstep(0.90, 0.95, dot(mirrored, normalize(vec3(-0.45, 0.80, 0.40))));
	EMISSION += vec3(0.80, 0.95, 0.70) * streak * wet * 0.30;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
