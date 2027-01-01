shader_type spatial;
render_mode cull_disabled;
// Blades and roots that hang from the turf edges. Green ones take the turf's own color.
#include "res://Assets/Props/HarbourSurfaces/HarbourSurface.gdshaderinc"
varying vec3 tint;
void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	tint = COLOR.g > COLOR.r * 0.95 ? vec3(0.150, 0.190, 0.040) * grass_tint(at.xz, 0.5) : vec3(0.13, 0.085, 0.05);
}
void fragment() { ALBEDO = tint; ROUGHNESS = 0.9; SPECULAR = 0.1; BACKLIGHT = tint * 0.3; if (!FRONT_FACING) NORMAL = -NORMAL; }
