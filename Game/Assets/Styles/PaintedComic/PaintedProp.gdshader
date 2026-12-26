shader_type spatial;
#include "res://Assets/Styles/PaintedComic/Comic.gdshaderinc"

// The red shed's own timbers, behind its boards.
uniform sampler2D parts : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 timber : source_color = vec3(0.42, 0.33, 0.35);
uniform vec3 trim : source_color = vec3(0.86, 0.82, 0.72);
uniform vec3 wall : source_color = vec3(0.55, 0.14, 0.13);
varying vec3 place;
varying vec3 world_way;
varying vec3 way;

void vertex() {
	place = VERTEX;
	way = NORMAL;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 part = texture(parts, UV).rgb;
	float high = max(part.r, max(part.g, part.b));
	float low = min(part.r, min(part.g, part.b));
	float is_wall = smoothstep(1.7, 1.9, part.r / max(part.g, 0.001));
	if (abs(place.x) < 9.7 && place.z > -13.8 && place.z < 6.9) {
		is_wall = 0.0;
	}
	float is_trim = smoothstep(0.24, 0.28, high) * (1.0 - smoothstep(0.42, 0.5, (high - low) / max(high, 0.001))) * (1.0 - is_wall);
	vec3 color = mix(mix(timber, trim, is_trim), wall, is_wall);
	vec3 side = abs(way);
	vec2 at = side.y > max(side.x, side.z) ? place.xz : (side.x > side.z ? place.zy : place.xy);
	color = grained(patchy(color, at, 9.0, 0.10), at, 0.7, length(VERTEX));
	float groove = 1.0 - smoothstep(0.010, 0.030, high); // The model's own seams.
	color = mix(color, mix(deep(color) * 0.8, inky(color), comic), groove * (surface > 0 ? 0.0 : 0.9));
	ALBEDO = form(color, normalize(world_way), 1.0);
	found = lay(at, 0.0, 0.0, NORMAL, VIEW, VERTEX);
	felt = touched(NORMAL, VERTEX, at, 1.0, stuff);
	AO = shade_depth();
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
