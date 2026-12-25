shader_type spatial;
#include "res://Assets/Styles/Cartoon/Cartoon.gdshaderinc"

// Any Meshy prop in the Cartoon look. Its cleaned picture only says which of six paints goes where; a few broad strokes go on top.
uniform sampler2D parts : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 keys[6] : source_color;
uniform vec3 paints[6] : source_color;
uniform bool grain_along_x = false;
uniform float clapboard = 0.0;
uniform float shine = 0.0; // Things the tongue slips off: smooth, with a few hard white shines.
uniform sampler2D shade : hint_default_white, filter_linear_mipmap_anisotropic;
uniform float worn_amount : hint_range(0.0, 1.0) = 0.75; // Low on the big shed, which wears the wet strokes but is not slippery.
uniform float keep : hint_range(0.0, 1.0) = 0.0;
uniform float roof_above = 0.0;
varying vec3 place;
varying vec3 way;
varying vec3 world_way;

void vertex() {
	vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	place = VERTEX * size;
	way = NORMAL / size;
	world_way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 side = abs(way);
	vec2 at = side.y > max(side.x, side.z) ? place.xz : (side.x > side.z ? place.zy : place.xy + 1.7);
	bool lapped = clapboard > 0.0 && side.y < max(side.x, side.z);
	if (lapped || grain_along_x && side.x < max(side.y, side.z)) {
		at = at.yx;
	}
	float away = length(VERTEX);
	vec3 part = texture(parts, UV).rgb;
	vec3 look = sqrt(part);
	vec3 color = vec3(0.0);
	float total = 0.0;
	for (int i = 0; i < 6; i++) {
		vec3 off = look - sqrt(keys[i]);
		float weight = exp(-dot(off, off) * 170.0) + 1e-9;
		color += paints[i] * weight;
		total += weight;
	}
	color /= total;
	float detail = clamp(gray(part) / max(gray(textureLod(parts, UV, 4.0).rgb), 0.004), 0.75, 1.25);
	color *= mix(1.0, detail, keep * 0.6);
	vec3 lie = normalize(way);
	if (roof_above > 0.0 && place.y > roof_above && lie.y > 0.28 && lie.y < 0.96 && abs(lie.x) > abs(lie.z) * 1.4) {
		// A roof of big tin sheets: each course a little darker under the one above. No ribs, no rust.
		float row = place.y * 1.5 / 3.2;
		float up = fract(row);
		float sheet = fract(sin(floor(row) * 41.0 + floor(place.z / 2.6 + floor(row) * 0.5) * 17.3) * 91.7);
		color = mix(vec3(0.17, 0.25, 0.30), vec3(0.24, 0.33, 0.37), sheet);
		color *= mix(1.0, 0.70, smoothstep(0.72, 0.98, up));
		at = vec2(place.z, place.y);
	}
	color = brushed(color, at, mix(9.0, 6.0, shine), mix(0.55, 0.15, shine), away);
	if (lapped) { // Only here and there does a board throw a line of shade.
		float up = fract(place.y / clapboard);
		color = mix(color, deep(color), smoothstep(0.30, 0.0, up) * smoothstep(0.40, 0.70, texture(marks, at.yx / 23.0).b) * 0.8);
	}
	vec2 baked = texture(shade, UV).rg;
	color = form(color, normalize(world_way), baked.r);
	float square_on = max(side.x, side.z) / max(length(way), 0.0001);
	float glint = shine > 0.0 && worn_amount > 0.5 ? shines(at, 4.6, 6.0) * smoothstep(0.80, 0.86, square_on) : 0.0;
	ALBEDO = mix(color, vec3(0.93, 0.98, 1.0), glint);
	EMISSION = ALBEDO * glint * 0.25;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
