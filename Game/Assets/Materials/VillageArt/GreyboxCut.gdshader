shader_type spatial;

// The greybox in its own flat colour, with a hole wherever a finished patch lies. Only what you see: he still stands on the greybox.
uniform vec4 albedo : source_color = vec4(1.0);
uniform float roughness = 1.0;
uniform vec4 patches[16]; // Middle x and z, half the size, and the round corner, in metres.
uniform int patch_count = 0;
uniform float overlap = 0.12; // The hole is this much smaller than the patch.
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	for (int i = 0; i < patch_count; i++) {
		vec2 q = abs(world.xz - patches[i].xy) - (patches[i].z - overlap) + patches[i].w;
		if (length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) < patches[i].w) discard;
	}
	ALBEDO = albedo.rgb;
	ROUGHNESS = roughness;
}
