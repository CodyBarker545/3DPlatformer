shader_type spatial;
render_mode diffuse_burley, specular_disabled;
uniform sampler2D relief : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D minerals : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 point;
varying vec3 axis;
void vertex() {
	point = VERTEX;
	axis = NORMAL;
}
void fragment() {
	vec3 n = normalize(axis);
	vec3 w = pow(abs(n),vec3(4.));
	w /= max(dot(w,vec3(1.)),.001);
	vec3 p = point;
	p.y -= .19*p.x + .18*sin(.69*p.x+.3*p.z);
	vec3 uv = p*vec3(.225,.29,.225);
	vec4 x = texture(relief,uv.zy);
	vec4 y = texture(relief,uv.xz);
	vec4 z = texture(relief,uv.xy);
	vec4 chip = x*w.x+y*w.y+z*w.z;
	vec3 ore = texture(minerals,p.xy*.097+p.zz*.041).rgb;
	vec4 fine = texture(relief,uv.xy*vec2(3.8,1.7) + uv.zz*.31);
	vec4 seam = texture(relief,uv.xy*vec2(.75,3.4)+vec2(.13,.31));
	float detail = (chip.b-.5)*.94 + (fine.b-.5)*.39;
	float planes = COLOR.g*.64+ore.r*.32+.12*n.y;
	float cracks = mix(.55,1.,chip.a)*mix(.81,1.,fine.a)*mix(.49,1.,seam.a);
	vec3 iron = mix(vec3(.079,.045,.064),vec3(.263,.119,.111),smoothstep(.06,.85,planes));
	vec3 rock = mix(iron,vec3(.391,.253,.195),smoothstep(.45,.93,planes+detail)*.72);
	float crust = .55*ore.b+.45*chip.b+.175*n.y;
	float moss = smoothstep(.74,.862,crust)*smoothstep(.4,3.5,point.y);
	rock = mix(rock, mix(vec3(.093,.122,.029),vec3(.32,.33,.088),ore.g),moss);
	float sod = smoothstep(.33,.64,COLOR.b + detail*.51 + (ore.r-.5)*.48);
	vec3 turf = mix(vec3(.045,.085,.021),vec3(.289,.347,.067),smoothstep(.18,.82,ore.g+detail*.6));
	rock = mix(rock,turf,sod);
	// Dark upright splits beneath the low, sloping bedding plane.
	float fracture = p.x + .24*p.y + .16*(ore.r-.5) + .075*detail;
	float fissure = min(abs(fracture - 4.31),abs(fracture - 5.05));
	float cut = (1.-smoothstep(.009,.063,fissure))*smoothstep(.5,1.9,p.y)*(1.-smoothstep(3.1,5.3,p.y));
	rock *= 1.-cut*.52;
	float shade = smoothstep(.05,.97,COLOR.r);
	float wet = 1.-smoothstep(-1.23,.52,point.y+detail*1.7+ore.b*.65);
	rock *= mix(vec3(1.),vec3(.29,.39,.56),wet);
	ALBEDO = rock*(.92+detail*1.17)*mix(vec3(.38,.28,.38),vec3(1.),shade)*cracks;
	AO = COLOR.r*cracks;
	AO_LIGHT_AFFECT = .49;
	ROUGHNESS = mix(.88,.38,wet);
	vec3 slopes = vec3(0.,x.g-.5,x.r-.5)*w.x + vec3(y.r-.5,0.,y.g-.5)*w.y + vec3(z.rg-.5,0.)*w.z;
	slopes *= .69;
	slopes += vec3(fine.rg-.5,0.)*.55 + vec3(seam.rg-.5,0.)*.69;
	vec3 bumped = normalize(n + (slopes-n*dot(n,slopes))*1.3);
	NORMAL = normalize(mat3(VIEW_MATRIX)*MODEL_NORMAL_MATRIX*bumped);
}
