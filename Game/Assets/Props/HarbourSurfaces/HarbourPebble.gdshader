shader_type spatial;
// Loose stones, cut from the beach of Iron Cove. Instance color is the stone's own. Dark and shiny where the waves reach.
#include "res://Assets/Props/HarbourSurfaces/HarbourSurface.gdshaderinc"
varying vec3 at;
varying vec3 own;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; own = VERTEX * 3.0 + fract(MODEL_MATRIX[3].xyz * 1.7) * 40.0 + 60.0; }
void fragment() {
	float a = soft2(own.xy + own.z * 0.7, 81.0), b = soft2(own.zx * 3.1 + own.y, 82.0), close = 1.0 - smoothstep(5.0, 16.0, length(VERTEX));
	vec3 c = COLOR.rgb * (0.80 + 0.40 * a + (b - 0.5) * 0.30 * close);
	float vein = abs(soft2(own.yz * 0.8 + own.x * 0.5, 83.0) - 0.5);
	c = mix(c, vec3(0.50, 0.46, 0.43), (1.0 - smoothstep(0.012, 0.04, vein)) * 0.5 * close);
	c = mix(vec3(0.24, 0.20, 0.18), c, mix(0.6, 1.0, small_detail));
	c = mix(c, vec3(0.255, 0.205, 0.185) * dot(c, vec3(1.55)), color_calm * 0.75);
	float wet = wet_at(at);
	c *= mix(vec3(1.0), vec3(0.42, 0.42, 0.45), wet);
	ALBEDO = c * mix(0.62, 1.0, smoothstep(-0.6, 0.3, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y));
	ROUGHNESS = mix(0.85, wet_rough, wet);
	SPECULAR = mix(0.25, wet_gloss, wet);
}
