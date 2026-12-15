from pathlib import Path
import bpy as b, bmesh, math, random
from mathutils import Vector
from math import sin,cos,pi,tau,sqrt

root=Path(__file__).resolve().parent
D=b.data
s=b.context.scene
assert Path(D.filepath).name=='Axis-Model-v5.blend'
out=root/'Study-v6'
out.mkdir(exist_ok=True)
random.seed(128)
def part(prefix,mat):
    return next(o for o in s.objects if o.type=='MESH' and o.name.startswith(prefix) and o.data.materials[0].name==mat)

# Each old spindle is an independent lathed island, not a separate object.
bal=part('04A |','Marble')
bm=bmesh.new();bm.from_mesh(bal.data)
removed=[];centres=[]
for v in bm.verts:
    if v.tag:continue
    stack=[v];v.tag=True;group=[]
    while stack:
        p=stack.pop();group.append(p)
        for e in p.link_edges:
            q=e.other_vert(p)
            if not q.tag:q.tag=True;stack.append(q)
    if len(group)!=48:continue
    x,y,z=sum((p.co for p in group),Vector())/len(group)
    if not -61<y<-33 or abs((y+61)%2-1)>.8:continue
    if min(abs(abs(x)-q) for q in (4.5,12,18,26,32,50,56))>.002:continue
    if abs(max(p.co.z for p in group)-min(p.co.z for p in group)-.56)>.001:continue
    removed.extend(group);centres.append((x,y))
print('Spindles replaced:',len(centres),flush=True)
assert len(centres)==980
bmesh.ops.delete(bm,geom=removed,context='VERTS');bm.to_mesh(bal.data);bm.free();bal.data.update()
for material,zmax in [('Granite',1.25),('Marble',1.351)]:
    g=part('01 |',material).data
    for v in g.vertices:
        x,y,z=v.co
        if z>zmax or abs(y)<18.65:continue
        for mid,r in [(-29,2.42),(-14,2.42),(0,3.15),(14,2.42),(29,2.42)]:
            if abs(abs(x-mid)-r)<.001:v.co.x+=math.copysign(.026,x-mid)
    g.update()

def material(name,hexcode,rough):
    m=D.materials.new(name);m.use_nodes=True
    c=tuple((v/255)**2.2 for v in bytes.fromhex(hexcode))+(1,);m.diffuse_color=c
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough
    return m
joint=material('Recessed lime joints','756859',.89)
stone=D.materials['Marble'];metal=D.materials['Patinated bronze'];gold=D.materials['Gilt bronze'];wood=D.materials['Rosewood']
brick=[]
for i,c in enumerate(('763a2e','824337','7e3d30','71382c')):brick.append(material('Vault masonry %d'%i,c,.83))
V=[];F=[];M=[];mats=[]
def band(m,rings,cap=True):
    if m not in mats:mats.append(m)
    start=len(V);n=len(rings[0]);count=len(F)
    for i,row in enumerate(rings):
        V.extend(row)
        if i:
            for j in range(n):
                u=start+(i-1)*n+j;v=start+(i-1)*n+(j+1)%n
                F.append((u,v,v+n,u+n))
    if cap:F.extend([tuple(reversed(range(start,start+n))),tuple(range(len(V)-n,len(V)))])
    M.extend([mats.index(m)]*(len(F)-count))
def block(m,x,y,z,w,d,h):
    band(m,[[(x+i*w/2,y+j*d/2,Z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for Z in (z-h/2,z+h/2)])
def lathe(m,x,y,points,n=24):
    band(m,[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)] for z,r in points])
def make(label,width):
    col=D.collections.new(label);s.collection.children.link(col)
    g=D.meshes.new(label);g.from_pydata(V,[],F)
    for m in mats:g.materials.append(m)
    g.polygons.foreach_set('material_index',M);g.update()
    o=D.objects.new(label,g);col.objects.link(o)
    if width:
        mod=o.modifiers.new('Rounded arrises','BEVEL');mod.width=width;mod.segments=2;mod.angle_limit=.54;mod.harden_normals=True
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    V.clear();F.clear();M.clear();mats.clear()
    return o
