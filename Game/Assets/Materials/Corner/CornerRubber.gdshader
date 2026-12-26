shader_type spatial;

// A fisherman's rubber boot: soft gloss, a red-brown sole and a rolled band at the top. Height is on the model itself, 0 to 1.
uniform sampler2D shade : filter_linear_mipmap;
uniform vec3 rubber : source_color = vec3(0.13, 0.20, 0.17);
uniform vec3 sole : source_color = vec3(0.56, 0.20, 0.11);
uniform vec3 band : source_color = vec3(0.72, 0.62, 0.42);
varying float up;

void vertex() {
	up = VERTEX.y + 0.012 * sin(VERTEX.x * 9.0);
}

void fragment() {
	float soft = max(fwidth(up), 0.003);
	ALBEDO = mix(rubber, sole, 1.0 - smoothstep(0.135, 0.135 + soft, up));
	ALBEDO = mix(ALBEDO, band, smoothstep(0.90, 0.90 + soft, up));
	AO = texture(shade, UV).r;
	AO_LIGHT_AFFECT = 0.45;
	ALBEDO *= mix(0.55, 1.0, AO);
	ROUGHNESS = 0.33;
	SPECULAR = 0.55;
}
