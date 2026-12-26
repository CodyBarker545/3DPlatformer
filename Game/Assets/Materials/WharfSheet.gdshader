shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Anything built for the wharf's one shared picture. SourceAssets/Props/Wharf/scripts/wharf_sheet.py holds the layout.
// Vertex color: R open to the sky, G one random tone per board, B worn edge, A 0 on glass.
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 hidden : source_color = vec3(0.62, 0.57, 0.70); // What shade is multiplied by.
uniform float shade_low : hint_range(0.0, 1.0) = 0.15;
uniform float shade_high : hint_range(0.0, 1.0) = 0.85;
uniform float tone_spread : hint_range(0.0, 0.5) = 0.13; // How much neighbouring boards differ.
uniform vec3 worn : source_color = vec3(0.86, 0.76, 0.61);
uniform float worn_amount : hint_range(0.0, 1.0) = 0.35;
uniform vec3 glow : source_color = vec3(1.0, 0.62, 0.28);
uniform float glow_amount : hint_range(0.0, 2.0) = 0.9; // Lamplight in the windows.

void fragment() {
	stroke_tone = 0.65; // No brush marks: the light's edge is clean.
	vec3 color = texture(sheet, UV).rgb;
	color *= 1.0 + (COLOR.g - 0.5) * 2.0 * tone_spread;
	color = mix(color, worn, COLOR.b * worn_amount);
	color *= mix(hidden, vec3(1.0), smoothstep(shade_low, shade_high, COLOR.r));
	ALBEDO = color;
	EMISSION = ALBEDO * shade_tint * 0.10 + glow * glow_amount * (1.0 - COLOR.a);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
