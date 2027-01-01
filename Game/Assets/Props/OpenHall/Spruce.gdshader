shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
instance uniform float freshness = 0.0;
varying vec3 pigment;
varying vec3 local;
varying float wood;
void vertex(){
	vec3 pos = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	float gust = sin(dot(pos.xz,vec2(.53,.37))-TIME*1.37);
	float wave = sin(pos.y*3.6+TIME*2.25+pos.x*.8);
	float tip = COLOR.a;
	VERTEX.x += .055 * tip * (gust+.28*wave);
	VERTEX.y += .026 * tip * wave;
	float leaf = step(.01,tip);
	local = VERTEX;
	wood = 1.-leaf;
	NORMAL = normalize(mix(NORMAL,vec3(.0,1.,.0),.48*leaf));
	pigment = mix(COLOR.rgb/12.92,pow((COLOR.rgb+.055)/1.055,vec3(2.4)),step(vec3(.04045),COLOR.rgb));
	pigment *= vec3(1.) + freshness*leaf*vec3(.32,.16,-.16);
}
void fragment(){
	float grain = sin(local.x*64. + local.z*42. + 1.7*sin(local.y*2.8+local.z*8.));
	float fissure = smoothstep(.48,.94,grain) * (.56+.44*sin(7.*local.z+local.y*6.));
	ALBEDO = pigment * (1.-wood*(.12+.35*fissure));
	BACKLIGHT = pigment * .19;
	ROUGHNESS = .9;
}
