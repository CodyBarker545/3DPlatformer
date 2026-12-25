shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, cull_back, shadows_disabled, fog_disabled;

// A thin painted edge of light, laid over the frog's skin and clothes so he stands out from any background.
// Strongest on top, as if the sky were behind him.
uniform vec3 color : source_color = vec3(1.0, 0.90, 0.68);
uniform float strength : hint_range(0.0, 2.0) = 0.55;
uniform float width : hint_range(0.0, 1.0) = 0.42;
uniform float under : hint_range(0.0, 1.0) = 0.25; // How much of it reaches edges that face down.
// Tints the light on one piece. The sweater's is red, or its broad soft edges look like cream patches instead of lit wool.
instance uniform vec3 tint : source_color = vec3(1.0);

void fragment() {
	float facing = dot(normalize(NORMAL), VIEW);
	float edge = 1.0 - clamp(facing, 0.0, 1.0);
	float line = smoothstep(1.0 - width, 1.0 - width * 0.55, edge);
	// In a stretched fold, such as a raised armpit, the smooth normal can point away from a surface that faces us.
	// That is no edge, and lighting it paints a flat cream patch. The triangle's own direction tells the two apart.
	float real = abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), VIEW));
	line *= 1.0 - smoothstep(0.2, 0.4, real - facing);
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	ALBEDO = color * tint * strength * line * mix(under, 1.0, smoothstep(-0.4, 0.6, up));
}
