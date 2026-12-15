from pathlib import Path
import ast
from mathutils import Euler
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(74818)
assert Path(D.filepath).name=='Beijing-Sunlight.blend'
col=group('68 | Jinshui | jointed stone decks')
granites=[skin('Jinshui | deck granite '+str(i),lo,hi,1.28,(.48,.81),.0017,('rock_01',1.72)) for i,(lo,hi) in enumerate([('98928c','c3bdb4'),('918b85','c3b6a8'),('999389','bcb8ae'),('84807c','c0b7b2')])]
def deck(y):
    return .072+.68*sin(pi*(y+61)/28)**2
for axis in (0,-15,15,-29,29,-53,53):
    w=9 if axis==0 else 6
    ids=[]
    for j in range(56):
        y=-61+.5*j
        cuts=[axis-w/2+.072]+[axis-w/2+k*1.5+(j%2)*.75 for k in range(0 if j%2 else 1,w*2//3)]+[axis+w/2-.072]
        for a,c in zip(cuts,cuts[1:]):
            lift=rng.uniform(.009,.012);r=rng.uniform(.0024,.0041)
            rows=[]
            for offset,dz in ((.002,-.01),(.002,lift-r),(.002+r,lift)):
                rows.append([(u,v,deck(v)+dz) for u,v in [(a+offset,y+offset),(c-offset,y+offset),(c-offset,y+.5-offset),(a+offset,y+.5-offset)]])
            rings(rows);ids.extend([rng.choices((0,1,2,3),(5,2,4,1))[0]]*10)
    g=mesh('Jinshui | individual pavers '+str(axis),granites[0],False)
    for m in granites[1:]:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.array(ids,'i'));put(g)
print('Jointed decks',len(col.objects),flush=True)

# Rotate the entire spherical capture to the sun direction, including its camera reflection.
t=s.world.node_tree;env=t.nodes['Environment Texture'];mapping=env.inputs[0].links[0].from_node
old=Euler(mapping.inputs['Rotation'].default_value[:]).to_matrix();disk=V((.79319507,-.57610404,.19734657)).normalized()
sun=D.objects['Sun | late afternoon'];direction=sun.matrix_world.to_quaternion()@V((0,0,1))
rotation=(old@direction).rotation_difference(disk).to_matrix()@old
mapping.inputs['Rotation'].default_value=rotation.to_euler()
assert (rotation@direction).dot(disk)>.99999
print('Aligned solar elevation',degrees(asin(direction.z)),flush=True)

col=group('69 | Spring | petunia trumpets and foliage')
gen=np.random.default_rng(80418)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
def basis(n):
    v=unit(np.cross(n,np.array([.073,.987,.12])))
    return v,np.cross(n,v)
def uniform(a,c):return gen.uniform(a,c,(N,1,1,1))
def patches(grid,material,loop=True):
    global total
    num,h,w,_=grid.shape
    start=np.arange(num*h*w,dtype='i').reshape(num,h,w)[:,:-1,:]
    if not loop:start=start[:,:,:-1]
    right=start+1-(start%w==w-1)*w
    quads=np.stack((start,right,right+w,start+w),axis=-1).reshape(-1,4)
    uv=np.empty((num,h,w,2),'f');uv[:,:,:,0]=np.linspace(0,1,w,endpoint=not loop);uv[:,:,:,1]=np.linspace(0,1,h)[None,:,None]
    uvlist.append(uv.reshape(-1,2));parts.append(grid.reshape(-1,3).astype('f'));indices.append((quads+total).astype('i'));slots.append(np.full(len(quads),material,'i'));total+=num*h*w
def botanical_mesh(name,mats):
    g=D.meshes.new(name);pos=np.concatenate(parts);fs=np.concatenate(indices);uvs=np.concatenate(uvlist)
    assert np.isfinite(pos).all() and fs.min()==0 and fs.max()<len(pos)
    g.vertices.add(len(pos));g.vertices.foreach_set('co',pos.ravel());g.loops.add(fs.size);g.loops.foreach_set('vertex_index',fs.ravel());g.polygons.add(len(fs))
    g.polygons.foreach_set('loop_start',np.arange(0,fs.size,4,dtype='i'));g.update(calc_edges=True)
    for m in mats:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.concatenate(slots));g.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
    coords=uvs[fs.ravel()];a=coords.reshape(-1,4,2);seam=a[:,1,0]<a[:,0,0];a[seam,1:3,0]=1
    g.uv_layers.new(name='Petal growth').data.foreach_set('uv',coords.ravel());return g
def abloom(source,k):
    m=source.copy();m.name='Petunia | ridged silk '+str(k);p=shader(m);t=m.node_tree;tex=node(t,'TexCoord',-2400,3402).outputs['UV']
    split=node(t,'SeparateXYZ',-2100,3721);drive(t,split.inputs[0],tex);value=split.outputs[1]
    dark=remap(t,value,.12,.78,.028,1.22,-1800,3702);veins=grain(t,mapped(t,tex,(13,.85,0),-2143,3043),11,-1864,3035)
    fibre=remap(t,veins,.26,.74,.607,1.196,-1533,3019);color=mix(t,1,p.inputs[0].links[0].from_socket,dark,'MULTIPLY',-1200,3413)
    color=mix(t,.84,color,fibre,'MULTIPLY',-909,3413);setlink(t,p.inputs[0],color)
    for n in t.nodes:
        if n.type=='BSDF_TRANSLUCENT':setlink(t,n.inputs[0],color)
    bump=node(t,'Bump',-800,3074);bump.inputs['Distance'].default_value=.00011;bump.inputs['Strength'].default_value=.33;drive(t,bump.inputs['Height'],veins);setlink(t,p.inputs['Normal'],bump.outputs[0]);return m
