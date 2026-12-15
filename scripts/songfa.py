from pathlib import Path
import ast
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[]
near=[o for name in ('78 | Jinshui | crossing the bridges','75 | Gate | side passage visitors')
      for o in D.collections[name].objects if o.type=='MESH' and o.data.name.startswith('Visitor | ')]
col=group('95 | Jinshui | close visitor hair and tailoring')
rng=random.Random(424158)
families=('walking-pedestrian-man','walking-pedestrian-woman','chinese-man-in-casual-clothes',
          'korean-woman-in-casual-clothes','chinese-woman-in-casual-clothes')
fibres=[new('Temple | '+str(i),tone,.43+.057*i) for i,tone in enumerate(('1e1a19','2f2621','453a31'))]
for m in fibres:
    p=shader(m);p.inputs['Specular IOR Level'].default_value=.235
    p.inputs['Sheen Weight'].default_value=.117

def trace(g):
    # Sample the packed atlas at face corners. Mesh-space tests alone also
    # select ears and temples, especially on the two walking figures.
    im=next(n.image for n in g.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name.endswith(' | diffuse'))
    w,h=im.size;rgba=np.empty((h,w,4),'f');im.pixels.foreach_get(rgba.ravel())
    uv=g.uv_layers.active.data
    xyz=[v.co.copy() for v in g.vertices];top=max(p.z for p in xyz)
    center=sum((p for p in xyz if p.z>top-.092),V())/sum(p.z>top-.092 for p in xyz)
    ids=[];faces3=[];samples=[]
    for f in g.polygons:
        if f.center.z<top-.175 or f.center.y<center.y-.064 and f.center.z<top-.045:continue
        u,v=sum((uv[i].uv for i in f.loop_indices),V((0,0)))/len(f.loop_indices)
        samples.append((f.index,rgba[int(v*h)%h,int(u*w)%w,:3].copy()))
    del rgba
    crown=[c for i,c in samples if g.polygons[i].center.z>top-.048]
    threshold=np.minimum([.394,.358,.322],np.percentile(crown,82,axis=0)+.045)
    for i,color in samples:
        if (color>threshold).any():continue
        ids.append(i);faces3.append(tuple(g.polygons[i].vertices))
    assert len(ids)>32,(g.name,len(ids))
    surf=BVHTree.FromPolygons(xyz,faces3)
    weights=[g.polygons[i].area for i in ids];mats=[]
    for idx in rng.choices(ids,weights=weights,k=490):
        f=g.polygons[idx];root=f.center.lerp(xyz[rng.choice(f.vertices)],rng.uniform(.04,.93))
        rad=root-center;direction=V((.078+rad.x*.78,.065+rad.y*.3,-.22*(top-root.z)))
        direction+=V((rng.uniform(-.034,.034),rng.uniform(-.01,.01),rng.uniform(-.021,.01)))
        axis=direction-f.normal*direction.dot(f.normal)
        axis.normalize();length=rng.uniform(.018,.058);rise=rng.uniform(.0021,.0069)
        if rng.random()<.08:rise*=1.81
        path=[]
        for j in range(7):
            q=j/6;pt,n,_,_=surf.find_nearest(root+axis*(q*length),.018)
            if pt is None or n.dot(f.normal)<.38:break
            # Edge tips are fine and lifted; the root terminates within the scan.
            point=pt+n*(-.00081+rise*sin(2.59*q)**.78+.0012*q)
            if path and (point-path[-1]).length<.00038:break
            path.append(point)
        if len(path)<4:continue
        r=rng.uniform(.00041,.00121);start=len(faces)
        tube(path,lambda u:r*(1-.86*u**1.62),4)
        mats.extend([rng.choice((0,0,1,1,1,2))]*(len(faces)-start))
    strands=mesh('Temple | '+g.name[10:],fibres[0]);assert len(strands.polygons)>1000
    for m in fibres[1:]:strands.materials.append(m)
    strands.polygons.foreach_set('material_index',np.asarray(mats,'i'))
    print('GROOM',g.name,len(ids),len(strands.polygons),flush=True)
    return strands

for family in families:
    source=D.meshes['Visitor | '+family];strands=trace(source)
    for person in near:
        if person.data==source:put(strands).parent=person

# Vary only near coats, keeping hands, hair, skin and soles on the original atlas.
for m in {o.material_slots[0].material for o in near}:
    assert m.name.startswith('Near | Visitor |')
    t=m.node_tree;p=shader(m);pos=node(t,'TexCoord',-2550,4990)
    local=node(t,'SeparateXYZ',-2250,5100);drive(t,local.inputs[0],pos.outputs['Generated'])
    low=remap(t,local.outputs[2],.43,.53,0,1,-1900,4850)
    high=remap(t,local.outputs[2],.778,.825,1,0,-1900,5190)
    coat=mix(t,1,low,high,'MULTIPLY',-1610,5020)
    index=node(t,'ObjectInfo',-2120,5650).outputs['Random']
    dye=node(t,'ValToRGB',-1460,5710);drive(t,dye.inputs[0],index)
    dyes=dye.color_ramp.elements;dyes[0].color=(.241,.288,.379,1);dyes[1].color=(1.08,1.05,1.02,1)
    dyes.new(.344).color=(.64,.592,.538,1);dyes.new(.68).color=(.808,.902,.877,1)
    setlink(t,p.inputs[0],mix(t,coat,p.inputs[0].links[0].from_socket,dye.outputs[0],'MULTIPLY',-925,5060))
print('VISITORS',len(near),len(col.objects),flush=True)
