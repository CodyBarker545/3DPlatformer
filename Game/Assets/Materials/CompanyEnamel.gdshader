shader_type spatial;
#include "res://Assets/Materials/PaintedStep.gdshaderinc"

// Company metal: pale cream enamel his tongue slips off, on the CompanyMetal panels only. Hard white shines lie across every
// plate and slide as you walk past, like a reflection, so it reads as slippery in sun and in shade.
// UV is metres across the panel. Vertex color: R a number for each plate, G 1 on plates and 0 on bolts, B 1 on the flat face.
uniform vec3 enamel : source_color = vec3(0.800, 0.755, 0.610);
uniform vec3 low_enamel : source_color = vec3(0.660, 0.640, 0.550);
uniform vec3 steel : source_color = vec3(0.400, 0.410, 0.430);
uniform float shine = 1.0;
uniform float shine_step = 2.3; // Metres between shines.
uniform float slide = 1.1; // How far they move as you pass.
varying vec3 way;

float band(float at, float from, float to, float soft) {
	return smoothstep(from - soft, from + soft, at) * (1.0 - smoothstep(to - soft, to + soft, at));
}

void vertex() {
	way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 eye = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), way) + vec3(0.0001, 0.0, 0.0));
	float walk = dot(eye, right) + eye.y * 0.5;
	float across = UV.x + UV.y * 0.62 + COLOR.r * 5.0 + walk * slide;
	float soft = clamp(fwidth(across), 0.004, 0.3);
	float at = mod(across, shine_step);
	float streak = max(band(at, 0.30, 0.78, soft), max(band(at, 0.90, 1.00, soft), band(at, 1.62, 1.72, soft) * 0.7)) * COLOR.b * COLOR.g * shine;
	stroke_tone = 0.75;
	vec3 color = mix(low_enamel, enamel, clamp(0.35 + 0.35 * sin(UV.y * 1.7 + COLOR.r * 9.0) + 0.3 * COLOR.r, 0.0, 1.0));
	color = mix(steel, color * mix(0.86, 1.0, COLOR.b), COLOR.g);
	ALBEDO = mix(color, vec3(1.0), streak);
	EMISSION = ALBEDO * shade_tint * 0.12 + vec3(0.92, 0.97, 1.0) * streak * 0.45;
	ROUGHNESS = 0.16;
	SPECULAR = 0.6;
}
