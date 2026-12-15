from pathlib import Path
from math import sin,cos,tau,pi,sqrt
import bpy as b
import bmesh
from mathutils import Vector as V

root=Path(__file__).resolve().parent
D=b.data
s=b.context.scene
assert Path(D.filepath).name=='Axis-Model-v11.blend'
out=root/'Study-v12'
out.mkdir(exist_ok=True)
def group(name):
    c=D.collections.new(name)
    s.collection.children.link(c)
    return c

def paint(name,color,rough):
    a=D.materials.new(name)
    a.use_nodes=True
    a.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(color))+(1,)
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=a.diffuse_color
    p.inputs['Roughness'].default_value=rough
    return a

stone=D.materials['Marble']
carved=D.materials['Carved limestone']
granite=D.materials['Granite']
ivory=paint('Ivory enamel','f7efe0',.37)
vermilion=paint('Red enamel','aa1913',.41)
edge=paint('Folded frame','c6bcaa',.35)
lettering=group('21 | Raised characters')
frames=group('22 | Enamel panels')
pillars=group('23 | Stone columns')
def box(col,name,mat,pos,size,bevel):
    verts=[(a*size[0]/2,c*size[1]/2,z*size[2]/2) for z in [-1,1] for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    g=D.meshes.new(name)
    g.from_pydata(verts,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    g.materials.append(mat);g.update()
    o=D.objects.new(name,g);col.objects.link(o);o.location=pos
    mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bevel;mod.segments=3
    o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o

font=D.fonts.load('C:/Windows/Fonts/simhei.ttf')
messages=['\u4e2d\u534e\u4eba\u6c11\u5171\u548c\u56fd\u4e07\u5c81','\u4e16\u754c\u4eba\u6c11\u5927\u56e2\u7ed3\u4e07\u5c81']
for k,txt in enumerate(messages):
    panel=D.objects[str(k)]
    panel.hide_render=True;panel.hide_viewport=True
    panel.name='Original reference '+str(k)
    x=-32 if k==0 else 32
    box(frames,'Enamel field',vermilion,(x,-19.044,9.5),(33.25,.112,3.7),.017)
    for sign in (-1,1):
        box(frames,'Top and bottom',edge,(x,-19.083,9.5+1.92*sign),(33.69,.167,.159),.019)
        box(frames,'Side frame',edge,(x+16.744*sign,-19.083,9.5),(.199,.167,3.743),.018)
        box(frames,'Frame lip',ivory,(x,-19.166,9.5+1.858*sign),(33.47,.027,.034),.006)
    for j,ch in enumerate(txt):
        cu=D.curves.new(ch,'FONT');cu.body=ch;cu.font=font;cu.size=3.4
        cu.extrude=.059;cu.bevel_depth=.012;cu.bevel_resolution=3;cu.resolution_u=9
        obj=D.objects.new(ch,cu);lettering.objects.link(obj)
        dg=b.context.evaluated_depsgraph_get()
        g=D.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg)
        assert len(g.vertices)>60, ch
        D.objects.remove(obj,do_unlink=True);D.curves.remove(cu)
        low=V(tuple(min(v.co[q] for v in g.vertices) for q in range(3)))
        high=V(tuple(max(v.co[q] for v in g.vertices) for q in range(3)))
        for v in g.vertices:
            a,c,h=v.co-(low+high)*.5
            v.co=(a*2.92/(high.x-low.x),-h,c*2.69/(high.y-low.y))
        g.update();g.materials.append(ivory)
        ob=D.objects.new(ch,g);lettering.objects.link(ob);ob.location=(x+(j-4)*3.62,-19.172,9.5)
assert len(lettering.objects)==18
if not font.users:D.fonts.remove(font)

# Remove only complete old column islands. Preserve deck, paving and bridge posts.
old=next(o for o in s.objects if o.name.startswith('04A |') and o.data.materials[0]==stone)
bm=bmesh.new();bm.from_mesh(old.data)
remove=[]
for seed in bm.verts:
    if seed.tag:continue
    seed.tag=True;todo=[seed];island=[]
    while todo:
        p=todo.pop();island.append(p)
        for e in p.link_edges:
            q=e.other_vert(p)
            if not q.tag:q.tag=True;todo.append(q)
    if all(abs(abs(p.co.x)-22)<2.05 and min(abs(p.co.y+26),abs(p.co.y+67))<1.56 for p in island):remove.extend(island)
per_column=6*24+82*6*12+8+6*24
for x in (-22,22):
    for y in (-26,-67):
        selected=sum(abs(p.co.x-x)<2.05 and abs(p.co.y-y)<1.56 for p in remove)
        assert selected==per_column,(x,y,selected)
assert len(remove)==4*per_column
print('Replaced column vertices',len(remove),flush=True)
bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(old.data);bm.free();old.data.update()

verts=[];faces=[]
def rings(rows):
    n=len(rows[0]);start=len(verts)
    for k,row in enumerate(rows):
        verts.extend(row)
        if k:
            for j in range(n):
                u=start+(k-1)*n+j;v=start+(k-1)*n+(j+1)%n
                faces.append((u,v,v+n,u+n))
    faces.extend([tuple(reversed(range(start,start+n))),tuple(range(len(verts)-n,len(verts)))])
def lathe(profile,n=64):
    rings([[(r*cos(tau*k/n),r*sin(tau*k/n),z) for k in range(n)] for z,r in profile])
def bead(p,scale,n=12):
    x,y,z=p;rx,ry,rz=scale
    rings([[(x+rx*sin(a)*cos(tau*i/n),y+ry*sin(a)*sin(tau*i/n),z-rz*cos(a)) for i in range(n)] for a in [.018+(pi-.036)*j/10 for j in range(11)]])
def tube(path,rad,n=10):
    pts=[V(p) for p in path];rows=[];last=None
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        u=t.orthogonal().normalized() if last is None else (last-last.dot(t)*t).normalized()
        last=u;v=t.cross(u);r=rad(i/(len(pts)-1)) if callable(rad) else rad
        rows.append([p+r*(cos(tau*j/n)*u+sin(tau*j/n)*v) for j in range(n)])
    rings(rows)
def mesh(label,mat,smooth=True):
    g=D.meshes.new(label);g.from_pydata(verts,[],faces);g.update();g.materials.append(mat)
    if smooth:
        g.set_sharp_from_angle(angle=.92)
        for f in g.polygons:f.use_smooth=True
    verts.clear();faces.clear()
    return g

lathe([(0,1.54),(.19,1.54),(.26,1.44),(.33,1.43),(.41,1.3),(.52,1.24),(.64,1.12),(.88,1.1),(.95,1.2),(1.07,1.23),(1.2,1.01),(1.29,.85)],8)
foot=mesh('Octagonal foundation',granite,False)
lathe([(1.26,.86),(1.35,.86),(1.4,.74),(1.51,.679),(1.56,.69),(1.62,.626),(1.72,.598),(7.96,.496),(8.05,.6),(8.11,.612),(8.18,.76),(8.32,.92),(8.39,.93),(8.44,.839),(8.52,.898),(8.6,.845),(8.68,.78),(8.76,.77)],48)
for z,r in [(1.39,.745),(1.59,.68),(8.04,.605),(8.41,.902),(8.62,.832)]:
    tube([(r*cos(j*tau/72),r*sin(j*tau/72),z) for j in range(73)],.026,8)
shaft=mesh('Tapered shaft and capital',stone)
def wrap(t,dr=0,da=0,dz=0):
    angle=3.52*tau*t+da;z=1.72+6.13*t+dz;r=.599-.102*t+dr
    return V((r*cos(angle),r*sin(angle),z))
tube([wrap(i/480,.012) for i in range(481)],lambda t:.046+.097*sin(pi*t*.81),18)
for j in range(104):
    t=.045+.898*j/104
    for sign in [-1,1]:
        path=[]
        for i in range(11):
            q=i/10;path.append(wrap(t+.004*sin(pi*q),.063+.093*sin(pi*t*.81)-.044*q*q,sign*.074*q,sign*.103*q))
        tube(path,.011,6)
    if j%3==0:tube([wrap(t,.132),wrap(t-.004,.185),wrap(t-.008,.195)],lambda q:.027*(1-.93*q),7)
for k in range(7):
    for j in range(6):
        a=j*tau/6+.22*(k%2);z=2.07+k*.857
        if abs(sin((a-(z-1.72)/6.13*3.52*tau)/2))<.51:continue
        def point(u,v):
            R=.61-.102*(z-1.72)/6.13
            return (R*cos(a+u),R*sin(a+u),z+v)
        for sign in [-1,1]:
            tube([point(sign*(.172+.29*(1-q)*cos(2.55*pi*q)),.142*(1-q)*sin(2.55*pi*q)) for q in [i/32 for i in range(33)]],lambda t:.027-.01*t,8)
        tube([point(.56*(i/22-.5),-.165+.034*sin(i*pi/11)) for i in range(23)],.019,8)
scroll=mesh('Carved spiral and cloud relief',carved)

for sign in [-1,1]:
    outline=[(.36,7.27),(.82,7.2),(1.14,7.25),(1.31,7.42),(1.67,7.41),(1.91,7.48),(2.08,7.68),(2.08,7.89),(1.94,8.05),(1.71,8.07),(1.49,7.98),(1.29,7.97),(1.13,8.07),(.84,8.1),(.4,8.04)]
    rings([[(sign*x,sign*y,z) for x,z in outline] for y in [.15,-.15]])
    for face in [-1,1]:
        tube([(sign*x,face*.144,z) for x,z in outline+[outline[0]]],.034,10)
        for u,z,r in [(1.03,7.65,.286),(1.73,7.75,.215)]:
            tube([(sign*(u+r*(1-q)*cos(tau*1.54*q)),face*.168,z+r*(1-q)*sin(tau*1.54*q)) for q in [i/54 for i in range(55)]],lambda t:.046-.026*t)
wing=mesh('Cloud tablet',stone)
for j in range(24):
    a=j*tau/24
    tube([(.686*cos(a),.686*sin(a),8.19),(.895*cos(a),.895*sin(a),8.31),(.913*cos(a),.913*sin(a),8.397)],lambda q:.018+.081*sin(pi*q),9)
bead((0,.09,9.06),(.327,.45,.41),24)
bead((0,-.206,9.48),(.298,.322,.273),24)
bead((0,-.447,9.41),(.221,.143,.122),18)
for sign in [-1,1]:
    bead((sign*.245,-.23,9.66),(.102,.089,.134))
    bead((sign*.13,-.471,9.545),(.049,.035,.044))
    bead((sign*.27,.204,8.965),(.179,.283,.22))
    tube([(sign*.188,-.19,9.33),(sign*.22,-.271,8.98),(sign*.225,-.281,8.82)],lambda q:.116-.035*q)
    bead((sign*.225,-.337,8.812),(.128,.177,.075))
    for j in range(8):
        a=j*pi/7;bead((sign*.262*sin(a),-.11+.256*cos(a),9.36+.194*cos(a)),(.094,.116,.12))
tube([(0,.343,8.88),(.16,.59,9.05),(.16,.563,9.31),(0,.412,9.38),(0,.364,9.25)],lambda q:.081-.03*q)
cap=mesh('Lotus crown and guardian',carved)
for x in [-22,22]:
    for y in [-26,-67]:
        for piece in [foot,shaft,scroll,wing,cap]:
            o=D.objects.new(piece.name,piece);pillars.objects.link(o);o.location=(x,y,.03)
            if y==-26:o.rotation_euler.z=pi
        for side in [-1,1]:
            for j in range(3):
                h=.16+j*.167
                box(pillars,'Plinth tread',stone,(x,y+side*(1.97-.22*j),h/2),(3.41,.48,h),.017)
def camera(name,p,aim,lens):
    c=D.cameras.new(name);c.lens=lens;c.clip_end=10000
    o=D.objects.new(name,c);s.collection.objects.link(o);o.location=p
    o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler()
camera('Huabiao',(27,-79,6.8),(22,-67,6.46),43)
camera('Lettering',(-10,-33,8.45),(-25,-19,9.5),45)
s.camera=D.objects['Gallery'];s.render.filepath='//Study-v12/';s.cycles.samples=64
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
target=root/'Axis-Model-v12.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target))
s=b.context.scene
files=[i for i in b.data.images if i.source=='FILE']
assert len(files)==15 and all(i.packed_file and min(i.size)>0 for i in files)
assert len(b.data.cameras)==24 and not b.data.actions and s.render.engine=='CYCLES'
assert len(b.data.collections['21 | Raised characters'].objects)==18
print('Reopened and checked',target,len(files),len(b.data.cameras),flush=True)
s.cycles.samples=24;s.render.use_persistent_data=True
for name in ['Huabiao','Lettering','North vista','Bridge','Gallery','Hall','Square','Eaves','Carving']:
    s.camera=b.data.objects[name];s.view_settings.exposure=-.57 if name=='Hall' else -1.55
    s.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
