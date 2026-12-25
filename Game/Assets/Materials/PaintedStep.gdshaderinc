// Shared by everything drawn in the concept's hand: light falls in flat steps with a ragged brushed border,
// and shade keeps a violet colour instead of going grey. Set stroke_tone in fragment().
uniform vec3 ink_color : source_color = vec3(0.07, 0.055, 0.11);
uniform vec3 shade_tint : source_color = vec3(0.60, 0.50, 0.74);
varying float stroke_tone;

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float reach = facing * smoothstep(0.3, 0.7, ATTENUATION) + (stroke_tone - 0.65) * 0.30;
		float lit = smoothstep(0.13, 0.17, reach) * 0.62 + smoothstep(0.52, 0.56, reach) * 0.38;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * lit;
	} else {
		float reach = clamp(facing * 0.7 + 0.3, 0.0, 1.0) * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * reach;
	}
}
