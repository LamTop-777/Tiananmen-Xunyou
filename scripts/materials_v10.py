from pathlib import Path
import bpy as b
from mathutils import Vector

root=Path(__file__).resolve().parent
D=b.data
s=b.context.scene
assert Path(D.filepath).name=='Axis-Model-v9.blend'
out=root/'Study-v10'
out.mkdir(exist_ok=True)
images={}
for path in sorted((root/'PBR-v10').glob('*.jpg')):
    name,channel=path.stem.rsplit('_',1)
    im=D.images.load(str(path))
    assert min(im.size)>0,path
    if channel!='Diffuse':im.colorspace_settings.name='Non-Color'
    images[name,channel]=im
assert len(images)==11

def finish(mat,asset,metres,strength,depth,roughness):
    t=mat.node_tree
    p=t.nodes.get('Principled BSDF')
    link=t.links.new
    def node(kind,x,y):
        n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    def source(socket):
        if socket.is_linked:return socket.links[0].from_socket
        n=node('RGB',620,625);n.outputs[0].default_value=socket.default_value;return n.outputs[0]
    p.location=(1880,170)
    t.nodes.get('Material Output').location=(2220,170)
    geo=node('NewGeometry',-1050,-1010)
    scale=node('VectorMath',-770,-1010);scale.operation='SCALE';scale.inputs['Scale'].default_value=1/metres
    link(geo.outputs['Position'],scale.inputs[0])
    maps={}
    for idx,key in enumerate(['Diffuse','Rough','Displacement']):
        if (asset,key) not in images:continue
        tex=node('TexImage',-420+idx*310,-980);tex.image=images[asset,key]
        tex.projection='BOX';tex.projection_blend=.26;tex.extension='REPEAT'
        link(scale.outputs[0],tex.inputs[0]);maps[key]=tex.outputs[0]
    # Preserve the local vermilion and stone palette using scan luminance.
    if asset=='asphalt_02':
        link(maps['Diffuse'],p.inputs['Base Color'])
    else:
        lum=node('RGBToBW',660,-690);link(maps['Diffuse'],lum.inputs[0])
        factor=node('MapRange',905,-690);factor.inputs[1].default_value=0;factor.inputs[2].default_value=.9
        factor.inputs[3].default_value=1-strength;factor.inputs[4].default_value=1+strength
        link(lum.outputs[0],factor.inputs[0]);mult=node('MixRGB',1490,470);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
        link(source(p.inputs['Base Color']),mult.inputs[1]);link(factor.outputs[0],mult.inputs[2]);link(mult.outputs[0],p.inputs['Base Color'])
    remap=node('MapRange',880,-320);remap.inputs[3].default_value=roughness[0];remap.inputs[4].default_value=roughness[1]
    link(maps['Rough'],remap.inputs[0]);mix=node('MixRGB',1500,110);mix.inputs[0].default_value=.61
    sock=p.inputs['Roughness']
    if sock.is_linked:link(sock.links[0].from_socket,mix.inputs[1])
    else:mix.inputs[1].default_value=(sock.default_value,)*3+(1,)
    link(remap.outputs[0],mix.inputs[2]);link(mix.outputs[0],sock)
    if 'Displacement' in maps:
        bump=node('Bump',1480,-280);bump.inputs['Distance'].default_value=depth;bump.inputs['Strength'].default_value=.43
        sock=p.inputs['Normal']
        if sock.is_linked:link(sock.links[0].from_socket,bump.inputs['Normal'])
        link(maps['Displacement'],bump.inputs['Height']);link(bump.outputs[0],sock)

avenue=next(o for o in s.objects if o.type=='MESH' and o.name.startswith('04A |') and o.data.materials[0].name=='Mortar')
assert avenue.dimensions.x>1000
asphalt=avenue.data.materials[0].copy();asphalt.name='Avenue | worn asphalt';avenue.data.materials[0]=asphalt
for a in [asphalt,D.materials['Pavement']]:finish(a,'asphalt_02',3.5,1,.006,(.36,.89))
for a in ['Marble','Carved limestone','Granite']:
    finish(D.materials[a],'rock_01',1.94,.22,.0017,(.37,.85))
for a in list(D.materials):
    if a.name.startswith('Paving'):finish(a,'rock_01',2.78,.16,.0014,(.4,.8))
for name in ['Rosewood','Lacquer']:
    finish(D.materials[name],'fine_grained_wood',1.82,.27 if name=='Rosewood' else .105,0,(.16,.48))
wall=D.materials['Cinnabar'].copy();wall.name='Lime plaster | gate wall'
for o in s.objects:
    if o.type=='MESH' and o.name.startswith('01 |') and o.data.materials[0].name=='Cinnabar':o.data.materials[0]=wall
assert wall.users
finish(wall,'white_plaster_02',3.19,.27,.0032,(.56,.91))

note=D.texts.new('Material sources')
note.write('Poly Haven / CC0. Texture identifiers, 2K JPEGs. Box projection in scene metres.\n')
for key in sorted(set(k[0] for k in images)):note.write('https://polyhaven.com/a/'+key+'\n')
pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX'
for d in pref.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.camera=D.objects['Gallery'];s.render.filepath='//Study-v10/';s.cycles.samples=64
b.ops.file.pack_all()
assert all(i.packed_file for i in D.images if i.source=='FILE')
target=root/'Axis-Model-v10.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target))
s=b.context.scene
files=[im for im in b.data.images if im.source=='FILE']
assert len(files)==15 and all(i.packed_file and min(i.size)>0 for i in files)
assert not b.data.actions and len(b.data.cameras)==22 and s.render.engine=='CYCLES'
print('Reopened:',len(files),'images,',len(b.data.cameras),'views,',len(b.data.collections),'collections',flush=True)
s.cycles.samples=24;s.render.use_persistent_data=True
for name in ['North vista','Bridge','Carving','Gallery','Hall','Eaves','Square','Monument N','Axis aerial']:
    s.camera=b.data.objects[name];s.view_settings.exposure={'Hall':-.57,'Monument N':-.95}.get(name,-1.55)
    s.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
