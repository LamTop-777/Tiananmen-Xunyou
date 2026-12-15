from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-North.blend'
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
col=D.collections['39 | Duanmen - north gate']
original=D.objects['01 | Gate | Marble'];reused=next(o for o in col.objects if o.data==original.data)
count=len(original.data.vertices);reused.data=original.data.copy();reused.data.name='Duanmen parapet and cut stone'
cut(reused,lambda x,y,z:abs(z-9.5)<2.05 and abs(y+18.75)<.25 and abs(abs(x)-32)<16.86)
assert count-len(reused.data.vertices)==16 and len(original.data.vertices)==count
assert len(D.collections['21 | Raised characters'].objects)==18
col=group('42 | Courtyard | fired brick and tree surrounds')
for o in list(D.collections['41 | Gardens and low courtyard context'].objects):
    if o.instance_type=='COLLECTION' and (o.location.y>149 or o.location.y<29) and abs(o.location.x)<47:
        if abs(o.location.x)<26:D.objects.remove(o,do_unlink=True)
        else:o.scale*=.84
for i in range(4):
    shade=['595752','6f6d64','63635d','716c65'][i];m=new('Court fired brick '+str(i),shade,.79);surf(m,'524f4c',shade,1.33,(.51,.83),.0028,('rock_01',1.34))
# Individual bricks in a reusable stretcher bond with a clipped end at the kerb.
for j in range(16):
    for i in range(8):
        x=(i+.5)*.79;y=(j+.5)*.395
        box(x,y,.003,.783,.389,.018)
g=mesh('Court | jointed paving',M['Court fired brick 0'],False)
for k in [1,2,3]:g.materials.append(M['Court fired brick '+str(k)])
idx=np.repeat(np.random.default_rng(42).integers(0,4,128,dtype='i'),6);g.polygons.foreach_set('material_index',idx)
for sign in [-1,1]:
    for j in range(22):
        for i in range(7):put(g,(sign*(5.318+6.32*i),18.5+j*138.5/22,0),0,(sign,138.5/22/6.32,1))
for o in D.collections['41 | Gardens and low courtyard context'].objects:
    if o.instance_type!='COLLECTION':continue
    x,y,z=o.location
    if 22<abs(x)<42 and 24<y<154:
        for q in [-1,1]:box(x+q*1.014,y,.109,.115,2.136,.202);box(x,y+q*1.014,.109,1.918,.115,.202)
ease(finish('Court | planter coping','Paving.003'),.012)
# The gate stone and the display lettering are checked once more after reloading.
s.render.filepath='//Stills/';b.context.preferences.filepaths.save_version=0;target=root/'Axis-Courts.blend';b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert len(D.objects['01 | Gate | Marble'].data.vertices)==count and len(D.objects['Duanmen | Marble'].data.vertices)==count-16
assert len(D.collections['21 | Raised characters'].objects)==18 and not D.actions
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
print('VERIFIED',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
