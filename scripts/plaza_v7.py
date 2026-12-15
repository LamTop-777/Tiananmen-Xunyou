from pathlib import Path
from math import pi, tau, sin, cos, atan2
from mathutils import Vector
import bpy as b, bmesh, random

root=Path(__file__).resolve().parent
out=root/'Study-v7'
out.mkdir(exist_ok=True)
D=b.data
s=b.context.scene
assert Path(D.filepath).name=='Axis-Model-v6.blend'
random.seed(131)
stone,white,bronze,grass,gold,red=[D.materials[k] for k in ['Granite','Marble','Patinated bronze','Lawn','Gilt bronze','Silk']]

# The original generator batched different landmarks into the same material meshes.
old=D.collections['04D | Paving and monuments']
for obj in list(old.objects):
    if obj.type!='MESH' or obj.data.materials[0].name.startswith('Paving'):continue
    g=obj.data
    bm=bmesh.new();bm.from_mesh(g)
    drop=[v for v in bm.verts if (abs(v.co.x)<28 and abs(v.co.y+465)<30 and v.co.z>-.02) or (abs(v.co.x)<19 and abs(v.co.y+174)<12 and v.co.z>-.05)]
    bmesh.ops.delete(bm,geom=drop,context='VERTS')
    bm.to_mesh(g);bm.free();g.update()
    if not len(g.polygons):b.data.objects.remove(obj,do_unlink=True)

def collection(name):
    c=D.collections.new(name);s.collection.children.link(c);return c
mon=collection('12 | Monument and terraces')
flag=collection('13 | Flag plaza')
garden=collection('14 | Planting')
batch={}
def solid(mat,rings):
    verts,faces=batch.setdefault(mat,([],[]))
    n=len(rings[0]);start=len(verts)
    for k,ring in enumerate(rings):
        verts.extend(ring)
        if k:
            for j in range(n):
                p=start+(k-1)*n+j;q=start+(k-1)*n+(j+1)%n
                faces.append((p,q,q+n,p+n))
    faces.extend((tuple(reversed(range(start,start+n))),tuple(range(len(verts)-n,len(verts)))))
def box(mat,x,y,z,w,d,h):
    solid(mat,[[(x+i*w/2,y+j*d/2,H) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for H in [z,z+h]])
def post(mat,x,y,profile,n=20):
    solid(mat,[[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z) for j in range(n)] for z,r in profile])
