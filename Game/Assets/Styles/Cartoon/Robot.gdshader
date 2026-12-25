shader_type spatial;
render_mode ambient_light_disabled;
#define CHARACTER
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// Company-made: smooth pale office enamel with hard white shines, dark joints, and one amber eye that is always lit.
uniform sampler2D color_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(1.0);
uniform float vertex_paint = 0.0;
uniform vec3 metal : source_color = vec3(0.31, 0.50, 0.45);

void fragment() {
	vec3 own = texture(color_map, UV, 1.5).rgb * tint.rgb * mix(vec3(1.0), COLOR.rgb, vertex_paint);
	float most = max(own.r, max(own.g, own.b));
	float colorful = (most - min(own.r, min(own.g, own.b))) / max(most, 0.02);
	float alive = smoothstep(0.55, 0.75, colorful) * smoothstep(0.30, 0.50, most);
	float light = sqrt(gray(own));
	vec3 joint = vec3(0.045, 0.055, 0.085);
	vec3 body = mix(joint, metal, smoothstep(0.20, 0.30, light));
	body = mix(body, vec3(0.90, 0.85, 0.72), smoothstep(0.62, 0.74, light)); // Punch cards and dials.
	vec3 eye = vec3(1.0, 0.50, 0.06);
	ALBEDO = mix(body, eye, alive);
	vec3 mirrored = reflect(-VIEW, NORMAL);
	// A window's shape, bent over the curve: one broad pane and a thin one.
	float across = dot(mirrored, normalize(vec3(-0.75, 0.35, 0.55)));
	float glint = smoothstep(0.86, 0.88, across) + (smoothstep(0.72, 0.74, across) - smoothstep(0.77, 0.79, across)) * 0.6;
	float up = smoothstep(-0.5, 0.6, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y);
	float rim = smoothstep(0.55, 0.85, 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0));
	EMISSION = ALBEDO * mix(vec3(0.20, 0.23, 0.36), vec3(0.46, 0.48, 0.50), up);
	EMISSION += vec3(1.0) * glint * 1.0 * smoothstep(0.02, 0.2, gray(body)) * (1.0 - alive);
	EMISSION = mix(EMISSION, eye * 1.9, alive);
	EMISSION += vec3(0.55, 0.75, 0.95) * rim * 0.18;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
