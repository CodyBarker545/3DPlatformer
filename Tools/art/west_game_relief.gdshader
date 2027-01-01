shader_type spatial;
render_mode diffuse_burley, cull_disabled;
uniform sampler2D relief : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D turf_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D dirt_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ground : repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool lane = false;
uniform bool coast = false;
varying vec3 point;
varying vec3 axis;
void vertex() {
	point = VERTEX;
	axis = NORMAL;
}
void fragment() {
	vec3 n = normalize(axis);
	vec3 w = pow(abs(n),vec3(4.0));
	w /= max(dot(w,vec3(1.0)),0.001);
	vec3 p = point;
	p.y -= 0.19*p.x;
	vec3 uv = p*vec3(0.225,0.29,0.225);
	vec4 x = texture(relief,uv.zy);
	vec4 y = texture(relief,uv.xz);
	vec4 z = texture(relief,uv.xy);
	vec4 chip = x*w.x+y*w.y+z*w.z;
	vec4 fine = texture(relief,uv.xy*vec2(3.8,1.7)+uv.zz*0.31);
	float grass = smoothstep(-.018,.065,COLOR.g-COLOR.r);
	float damp = 1.0-smoothstep(-1.23,0.52,point.y);
	float cracks = mix(0.78,1.0,chip.a)*mix(0.86,1.0,fine.a);
	// Keep the original painted albedo and use the existing packed rock relief.
	vec3 tint = COLOR.rgb;
	float value = dot(tint, vec3(0.2126, 0.7152, 0.0722));
	tint = mix(vec3(value), tint, 0.88);
	vec2 field_uv = point.xz * .32 + point.y * vec2(.08,-.21);
	float detail = 1.0-smoothstep(7.,27.,length(VERTEX));
	vec4 soil = texture(ground,field_uv);
	float turf_grain = mix(1., .72+.46*soil.r+.15*soil.g,detail);
	vec3 earth = tint * vec3(.64,.69,.76) * mix(1.,.78+.41*soil.b,detail);
	earth = mix(earth,vec3(.235,.156,.115),soil.a*.58*detail);
	vec3 rock = tint * .53 * cracks * (.90+.19*chip.b);
	vec3 field = tint * vec3(.42,.48,.56) * turf_grain;
	if (coast) {
		// Follow the dipping beds with the existing mineral map. Keep the
		// lower, sheltered cuts cooler than the sun-facing ledges.
		float fissure = (1.-smoothstep(.32,.92,chip.a)) * .48
			+ (1.-smoothstep(.32,.85,fine.a)) * .21;
		rock = mix(rock,vec3(value*.48),.19) * vec3(.96,.94,1.12);
		rock *= (1.08-fissure) * (.76+.48*chip.b);
		rock *= mix(vec3(.85,.87,1.),vec3(1.08,1.04,1.),smoothstep(-.5,.65,n.y));
		field *= vec3(.81,.87,.99) * (.60+.72*chip.b+.48*(soil.g-.50));
	}
	ALBEDO = mix(lane ? earth : rock,field,grass);
	ROUGHNESS = lane ? .9 : mix(0.87,0.40,damp);
	SPECULAR = .24;
	AO = mix(cracks,1.0,grass);
	AO_LIGHT_AFFECT = 0.24;
	vec3 slopes = vec3(0.0,x.g-0.5,x.r-0.5)*w.x + vec3(y.r-0.5,0.0,y.g-0.5)*w.y + vec3(z.rg-0.5,0.0)*w.z;
	slopes += vec3(fine.rg-0.5,0.0)*0.4;
	vec2 blades = texture(turf_normal,field_uv).rg*2.-1.;
	vec2 dirt = texture(dirt_normal,field_uv).rg*2.-1.;
	if (coast) {
		slopes *= 1.46;
		blades *= 1.6;
		detail = max(detail, .68);
	}
	slopes = mix(lane ? vec3(dirt.x,0.,-dirt.y)*.44*detail : slopes*1.2,
		vec3(blades.x,0.,-blades.y)*.52*detail,grass);
	vec3 bumped = normalize(n + slopes-n*dot(n,slopes));
	NORMAL = normalize(mat3(VIEW_MATRIX)*MODEL_NORMAL_MATRIX*bumped);
}


