# Compare the complete Iron Cove hillside with the fitted village, in memory only.
extends Node3D
const DIR="../Temp/VillageScale/"
const VIEWS={
	"bank":[Vector3(-22,13,-35),Vector3(-9,14,-51)],
	"lip":[Vector3(-17,12.8,-39),Vector3(-12,14,-48)],
	"crest":[Vector3(-24,18,-36),Vector3(-12,15,-50)]
}
func pose(t):
	return Transform3D(Vector3(t[0],t[4],t[8]),Vector3(t[1],t[5],t[9]),Vector3(t[2],t[6],t[10]),Vector3(t[3],t[7],t[11]))

func _ready():
	position=Vector3(-14.8,5.7,-53.1)
	rotation.x=.245
	scale=Vector3.ONE*.77
	var pieces=JSON.parse_string(FileAccess.get_file_as_string(DIR+"index.json"))
	var rock=ShaderMaterial.new()
	rock.shader=Shader.new()
	rock.shader.code="""
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D relief : hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D grain : repeat_enable,filter_linear_mipmap_anisotropic;
varying vec3 p;
varying vec3 n;
void vertex(){p=VERTEX;n=NORMAL;}
void fragment(){
	vec3 w=pow(abs(n),vec3(4.));
	w/=max(.001,dot(w,vec3(1.)));
	vec3 q=p*vec3(.32,.53,.32);
	q.y-=q.x*.19;
	vec3 ore=texture(grain,q.zy).rgb*w.x+texture(grain,q.xz).rgb*w.y+texture(grain,q.xy).rgb*w.z;
	float g=dot(ore-.5,vec3(.82,.62,.35));
	vec3 c=COLOR.rgb;
	vec2 uv=vec2(p.x*.51+p.z*.25,p.y*.68-p.x*.17);
	vec2 bump=texture(relief,uv).rg*2.-1.;
	bump+=.46*(texture(relief,uv.yx*2.31).rg*2.-1.);
	vec3 fine=texture(grain,uv*1.7).rgb;
	float bed=fract(uv.y*1.64+g*.47+sin(uv.x*4.)*.085);
	float joint=(1.-smoothstep(.003,.04,abs(bed-.51)))*smoothstep(.35,.66,fine.r);
	float green=smoothstep(-.01,.06,c.g-c.r);
	c*=mix(1.+.9*(fine.g-.5)-.47*joint,1.,green);
	NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(bump.x,bump.y,.0)*mix(.87,.21,green));
	ALBEDO=c*vec3(.71,.69,.86)*clamp(1.+g*.89,.55,1.45);
	ROUGHNESS=.94;
}
"""
	rock.set_shader_parameter("grain",load("res://Assets/Props/VillageArt/Minerals.png"))
	rock.set_shader_parameter("relief",load("res://Assets/Props/VillageArt/Bedding_Normal.png"))
	var flora=StandardMaterial3D.new()
	flora.vertex_color_use_as_albedo=true
	flora.cull_mode=BaseMaterial3D.CULL_DISABLED
	flora.roughness=1.
	for i in pieces.size():
		var r=pieces[i]
		if r.tag!="west": continue
		if r.kind=="shingle": continue
		var f=FileAccess.open(DIR+str(i)+".bin",FileAccess.READ)
		var count=int(r.count)
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=f.get_buffer(count*12).to_vector3_array()
		a[Mesh.ARRAY_NORMAL]=f.get_buffer(count*12).to_vector3_array()
		a[Mesh.ARRAY_COLOR]=f.get_buffer(count*16).to_color_array()
		a[Mesh.ARRAY_INDEX]=f.get_buffer(int(r.indices)*4).to_int32_array()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		mesh.surface_set_material(0,rock if r.kind in ["wall","rock"] else flora)
		if r.has("poses"):
			for t in r.poses:
				var obj=MeshInstance3D.new()
				obj.mesh=mesh
				obj.transform=pose(t)
				add_child(obj)
		else:
			for batch in r.batches:
				var obj=MultiMeshInstance3D.new()
				var mm=MultiMesh.new()
				mm.transform_format=MultiMesh.TRANSFORM_3D
				mm.mesh=mesh
				mm.instance_count=batch.size()
				for j in batch.size(): mm.set_instance_transform(j,pose(batch[j]))
				obj.multimesh=mm
				add_child(obj)
