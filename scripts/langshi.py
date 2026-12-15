from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;M=D.materials;s=b.context.scene;verts=[];faces=[]
assert Path(D.filepath).name=='Tiananmen-Yelan.blend'
col=group('93 | Terrace | dressed plinths and walking surface')
rng=random.Random(31884);surface=13.772

def limestone(name,lo,hi,base=False):
    m=skin(name,lo,hi,.61,(.4,.735),.00093,('rock_01',2.61),.142 if base else .062)
    t=m.node_tree;p=shader(m);geo=node(t,'NewGeometry',-2146,3791);pos=geo.outputs['Position']
    fine=grain(t,pos,241,-1810,3395)
    pores=remap(t,fine,.324,.448,.36,1.04,-1604,3343)
    flow=grain(t,mapped(t,pos,(.318,1.77,4.1),-1855,2884),5.01,-1613,2880)
    seam=remap(t,flow,.28,.75,.72,1.124,-1394,2903)
    amount=mix(t,.68,pores,seam,'MULTIPLY',-1052,3328)
    if base:
        local=node(t,'TexCoord',-1933,4266).outputs['Generated']
        axes=node(t,'SeparateXYZ',-1687,4382);drive(t,axes.inputs[0],local)
        dark=remap(t,axes.outputs[2],.007,.137,.584,1,-1389,4297)
        amount=mix(t,.8,amount,dark,'MULTIPLY',-835,3723)
    else:
        tint=remap(t,geo.outputs['Random Per Island'],0,1,.861,1.108,-1365,3827)
        amount=mix(t,1.,amount,tint,'MULTIPLY',-835,3723)
    setlink(t,p.inputs[0],mix(t,.81,p.inputs[0].links[0].from_socket,amount,'MULTIPLY',-361,3653))
    bump=node(t,'Bump',-330,3030);bump.inputs['Strength'].default_value=.44;bump.inputs['Distance'].default_value=.00091
    drive(t,bump.inputs['Height'],fine);drive(t,bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],bump.outputs[0]);return m

stone=limestone('Terrace | fine-grained Fangshan','aba190','ddd5c7',True)
obj=D.objects['02B | Brackets and gallery | Marble'];assert obj.data.users==2
assert len(obj.data.vertices)==8*32*5+20*48*6
profile=[(-.006,.623),(.001,.649),(.007,.656),(.015,.659),(.078,.659),(.087,.656),
         (.095,.649),(.104,.635),(.113,.604),(.119,.574),(.122,.552),(.128,.545),
         (.14,.542),(.151,.548),(.159,.56),(.168,.581),(.183,.596),(.204,.604),
         (.229,.605),(.256,.599),(.278,.589),(.304,.568),(.324,.537),(.339,.503),
         (.346,.48),(.349,.467),(.355,.459),(.365,.457),(.374,.463),(.379,.476),
         (.384,.479),(.388,.476)]
for sign in (-1,1):
    for j in range(10):turn((j-4.5)*63.6/9,sign*10.7,[(surface+h,r) for h,r in profile],144)
    for y in (-6.42,-2.14,2.14,6.42):turn(sign*31.8,y,[(surface+h,r*.954) for h,r in profile],144)
obj.data=mesh('Terrace | 28 lathed footings',stone)
assert abs(min(v.co.z for v in obj.data.vertices)-surface+.006)<.00001
assert abs(max(v.co.z for v in obj.data.vertices)-14.16)<.00001

# Keep the north gate's shared batches, the hall and the original tread height.
# Replace only the south gallery strips between y=-18 and y=-10.
removed=0
for o in list(D.collections['01 | Gate'].objects):
    if not o.name.startswith('01 | Gate | Paving'):continue
    o.data=o.data.copy();g=o.data;bm=bmesh.new();bm.from_mesh(g)
    drop=[]
    for v in bm.verts:
        if v.tag:continue
        part=[v];v.tag=True
        for a in part:
            for e in a.link_edges:
                q=e.other_vert(a)
                if not q.tag:part.append(q);q.tag=True
        assert len(part)==8
        if sum(a.co.y for a in part)/8<-9.99:drop.extend(part);removed+=1
    bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(g);bm.free();g.update()
assert removed==256,removed

walk=limestone('Terrace | warm grey walking slabs','847e74','beb7ad')
grout=skin('Terrace | worn joints','4e4941','777164',6,(.62,.84),.00043)
box(0,-14,13.749,128,8,.032);finish('Gallery | compacted joint fill',grout)
total=0
for row in range(8):
    y=-17.5+row;start=-64
    while start<64:
        end=min(64,start+(.8 if row%2 and start==-64 else 1.6))
        if end-start<.01:break
        r=rng.uniform(.0024,.0042);left=start+.0023;right=end-.0023
        corners=[(left,y-.4977),(right,y-.4977),(right,y+.4977),(left,y+.4977)]
        h=surface+rng.uniform(-.00069,.00058);rows=[]
        for height,shift in ((13.746,0),(h-r,0),(h-.00066,.45*r),(h,r)):
            outline=[]
            for j,(x0,y0) in enumerate(corners):
                dx=1 if j in (0,3) else -1;dy=1 if j<2 else -1
                for i in (1-j%2,j%2):
                    outline.append((x0+dx*(shift+(1-i)*r),y0+dy*(shift+i*r),height))
            for a,b0,c in zip(outline[-1:]+outline[:-1],outline,outline[1:]+outline[:1]):
                assert (b0[0]-a[0])*(c[1]-b0[1])>(b0[1]-a[1])*(c[0]-b0[0])
            rows.append(outline)
        rings(rows);total+=1;start=end
assert total==644,total
slabs=finish('Gallery | staggered walking slabs',walk)
assert not slabs.data.validate(verbose=True)
print('PLINTHS 28, JOINTED SLABS',total,flush=True)
