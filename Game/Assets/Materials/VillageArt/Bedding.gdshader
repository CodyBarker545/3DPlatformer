shader_type spatial;
uniform sampler2D bedding_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D minerals : filter_linear_mipmap_anisotropic;
uniform vec3 shale : source_color = vec3(.42,.235,.222);
uniform vec3 rust : source_color = vec3(.545,.317,.275);
uniform vec3 sand : source_color = vec3(.65,.425,.335);
uniform vec3 lichen : source_color = vec3(.47,.46,.36);   // Grey-green, in broad patches high up.
uniform vec3 earth : source_color = vec3(.40,.285,.20);   // Bare soil that has run down over the face.
uniform vec2 wet = vec2(-1.3, -.3);                      // Heights in the world: wet below the first, dry above the second.
uniform float weed : hint_range(0.0, 1.0) = 0.0;         // A band of seaweed on the wet foot.
uniform float patches : hint_range(0.0, 1.0) = 1.0;
instance uniform bool ridge_study = false;
varying vec3 place;

float hash(vec3 p) {
    uvec3 q = uvec3(ivec3(p)); // Whole numbers: the usual fract() version tears between cells (RegularWater.gdshader).
    uint n = (q.x * 1597334673u) ^ (q.y * 3812015801u) ^ (q.z * 2798796415u);
    n = (n ^ (n >> 15u)) * 2246822519u;
    n ^= n >> 13u;
    return float(n & 16777215u) / 16777215.;
}

float soft_noise(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3. - 2. * f);
    return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
        mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}

void vertex(){
    place = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
}

void fragment(){
    float distant = smoothstep(2.0,10.0,length(VERTEX));
    vec3 grain = texture(minerals,UV).rgb - .5;
    float beds = dot(grain,vec3(.53,.41,.24))*(.8-.6*distant);
    vec3 rock = mix(shale,rust,clamp(COLOR.g+beds,0.,1.));
    rock = mix(rock,sand,COLOR.b * mix(.5,.4,distant) + max(0.,beds-.08)*.46);
    float wide = soft_noise(place * vec3(.11,.16,.11) + 5.);
    float run = soft_noise(place * vec3(.55,.09,.55) + 11.); // Long upright streaks.
    float up = soft_noise(place * vec3(.32,.4,.32) + 23.);
    rock *= mix(1., .80 + .40 * wide, patches);
    rock = mix(rock, earth, smoothstep(.60,.78,run) * .65 * patches);
    // Warm worn rims and cooler exposed shale. Let lichen break across beds.
    rock *= mix(vec3(.83,.90,1.20), vec3(1.09,1.06,.98), smoothstep(.08,.85,COLOR.g));
    float crust = smoothstep(.58,.71,up + grain.g * .18) * smoothstep(.39,.59,wide);
    rock = mix(rock, lichen, crust * .78 * patches);
    rock *= mix(vec3(.62,.66,.70), vec3(1.), smoothstep(wet.x,wet.y,place.y)); // Wet by the sea.
    rock = mix(rock, vec3(.17,.20,.10), weed * (1. - smoothstep(wet.x,wet.y,place.y + (soft_noise(place * vec3(1.3,.5,1.3)) - .5) * 1.6)) * .8);
    if (ridge_study) {
        vec2 local = abs(place.xz - vec2(72.,-2.5));
        float area = 1. - smoothstep(-1.25,0.,max(local.x-10.,local.y-7.5));
        float level = place.y + .32*place.x - .19*place.z + up*.45 + grain.g*.13;
        float layer = fract(level*.82);
        float seam = smoothstep(.0,.08,layer) * (1.-smoothstep(.91,1.,layer));
        vec3 shale_tone = mix(vec3(.066,.037,.067),vec3(.38,.154,.132),
            clamp(.12 + COLOR.g*.6 + grain.r*.48 + .28*run,0.,1.));
        shale_tone *= .57 + seam*.43;
        shale_tone += vec3(.14,.083,.048)*smoothstep(.73,.94,layer)*seam;
        shale_tone = mix(shale_tone,vec3(.27,.29,.057),smoothstep(.68,.8,up + grain.b*.43)*.76);
        rock = mix(rock,shale_tone,area);
        distant *= 1.-area*.72;
    }
    ALBEDO = rock * mix(mix(vec3(.40,.33,.38),vec3(.62,.55,.58),distant), vec3(1.), COLOR.r);
    AO = COLOR.r;
    AO_LIGHT_AFFECT = .2;
    ROUGHNESS = .91;
    SPECULAR = .19;
    NORMAL_MAP = texture(bedding_normal,UV).rgb;
    NORMAL_MAP_DEPTH = mix(.8,.12,distant);
}
