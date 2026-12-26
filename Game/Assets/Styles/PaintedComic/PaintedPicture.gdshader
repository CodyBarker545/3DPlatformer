shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// The fish box. Its picture is hand-painted already. Its light and dark settle into clear steps of warm wood, the near-black lines
// become deep brown and take the ink, and the teal gets a hard border with a dark lip. A few big strokes go on top.
uniform sampler2D picture : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 wood : source_color = vec3(0.570, 0.475, 0.375);
uniform vec3 teal : source_color = vec3(0.150, 0.500, 0.470);
const vec3 box_average = vec3(0.89, 0.875, 0.90); // What the painted lights and darks come to.
varying vec3 place;
varying vec3 way;
varying vec3 world_way;

float is_teal(vec2 at) {
	vec3 paint = texture(picture, at).rgb;
	return (paint.g - paint.r) / max(max(paint.g, paint.b), 0.01);
}

float is_teal_far(vec2 at) {
	vec3 paint = textureLod(picture, at, 3.0).rgb;
	return (paint.g - paint.r) / max(max(paint.g, paint.b), 0.01);
}

void vertex() {
	place = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	way = NORMAL;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 paint = texture(picture, UV).rgb;
	float hue = is_teal(UV);
	float soft = clamp(fwidth(hue), 0.02, 0.2);
	float flake = smoothstep(0.14 - soft, 0.14 + soft, hue) * smoothstep(0.02, 0.04, paint.g);
	float lip = smoothstep(0.10, 0.18, is_teal(UV + vec2(0.0016, -0.0016))) * (1.0 - flake);
	float tone = sqrt(gray(paint));
	float blur = clamp(fwidth(tone), 0.015, 0.10);
	vec3 color = mix(wood, teal, flake);
	vec3 dark = mix(color * vec3(0.46, 0.36, 0.38), color * vec3(0.42, 0.58, 0.68), flake);
	vec3 low = mix(color * vec3(0.76, 0.68, 0.66), color * vec3(0.70, 0.82, 0.86), flake);
	vec3 lit = pale(color);
	float mid = mix(0.36, 0.44, flake);
	color = mix(low, color, smoothstep(mid - blur, mid + blur, tone));
	color = mix(dark, color, smoothstep(0.235 - blur, 0.235 + blur, tone));
	color = mix(color, inky(wood), (1.0 - smoothstep(0.170 - blur, 0.170 + blur, tone)) * comic);
	color = mix(color, lit, smoothstep(0.56 - blur, 0.56 + blur, tone) * 0.8);
	color = mix(color, dark, lip * 0.75);
	color = mix(color, paint * 1.15, 0.40); // The picture's own uneven browns and greens.
	if (surface > 0) { // Only where the teal is, from the picture. No strokes, light or dark from it.
		float share = is_teal_far(UV);
		float edge = clamp(fwidth(share), 0.01, 0.2);
		flake = smoothstep(0.14 - edge, 0.14 + edge, share);
		color = mix(wood, teal, flake) * box_average;
	}
	vec3 side = abs(way);
	vec2 at = side.y > max(side.x, side.z) ? place.zx : (side.x > side.z ? place.yz : place.yx);
	color = grained(color, at, surface == 2 ? 0.60 : 0.60 * (1.0 - flake * (surface == 3 ? 0.6 : 1.0)), length(VERTEX));
	ALBEDO = form(color, normalize(world_way), 1.0);
	found = lay(at, 0.0, 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, at, 1.0, stuff);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
