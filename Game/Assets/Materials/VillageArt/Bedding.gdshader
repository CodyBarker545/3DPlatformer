shader_type spatial;
uniform sampler2D bedding_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D minerals : filter_linear_mipmap_anisotropic;
uniform vec3 shale : source_color = vec3(.42,.235,.222);
uniform vec3 rust : source_color = vec3(.545,.317,.275);
uniform vec3 sand : source_color = vec3(.65,.425,.335);

void fragment(){
    float distant = smoothstep(2.0,10.0,length(VERTEX));
    vec3 grain = texture(minerals,UV).rgb - .5;
    float beds = dot(grain,vec3(.53,.41,.24))*(.8-.6*distant);
    vec3 rock = mix(shale,rust,clamp(COLOR.g+beds,0.,1.));
    rock = mix(rock,sand,COLOR.b * mix(.5,.4,distant) + max(0.,beds-.08)*.46);
    ALBEDO = rock * mix(mix(vec3(.40,.33,.38),vec3(.62,.55,.58),distant), vec3(1.), COLOR.r);
    AO = COLOR.r;
    AO_LIGHT_AFFECT = .2;
    ROUGHNESS = .91;
    SPECULAR = .19;
    NORMAL_MAP = texture(bedding_normal,UV).rgb;
    NORMAL_MAP_DEPTH = mix(.8,.12,distant);
}
