shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, cull_back, shadows_disabled, fog_disabled;

// A soft rim of light instead of an outline: strongest on edges that face the sky, fading inward with no hard line.
uniform vec3 color : source_color = vec3(1.0, 0.95, 0.82);
uniform float strength : hint_range(0.0, 2.0) = 0.28;
uniform float narrow = 3.6; // Higher is thinner.
uniform float under : hint_range(0.0, 1.0) = 0.15;

void fragment() {
	float facing = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float real = abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), VIEW));
	float edge = pow(1.0 - facing, narrow) * (1.0 - smoothstep(0.2, 0.4, real - facing));
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	ALBEDO = color * strength * edge * mix(under, 1.0, smoothstep(-0.3, 0.7, up));
}
