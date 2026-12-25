shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// Rope as two soft tones and no lines between the strands. UV is around, then metres along.
uniform vec3 straw : source_color = vec3(0.70, 0.55, 0.35);
uniform vec3 shade : source_color = vec3(0.40, 0.27, 0.19);

void fragment() {
	if (IN_SHADOW_PASS) {
		discard; // As in the game: thin ropes throw long shadows.
	}
	float strand = abs(fract((UV.x + UV.y * 1.15) * 1.5) - 0.5) * 2.0; // Half as many strands, twice as fat.
	float blur = clamp(fwidth(UV.y) * 4.0, 0.0, 1.0);
	ALBEDO = mix(straw, shade, mix(smoothstep(0.55, 0.80, strand) * 0.6, 0.25, blur)) * 0.9;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
