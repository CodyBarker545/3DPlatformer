shader_type spatial;

// For a Meshy model that keeps its own shape and picture, brought up to the frog: the picture's fine noise is smoothed into broad colours,
// the baked bumps do the drawing, edges are rubbed, the foot is damp and dark. One material for each prop. Pictures come from bake_depth.py.
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D dark : hint_default_white, filter_linear_mipmap;
uniform float calm : hint_range(0.0, 1.0) = 0.7;       // How much of the picture's fine detail goes.
uniform float broad = 5.0;                             // How soft what replaces it is: 4 is 16 dots, 5 is 32, 6 is 64.
uniform float depth : hint_range(0.0, 3.0) = 1.2;
uniform float strength : hint_range(0.3, 2.0) = 1.0;   // How bright the picture is.
uniform float rough : hint_range(0.0, 1.0) = 0.75;     // Wood 0.8, rope 0.72, painted boat 0.55, iron 0.42, rubber 0.26.
uniform float metal : hint_range(0.0, 1.0) = 0.0;      // Iron 0.6.
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 edge_color : source_color = vec3(0.7, 0.68, 0.66);
uniform float edges : hint_range(0.0, 1.0) = 0.0;      // Rubbed ridges, for iron and old paint.
uniform float damp : hint_range(0.0, 1.0) = 0.6;
uniform float damp_height = 0.30;                      // Metres above its own foot.
uniform vec3 corner_shade : source_color = vec3(0.36, 0.30, 0.40);
uniform float natural = 0.0;                           // The C key: greyer.
varying float high;

void vertex() {
	high = VERTEX.y * length(MODEL_MATRIX[1].xyz);
}

void fragment() {
	vec3 sharp = texture(paint, UV).rgb;
	vec3 soft = textureLod(paint, UV, broad).rgb * 0.7 + textureLod(paint, UV, broad - 1.5).rgb * 0.3;
	vec3 color = mix(sharp, soft, calm) * strength * tint;
	float open = texture(dark, UV).r;
	vec3 bump = texture(bumps, UV).rgb;
	float ridge = smoothstep(0.35, 0.75, length(fwidth(NORMAL)) / max(length(fwidth(VERTEX)), 1e-4) * 0.05) * open; // Where the surface turns fast.
	color = mix(color, edge_color, ridge * edges);
	float wet = damp * (1.0 - smoothstep(0.35, 1.0, high / damp_height));
	color *= mix(vec3(1.0), vec3(0.60, 0.57, 0.62), wet);
	color = mix(color, vec3(dot(color, vec3(0.3, 0.55, 0.15))) * vec3(1.02, 1.0, 0.96), natural * 0.35);
	ALBEDO = color * mix(corner_shade, vec3(1.0), smoothstep(0.1, 0.9, open));
	AO = open;
	AO_LIGHT_AFFECT = 0.35;
	ROUGHNESS = mix(rough, min(rough, 0.42), wet * 0.8);
	METALLIC = metal;
	SPECULAR = 0.45;
	NORMAL_MAP = bump;
	NORMAL_MAP_DEPTH = depth;
}
