from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;M=D.materials

# Actual envelope of each boss sits on one of the three stepped faces.
# Flatten the transverse section only, keeping the painted outline intact.
g=D.meshes['Bracket | leaf and gilded bosses']
bm=bmesh.new();bm.from_mesh(g);count=0
for seed in bm.verts:
    if seed.tag:continue
    island=[seed];seed.tag=True
    for v in island:
        for e in v.link_edges:
            other=e.other_vert(v)
            if not other.tag:other.tag=True;island.append(other)
    cent=sum((v.co for v in island),V())/len(island)
    k=int((cent.z+.09)/.356)
    z=cent.z-k*.356
    if -cent.y-.245*k>.19:face=.248 if z>.15 else .253
    elif z>.13:face=.1335
    elif .042<z<.087:face=.134
    else:face=.132
    low=min(v.co.y for v in island);high=max(v.co.y for v in island)
    for v in island:
        x,y,h=v.co
        v.co.y=-.245*k-face-.00038+.00151*((y-low)/(high-low)-.5)+.000073*sin(x*284+h*93)
    count+=1
bm.to_mesh(g);bm.free();g.update()
assert count>60

def atlas(name,mask):
    image=D.images.load(str(root/name),check_existing=False)
    assert tuple(image.size)==(4096,416)
    if mask:image.colorspace_settings.name='Non-Color'
    image.pack();assert image.packed_file
    return image

for i in range(3):
    m=M['Hexi | mineral paint '+str(i)];t=m.node_tree;t.nodes.clear()
    p=node(t,'BsdfPrincipled',1180,0);out=node(t,'OutputMaterial',1490,0)
    drive(t,out.inputs['Surface'],p.outputs[0]);p.inputs['Specular IOR Level'].default_value=.279
    ground=node(t,'TexImage',-1540,40);ground.image=atlas(f'hecai_{i}.png',False)
    leaf=node(t,'TexImage',-1540,620);leaf.image=atlas(f'hecai_leaf_{i}.png',True)
    for tex in (ground,leaf):tex.extension='EXTEND';tex.interpolation='Linear'
    pos=node(t,'NewGeometry',-1940,-601).outputs['Position']
    part=node(t,'ObjectInfo',-1270,-1280).outputs['Random']
    wear=grain(t,pos,18.3,-1280,-445)
    wood=grain(t,mapped(t,pos,(.136,.16,1.9),-1640,-826),106,-1290,-840)
    patina=remap(t,wear,.272,.678,.71,1.14,-968,-360)
    age=remap(t,part,0,1,.899,1.112,-895,-1190)
    pigment=mix(t,1,ground.outputs[0],age,'MULTIPLY',-460,-54)
    pigment=mix(t,.87,pigment,patina,'MULTIPLY',-160,-50)
    drive(t,p.inputs[0],pigment)
    metal=remap(t,leaf.outputs[0],.21,.87,0,.542,-818,493)
    drive(t,p.inputs['Metallic'],metal)
    matte=remap(t,wood,.29,.703,.521,.787,-786,-755)
    foil=remap(t,wear,.291,.693,.288,.52,-495,977)
    drive(t,p.inputs['Roughness'],mix(t,leaf.outputs[0],matte,foil,'MIX',390,947))
    # Isolate raised gesso from the board's longitudinal surface roughness.
    for j,(height,dist,weight) in enumerate([(wood,.00044,.37),(leaf.outputs[0],.00124,.72)]):
        b0=node(t,'Bump',260+290*j,-450);b0.inputs['Distance'].default_value=dist
        b0.inputs['Strength'].default_value=weight;drive(t,b0.inputs['Height'],height)
        if j:drive(t,b0.inputs['Normal'],previous)
        previous=b0.outputs[0]
    drive(t,p.inputs['Normal'],previous)
if 'Material sources' in D.texts:
    D.texts['Material sources'].write('\nHexi: hand constructed dragon, pearl, flame and cloud fields; luminance modulation from the existing reference registration. Reconstructed pattern, not a facsimile. Gilding masks stored as linear data.\n')
print('HECAI',count,'gilt marks, six packed textures',flush=True)
