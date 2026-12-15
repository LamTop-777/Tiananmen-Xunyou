from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-Craft.blend'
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
col=group('36 | Silk fringes and woven knots')
for key in ['Silk','Silk embroidery']:
    o=D.objects['02 | Double eaves | '+key];cut(o,lambda x,y,z:z<17.83)
# Matched to the lower bell lip. Thread arcs respond to a common lateral breeze.
thread=[]
for j,c in enumerate(['901c12','c13822','b72515','e05f2c','a51d10','c99745']):
    m=new('Silk fibre '+str(j),c,.66);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Sheen Weight'].default_value=.34;p.inputs['Specular IOR Level'].default_value=.21;thread.append(m)
for j,x in enumerate([-28,-21,-14,-7,7,14,21,28]):
    idx=[];wind=.037+.052*sin(j*1.69)
    for k in range(355):
        a=k*2.3999632;u=sqrt((k+.5)/355);r=.093*u;length=rng.uniform(.651,.721)+.027*cos(a*5+j)+rng.uniform(-.024,.024);curl=rng.uniform(-.041,.038);slack=rng.uniform(.3,1.2);phi=rng.uniform(0,tau)
        def path(t):
            d=r*(1+.54*t**.75)+t*curl;A=a+.093*sin(t*4+phi)+.04*t
            return (x+d*cos(A)+t**1.7*wind+.009*t*sin(11*t+phi),-12.24+d*sin(A)+slack*.017*t*t,17.829-length*t)
        tube([path(t) for t in np.linspace(0,1,10)],lambda t:.0057*(1-.39*t),5);idx.extend([rng.choices(range(6),weights=[16,19,26,9,25,5])[0]]*(len(faces)-len(idx)))
    g=mesh('Tassel | spun silk '+str(j+1),thread[0]);
    for m in thread[1:]:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.array(idx,dtype=np.int32));put(g)
    for ring in range(6):
        q=.115+.015*sin(ring*pi/5);tube([(x+q*cos(a),-12.24+q*sin(a),17.787+.009*ring) for a in np.linspace(0,tau,49)],.006,7)
    for strand in range(14):
        tube([(x+.128*cos(t+strand*tau/14),-12.24+.128*sin(t+strand*tau/14),17.766+.021*sin(7*t)) for t in np.linspace(0,tau/7,19)],.0055,6)
    finish('Knotted gold braid','Silk embroidery',True)
# Mix a diffuse skylight contribution into the spherical illumination, so the portico is legible in shade.
t=s.world.node_tree;ln=t.links.new;sky=t.nodes['Environment Texture'];bg=t.nodes['Background'];sc=node(t,'MixRGB',-94,315);sc.blend_type='ADD';sc.inputs[0].default_value=.37;sc.inputs[2].default_value=(.303,.347,.41,1);ln(sky.outputs[0],sc.inputs[1]);ln(sc.outputs[0],bg.inputs[0]);bg.location=(157,132);bg.inputs[1].default_value=.52;t.nodes['World Output'].location=(455,140)
s.view_settings.look='None';s.view_settings.exposure=.48
# Unify the visible sky with the sunlight. Only existing interior fixtures are changed.
for l in D.lights:
    if l.type=='POINT':l.energy*=.86;l.color=(1,.706,.462)
next(n for n in M['Dry winter air'].node_tree.nodes if n.type=='VOLUME_SCATTER').inputs['Density'].default_value=.00025
# Lantern rim braids and silk stitches in the fabric at each seam.
for j,x in enumerate([-28,-21,-14,-7,7,14,21,28]):
    for side in [-1,1]:
        for k in range(2):
            z=.718+k*.011;r=1.03*(1-(z/.81)**2)**.39
            tube([(x+r*(1+.01*cos(32*a))*cos(a),-12.24+r*(1+.01*cos(32*a))*sin(a),18.89+side*z)for a in np.linspace(0,tau,193)],.005,5)
finish('Gold | rim braid','Silk embroidery',True)
# Distinguish the individual carved groups by posture and cloth folds without flattening their side profiles.
for ob in D.collections['33 | Marble narratives'].objects:
    if 'figure_count' not in ob:continue
    g=ob.data;co=np.empty(len(g.vertices)*3,dtype='f');g.vertices.foreach_get('co',co);co=co.reshape(-1,3);x,y,z=co.T;limit=max(x);amp=np.clip((limit-abs(x)-.072)*5,0,1)*np.clip((-y-.06)*13,0,1)*np.clip((z-.162)*2.1,0,1)*np.clip((1.93-z)*4.5,0,1)
    phase=rng.uniform(0,6);x+=amp*(.033*np.sin(6*x+z*4+phase)+.013*np.cos(8*z-x*9));z+=amp*(.077*np.sin(x*8.3+phase)+.019*np.cos(x*11.9-z*7.1));y-=amp*(.0032*np.sin(x*47+np.sin(z*26))+.0017*np.cos(121*z+np.sin(x*21)));g.vertices.foreach_set('co',co.ravel());g.update()
# Preserve the original unedited scene, plus the material sources for the user.
s.camera=D.objects['Chang An | afternoon'];s.render.filepath='//Stills/';s.cycles.samples=160;s.cycles.adaptive_threshold=.009
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all();target=root/'Axis-Silk.blend';b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len([o for o in D.collections['36 | Silk fringes and woven knots'].objects if o.name.startswith('Tassel')])==8
print('REOPENED',len(D.images),len(s.objects),sum(len(g.polygons) for g in D.meshes if g.users),flush=True)