def profile(mat,steps):
    solid(mat,[[(i*w/2,-465+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,w,d in steps])
def flush(col,name,bevel=.014):
    for mat,(v,f) in batch.items():
        g=D.meshes.new(name);g.from_pydata(v,[],f);g.materials.append(mat);g.update()
        o=D.objects.new(name+' | '+mat.name,g);col.objects.link(o)
        if bevel:
            mod=o.modifiers.new('Stone arrises','BEVEL');mod.width=bevel;mod.segments=2;mod.angle_limit=.62;mod.harden_normals=True
            o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    batch.clear()
def balustrade(a,c,z,scale=1):
    x,y=a;dx,dy=c[0]-x,c[1]-y;count=max(1,round((abs(dx)+abs(dy))/(1.8*scale)))
    for k in range(count+1):
        X=x+k*dx/count;Y=y+k*dy/count
        box(white,X,Y,z,.235*scale,.235*scale,scale*.93)
        post(white,X,Y,[(z+h*scale,r*scale) for h,r in [(.9,.154),(.98,.16),(1.02,.101),(1.1,.146),(1.18,.1),(1.25,.025)]],12)
        if k==count:continue
        for h,w,d in [(.055,.185,.2),(.268,.39,.124),(.655,.085,.18),(.82,.105,.146)]:
            box(white,X+dx/2/count,Y+dy/2/count,z+h*scale,abs(dx)/count+d*scale,abs(dy)/count+d*scale,w*scale)
        for j in [1,2,3]:post(white,X+j*dx/(4*count),Y+j*dy/(4*count),[(z+.68*scale,.035*scale),(z+.83*scale,.041*scale)],8)
for level,(w,d,base,n,opening) in enumerate([(46,43,0,9,5.8),(30,27,1.53,9,4.8)]):
    for k in range(n):
        a=w-.62*k;c=d-.62*k
        box(stone,0,-465,base+k*.17,a,c,.17)
        if not level:
            for side in [-1,1]:
                box(stone,0,-465+side*(c/2+1.02),base+k*.17,17-.28*k,2.06,.17)
                box(stone,side*(a/2+1.02),-465,base+k*.17,2.06,17-.28*k,.17)
    A=a/2-.35;B=c/2-.35;Z=base+n*.17
    for side in [-1,1]:
        for sign in [-1,1]:
            balustrade((sign*opening,-465+side*B),(sign*A,-465+side*B),Z)
            balustrade((side*A,-465+sign*opening),(side*A,-465+sign*(B-.16)),Z)
    flush(mon,'Terrace %d'%(level+1))
profile(stone,[(3.06,19.3,15),(3.42,19.3,15),(3.49,18.93,14.63),(3.7,18.8,14.5),(4.08,17.5,13.2),(4.34,17.5,13.2),(4.5,17.1,12.8),(6.55,17.1,12.8),(6.76,17.54,13.24),(7.11,18.7,14.4),(7.29,18.7,14.4),(7.33,18.12,13.82),(7.5,18.12,13.82)])
for sign in [-1,1]:
    for i in [-1,0,1]:
        box(white,5.55*i,-465+sign*6.45,4.53,5.3,.15,1.96)
        for j in [-1,1]:box(stone,5.55*i+j*2.61,-465+sign*6.55,4.49,.1,.18,2.05)
    box(white,sign*8.61,-465,4.53,.16,12.31,1.96)
profile(white,[(7.5,12.7,9.6),(7.74,12.7,9.6),(8.07,11.8,8.7),(8.24,11.8,8.7),(8.4,11.15,8.05),(10.17,11.15,8.05),(10.36,11.65,8.55),(10.74,12.51,9.41),(11.03,12.51,9.41)])
for sign in [-1,1]:
    for x in [-3.35,0,3.35]:
        r=.69 if x==0 else .57
        for j in range(32):
            a=tau*j/32;X=x+r*cos(a);Z=9.26+r*sin(a)
            solid(white,[[(X+.17*cos(t)*cos(a)-.082*sin(t)*sin(a),-465+sign*(4.02+depth),Z+.17*cos(t)*sin(a)+.082*sin(t)*cos(a)) for t in [tau*i/10 for i in range(10)]] for depth in [.0,.155]])
flush(mon,'Carved plinths')
profile(stone,[(11.03,8.45,5.58),(11.41,8.45,5.58),(11.63,8.03,5.16),(12.2,7.89,5.02),(33.79,6.97,4.58),(34.1,7.35,4.96),(34.46,7.35,4.96),(34.72,7.95,5.56),(35.14,8.1,5.71),(35.32,8.61,6.22),(35.68,8.61,6.22),(35.85,8.23,5.84),(36.21,8.23,5.84),(36.45,8.89,6.5),(36.77,8.89,6.5),(37.77,4.27,1.87),(37.94,4.22,1.82)])
for sign in [-1,1]:
    for u in [-1,1]:
        box(white,u*2.69,-465+sign*2.51,12.48,.18,.29,20.89)
    for h in [12.5,33.24]:box(white,0,-465+sign*2.51,h,5.55,.3,.115)
    box(stone,0,-465+sign*2.51,12.6,5.24,.19,20.63)
    for j in range(26):box(white,-3.82+j*.306,-465+sign*2.86,34.85,.136,.16,.31)
flush(mon,'Stele')
text=D.objects['2']
for v in text.data.vertices:
    v.co=(-v.co.x*.97,-462.38,23+(v.co.z-22)*14.7/22)
text.data.update();text.name='North inscription'
for c in list(text.users_collection):c.objects.unlink(text)
mon.objects.link(text)
assert text.data.polygons[0].normal.y>.99

def colour(name,hexcode,rough,metal=0):
    a=D.materials.new(name);a.use_nodes=True
    c=tuple((i/255)**2.2 for i in bytes.fromhex(hexcode))+(1,);a.diffuse_color=c
    p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return a
ochre=colour('Russet granite','8a4838',.46)
pole=colour('Brushed steel','b9b7ae',.27,.68)
yellow=colour('Woven yellow','ffdb24',.67)
for j in range(3):box(white,0,-174,.07+j*.15,6.4-.2*j,6.4-.2*j,.15)
box(ochre,0,-174,.01,10.9,10.9,.06)
for sign in [-1,1]:
    balustrade((-2.9,-174+sign*2.9),(2.9,-174+sign*2.9),.52,.64)
    for a in (-1,1):balustrade((2.9*sign,-174+a*1.02),(2.9*sign,-174+a*2.75),.52,.64)
    box(grass,0,-174+sign*7.95,.014,20.9,5,.087)
    for side in [-1,1]:box(grass,sign*7.95,-174+side*3.31,.014,5,4.28,.087)
    box(ochre,sign*7.95,-174,.01,5.01,2.34,.06)
    box(stone,0,-174+sign*10.48,.01,21.14,.17,.123)
    for side in (-1,1):box(stone,sign*10.48,-174+side*5.85,.01,.17,9.34,.123)
post(pole,0,-174,[(.52,.46),(.74,.46),(.81,.32),(1.18,.27),(1.3,.195),(30.52,.088)],64)
post(gold,0,-174,[(30.52,.089),(30.62,.164),(30.76,.127),(30.8,.035)],32)
flush(flag,'Flag terrace',.005)

# Place embroidery on the same parametric fabric surface on both sides.
def fabric(u,v,offset=0):
    return (.104+u*.207,-174+offset+(.037+.009*u)*sin(.55*u+.085*v)+.0041*u*sin(.37*u-.23*v),30.31-v*.207-.014*u+.007*u*sin(.36*u+.17*v))
vs=[fabric(i/4,j/4) for j in range(81) for i in range(121)]
fs=[(k,k+121,k+122,k+1) for j in range(80) for k in range(j*121,j*121+120)]
g=D.meshes.new('Woven field');g.from_pydata(vs,[],fs);g.materials.append(red);g.materials.append(yellow)
for p in g.polygons:p.use_smooth=True
o=D.objects.new('Flag cloth',g);flag.objects.link(o)
stars=[];faces=[]
for x,y,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
    angle=-pi/2 if r==3 else atan2(5-y,5-x)
    outline=[(x+r*(.381966 if i%2 else 1)*cos(angle+i*pi/5),y+r*(.381966 if i%2 else 1)*sin(angle+i*pi/5)) for i in range(10)]
    for off in (-.005,.005):
        for i in range(10):
            A,B=outline[i],outline[(i+1)%10];n=12
            def position(j,k):return fabric(x+(A[0]-x)*j/n+(B[0]-x)*k/n,y+(A[1]-y)*j/n+(B[1]-y)*k/n,off)
            for j in range(n):
                for k in range(n-j):
                    a=len(stars);stars.extend([position(j,k),position(j+1,k),position(j,k+1)]);faces.append((a,a+1,a+2))
                    if j+k<n-1:stars.append(position(j+1,k+1));faces.append((a+1,a+3,a+2))
g=D.meshes.new('Embroidery');g.from_pydata(stars,[],faces);g.materials.append(yellow);flag.objects.link(D.objects.new('Five stars',g))

greens=[colour('Boxwood %d'%j,c,.86) for j,c in enumerate(['354629','435b34','526a38','61783d'])]
for side in [-1,1]:
    for j in range(5):
        x=140*side;y=-235-j*119
        for a in [-1,1]:
            for k in range(94):
                X=x+37.6*a;Y=y-46.5+k
                post(random.choice(greens),X,Y,[(.48,.8),(.7,.72),(random.uniform(.75,1.04),.44)],8)
            for k in range(74):
                X=x-36.5+k;Y=y+47.6*a
                post(random.choice(greens),X,Y,[(.48,.8),(.71,.72),(random.uniform(.78,1.04),.44)],8)
        for k in range(16):
            u=tau*k/16
            post(greens[1],x+32*cos(u),y+42*sin(u),[(.067,1.53),(.38,1.3),(.59,.85)],14)
flush(garden,'Clipped borders',0)

def camera(name,point,target,lens):
    data=D.cameras.new(name);data.lens=lens;data.clip_end=3500
    o=D.objects.new(name,data);s.collection.objects.link(o);o.location=point
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
camera('Monument N',(15,-370,12),(0,-465,17.6),44)
camera('Standard',(11,-211,28),(3,-174,28),116)
camera('Flag base',(20,-206,14),(0,-174,.65),46)
camera('Axis aerial',(-119,-83,233),(0,-435,0),28)
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.render.filepath='//Study-v7/';s.camera=D.objects['Gallery'];s.cycles.samples=48
b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Model-v7.blend'),compress=True)
s.cycles.samples=18
for name in ['Monument N','Standard','Flag base','Axis aerial','Square','Gate','Gallery','Hall','Bridge']:
    s.camera=D.objects[name];s.view_settings.exposure={'Monument N':-.92,'Hall':-.63}.get(name,-1.72)
    s.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
