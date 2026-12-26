shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// Rope as fat strands: a lit back, a body and a dark groove, all with hard borders. UV is around, then metres along.
uniform vec3 straw : source_color = vec3(0.70, 0.55, 0.35);
uniform vec3 shade : source_color = vec3(0.40, 0.27, 0.19);

void fragment() {
	if (IN_SHADOW_PASS) {
		discard; // As in the game: thin ropes throw long shadows.
	}
	float strand = abs(fract((UV.x + UV.y * 1.15) * 1.5) - 0.5) * 2.0; // Half as many strands, twice as fat.
	float blur = clamp(fwidth(UV.y) * 9.0 + length(VERTEX) * 0.05 - 0.2, 0.0, 1.0); // Plain straw from a few metres off: strands sweeping past flicker.
	ALBEDO = mix(mix(straw, mix(shade, inky(straw), comic * 0.3), mix(smoothstep(0.62, 0.70, strand) * 0.85, 0.28, blur)), vec3(0.80, 0.66, 0.45), smoothstep(0.22, 0.14, strand) * 0.6 * (1.0 - blur)) * 0.95;
	if (surface > 0) {
		vec3 even = mix(straw, shade, 0.40);
		float groove = smoothstep(0.55, 0.85, strand);
		float round_part = (groove - 0.32) * (1.0 - blur);
		ALBEDO = surface == 1 ? even : surface == 2 ? even * (1.0 - round_part * 0.75) : even * (1.0 - round_part * 0.55) * (1.0 + (texture(rough_marks, vec2(UV.x * 0.4, UV.y)).b - 0.5) * 0.9 * (1.0 - blur));
	}
	found = lay(UV, 0.0, 1.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, UV, 1.0, 2);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