for x,y in centres:
    h=.071+.68*sin(pi*(y+61)/28)**2
    lathe(stone,x,y,[(h+.229,.064),(h+.247,.074),(h+.261,.062),(h+.275,.06)],16)
    lathe(stone,x,y,[(h+.633,.06),(h+.646,.074),(h+.665,.074),(h+.68,.042),(h+.711,.042),(h+.728,.065),(h+.76,.065)],16)
make('08 | Split balusters',.002)
for centre in [-53,-29,-15,0,15,29,53]:
    for sign in [-1,1]:
        x=centre+(4.5 if centre==0 else 3)*sign
        for j in range(14):
            y=-60+2*j;h=.071+.68*sin(pi*(y+61)/28)**2
            for u in [-.59,0,.59]:
                Y=y+u;Z=.071+.68*sin(pi*(Y+61)/28)**2+.451
                for face in (-1,1):
                    band(stone,[[(x+face*d,Y+r*cos(tau*i/24),Z+r*sin(tau*i/24)) for i in range(24)] for d,r in [(.056,.045),(.089,.042),(.098,.033),(.103,.016)]])
make('09 | Lotus hearts',.0015)

for x,r,h in [(-29,2.42,3.4),(-14,2.42,3.4),(0,3.15,4.2),(14,2.42,3.4),(29,2.42,3.4)]:
    # Continuous return reveals cover the original coincident wall faces.
    for side in (-1,1):
        block(joint,x+side*(r-.02),0,h*.5,.056,37,h)
        for k in range(11):
            a=-18.498;step=h/11
            while a<18.49:
                c=min(18.497,a+(.56 if k%2 and a<-18.49 else 1.12))
                if c-a>.014:block(random.choice(brick),x+side*(r-.055),(a+c)/2,(k+.5)*step,.034,c-a-.01,step-.01)
                a=c
    for j in range(35):
        a=j*pi/35+.001;c=(j+1)*pi/35-.001
        for k in range(31):
            start=-18.5+k*37/31
            band(random.choice(brick),[[(x+rad*cos(t),yy,h+rad*sin(t)) for rad,t in [(r-.071,a),(r-.071,c),(r+.018,c),(r+.018,a)]] for yy in [start+.005,start+37/31-.005]])
    make('10 | Vault %d'%x,.003)
    for side in [-1,1]:
        for face in [-1,1]:
            y=6+face*.159
            block(wood,x+side*.058,y,(h+r)/2,.106,.058,h+r-.014)
            for k in range(4):
                z=.46+k*1.14
                block(metal,x+side*(r-.59),y,z,1.04,.068,.147)
                for j in range(4):
                    lathe(gold,x+side*(r-.19-j*.22),y+face*.034,[(z-.03,.032),(z+.03,.031)],12)
            X=x+side*.324
            band(metal,[[(X+.222*cos(tau*j/48),yy,1.68+.222*sin(tau*j/48)) for j in range(48)] for yy in [y,y+.061*face]])
            band(gold,[[(X+(.153+.024*cos(tau*j/12))*cos(tau*i/56),y+face*(.121+.024*sin(tau*j/12)),1.55+(.153+.024*cos(tau*j/12))*sin(tau*i/56)) for j in range(12)] for i in range(57)],False)
            block(metal,X,y+face*.09,1.7,.083,.12,.071)
    make('11 | Door hardware %d'%x,.005)
cam=D.cameras.new('Portal');o=D.objects.new('Portal',cam);s.collection.objects.link(o)
o.location=(-1.93,-1.6,1.65);o.rotation_euler=(Vector((0,6,2.87))-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=30
s.render.filepath='//Study-v6/';s.cycles.samples=48
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Model-v6.blend'),compress=True)
s.cycles.samples=18
for name in ['Carving','Masonry','Portal','Bridge','Gate','Gallery','Hall','Eaves','Square']:
    s.camera=D.objects[name];s.view_settings.exposure={'Portal':1.9,'Hall':-.63}.get(name,-1.72)
    s.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