stalk=skin('Pistil | filament','e1bd63','fff9c4',65,(.43,.68),.00002)
anther=skin('Anther | pollen grains','c16812','ffe88b',488,(.61,.85),.00012)
for o in list(s.objects):
    if o.type=='MESH' and o.data.name.startswith('Petunia | curved corollas'):D.objects.remove(o,do_unlink=True)
for k in range(3):
    instances=[o for o in s.objects if o.type=='MESH' and o.data.name=='Petunia | planted globe '+str(k)];assert len(instances)==6
    old=instances[0].data;parts=[];indices=[];slots=[];uvlist=[];total=0
    N=2730;theta=uniform(0,tau);z=uniform(-1,1);r=np.sqrt(1-z*z);radial=np.concatenate((r*np.cos(theta),r*np.sin(theta),z),axis=-1);a,c=basis(radial)
    centers=radial*(uniform(.907,.98)+.014*np.sin(9*theta+11*z));n=unit(radial+a*uniform(-.52,.52)+c*uniform(-.46,.45)+[0,0,.157]);u,v=basis(n)
    radius=uniform(.026,.047);phase=uniform(0,tau);roll=uniform(-.08,.084)
    q=np.linspace(0,tau,45,endpoint=False)[None,None,:,None];lobe=5*q+phase
    e=np.cos(q)*u+np.sin(q)*v;f=np.array([0,.12,.27,.46,.64,.826,.943,1])[None,:,None,None]
    rim=1-.225*((1+np.cos(lobe))/2)**4+.063*np.sin(3*q+phase)+.022*np.sin(17*q+phase)
    rho=.047+.958*f**1.64*(1+f**3*(rim-1))
    rise=-.125+1.05*f-.465*f**3+(.094*np.cos(lobe)+.047*np.sin(14*q+phase)+roll*np.sin(q))*f**2+.026*np.sin(23*q+phase)*f**6
    patches(centers+radius*(rho*e+rise*n),0)
    t=np.linspace(0,tau,5,endpoint=False)[None,None,:,None];ring=np.cos(t)*u+np.sin(t)*v
    patches(np.concatenate([.802*radial+.0023*ring,centers-.064*radius*n+.0018*ring],axis=1),3)
    for j in range(5):
        q=phase+j*tau/5+uniform(-.17,.17);b0=np.cos(q)*u+np.sin(q)*v;d=centers+radius*(uniform(.265,.445)*n+.103*b0)
        patches(np.concatenate([centers+.019*radius*ring,d+.011*radius*ring],axis=1),1)
        t=np.linspace(.064,pi-.064,5)[None,:,None,None];patches(d+.069*radius*np.cos(t)*n+.036*radius*np.sin(t)*ring,2)
    for j in (-1,1):
        q=phase+j*1.44;long=unit(np.cos(q)*a+np.sin(q)*c+uniform(.07,.44)*radial);across=unit(np.cross(radial,long));length=uniform(.058,.127)
        t=np.linspace(0,1,8)[None,:,None,None];w=np.array([-1,-.42,0,.42,1])[None,None,:,None]
        width=.358*length*(.031+np.sin(pi*t)**.79);curl=uniform(-.37,.17)*t**2+.157*np.sin(pi*t)-.094*np.abs(w)*np.sin(pi*t)
        patches(radial*uniform(.843,.897)+long*t*length+across*width*w+radial*length*curl,3+(j>0),False)
    mats=[abloom(old.materials[10+k],k),stalk,anther,M['Garden | leaves 0'],M['Garden | leaves 1']]
    g=botanical_mesh('Petunia | trumpet '+str(k),mats)
    bead((0,0,0),(.863,.863,.863),52);support=mesh('Petunia | rooted moss '+str(k),M['Garden | leaves 2'])
    for o in instances:
        o.data=g;core=put(support);core.parent=o
    print('New floral geometry',k,len(g.polygons),flush=True)
    if k==1:
        ball=next(o for o in instances if abs(o.location.x-128.252)<.05 and abs(o.location.y+245.8)<.05)
        cam=D.objects['Garden | petal'];inv=ball.matrix_world.inverted();eye=inv@cam.location
        hit,point,normal,index=ball.ray_cast(eye,-eye.normalized());assert hit
        cam.data.dof.focus_distance=(ball.matrix_world@point-cam.location).length;cam.data.dof.aperture_fstop=9.5
    del parts,indices,uvlist,slots
s.camera=D.objects['Golden Water | west'];s.view_settings.exposure=s.camera['exposure_ev']
target=root/'Beijing-Jinshui.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert s.render.engine=='CYCLES' and all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
assert sum(o.type=='MESH' and o.data.name.startswith('Petunia | trumpet') for o in s.objects)==18
print('Reopened',len(s.objects),len(D.images),s.render.engine,flush=True)
