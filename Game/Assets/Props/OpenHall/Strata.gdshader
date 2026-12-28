shader_type spatial;
render_mode diffuse_burley, specular_disabled;
varying vec3 rock_pos;
uniform bool near_rock = false;
uniform sampler2D mineral_map : filter_linear_mipmap, repeat_enable;
varying vec3 axis;
varying float face;
void vertex(){
	rock_pos = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	axis = MODEL_NORMAL_MATRIX * NORMAL;
	face = axis.y;
}
void fragment(){
	vec3 p = rock_pos;
	float fold = .29 * sin(.8*p.x + .39*p.z) + .12*sin(1.27*p.z + p.y);
	float bed = fract((p.y + .28*p.x - .24*p.z + fold)*.41);
	float split = smoothstep(.01,.12,bed)*(1.-smoothstep(.89,1.,bed));
	float hue = clamp(.14 + .46*COLOR.r + face*.33 + .14*sin(.52*p.z+.4*p.x),0.,1.);
	vec3 color = mix(vec3(.046,.028,.054),vec3(.405,.167,.133),hue);
	color *= .64 + .36 * split;
	color += vec3(.09,.053,.033)*smoothstep(.62,.88,bed)*split;
	color = mix(color,vec3(.18,.237,.045),smoothstep(.54,.84,face+fold*.6));
	if (near_rock) {
		vec3 w = pow(abs(axis),vec3(4.));
		w /= max(dot(w,vec3(1.)),.001);
		vec3 grit = texture(mineral_map,p.zy*.82).rgb*w.x +
			texture(mineral_map,p.xz*.82).rgb*w.y + texture(mineral_map,p.xy*.82).rgb*w.z;
		float moss = smoothstep(.64,.87,face*.6 + grit.r*.68 + fold*.35);
		color = mix(color * (.56 + .79*grit.g),vec3(.127,.202,.035)*(.51+grit.r),moss);
		color *= .52 + .48*COLOR.r;
	}
	ALBEDO = color * mix(vec3(.31,.39,.49),vec3(1.),smoothstep(-1.45,.56,p.y+fold));
	ROUGHNESS = .93;
}
