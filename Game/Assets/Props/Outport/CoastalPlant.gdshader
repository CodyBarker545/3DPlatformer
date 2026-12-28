shader_type spatial;
render_mode cull_disabled, diffuse_burley;

uniform sampler2D leaf : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 low : source_color;
uniform vec3 high : source_color;
uniform float breeze = .08;
uniform bool bark = false;
uniform bool bloom = false;
instance uniform bool understory = false;
varying float variation;
varying float leaf_light;
void vertex(){
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	float wind = sin(dot(p.xz,vec2(.44,.24))-TIME*1.75) + .34*sin(TIME*3.1 + p.z);
	VERTEX.x += wind * COLOR.r * COLOR.r * breeze;
	variation = sin(MODEL_MATRIX[3].x*2.35 + MODEL_MATRIX[3].z*.95);
	// Shade the canopy as a volume while retaining each spray of leaves.
	leaf_light = .5 + .5*sin(12.*VERTEX.x + 5.*VERTEX.y)*cos(9.*VERTEX.z - 6.*VERTEX.y);
	if (understory && !bloom) {
		vec3 dome = normalize(vec3(VERTEX.x,.37 + .42*COLOR.r,VERTEX.z));
		NORMAL = normalize(dome + .20*NORMAL);
	} else if (!bark) NORMAL = normalize(mix(NORMAL,vec3(0.,1.,0.),.76));
}
void fragment(){
	vec4 tex = texture(leaf, UV);
	ALPHA = tex.a;
	if (understory) ALPHA *= smoothstep(.72,1.48,length(VERTEX));
	ALPHA_SCISSOR_THRESHOLD = .33;
	float light = clamp(.06 + COLOR.r*.80 + .12*variation + .10*COLOR.g,0.,1.);
	vec3 paint = mix(low,high,light);
	if (bark) paint *= .52 + tex.r*1.65;
	if (bloom) paint = mix(low,high,clamp(.26 + .32*variation + .22*tex.g,0.,1.)) * .72;
	if (understory && !bloom) {
		float level = clamp(COLOR.r*.83 + .14*leaf_light + .08*variation + .1*COLOR.g,0.,1.);
		vec3 base = vec3(.012,.047,.041);
		vec3 middle = vec3(.043,.16,.062);
		vec3 tips = vec3(.24,.375,.075);
		paint = mix(base,middle,smoothstep(.12,.65,level));
		paint = mix(paint,tips,smoothstep(.61,1.,level));
		paint *= .78 + .28*leaf_light + .32*tex.r;
	} else if (!bark && !FRONT_FACING) NORMAL = -NORMAL;
	ALBEDO = paint * (bark ? 1. : .82 + .16 * COLOR.r);
	BACKLIGHT = paint * (bark ? .0 : (understory ? .07 : .25));
	ROUGHNESS = .92;
	SPECULAR = .12;
}
