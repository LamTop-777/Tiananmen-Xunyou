from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-Silk.blend'
rng=random.Random(412)
def group(name):
    c=D.collections.new(name);s.collection.children.link(c);return c
def put(g,pos=(0,0,0),rot=0,scale=(1,1,1)):
    o=D.objects.new(g.name,g);col.objects.link(o);o.location=pos;o.rotation_euler.z=rot;o.scale=scale;return o
def rgb(h):return tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,)
def new(name,h,rough):
    m=M.new(name);m.use_nodes=True;m.diffuse_color=rgb(h);p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=rgb(h);p.inputs['Roughness'].default_value=rough;return m
def node(t,key,x,y):
    n=t.nodes.new('ShaderNode'+key);n.location=(x,y);return n
def drive(t,sock,val):
    if isinstance(val,b.types.NodeSocket):t.links.new(val,sock)
    else:sock.default_value=val
def surf(mat,c1,c2,scale,rough,depth,scan=None,weather=0):
    m=M[mat] if type(mat)==str else mat;t=m.node_tree;t.nodes.clear();link=t.links.new
    p=node(t,'BsdfPrincipled',860,0);out=node(t,'OutputMaterial',1210,0);link(p.outputs[0],out.inputs[0]);pos=node(t,'NewGeometry',-1380,210).outputs['Position']
    def noise(k,y):
        n=node(t,'TexNoise',-1020,y);link(pos,n.inputs[0]);n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.63;return n.outputs[0]
    def mix(a,c,d,y,mode='MIX'):
        n=node(t,'MixRGB',-450+y*.63,y);n.blend_type=mode
        for i,v in enumerate((a,c,d)):drive(t,n.inputs[i],v)
        return n.outputs[0]
    def bounds(val,lo,hi,v1,v2,x,y):
        n=node(t,'MapRange',x,y);link(val,n.inputs[0]);
        for i,v in enumerate((lo,hi,v1,v2)):n.inputs[i+1].default_value=v
        return n.outputs[0]
    macro=noise(scale,510);micro=noise(140,-380)
    col=mix(bounds(macro,.24,.77,0,1,-736,575),rgb(c1),rgb(c2),412);height=micro
    if scan:
        vec=node(t,'VectorMath',-1040,-54);vec.operation='SCALE';vec.inputs['Scale'].default_value=1/scan[1];link(pos,vec.inputs[0]);tex=node(t,'TexImage',-780,-42);tex.image=D.images[scan[0]+'_Diffuse.jpg'];tex.projection='BOX';tex.projection_blend=.32;link(vec.outputs[0],tex.inputs[0]);gray=node(t,'RGBToBW',-478,-10);link(tex.outputs[0],gray.inputs[0]);col=mix(.46,col,bounds(gray.outputs[0],.08,.72,.49,1.48,-285,68),622,'MULTIPLY');height=mix(.37,micro,gray.outputs[0],-222)
    if weather:
        ao=node(t,'AmbientOcclusion',-120,1000);ao.samples=3;ao.inputs['Distance'].default_value=weather
        dark=node(t,'MixRGB',337,552);dark.blend_type='MULTIPLY';dark.inputs[0].default_value=.47;link(col,dark.inputs[1]);link(ao.outputs[0],dark.inputs[2]);col=dark.outputs[0]
    link(col,p.inputs[0]);link(bounds(micro,.16,.81,rough[0],rough[1],228,0),p.inputs['Roughness']);bump=node(t,'Bump',525,-312);link(height,bump.inputs['Height']);bump.inputs['Strength'].default_value=.48;bump.inputs['Distance'].default_value=depth;link(bump.outputs[0],p.inputs['Normal']);return p
verts=[];faces=[]
def rings(rows,caps=True):
    a=len(verts);n=len(rows[0]);
    for row in rows:verts.extend(row)
    for j in range(len(rows)-1):
        k=a+n*j
        for i in range(n):
            u=k+i;v=k+(i+1)%n;faces.append((u,v,v+n,u+n))
    if caps:faces.extend([tuple(reversed(range(a,a+n))),tuple(range(len(verts)-n,len(verts)))])
def bead(c,r,n=10):
    rings([[(c[0]+r[0]*cos(q*tau/n)*sin(a),c[1]+r[1]*sin(q*tau/n)*sin(a),c[2]-r[2]*cos(a)) for q in range(n)] for a in [.035+(pi-.07)*j/8 for j in range(9)]])
def tube(path,R,n=8):
    path=list(map(V,path));rows=[];u=None
    for j,p in enumerate(path):
        z=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized();u=(z.orthogonal() if u is None else u-z.dot(u)*z).normalized();v=z.cross(u);r=R(j/(len(path)-1)) if callable(R) else R
        rows.append([p+r*(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)])
    rings(rows)
