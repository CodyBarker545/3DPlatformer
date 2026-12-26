shader_type spatial;
render_mode shadows_disabled;

// The land across the bay and the rocks offshore. Big calm planes only: it must sit behind the village and never call him.
// Vertex colour: R soft shade, G 1 for a spruce, B 1 for a painted house.
uniform vec3 rock_dark : source_color = vec3(0.36, 0.23, 0.23);
uniform vec3 rock_light : source_color = vec3(0.56, 0.36, 0.32);
uniform vec3 grass : source_color = vec3(0.30, 0.39, 0.23);
uniform vec3 spruce : source_color = vec3(0.13, 0.24, 0.19);
varying vec3 place;
varying vec3 way;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	way = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	float up = normalize(way).y;
	float bed = place.y * 0.55 + 0.09 * place.x + 0.6 * sin(place.z * 0.05);
	vec3 color = mix(rock_dark, rock_light, 0.5 + 0.35 * sin(bed) + 0.15 * sin(bed * 2.7 + 1.0));
	color = mix(color, rock_dark * vec3(0.55, 0.62, 0.62), 1.0 - smoothstep(-1.2, 0.6, place.y)); // Wet at the foot.
	float turf = smoothstep(0.62, 0.80, up) * smoothstep(3.0, 6.0, place.y);
	color = mix(color, grass * (0.9 + 0.2 * sin(place.x * 0.06 + place.z * 0.045)), turf);
	color = mix(color, spruce, step(0.5, COLOR.g));
	color = mix(color, vec3(0.62, 0.59, 0.54), step(0.5, COLOR.b));
	ALBEDO = color * mix(0.6, 1.0, COLOR.r);
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
}
