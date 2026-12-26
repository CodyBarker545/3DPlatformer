shader_type spatial;

// Company metal on a house, in soft light: pale polished plates his tongue slips off. Soft white shines lie across them and slide as he walks past.
// UV is metres across the wall. Vertex colour: R a number for each plate, G 1 on plates and 0 on bolts, B 1 on the flat face.
uniform vec3 plate : source_color = vec3(0.74, 0.77, 0.78);
uniform vec3 rim : source_color = vec3(0.42, 0.46, 0.50);
uniform vec3 bolt : source_color = vec3(0.46, 0.48, 0.52);
uniform float shine = 0.75;
uniform float shine_step = 4.2;
uniform float natural = 0.0;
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
	float across = UV.x + UV.y * 0.55 + COLOR.r * 0.5 + dot(eye, right) * 1.1;
	float at = mod(across, shine_step);
	float streak = max(band(at, 0.6, 1.5, 0.22), band(at, 1.95, 2.15, 0.10) * 0.8) * COLOR.b * COLOR.b * COLOR.g * shine;
	vec3 color = mix(bolt, mix(rim, plate * (0.94 + 0.10 * COLOR.r), smoothstep(0.35, 1.0, COLOR.b)), COLOR.g);
	// A painted sky to mirror: bright above, sea-blue below.
	vec3 bounce = reflect(-eye, normalize(way));
	color = mix(color, mix(vec3(0.42, 0.55, 0.62), vec3(0.93, 0.97, 1.0), smoothstep(-0.5, 0.7, bounce.y)), 0.35 * COLOR.g);
	ALBEDO = mix(color, vec3(1.0), streak * 0.6);
	EMISSION = vec3(0.92, 0.97, 1.0) * streak * 0.22;
	ROUGHNESS = 0.18;
	METALLIC = 0.25;
	SPECULAR = 0.7;
}