def box(x,y,z,w,d,h):rings([[(x+w*a/2,y+d*b/2,z+t*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for t in (-1,1)])
def mesh(name,m,smooth=True):
    g=D.meshes.new(name);g.from_pydata(verts,[],faces);g.materials.append(M[m] if type(m)==str else m);g.update();verts.clear();faces.clear()
    if smooth:g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool));g.set_sharp_from_angle(angle=1.14)
    return g
def camera(name,loc,target,lens):
    d=D.cameras.new(name);d.lens=lens;d.clip_end=10500;o=D.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
import bmesh

def cut(o,test):
    bm=bmesh.new();bm.from_mesh(o.data);drop=[v for v in bm.verts if test(*v.co)]
    bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
    if not len(o.data.polygons):D.objects.remove(o,do_unlink=True)

def turn(x,y,profile,n=32):
    rings([[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z) for j in range(n)] for z,r in profile])
def finish(name,m,smooth=False):return put(mesh(name,m,smooth))
def ease(obj,d):
    mod=obj.modifiers.new('Softened edge','BEVEL');mod.width=d;mod.segments=2;mod.angle_limit=.65;mod.harden_normals=True
    return obj

def blocks(m,prefix,rows):
    for row in rows:box(*row)
    return finish(prefix,m)
# Roof skin: preserve eave end-caps, gables, ridge beasts, finials and the underlay.
col=group('37 | Ceramic roof fields')
for material,N,R in [('Imperial yellow',14,.075),('Glazed roll',16,.082)]:
    old=D.objects['02A | Tile courses and roof crests | '+material]
    bm=bmesh.new();bm.from_mesh(old.data);erase=[]
    for seed in bm.verts:
        if seed.tag:continue
        island=[seed];seed.tag=True
        for v in island:
            for e in v.link_edges:
                q=e.other_vert(v)
                if not q.tag:island.append(q);q.tag=True
        if len(island)!=N:continue
        island.sort(key=lambda v:v.index)
        pts=np.array([v.co[:] for v in island]);p=pts[:N//2].mean(0);q=pts[N//2:].mean(0)
        if abs(np.linalg.norm(pts[0]-p)-R)<.0001 and (np.linalg.norm(p-q)>.46 if N==14 else abs(np.linalg.norm(p-q)-.03)<.001):erase.extend(island)
    print('Removed old rolls',material,len(erase)//N,flush=True)
    assert len(erase)//N==(15440 if N==14 else 13896),material
    if erase:bmesh.ops.delete(bm,geom=erase,context='VERTS')
    bm.to_mesh(old.data);bm.free();old.data.update()
# Rows run up the slope, clipped at the diagonal hip. The old courses fanned out towards the corners.
ceramics=[]
for j,(a,c) in enumerate([('984e13','df9b30'),('a85a15','eca83b'),('884812','d79422'),('a35b14','dc942c'),('894717','ce8427')]):
    m=new('Fired glaze | kiln '+str(j),c,.31);p=surf(m,a,c,4.8,(.24,.43),.0007,('white_plaster_02',.89));p.inputs['Coat Weight'].default_value=.32;p.inputs['Coat Roughness'].default_value=.213;ceramics.append(m)
gen=np.random.default_rng(274)
def skin(W,Y,Z,H,L,side,end):
    stop=.5 if Z>25 else 1.;span=Y if end else W;inset=(W-L) if end else Y;run=Y*stop if end else W-L
    # A full course has vertical walls at the lap, concave pans and a convex barrel.
    step=.25;dist=.364 if end else .355;n=round(2*span/step);nrows=ceil(inset/dist)
    lane,row=np.meshgrid(np.arange(n),np.arange(nrows));x=-span+step*lane.flatten();z=row.flatten();base=dist*z
    limit=np.minimum(inset,np.maximum(0,(span-np.abs(x+step*.5))*(inset if end else Y*stop)/run))
    if not end:limit=np.where(np.abs(x+step*.5)<L,inset,limit)
    keep=base+.032<limit;x=x[keep];base=base[keep];limit=limit[keep];n=len(base)
    rnd=gen.uniform(-.0017,.0017,n);colors=gen.choice(5,n,p=[.35,.19,.18,.24,.04]);pts=[];faces=[];slots=[];smooth=[]
    def point(u,v,dh):
        off=np.minimum(base+v,limit+.018);a=x+u
        t=off/inset*stop if end else off/Y
        half=W+(L-W)*np.minimum(t/stop,1);deep=Y*(1-t)
        b=a/np.maximum(.001,deep if end else half);b=np.clip(b,-1,1)
        h=Z+H*(.38*t+.62*t*t)+1.55*abs(b)**9*np.maximum(0,1-t/stop)**2
        return np.stack([side*half if end else a,a if end else side*deep,h+dh+rnd+.018],axis=1)
    def sheet(profile,laps,soft):
        start=len(pts);K=len(profile)
        for j,(v,dh) in enumerate(laps):
            for i,(u,h) in enumerate(profile):
                pts.append(point(u,v,h+dh));m=start+j*K+i
                if i*j==0:continue
                q=[m-K-1,m-K,m,m-1]
                if (not end and side>0) or (end and side<0):q=q[::-1]
                faces.append(q);slots.append(colors);smooth.append(soft and j>1)
    sheet([(.049,.023),(.089,.013),(.125,.010),(.161,.013),(.201,.023)],[(.002,-.014),(.003,.015),(.018,.017),(dist+.011,.001)],True)
    sheet([(.078*cos(a),.016+.078*sin(a)) for a in np.linspace(pi,0,9)],[(.001,-.017),(.001,.013),(.011,.016),(.036,.007),(dist+.012,-.002)],True)
    verts0=np.concatenate(pts,axis=0).astype('f');quads=(np.asarray(faces,dtype='i')[:,None,:]*n+np.arange(n,dtype='i')[None,:,None]).reshape(-1,4)
    # Drop collapsed tails along the hips.
    keep=np.linalg.norm(verts0[quads[:,3]]-verts0[quads[:,1]],axis=1)>.00005
    keep &= np.linalg.norm(np.cross(verts0[quads[:,1]]-verts0[quads[:,0]],verts0[quads[:,3]]-verts0[quads[:,0]]),axis=1)>1e-8
    quads=quads[keep];label=('Upper' if Z>25 else 'Lower')+' | '+(('E' if side>0 else 'W') if end else ('N' if side>0 else 'S'))
    g=D.meshes.new(label+' | glazed courses');g.vertices.add(len(verts0));g.vertices.foreach_set('co',verts0.ravel());g.loops.add(quads.size);g.loops.foreach_set('vertex_index',quads.ravel());g.polygons.add(len(quads));g.polygons.foreach_set('loop_start',np.arange(0,quads.size,4,dtype='i'))
    for m in ceramics:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.concatenate(slots).astype('i')[keep]);g.polygons.foreach_set('use_smooth',np.repeat(np.array(smooth,dtype=bool),n)[keep]);g.update(calc_edges=True);o=put(g);o['roll_count']=n
    return n
print('Glazed rolls',sum(skin(*dims,sg,end) for dims in [(37,14.5,22,4.35,24),(34,11.5,26.2,6.7,28.25)] for sg in [-1,1] for end in [False,True]),flush=True)
# Segment mouldings on the upper ridge and finial scroll cheeks.
for j in range(-67,68):
    x=j*.427;tube([(x,.402*cos(a),32.9+.402*sin(a)) for a in np.linspace(0,tau,25)],.012,6)
for sg in [-1,1]:
    for side in [-1,1]:
        for j in range(8):
            a=j*.124;path=[(sg*(28.25-.52+.95*t-.44*a),side*.377,33.32+a+.214*sin(pi*t)-.39*a*t) for t in np.linspace(0,1,16)];tube(path,.021,7)
        for k in range(4):tube([(sg*(28.25-.155-.145*k+.18*(1-t)*cos(8*t)),side*.39,33.38+.265*k+.188*(1-t)*sin(8*t)) for t in np.linspace(0,1,29)],.024,6)
finish('Ridge | moulded joints and volutes','Glazed roll',True)
col=group('38 | Reception room details')
runner=new('Wool | madder and cochineal','822e22',.82);bs=surf(runner,'65221b','9b352a',4.7,(.65,.94),.0013);bs.inputs['Sheen Weight'].default_value=.32;bs.inputs['Sheen Roughness'].default_value=.76
D.objects['03 | Reception hall | Cinnabar'].data.materials[0]=runner
for a in [-1,1]:
    for j in range(6):box(0,a*(1.45+.029*j),13.856,61.97,.01 if j!=3 else .022,.0015)
finish('Carpet | silk cord inlay','Silk embroidery')
for j in range(12):
    angle=tau*j/12
    for b0 in [-1,1]:
        path=[]
        for t in np.linspace(0,pi,15):
            R=.019+.077*sin(t);q=angle+b0*.21*cos(t);path.append((R*cos(q),R*sin(q),0))
        tube(path,.0021,5)
flower=mesh('Wool | border palmette','Silk embroidery')
for sign in [-1,1]:
    for j in range(145):put(flower,((j-72)*.425,1.303*sign,13.858),pi*(j%2)/12)
# Vase profiles and sculpted prunus branches on the end tables. Every stem meets the mouth.
celadon=new('Celadon | pale green ware','9eaf9e',.21);p=celadon.node_tree.nodes.get('Principled BSDF');p.inputs['Coat Weight'].default_value=.51;p.inputs['Coat Roughness'].default_value=.142
petal=new('Prunus | ivory petals','f6dfd3',.59);p=petal.node_tree.nodes.get('Principled BSDF');p.inputs['Subsurface Weight'].default_value=.046
for sign in [-1,1]:
    for y in [-2.47,2.47]:
        x=sign*29.59;box(x,y,14.72,.95,1.18,.089)
        for a in [-1,1]:
            for c in [-1,1]:box(x+a*.387,y+c*.49,14.244,.089,.089,.85)
            box(x+a*.394,y,14.586,.091,.99,.162);box(x,y+a*.489,14.586,.85,.08,.162)
        ease(finish('Console | mortised tea stand','Rosewood'),.009)
        turn(x,y,[(14.765,.149),(14.785,.15),(14.816,.137),(14.88,.178),(15.08,.21),(15.193,.164),(15.267,.087),(15.384,.067),(15.44,.094),(15.458,.098),(15.461,.081),(15.44,.067),(15.38,.054)],48)
        finish('Celadon | stem vase',celadon,True)
        buds=[]
        for j in range(7):
            a=tau*j/7+rng.uniform(-.39,.39);rad=rng.uniform(.28,.71);height=rng.uniform(.43,1.16)
            path=[V((x+rad*t**1.4*cos(a)+.032*t*sin(14*t),y+rad*t**1.32*sin(a)+.038*t*cos(t*11),15.39+t*height))for t in np.linspace(0,1,13)]
            tube(path,lambda t:.011-.009*t,7)
            for k in range(4,12,2):
                base=path[k];q=a+rng.choice([-1,1])*rng.uniform(.64,1.37);tip=base+V((.16*cos(q),.16*sin(q),rng.uniform(.02,.227)));tube([base,base.lerp(tip,.47)+V((.027,.01,0)),tip],lambda t:.005-.0039*t,6);buds.extend([tip,base.lerp(tip,.76)])
        finish('Branch | prunus wood','Rosewood',True)
        for bud in buds:
            for k in range(5):
                a=k*tau/5;bead(bud+V((.018*cos(a),.018*sin(a),.008*sin(2*a))),(.015,.014,.011),7)
        finish('Branch | prunus buds',petal,True)
# Chamfered serving trays, stationery, tea leaves and used porcelain lids give the repeated arrangements distinct silhouettes.
paper=new('Paper | soft ivory','d7c9ae',.84);jade=new('Tea | leaf tips','506033',.7)
for sg in [-1,1]:
    for j in [-3,-1,0,2,4]:
        x=j*7;y=sg*6.4;v=y-.206*sg
        box(x,v,14.578,.317,.236,.009);tray=ease(finish('Stationery | portfolio','Black lacquer'),.003)
        for k in range(rng.randint(2,6)):box(x+rng.uniform(-.005,.006),v+rng.uniform(-.004,.004),14.584+k*.0017,.299,.215,.0013)
        finish('Stationery | hand-set leaves',paper)
        tube([(x-.105,v+.01,14.602),(x+.096,v+.067,14.602)],.0062,12);finish('Writing pen','Black lacquer',True)
        tube([(x+.041,v+.0514,14.602),(x+.051,v+.054,14.602)],.0067,12);finish('Pen | gilt band','Gilt bronze',True)
for sg in [-1,1]:
    for j in [-4,-2,1,3]:
        x=j*7;y=sg*6.4
        turn(x,y,[(14.573,.067),(14.59,.081),(14.623,.125),(14.642,.13),(14.646,.124),(14.621,.093),(14.599,.038)],36);finish('Serving | tea dish',celadon,True)
        for q in range(47):
            X=x+rng.uniform(-.069,.069);Y=y+rng.uniform(-.045,.045);u=rng.uniform(0,tau);tube([(X+t*.021*cos(u),Y+t*.021*sin(u),14.636+.007*sin(pi*t)+.003*cos(q))for t in np.linspace(-.9,.9,5)],.0023,5)
        finish('Serving | loose tea',jade,True)
camera('Roof | upper pitch',(-13.8,-18.6,32.1),(-8.9,-8.1,27.45),66)
camera('Roof | oblique',(-42,-46,38.8),(-8,-.8,25.5),48)
camera('Hall | prunus',(25.72,1.27,15.53),(29.56,2.46,15.29),50)
camera('Hall | tea table',(-1.92,-4.58,15.37),(.03,-6.43,14.79),51)
s.camera=D.objects['Chang An | afternoon'];s.render.filepath='//Stills/';b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all();target=root/'Axis-Ceramic.blend';b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
fields=[o for o in D.collections['37 | Ceramic roof fields'].objects if 'roll_count' in o];assert len(fields)==8
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
print('REOPENED',len(D.images),len(s.objects),len(D.cameras),sum(len(m.polygons) for m in D.meshes if m.users),sum(o['roll_count'] for o in fields),flush=True)

