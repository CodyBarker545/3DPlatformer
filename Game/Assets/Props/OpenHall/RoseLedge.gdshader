shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
uniform sampler2D minerals : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bedding : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 point;
varying vec3 axis;
varying float elevation;
void vertex(){
	point = VERTEX;
	elevation = (MODEL_MATRIX*vec4(VERTEX,1.)).y;
	axis = NORMAL;
}
void fragment(){
	vec3 n = normalize(axis);
	vec3 w = pow(abs(n),vec3(4.));
	w /= max(.001,dot(w,vec3(1.)));
	vec3 p = point * vec3(.52,.77,.54);
	p.y += p.x*.17;
	vec3 ore = texture(minerals,p.zy).rgb*w.x + texture(minerals,p.xz).rgb*w.y + texture(minerals,p.xy).rgb*w.z;
	vec3 flecks = texture(minerals,point.xy*mat2(vec2(.93,.71),vec2(-.71,.93))).rgb;
	ore = mix(ore,flecks,.36);
	float grain = dot(ore-.5,vec3(.83,.46,.21));
	float vein = fract(p.y*3.7 + p.x*.25 + grain*.35);
	float crack = (1.-smoothstep(.005,.074,abs(vein-.52))) * smoothstep(.43,.74,ore.r);
	float light = clamp(.25 + COLOR.r*.83 + grain*.83 + n.y*.19,0.,1.);
	vec3 stone = mix(vec3(.063,.031,.056),vec3(.397,.158,.105),light);
	stone = mix(stone,vec3(.52,.308,.194),smoothstep(.64,1.,light)*.69);
	float moss = smoothstep(.63,.84,ore.r*.52 + n.y*.49 + .17*COLOR.g);
	stone = mix(stone,vec3(.17,.226,.045)*(.55+ore.g),moss);
	float turf = smoothstep(.0,.065,COLOR.g-COLOR.r);
	stone = mix(stone,COLOR.rgb*.96,.48);
	stone = mix(stone,COLOR.rgb*(.69+ore.g*.5),turf);
	float shade = smoothstep(.01,.29,max(COLOR.r,COLOR.g))*(.65+.35*smoothstep(-.1,.46,point.y));
	stone *= mix(vec3(.33,.45,.55),vec3(1.),smoothstep(-1.4,-.26,elevation+grain*.25));
	ALBEDO = stone*(1.-.39*crack)*mix(vec3(.24,.22,.32),vec3(1.),shade);
	AO = .56+.44*shade;
	AO_LIGHT_AFFECT = .49;
	ROUGHNESS = .82 + .15*ore.g;
	vec2 relief = texture(bedding,p.xy).xy*2.-1.;
	vec3 detail = vec3(relief + .56*(texture(bedding,p.yx*2.2).yx*2.-1.),0.);
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*mat3(normalize(MODEL_MATRIX[0].xyz),normalize(MODEL_MATRIX[1].xyz),normalize(MODEL_MATRIX[2].xyz))*detail*.74);
}
