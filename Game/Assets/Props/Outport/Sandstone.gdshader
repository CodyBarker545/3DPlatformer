shader_type spatial;
render_mode diffuse_burley;

uniform sampler2D stone : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 shale : source_color = vec3(.32,.18,.22);
uniform vec3 clay : source_color = vec3(.63,.33,.23);
uniform vec3 rim : source_color = vec3(.83,.56,.34);
uniform vec3 moss : source_color = vec3(.40,.54,.22);
instance uniform float cover = 0.0;
instance uniform float warmth = 0.5;
varying vec3 place;
varying float slope;
void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	slope = (MODEL_NORMAL_MATRIX * NORMAL).y;
}
void fragment() {
	vec3 tex = texture(stone, UV).rgb;
	float value = clamp(dot(tex,vec3(1.9,2.5,1.3)),0.,1.);
	float bed = place.y + .17 * place.x + .12 * place.z;
	float stripe = sin(bed*3.2 + .6*sin(place.x + place.z) + tex.r*2.);
	float high = COLOR.r;
	float sun = clamp(.10 + .33*high + .30*value + .29*warmth + .13*slope + .055*stripe,0.,1.);
	vec3 rock = mix(shale,clay,smoothstep(.15,.86,sun));
	rock = mix(rock,rim,smoothstep(.69,1.,sun)*.6);
	float turf = smoothstep(.44,.71,slope + (tex.g-tex.r)*2.4 + .08*stripe) * cover;
	rock = mix(rock,moss * (.52 + .64*value),turf);
	float wet = 1. - smoothstep(-1.28,-.46,place.y + stripe*.08);
	ALBEDO = rock * (.66 + .48*value) * mix(vec3(1.),vec3(.35,.46,.53),wet);
	AO = mix(.54,1.,smoothstep(.02,.42,high));
	AO_LIGHT_AFFECT = .28;
	ROUGHNESS = mix(.89,.36,wet);
}
