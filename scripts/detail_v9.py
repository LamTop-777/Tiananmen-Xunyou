from pathlib import Path
from math import sin,cos,tau,pi
from mathutils import Vector
import bpy as b

root=Path(__file__).resolve().parent
D=b.data
s=b.context.scene
assert Path(D.filepath).name=='Axis-Model-v8.blend'
out=root/'Study-v9'
out.mkdir(exist_ok=True)
air=next(n for n in D.materials['Dry winter air'].node_tree.nodes if n.type=='VOLUME_SCATTER')
air.inputs['Density'].default_value=.000115
blue,green,teal,gold,red,white=[D.materials[k] for k in ('Azurite','Malachite','Painted turquoise','Mineral gold','Cinnabar','Marble')]
def group(name):
    c=D.collections.new(name);s.collection.children.link(c);return c

def patch(m,pts):
    v,f=pieces.setdefault(m,([],[]));i=len(v);v.extend(pts);f.append(tuple(range(i,len(v))))

def strip(m,coords,width,z):
    for (x,y),(u,v) in zip(coords,coords[1:]):
        n=Vector((y-v,u-x)).normalized()*(width/2)
        patch(m,[(x+n.x,-z,y+n.y),(x-n.x,-z,y-n.y),(u-n.x,-z,v-n.y),(u+n.x,-z,v+n.y)])

def prototype(name):
    parts=[]
    for mat,(v,f) in pieces.items():
        g=D.meshes.new(name+' '+mat.name);g.from_pydata(v,[],f);g.update();g.materials.append(mat);parts.append(g)
    pieces.clear();return parts

def place(col,parts,p,angle,scale=1):
    for g in parts:
        o=D.objects.new(g.name,g);col.objects.link(o);o.location=p;o.rotation_euler.z=angle;o.scale=(scale,scale,scale)

pieces={}
paint=group('18 | Painted tie beams')
for z,w,h,mat in [(0,3.48,.297,blue),(.002,3.46,.276,gold),(.004,3.45,.257,green),(.006,3.4,.217,blue)]:
    patch(mat,[(-w,-z,-h),(w,-z,-h),(w,-z,h),(-w,-z,h)])
for sign in [-1,1]:
    for k in range(5):
        cx=sign*(.62+k*.612)
        for d in [-1,1]:
            path=[]
            for j in range(37):
                t=j/36;a=t*tau*1.24;r=(1-t)*.14+.01
                path.append((cx+sign*(.105*d+1.22*r*cos(a)),d*(.028+r*sin(a))))
            strip(gold,path,.011,.009)
            for u in [-1,1]:
                path=[(cx+sign*(.305*t-.151),d*(.132+u*.037*sin(pi*t))) for t in [j/11 for j in range(12)]]
                strip(teal,path,.016,.011)
    for dz in [-.248,.248]:
        strip(gold,[(sign*.035,dz),(sign*3.416,dz)],.01,.012)
for k in range(12):
    a=k*tau/12
    for r,width,z,mat in [(.208,.052,.013,gold),(.172,.032,.015,teal)]:
        pts=[]
        for j in range(18):
            t=tau*j/18;u=.015+(r-.015)*(.5+.5*cos(t));v=width*sin(t)
            pts.append((1.82*(u*cos(a)-v*sin(a)),-z,u*sin(a)+v*cos(a)))
        patch(mat,pts)
for radius,z,mat in [(.073,.017,gold),(.054,.019,red),(.025,.021,gold)]:
    patch(mat,[(radius*cos(j*tau/24),-z,radius*sin(j*tau/24)) for j in range(24)])
beam=prototype('Floral beam panel')
for i in range(9):
    x=(i-4)*63.6/9
    for sign in [-1,1]:
        place(paint,beam,(x,sign*10.78,19.59),0 if sign<0 else pi,63.6/9/6.96)
        place(paint,beam,(x,sign*8.82,19.97),0 if sign<0 else pi,63.6/9/6.96)
        place(paint,beam,(x,sign*8.39,19.94),pi if sign<0 else 0,63.6/9/6.96)
for sign in [-1,1]:
    for i in range(5):place(paint,beam,(sign*31.91,(i-2)*4.28,19.68),sign*pi/2,4.28/6.96)

# Each finial is shared by all 210 bridge posts; reliefs follow the radius of the old stone core.
carved=group('19 | Bridge lotus finials')
for row in range(2):
    for k in range(12):
        a=(k+row*.5)*tau/12
        rings=[]
        for j in range(13):
            t=j/12;z=1.174+.102*row+.142*t
            r=.111+.057*sin((z-1.163)*pi/.277)+.017*sin(pi*t)
            width=.242*sin(pi*t)**.72
            rings.append([((r+.014*cos(f*pi/2))*cos(a+f*width),(r+.014*cos(f*pi/2))*sin(a+f*width),z) for f in [-1,-.5,0,.5,1]])
        for A,B in zip(rings,rings[1:]):
            for j in range(4):patch(white,[A[j],A[j+1],B[j+1],B[j]])
for z,r in [(1.159,.136),(1.423,.102)]:
    def point(i,j):
        u=i*tau/36;v=j*tau/8;return ((r+.013*cos(v))*cos(u),(r+.013*cos(v))*sin(u),z+.013*sin(v))
    for i in range(36):
        for j in range(8):patch(white,[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)])
finial=prototype('Lotus capital')
for poly in finial[0].polygons:poly.use_smooth=True
for x in [-53,-29,-15,0,15,29,53]:
    for sign in [-1,1]:
        for j in range(15):
            place(carved,finial,(x+sign*(4.5 if not x else 3),-61+2*j,.071+.68*sin(pi*j/14)**2),0)
assert len(carved.objects)==210

# Recessed backing gives the beam decoration a physical substrate.
def backing(x,y,z,w,d,h):
    v,f=pieces.setdefault(blue,([],[]));i=len(v)
    v.extend((x+a*w/2,y+c*d/2,z+k*h/2) for k in [-1,1] for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)])
    for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:f.append(tuple(i+j for j in face))
for sign in [-1,1]:
    backing(0,sign*10.65,19.59,63.61,.254,.616)
    backing(0,sign*8.607,19.96,63.61,.411,.668)
    backing(sign*31.773,0,19.68,.266,21.42,.393)
place(paint,prototype('Beam backing'),(0,0,0),0)
s.camera=D.objects['Gallery'];s.view_settings.exposure=-1.55;s.render.filepath='//Study-v9/'
s.cycles.samples=64;s.render.use_persistent_data=True
pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX'
for d in pref.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
def render(name):
    s.camera=D.objects[name];s.view_settings.exposure={'Hall':-.57,'Monument N':-.95,'South approach':-1.03,'Plaza eye level':-1.23}.get(name,-1.55)
    s.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Model-v9.blend'),compress=True)
s.cycles.samples=24
for name in ('Gallery','Carving','Axis aerial','Hall','Bridge','North vista','South approach','Monument N','Plaza eye level','Square','Eaves','Gable'):render(name)
