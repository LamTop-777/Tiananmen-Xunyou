from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(19617)
assert Path(D.filepath).name=='Beijing-Axis.blend'
col=group('67 | Spring | late afternoon sunlight')
world=s.world.node_tree;env=world.nodes['Environment Texture'];im=env.image
w,h=im.size;px=np.empty(w*h*4,'f');im.pixels.foreach_get(px);px=px.reshape(h,w,4)
L=px[:,:,0]*.2126+px[:,:,1]*.7152+px[:,:,2]*.0722
row,column=np.unravel_index(L.argmax(),L.shape);phi=pi*((row+.5)/h-.5);theta=pi*(1-2*(column+.5)/w)
disk=V((cos(theta)*cos(phi),sin(theta)*cos(phi),sin(phi)))
print('HDRI',im.name,w,h,'sun',list(disk),'peak',float(L.max()),'mean',float(L.mean()),flush=True)
sock=env.inputs[0]
while sock.is_linked:
    n=sock.links[0].from_node;print('Transform',n.name,[(i.name,str(i.default_value[:]) if i.type=='VECTOR' else str(i.default_value)) for i in n.inputs if hasattr(i,'default_value')],flush=True)
    if n.type=='MAPPING':
        from mathutils import Euler
        disk=Euler(n.inputs['Rotation'].default_value[:]).to_matrix().inverted()@disk
    if not n.inputs:break
    sock=n.inputs[0]
del px,L
print('World disk',list(disk),flush=True)
# The large hall at the west casts its own afternoon shadow over the plaza.
# Separate the sun disk from the indirect sky so the direction can be raised above its cornice.
sun=D.lights.new('Sun | late afternoon','SUN');sun.energy=3.15;sun.angle=radians(.76);sun.color=(1,.841,.652)
ob=D.objects.new(sun.name,sun);col.objects.link(ob);ob.location=(-160,-220,112)
light=V((-.749,-.513,.42)).normalized();ob.rotation_euler=(-light).to_track_quat('-Z','Y').to_euler()
bg=world.nodes['Background'];base=bg.inputs[0].links[0].from_socket
cap=node(world,'VectorMath',-243,411);cap.operation='MINIMUM';drive(world,cap.inputs[0],base);cap.inputs[1].default_value=(4.85,5.04,5.58)
setlink(world,bg.inputs[0],cap.outputs[0]);bg.inputs[1].default_value=.466
for camera0 in s.objects:
    if camera0.type!='CAMERA':continue
    x,y,z=camera0.location
    if -13<y<13 and abs(x)<40 and 13<z<24:continue
    camera0['exposure_ev']=camera0.get('exposure_ev',.67)-.17
sources=[D.collections['Sophora | crown '+str(i)] for i in range(5)];count=0
for tree in s.objects:
    if not tree.instance_collection or not tree.instance_collection.name.startswith('Tree source'):continue
    x,y,z=tree.location
    if not (abs(x)<245 and -782<y<215):continue
    tree.instance_collection=rng.choice(sources);tree.scale.x*=1.18;tree.scale.y*=1.18;tree.scale.z*=1.136;count+=1
print('Replaced old tree crowns',count,flush=True)
for m in [M['Garden | leaves '+str(k)] for k in range(3)]:
    t=m.node_tree;p=shader(m);c=p.inputs[0].links[0].from_socket
    varied=mix(t,1,c,(1.28,1.524,1.04,1),'MULTIPLY',411,1314);setlink(t,p.inputs[0],varied)
    for n in t.nodes:
        if n.type=='BSDF_TRANSLUCENT':setlink(t,n.inputs[0],varied)
