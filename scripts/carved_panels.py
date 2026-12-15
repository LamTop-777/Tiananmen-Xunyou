from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-Beijing.blend'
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
# Bas-reliefs are sculptural reconstructions; no assertion of a facsimile.
col=group('33 | Marble narratives')
stone=new('Fangshan | satin cut stone','e3e1da',.62)
surf(stone,'b7b1a6','e2ded1',3.7,(.48,.8),.00152,('rock_01',1.1),.125)
plinth=D.objects['Carved plinths | Marble']
cut(plinth,lambda x,y,z:4.42<z<6.6)
cut(D.objects['Carved plinths | Granite'],lambda x,y,z:4.47<z<6.6 and (abs(y+465)>6.48 and abs(x)<8.35))
# Keep the original central solid, with a new continuous backing for the stone inserts.
box(0,-465,5.517,17.235,12.957,2.055)
ease(finish('Ashlar | supporting core','Granite'),.008)
for sign in [-1,1]:
    for X in [-7.724,7.724]:box(X,-465+sign*6.48,5.515,1.736,.203,2.043)
    for Y in [-5.357,5.357]:box(sign*8.58,-465+Y,5.515,.198,2.22,2.043)
    for z in [4.489,6.549]:
        box(0,-465+sign*6.525,z,17.44,.19,.052);box(sign*8.622,-465,z,.205,13.11,.052)
ease(finish('Narrative panels | returns and caps',stone),.009)

