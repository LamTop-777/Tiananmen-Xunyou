from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py','spring.py','corollas.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];ids=[];up=V((0,0,1))
assert Path(D.filepath).name=='Tiananmen-ChangAn.blend'
col=group('76 | Spring | trailing cloud borders')
rng=random.Random(4771);rand=rng.uniform;gen=np.random.default_rng(98274)
cam=D.objects['Garden | petal']
def refine(grid,axis,periodic,factor):
    a=np.moveaxis(grid,axis,0);size=len(a)
    q=np.arange((size-int(not periodic))*factor+int(not periodic))/factor
    i=np.floor(q).astype(int);t=(q-i)[:,None,None,None]
    def sample(n):return a[(i+n)%size if periodic else np.clip(i+n,0,size-1)]
    m,x,y,p=[sample(j) for j in range(-1,3)]
    return np.moveaxis(x+.5*t*((y-m)+t*((2*m-5*x+4*y-p)+t*(3*x-3*y+p-m))),0,axis)

def crown(k):
    global parts,indices,slots,uvlist,total
    old=D.meshes['Petunia | trumpet '+str(k)]
    group0=[o for o in s.objects if o.type=='MESH' and o.data==old];assert len(group0)==6
    nearest=min(group0,key=lambda o:(cam.location-o.location).length)
    eye=nearest.matrix_world.inverted()@cam.location
    pts=np.empty(3*len(old.vertices),'f');old.vertices.foreach_get('co',pts);pts=pts.reshape(-1,3)
    N=2730;parts=[];indices=[];slots=[];uvlist=[];total=0
    tips=pts[:N*8*45].reshape(N,8,45,3)[:,0].mean(axis=1)
    detail=(unit(tips)@np.array(eye.normalized()))>(.779 if k==1 else .927)
    source=[(8,45,0),(2,5,3)]+[(2,5,1),(5,5,2)]*5+[(8,5,3),(8,5,4)]
    offset=0
    for h,w,mat in source:
        count=N*h*w;grid=pts[offset:offset+count].reshape(N,h,w,3);offset+=count
        wrap=(w!=5 or h!=8)
        patches(grid[~detail],mat,wrap)
        close=grid[detail]
        if mat==0:
            close=refine(refine(close,2,True,4),1,False,2)
            q=np.linspace(0,tau,close.shape[2],endpoint=False)[None,None,:,None]
            f=np.linspace(0,1,close.shape[1])[None,:,None,None]
            phase=gen.uniform(0,tau,(sum(detail),1,1,1))
            normal=unit(np.cross(np.roll(close,-1,axis=2)-np.roll(close,1,axis=2),np.gradient(close,axis=1)))
            close+=normal*(.00067*np.sin(31*q+phase)*f**4+.00037*np.cos(54*q-2*phase)*f**8+.00015*np.sin(19*q+6*f)*f)
        elif mat==2:
            close=refine(refine(close,2,True,4),1,False,2)
            center=close.mean((1,2),keepdims=True)
            close+=unit(close-center)*gen.normal(0,.000054,(*close.shape[:-1],1))
        elif not wrap:
            close=refine(refine(close,1,False,3),2,False,3)
            q=np.linspace(-1,1,close.shape[2])[None,None,:,None];f=np.linspace(0,1,close.shape[1])[None,:,None,None]
            ripple=gen.uniform(0,tau,(sum(detail),1,1,1))
            close+=unit(close)*.0016*q*q*np.sin(pi*f)*np.sin(51*f+q+ripple)
        patches(close,mat,wrap)
    assert offset==len(pts)
    g=botanical_mesh('Petunia | curved trumpets '+str(k),list(old.materials))
    for o in group0:o.data=g
    if k==1:
        hit,point,normal,index=nearest.ray_cast(eye,-eye.normalized());assert hit
        cam.data.dof.focus_distance=(nearest.matrix_world@point-cam.location).length
    print('Refined',k,sum(detail),len(g.polygons),flush=True)
    D.meshes.remove(old);parts=[];indices=[];slots=[];uvlist=[]
for k in range(3):crown(k)