# Keep the original contact point at the flower throat and round the lobes nearest the macro lens.
cam=D.objects['Garden | petal'];ball=next(o for o in s.objects if o.name.startswith('Petunia | planted globe') and abs(o.location.x-128.252)<.05 and abs(o.location.y+245.8)<.05)
view=(ball.matrix_world.inverted()@cam.location).normalized();g=ball.data
pts=np.empty(len(g.vertices)*3,'f');g.vertices.foreach_get('co',pts);pts=pts.reshape(-1,3)
indices=np.empty(len(g.polygons),'i');g.polygons.foreach_get('material_index',indices)
starts=np.empty(len(indices),'i');g.polygons.foreach_get('loop_start',starts);vi=np.empty(len(g.loops),'i');g.loops.foreach_get('vertex_index',vi)
idx=vi[starts];sel=np.where((indices==11)&(pts[idx]@np.array(view)>.806))[0]
# Each disconnected lobe is a 5 by 7 patch of quads.
firsts=sel[np.r_[True,np.diff(sel)!=1]];ends=sel[np.r_[np.diff(sel)!=1,True]]+1
selected=[]
for start,end in zip(firsts,ends):
    for face in range(start,end,24):
        base=int(idx[face]);center=pts[base]
        if (end-start)%24 or center@np.array(view)<.844:continue
        selected.append(base)
assert selected
mat=g.materials[11];top=g.materials[6];mat2=mat.copy();mat2.name='Petunia | folds and radial venation'
t=mat2.node_tree;p=shader(mat2);coord=node(t,'TexCoord',-1662,2195).outputs['UV']
noise=grain(t,mapped(t,coord,(1,.297,1),-1450,2195),36,-1210,2195);vein=remap(t,noise,.351,.71,.734,1.169,-993,2195)
basecolor=p.inputs[0].links[0].from_socket;grainy=mix(t,.78,basecolor,vein,'MULTIPLY',-683,2195)
split=node(t,'SeparateXYZ',-1184,2600);drive(t,split.inputs[0],coord);edge=remap(t,split.outputs[1],.128,.963,.47,1.23,-945,2600)
pigment=mix(t,1,grainy,edge,'MULTIPLY',-471,2409);setlink(t,p.inputs[0],pigment)
for n in t.nodes:
    if n.type=='BSDF_TRANSLUCENT':setlink(t,n.inputs[0],pigment)
def spline(n,steps):
    a=np.arange(n);u=np.linspace(0,n-1,steps);i=np.minimum(u.astype(int),n-2);v=u-i
    out=np.zeros((steps,n),'f')
    for j,f in enumerate((-.5*v+v*v-.5*v**3,1-2.5*v*v+1.5*v**3,.5*v+2*v*v-1.5*v**3,-.5*v*v+.5*v**3)):
        out[np.arange(steps),np.clip(i+j-1,0,n-1)]+=f
    return out
u=spline(5,9);v=spline(7,13)
arr=np.array(selected)[:,None]+np.arange(35);petals=pts[arr].reshape(-1,5,7,3)
curves=np.einsum('ai,nijc,bj->nabc',u,petals,v,optimize=True)
count=len(curves);vs=curves.reshape(-1,3);quads=np.arange(117).reshape(9,13)[:-1,:-1].reshape(-1,1)+np.array([0,13,14,1]);qs=(np.arange(count)[:,None,None]*117+quads).reshape(-1,4)
detail=D.meshes.new('Petunia | curved corollas');detail.from_pydata(vs.tolist(),[],qs.tolist());detail.materials.append(mat2);detail.update()
detail.polygons.foreach_set('use_smooth',np.ones(len(detail.polygons),bool));uv=detail.uv_layers.new(name='Growth')
tex=np.column_stack(((qs.ravel()%13)/12,((qs.ravel()%117)//13)/8)).astype('f');uv.data.foreach_set('uv',tex.ravel())
# Remove only the replaced faces, leaving stems, sepals and distant blooms untouched.
bm=bmesh.new();bm.from_mesh(g);bm.verts.ensure_lookup_table();drop=[bm.verts[int(i)] for i in arr.ravel()]
bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(g);bm.free();g.update()
for obj in [o for o in s.objects if o.type=='MESH' and o.data==g]:
    x=put(detail);x.matrix_world=obj.matrix_world.copy();x.parent=obj;x.matrix_parent_inverse=obj.matrix_world.inverted()
print('Curved petals',count,len(detail.polygons),flush=True)
s.camera=D.objects['Golden Water | west'];s.view_settings.exposure=s.camera['exposure_ev']
target=root/'Beijing-Sunlight.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
print('Reopened',len(s.objects),len(D.images),s.render.engine,flush=True)