def tablet(idx,title,pos,rot,width,count):
    # Metric height field. Each brush is limited to its projected bounding box.
    den=85;h=170;w=round(width*den);H=np.zeros((h+1,w+1),dtype=np.float32)
    px=np.linspace(0,width,w+1)[None,:];pz=np.linspace(0,2,h+1)[:,None]
    def stamp(x,z,rx,rz,elev,body,tilt=0,hard=1):
        c=cos(tilt);v=sin(tilt);dx=abs(c*rx)+abs(v*rz);dz=abs(v*rx)+abs(c*rz)
        i=max(0,int((x-dx)*den)-1);j=min(w+1,int((x+dx)*den)+2);k=max(0,int((z-dz)*den)-1);l=min(h+1,int((z+dz)*den)+2)
        if i>=j or k>=l:return
        X=px[:,i:j]-x;Z=pz[k:l]-z;q=1-((X*c+Z*v)/rx)**2-((Z*c-X*v)/rz)**2
        old=H[k:l,i:j];new=(body+elev*np.sqrt(np.maximum(0,q)))*np.clip(q*hard*6,0,1)
        np.maximum(old,new,out=old)
    def line(a,b,r,z,d):
        x,y=a;u,v=b;stamp((x+u)/2,(y+v)/2,hypot(x-u,y-v)*.61+r*.36,r,d,z,atan2(v-y,u-x))
    def person(x,y,s,base,lean,phase,sg):
        def point(a,b):return x+s*(sg*a+lean*(b-.4)),y+s*b
        def spot(a,b,rx,rz,offset,lift,t=0):stamp(*point(a,b),rx*s,rz*s,lift,base+offset,t*sg-lean)
        def limb(a,b,r,plus=0,lift=.042):line(point(*a),point(*b),s*r,base+plus,lift)
        for side in (-1,1):
            knee=(side*.129+phase*.12,.421-.05*phase);ank=(side*(.16+.145*phase)-phase*.046,.095)
            limb((.088*side,.798),knee,.104,.002+side*.008);limb(knee,ank,.081,side*.009);limb(ank,(ank[0]+.104,.065),.049,.012)
            for j in range(3):limb((knee[0]-.049,.44+j*.045),(knee[0]+.048,.39+j*.047),.01,.046,.012)
        spot(0,.814,.206,.196,0,.068);spot(0,1.024,.19,.269,.015,.075);spot(.014,1.183,.248,.176,.022,.066)
        for j in range(6):
            u=-.151+j*.055;limb((u*.68,.702),(u+.031*sin(phase+j),.914),.019,.064,.013)
        limb((-.135,1.257),(.142,.833),.023,.087,.022);limb((-.185,.932),(.169,.891),.026,.09,.015)
        for q in range(4):limb((-.127+.062*q,1.22),(-.071+.055*q,1.064),.012,.083,.012)
        spot(.027,1.337,.072,.091,.022,.054);spot(.035,1.464,.108,.148,.025,.07);spot(.112,1.451,.054,.085,.042,.049)
        spot(.134,1.462,.048,.025,.081,.023);spot(.096,1.495,.059,.015,.087,.017);spot(.112,1.402,.042,.011,.082,.012)
        spot(-.011,1.439,.021,.029,.094,.017);spot(.009,1.552,.119,.074,.063,.051,.09)
        if idx in (2,6,7,8,9):limb((-.068,1.527),(.187,1.547),.021,.109,.021)
        if idx in (0,1,4):spot(-.08,1.518,.062,.066,.052,.038)
        for side in (-1,1):
            shoulder=(.169*side,1.219)
            a=phase*1.94+.19 if side>0 else -2.11-.74*phase
            elbow=(shoulder[0]+.251*cos(a),shoulder[1]+.248*sin(a));hand=(elbow[0]+.208*cos(a+.51),elbow[1]+.225*sin(a+.51))
            limb(shoulder,elbow,.078,.05,.065);limb(elbow,hand,.062,.068,.058);spot(*hand,.047,.053,.093,.044)
            for j in range(3):
                u=elbow[0]-.033+j*.035;limb((u-.023,elbow[1]-.041),(u+.006,elbow[1]+.029),.011,.113,.011)
    for j in range(25):
        x=rng.random()*width;stamp(x,rng.uniform(.02,.52),rng.uniform(.18,1.29),rng.uniform(.16,.46),.024,.002,rng.uniform(-.2,.2))
    for j in range(7):
        x=rng.random()*width;z=rng.uniform(1.09,1.79);stamp(x,z,rng.uniform(.21,.79),.052,.014,.004,.07)
    if idx in [1,2,3,4,5,6,8]:
        x=width*rng.uniform(.31,.75);line((x+.21,.156),(x-.09,1.913),.016,.036,.014)
        for j in range(45):
            v=j/45;stamp(x-.079-.99*v,1.754+.049*sin(v*8+idx)-v*.096,.049,.173-.04*v,.029+.013*sin(v*14),.022)
    if idx==8:
        for k in range(13):
            line((.05,.047+k*.029),(width-.12,.092+k*.029),.016,.018,.022)
    back=round(count*.43);front=count-back
    for n in range(back):
        x=.28+(width-.56)*(n+.22)/(back-.57);person(x,rng.uniform(.33,.581),rng.uniform(.71,.849),.021,rng.uniform(-.22,.21),rng.uniform(-.86,.71),rng.choice([-1,1]))
    for n in range(front):
        x=.335+(width-.67)*n/max(1,front-1)+rng.uniform(-.047,.047);k=n+idx*19;u=.88+.086*sin(k*1.91)
        if idx in (0,7,8) and n%3==1:u*=.79
        person(x,.066+.044*cos(k*3.7),u,.086+.017*cos(7*k),.171*sin(k*1.99),.772*sin(k*2.63),1 if idx not in (1,7,9) else -1)
    for j in range(int(width*12)):
        x=rng.uniform(.01,width);stamp(x,.045,.111,.036,.041,.064,rng.uniform(-.39,.39))
    for k in range(3):
        H[1:-1,1:-1]=.46*H[1:-1,1:-1]+.135*(H[2:,1:-1]+H[:-2,1:-1]+H[1:-1,2:]+H[1:-1,:-2])
    edge=np.minimum(np.minimum(px,width-px),np.minimum(pz,2-pz));H*=np.clip((edge-.044)*22,0,1)
    H+=.007+.014*np.exp(-((edge-.027)/.013)**2)+.00079*np.sin(px*121.1)*np.cos(pz*81.2)
    xyz=np.empty((h+1,w+1,3),dtype=np.float32);xyz[:,:,0]=px-width/2;xyz[:,:,1]=-H;xyz[:,:,2]=pz
    I=np.arange(h*(w+1),dtype=np.int32).reshape(h,w+1)[:,:w].ravel();quad=np.array([I,I+1,I+w+2,I+w+1]).T.copy().ravel()
    g=D.meshes.new(title);g.vertices.add(xyz.size//3);g.vertices.foreach_set('co',xyz.ravel());g.loops.add(quad.size);g.loops.foreach_set('vertex_index',quad);g.polygons.add(len(I));g.polygons.foreach_set('loop_start',np.arange(0,quad.size,4,dtype=np.int32));g.polygons.foreach_set('use_smooth',np.ones(len(I),dtype=bool));g.update(calc_edges=True);g.materials.append(stone)
    ob=put(g,pos,rot);ob['interpretation']='Procedural carved study, not an archival scan';ob['figure_count']=count
    box(0,.049,1,width+.035,.112,2.026);ease(put(mesh('Marble liner '+str(idx),stone,False),pos,rot),.009)
# Carved lengths in metres: 4*4.08 + 3*4.44 + 6.4 + 2*2.32 = 40.68.
names=['Humen','Jintian','Wuchang','May Fourth','May Thirtieth','Nanchang','Resistance','Support','River crossing','Welcome']
for i,(sg,y) in enumerate([(1,2.132),(1,-2.132),(-1,-2.132),(-1,2.132)]):
    k=[0,1,5,6][i];tablet(k,names[k],(8.68*sg,-465+y,4.515),sg*pi/2,4.08,[18,16,17,18][i])
for i in range(3):tablet(i+2,names[i+2],((i-1)*4.547,-471.57,4.515),0,4.44,[18,19,18][i])
for k,x,width,num in [(7,4.478,2.32,10),(8,0,6.4,28),(9,-4.478,2.32,11)]:tablet(k,names[k],(x,-458.43,4.515),pi,width,num)
# Stone letter bed and fine joints between the stele courses.
for o in D.collections['30 | Landmark finishing'].objects:
    if o.type=='MESH' and abs(o.location.y+462.339)<.01 and abs(o.location.x)<.2:
        o.scale=(.804,.86,.804);o.location.z=22.915+(o.location.z-22.94)*.783;o.location.y=-462.266
box(0,-462.358,22.905,2.72,.114,14.4);ease(finish('Inscription | monolith','Granite'),.008)
for side in [-1,1]:
    for j in range(31):
        t=(j+1)/32;z=12.2+t*21.59;half=3.945-.46*t;depth=2.51-.22*t
        box(side*half,-465,z,.008,depth*1.995,.013)
        for sgn in [-1,1]:box(side*(half+2.8)/2,-465+sgn*depth,z,half-2.8,.01,.013)
finish('Stele | bed joints','Blue-grey brick')
cam=camera('Relief | north oblique',(6.6,-448.6,5.32),(.1,-458.44,5.54),50)
camera('Relief | detail',(-2.46,-453.68,5.73),(-.91,-458.44,5.53),63)
print('Reliefs:',sum(len(o.data.polygons) for o in col.objects),flush=True)

col=group('34 | District rooflines and deep facades')
# Vary whole connected building groups, including each rooftop service and window bay.
from collections import defaultdict
cells=defaultdict(list)
for c in D.collections:
    if not c.name.startswith('16 | Lateral'):continue
    for o in c.objects:
        for i in range(0,len(o.data.vertices),8):
            vs=[o.data.vertices[j] for j in range(i,i+8)];mid=sum((v.co for v in vs),V())/8
            key=(1 if mid.x>0 else -1,round((abs(mid.x)-462)/77),round((573-mid.y)/52))
            cells[key].append((o,vs))
# Classify the parapet meshes by the nearest wall volume as well.
services=D.objects['Roof parapets and services']
for i in range(0,len(services.data.vertices),8):
    vs=[services.data.vertices[j] for j in range(i,i+8)];mid=sum((v.co for v in vs),V())/8
    key=(1 if mid.x>0 else -1,round((abs(mid.x)-462)/77),round((573-mid.y)/52));cells[key].append((services,vs))
for m in [m for m in M if m.name.startswith('Street masonry')]:
    palette=[('767773','a4a9a9'),('9e8779','c7b8a6'),('8a8174','aaa39a'),('797a78','c1b8a5'),('807061','bda897')]
    a,b0=palette[int(m.name[-1])];surf(m,a,b0,.39,(.52,.83),.003,('white_plaster_02',3.2))
# Cut window ribbons with vertical piers, reveals and balcony edges on the first four city rows.
for key,parts in cells.items():
    sign,i,j=key
    if i>5:continue
    for o,vs in parts:
        if not o.data.materials[0].name.startswith('Street masonry') or o==services:continue
        xs,ys,zs=zip(*(v.co[:] for v in vs));w=max(xs)-min(xs);d=max(ys)-min(ys)
        if w>32 and d>21 and min(zs)<0:break
    else:continue
    x=sum(xs)/8;y=sum(ys)/8;h=max(zs);level=rng.choice([.58,.67,.74,.78,.81,.97,1.03]) if i<3 else rng.uniform(.77,1.03)
    if abs(y)<205 and i<3:level=min(level,19/h)
    for o,vs in parts:
        for v in vs:
            if v.co.z>0:v.co.z*=level
    if i>3:continue
    H=h*level;offset=rng.choice([.38,.77,1.13,1.84]);n=rng.randint(7,13)
    for k in range(n+1):
        Y=y+(k/n-.5)*(d-2.2);box(x-sign*(w*.5+.19),Y,H*.5,offset,.34,H)
    for k in range(int(w/3.3)+1):
        X=x+(k/int(w/3.3)-.5)*(w-1.94);box(X,y-d*.5-.16,H*.5,.37,.52,H)
    for k in range(1,int(h/3.25)):
        Z=level*(k*3.25-.84);box(x-sign*(w*.5+.19),y,Z,offset+.2,d,.17);box(x,y-d*.5-.22,Z,w,.65,.15)
    if rng.random()<.65:
        dx=rng.uniform(-.18,.18)*w;dy=rng.uniform(-.19,.19)*d;rise=rng.uniform(.68,3.21)
        box(x+dx,y+dy,H+rise/2,w*.4,d*.54,rise);box(x+dx,y+dy,H+rise,w*.43,d*.57,.23)
    if rng.random()<.41:
        for a in [-1,1]:turn(x+w*.26*a,y,H and [(H,.12),(H+rng.uniform(1,4),.068)],8)
    if len(verts)>65000:finish('Urban cornice and reveal','Street masonry '+str(rng.randrange(5)))
if verts:finish('Urban cornice and reveal','Street masonry 1')
for c in D.collections:
    if c.name.startswith('16 | Lateral'):
        for o in c.objects:o.data.update()
services.data.update()
# A belt of uneven deciduous canopies interrupts the near skyline.
variants=[c for c in D.collections if c.name.startswith('Tree source')]
for side in [-1,1]:
    for j in range(188):
        y=rng.uniform(-231,288)
        if -145<y<-61 or -58<y<-35:continue
        o=D.objects.new('City shade trees',None);col.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=rng.choice(variants);k=rng.uniform(.8,1.49);o.scale=(k,k,k*rng.uniform(.96,1.38));o.location=(side*rng.uniform(356,415),y,-.04);o.rotation_euler.z=rng.uniform(0,tau);o.empty_display_size=.14
# The generated proxies have insufficient detail for portrait distances. Keep them off the ceremonial bridges.
vis=D.collections['31 | Visitors - independent street figures']
for o in list(vis.objects):
    x,y,z=o.location
    if -63<y<-33 and abs(x)<20 or (-252<y<-167 and -66<x<-16):D.objects.remove(o,do_unlink=True)
    elif -33<y<-19 and abs(x)<10 and abs(x)>2.74:D.objects.remove(o,do_unlink=True)
# Rebuild the missing centre lane stripes and separate the concrete curb from the asphalt.
for j in range(-6,7):
    if j:box(0,-104+4.5*j,.011,6,.16,.006)
finish('Lane stripes | centre','Ivory enamel')
# More natural stone: reduce the contrast of large low-frequency mineral patches.
surf('Granite','8d887f','b8b1a6',2.65,(.42,.78),.0022,('rock_01',1.96),.12)
surf('Marble','bdb7a9','e2dfd6',3,(.45,.77),.00165,('rock_01',1.42),.13)
# A darker, matte band of accumulated dirt only at the wall-foot joint.
m=M['Lime plaster | gate wall'];t=m.node_tree;p=t.nodes.get('Principled BSDF');link=t.links.new
sep=node(t,'SeparateXYZ',-665,1050);link(next(n for n in t.nodes if n.type=='NEW_GEOMETRY').outputs['Position'],sep.inputs[0]);mask=node(t,'MapRange',-355,1230);link(sep.outputs[2],mask.inputs[0]);mask.inputs[1].default_value=1.32;mask.inputs[2].default_value=2.45;mask.inputs[3].default_value=.48;mask.inputs[4].default_value=0
shade=node(t,'MixRGB',630,725);shade.blend_type='MULTIPLY';link(mask.outputs[0],shade.inputs[0]);link(p.inputs[0].links[0].from_socket,shade.inputs[1]);shade.inputs[2].default_value=(.33,.38,.41,1);link(shade.outputs[0],p.inputs[0])
# Check the mesh, scene, and packed texture dependencies again after the compressed write.
D.texts['Material sources'].write('\nNarrative reliefs: sculptural studies with ten independently editable height fields, not replicas or scans. Street figures are optional mid-distance proxies. District is contextual, not a survey.\n')
front=camera('River | afternoon',(-32.5,-67,2.46),(-6,-4,12.73),32)
s.camera=D.objects['Chang An | afternoon'];s.render.resolution_percentage=100;s.render.image_settings.color_depth='16';s.render.filepath='//Stills/';s.render.use_persistent_data=False
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all();target=root/'Axis-Atelier.blend';b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
panels=[o for o in D.collections['33 | Marble narratives'].objects if 'figure_count' in o]
assert len(panels)==10 and all(len(o.data.polygons)>32000 for o in panels)
assert len(D.collections['04D | Paving and monuments'].objects)==5 and not D.actions
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
print('REOPENED',len(panels),'reliefs;',len(s.objects),'objects;',sum(len(g.polygons) for g in D.meshes if g.users),'faces',flush=True)

