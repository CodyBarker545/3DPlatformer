"""Blender-only mineral finish for IronCoveStrata. Preserve original paint and topology."""
from pathlib import Path
import bpy
dest=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village/IronCoveWeather.blend'

def weather():
    tree=bpy.data.node_groups.new('Cove | mineral weathering','ShaderNodeTree')
    for name,kind in [('Stone','Color'),('Relief','Vector'),('Roughness','Float')]:
        for io in ('INPUT','OUTPUT'):
            tree.interface.new_socket(name=name,in_out=io,socket_type='NodeSocket'+kind)
    def node(kind,x,y,label=''):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        n.label=label
        return n
    def connect(a,b):
        if isinstance(a,bpy.types.NodeSocket):tree.links.new(a,b)
        else:b.default_value=a
    def math(op,a,b,x,y,label=''):
        n=node('ShaderNodeMath',x,y,label)
        n.operation=op
        connect(a,n.inputs[0]);connect(b,n.inputs[1])
        return n.outputs[0]
    def band(a,lo,hi,x,y,label='',low=0,high=1):
        n=node('ShaderNodeMapRange',x,y,label)
        n.clamp=True
        for socket,value in zip(n.inputs,[a,lo,hi,low,high]):connect(value,socket)
        return n.outputs[0]
    def mix(a,b,t,x,y,label,op='MIX'):
        n=node('ShaderNodeMixRGB',x,y,label)
        n.blend_type=op
        for socket,value in zip(n.inputs,[t,a,b]):connect(value,socket)
        return n.outputs[0]
    def noise(vec,scales,x,y,label,detail=3.4,distortion=.17):
        scale=node('ShaderNodeVectorMath',x,y)
        scale.operation='MULTIPLY'
        connect(vec,scale.inputs[0]);connect(scales,scale.inputs[1])
        n=node('ShaderNodeTexNoise',x+185,y,label)
        connect(scale.outputs[0],n.inputs['Vector'])
        for k,v in [('Scale',1),('Detail',detail),('Roughness',.62),('Distortion',distortion)]:
            connect(v,n.inputs[k])
        return n.outputs[0]
    inp=node('NodeGroupInput',-110,1130)
    out=node('NodeGroupOutput',2030,940)
    geo=node('ShaderNodeNewGeometry',-2200,100)
    pos=geo.outputs['Position']
    def xyz(vec,x,y):
        n=node('ShaderNodeSeparateXYZ',x,y)
        connect(vec,n.inputs[0])
        return n.outputs
    x,y,z=xyz(pos,-2000,580)
    nz=xyz(geo.outputs['Normal'],-2000,-710)[2]
    attr=node('ShaderNodeVertexColor',-2200,-1080,'Turf exclusion')
    attr.layer_name='Cavity'
    sep=node('ShaderNodeSeparateColor',-2010,-1080)
    connect(attr.outputs[0],sep.inputs[0])
    dry=band(z,-.78,1.5,-1760,-730,'Above splash zone')
    bare=band(sep.outputs[2],.04,.44,-1770,-1040,'Exposed bedrock',1,0)
    rock=math('MULTIPLY',bare,dry,-1530,-845)
    tilt=node('ShaderNodeCombineXYZ',-1510,630,'Sandstone bedding')
    offset=math('MULTIPLY',x,-.245,-1850,860)
    height=math('ADD',z,offset,-1680,770)
    for i,a in enumerate([x,y,height]):connect(a,tilt.inputs[i])
    grain=noise(tilt.outputs[0],(3.9,5.7,29),-1280,920,'Flaking along beds',2.8,.14)
    veins=noise(tilt.outputs[0],(.84,1.5,6.9),-1280,480,'Thin mineral lenses')
    streak=noise(pos,(4.7,4.4,.57),-1280,60,'Rain tracks',3,.29)
    islands=noise(pos,(1.65,1.65,1.65),-1280,-366,'Lichen colonies',4,.32)
    speck=noise(pos,(24,24,24),-1280,-815,'Pitted edges',2,.11)
    stain=math('ADD',math('MULTIPLY',streak,.73,-848,92),math('MULTIPLY',veins,.27,-848,310),-665,230)
    oxide=band(stain,.48,.665,-460,255,'Iron runoff',0,.83)
    deep=mix(inp.outputs['Stone'],(.81,.78,.95,1),.54,110,1100,'Cool stone','MULTIPLY')
    rusty=mix(deep,(1.28,.76,.53,1),oxide,310,1070,'Rust wash','MULTIPLY')
    pale=band(veins,.57,.715,-665,625,'Pale seams',0,.54)
    exposed=mix(rusty,(1.32,1.39,1.43,1),pale,505,1040,'Fresh split','MULTIPLY')
    chips=band(grain,.295,.46,-650,910,'Recesses',.83,0)
    chipped=mix(exposed,(.52,.48,.47,1),chips,715,1015,'Broken flakes','MULTIPLY')
    # Colonies gather on drier tilted shoulders. Break the borders into grains.
    slope=band(nz,-.21,.68,-835,-1210,'Light facing',0,.135)
    spread=math('ADD',math('MULTIPLY',islands,.77,-810,-335),math('MULTIPLY',speck,.23,-810,-670),-615,-492)
    patch=math('ADD',spread,slope,-396,-492)
    lichen=band(patch,.688,.728,-185,-487,'Lichen coverage',0,.78)
    hue=band(speck,.29,.68,-365,-850,'Lichen tones')
    tint=mix((.13,.139,.037,1),(.47,.37,.103,1),hue,90,-727,'Olive and ochre')
    mottled=mix(chipped,tint,lichen,930,970,'Sunlit lichen')
    final=mix(inp.outputs['Stone'],mottled,rock,1520,1120,'Leave turf intact')
    connect(final,out.inputs['Stone'])
    dryrough=math('MAXIMUM',inp.outputs['Roughness'],math('MULTIPLY',lichen,1.22,585,-620),840,-550)
    factor=math('MULTIPLY',rock,lichen,840,-780)
    rough=math('ADD',inp.outputs['Roughness'],math('MULTIPLY',factor,math('SUBTRACT',dryrough,inp.outputs['Roughness'],1060,-577),1250,-562),1460,-530)
    connect(rough,out.inputs['Roughness'])
    pits=math('MULTIPLY',chips,-.35,285,290)
    profile=math('ADD',grain,pits,486,315)
    profile=math('ADD',profile,math('MULTIPLY',lichen,.34,482,84),710,245)
    bump=node('ShaderNodeBump',1540,513,'Thin spalled edges')
    connect(math('MULTIPLY',rock,.47,1110,401),bump.inputs['Strength'])
    connect(.023,bump.inputs['Distance'])
    connect(profile,bump.inputs['Height'])
    connect(inp.outputs['Relief'],bump.inputs['Normal'])
    connect(bump.outputs[0],out.inputs['Relief'])
    return tree

def build(s):
    assert Path(bpy.data.filepath).name=='IronCoveStrata.blend' and not dest.exists()
    group=weather()
    for key in ('WestCut','Coastal ledges'):
        mat=s.objects[key].active_material
        nt=mat.node_tree
        shader=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        g=nt.nodes.new('ShaderNodeGroup')
        g.node_tree=group
        g.location=(270,1010)
        shader.location=(620,1010)
        for output in nt.nodes:
            if output.type=='OUTPUT_MATERIAL':output.location=(980,1010)
        for i,k in enumerate(['Base Color','Normal','Roughness']):
            socket=shader.inputs[k]
            nt.links.new(socket.links[0].from_socket,g.inputs[i])
            nt.links.new(g.outputs[i],socket)
    s.camera=s.objects['Split shelf']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    build(bpy.data.scenes['Iron coast'])