# A continuous planting design in quarter-metre cells, mirrored across the square.
x,y=np.meshgrid((np.arange(120)+.5)*.25-15,(np.arange(640)+.5)*.25-80)
edge=np.minimum(15-abs(x),80-abs(y));flow=3.1*np.sin(.117*y+.43)+1.43*np.sin(.211*y-.37)-1.67
width=2.26+.54*np.cos(.173*y);field=np.abs(x-flow)-width
for j,(xc,yc,r) in enumerate([(-3,-61,8.23),(3.1,-35,6.1),(-1.7,-4.7,9.68),(3,28,6.62),(-3,57.1,8.44)]):
    flip=(-1)**j;dx=(x-xc)*flip;dy=(y-yc)*.761
    d=np.hypot(dx,dy);a=np.arctan2(dy,dx)
    outline=d-r-.528*np.sin(3*a+.22)-.404*np.sin(2*a+.67)
    field=np.minimum(field,outline)
    line=np.full_like(d,100)
    for t in np.linspace(0,1,143):
        rho=r*(.115+.942*t);q=6.57*t+.48
        line=np.minimum(line,np.hypot(dx-rho*cos(q),dy-rho*sin(q))-(.47+1.06*t))
    field=np.maximum(field,-line)
field+=.039*np.sin(4.21*x+.62*y)+.052*np.cos(2.6*y+.35*x)
plan=np.where(field<0,8,np.where(field<1.31,9,3))
plan=np.where(edge<.96,8,np.where(edge<1.81,3,plan))
plan=np.where((abs(y)>74)&(edge>1.8),3,plan)
for y0 in [-58.2,0,58.2]:
    for j in (-1,0,1):plan[np.hypot(x-11.5,y-y0-3.98*j)<1.63]=3
image=D.images['Jinshui | spring bedding plan'];lookup=np.zeros((10,4),'f')
for j,c in [(3,'638323'),(8,'db1434'),(9,'ffd139')]:lookup[j]=rgb(c)
pixels=lookup[plan[(np.arange(4096)/6.4).astype(int)[:,None],(np.arange(768)/6.4).astype(int)[None,:]]]
image.pixels.foreach_set(pixels.ravel());image.update();image.pack()
obs=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Flowering groundcover | rooted')]
assert len(obs)>9600
allm=list(obs[0].data.materials);cover={};objects=iter(obs);used=0
def place(data,x,y,rot):
    global used
    used+=1;o=next(objects,None)
    if o is None:put(data,(x,y,0),rot);return
    o.data=data;o.location=(x,y,0);o.rotation_euler.z=rot
for sign in (-1,1):
    for i in range(30):
        for j in range(160):
            x0=sign*(103+i);y0=-224.5-j
            vals=plan[4*j:4*j+4,4*i:4*i+4][::-1,::sign]
            if vals.min()==vals.max():
                place(patch(tuple(vals.ravel()),4,rng.randrange(5)),x0,y0,rng.randrange(4)*pi/2)
            else:
                for a in (0,2):
                    for c in (0,2):place(patch(tuple(vals[a:a+2,c:c+2].ravel()),2,0),x0+(c-1)*.25,y0+(a-1)*.25,0)
for o in objects:D.objects.remove(o,do_unlink=True)
print('New planted areas',used,len(cover),flush=True)
for g in list(D.meshes):
    if not g.users and g.name.startswith('Flowering groundcover | rooted'):D.meshes.remove(g)
for m in (M['Petunia | veined leaf 0'],M['Petunia | veined leaf 1']):
    t=m.node_tree;leaf=shader(m);socket=leaf.inputs[0].links[0].from_node.inputs[2];socket.default_value=rgb('75883a')
s.render.filepath='//Stills/ChangAn-Spring/';s.render.resolution_percentage=100
target=root/'Tiananmen-Springtime.blend';b.context.preferences.filepaths.save_version=0
assert not target.exists()
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.type=='MESH' and o.data.name.startswith('Petunia | curved trumpets') for o in s.objects)==18
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
assert len(D.collections['21 | Raised characters'].objects)==18 and s.render.engine=='CYCLES'
print('REOPENED',len(s.objects),len(D.images),len(D.cameras),sum(len(g.polygons) for g in D.meshes if g.users),target.stat().st_size,flush=True)
