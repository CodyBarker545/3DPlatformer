shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

// The soft dark ground at the foot of a house (VillageDressing.cs). Laid over, not multiplied: see CornerContact.gdshader.
uniform vec3 shade : source_color = vec3(0.10, 0.10, 0.12);
uniform float strength : hint_range(0.0, 1.0) = 0.58;

void fragment() {
	ALBEDO = shade;
	ALPHA = COLOR.a * COLOR.a * strength;
}
