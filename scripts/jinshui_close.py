from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    tree=ast.parse((root/mod).read_text(encoding='utf8'))
    tree.body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(tree,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(6394)

# Locate the actual tied ends of the old fringe, including the octagonal centre lamp.
def points(o):
    a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel());return a

thread=[M['Silk fibre '+str(i)] for i in range(6)]
def bundle(index):
    slots=[]
    for j in range(148):
        phase=rng.uniform(0,tau);a=j*2.399963+.034*index
        radial=sqrt((j+.5)/148);length=rng.uniform(.938,1.028)-radial*.016
        width=rng.uniform(.00165,.00297)
        path=[]
        for u in (0,.065,.143,.287,.452,.603,.807,.936,1):
            angle=a+u*.236+.074*sin(9*u+phase)
            r=radial*(.027+.013*(1-exp(-u*9))+.012*u**2)+.0023*u*sin(12*u+phase)
            path.append((r*cos(angle)+.007*u**2*sin(index+1),r*sin(angle)+.004*sin(u*4),-u*length))
        first=len(faces);tube(path,lambda u:width*(1-.61*u**6),5)
        slots.extend([rng.choice([0,0,1,1,2,3,3,4,5])]*(len(faces)-first))
    g=mesh('Hall | twisted fringe '+str(index),thread[0])
    for m in thread[1:]:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.array(slots,dtype='i'));return g

fringes=[bundle(i) for i in range(6)]
turn(0,0,[(-.061,.035),(-.053,.038),(-.044,.036),(-.036,.035),(-.022,.036),(-.014,.041),(-.004,.039),(.004,.023)],36)
for z in (-.05,-.044,-.029,-.024,-.019):
    tube([(.037*cos(a),.037*sin(a),z+.0014*sin(a*8)) for a in np.linspace(0,tau,73)],.0024,7)
ties=mesh('Hall | couched gold tie',M['Silk embroidery'])
count=0
for col in [c for c in D.collections if c.name.startswith('03L | Lantern ')]:
    old=[o for o in col.objects if o.type=='MESH' and o.data.materials[0].name in ('Silk embroidery','Silk')]
    assert len(old)==2
    a=np.vstack([points(o) for o in old]);tips=a[a[:,2]>a[:,2].max()-.026]
    # The projecting fringe at each corner is well separated from its neighbours.
    clusters=[]
    while len(tips):
        selected=np.linalg.norm(tips[:,:2]-tips[0,:2],axis=1)<.28
        clusters.append(tips[selected].mean(axis=0));tips=tips[~selected]
    assert len(clusters) in (6,8),col.name
    for x,y,z in clusters:
        near=a[np.linalg.norm(a[:,:2]-(x,y),axis=1)<.32]
        h=float(near[:,2].max()-near[:,2].min());assert .4<h<1.1
        k=1.21 if len(clusters)==8 else 1
        anchor=(x,y,float(near[:,2].max())+.005)
        put(rng.choice(fringes),anchor,rng.random()*tau,(k,k,h));put(ties,anchor,0,(k,k,k))
        count+=1
    for o in old:D.objects.remove(o,do_unlink=True)
assert count==104
cover=shader(M['Amber glass']);cover.inputs['Emission Strength'].default_value*=.806
print('HALL FRINGES',count,148*count,flush=True)

# Fit the closest walker to the crossfall of the bridge at the sole, not the body origin.
guests=D.collections['78 | Jinshui | crossing the bridges'].objects
guest=next(o for o in guests if o['bridge_axis']==15 and o.location.y>-46)
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get();down=V((0,0,-1))
hit,pt,n,_,support,_=s.ray_cast(deps,V((15.12,-37.36,3.2)),down,distance=3.25)
assert hit and support.name.startswith('Jinshui | individual pavers'),support
guest.data=D.meshes['Visitor | walking-pedestrian-man']
guest.location=(15.12,-37.36,0);guest.rotation_euler.z=pi+.169
guest.scale=(.987,)*3
b.context.view_layer.update()
local=support.matrix_world.inverted();sole=[]
for v in guest.data.vertices:
    if v.co.z>.072:continue
    p=guest.matrix_world@v.co
    hit,q,_,_=support.ray_cast(local@V((p.x,p.y,3.2)),local.to_3x3()@down)
    if hit:sole.append((support.matrix_world@q).z-p.z)
assert sole and all((guest.location.xy-o.location.xy).length>.83 for o in guests if o!=guest)
guest.location.z=max(sole)-.0021
print('BRIDGE WALKER',guest.data.name,tuple(guest.location),len(sole),flush=True)
