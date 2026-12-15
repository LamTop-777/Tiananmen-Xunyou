from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-Working.blend'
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
for c in list(D.collections):
    if c.name.startswith(('04E |','04W |','04C |')):
        for o in list(c.objects):
            k=o.data.materials[0].name
            if k in ('Canopy','Lawn','Porcelain','Mortar'):D.objects.remove(o,do_unlink=True)
            elif k=='Marble' and not c.name.startswith('04W'):cut(o,lambda x,y,z:abs(x)<182)
            elif k=='Gilt bronze':cut(o,lambda x,y,z:abs(x)<203)
    if c.name.startswith('04D |'):
        for o in list(c.objects):
            if o.data.materials[0].name.startswith('Paving'):D.objects.remove(o,do_unlink=True)
            elif 'Granite' in o.name:cut(o,lambda x,y,z:z<.01)
    if c.name.startswith('14 |'):
        for o in list(c.objects):D.objects.remove(o,do_unlink=True)
    if c.name.startswith('26 |'):
        for o in list(c.objects):
            if o.name.startswith(('South plaza','Southern joints')) or ('Boxwood' in o.name and o.location.y<-140):D.objects.remove(o,do_unlink=True)
old=D.objects['04A | Canal and avenue | Marble'];cut(old,lambda x,y,z:-132<y<-75 and z<.1)
assert len(D.collections['04D | Paving and monuments'].objects)==5
assert D.objects['04D | Paving and monuments | Marble'].dimensions.z>25
assert D.objects['04D | Paving and monuments | Granite'].dimensions.z>=24
D.objects['South approach'].location=(25,-510,7.4)
D.objects['South approach'].rotation_euler=(V((0,-646,16))-D.objects['South approach'].location).to_track_quat('-Z','Y').to_euler()
col=group('27 | Stone paving and cross streets')
# Linked panels of full-scale, individually chamfered pavers. A single bed below all joints.
pavers=[]
for i,(a,c) in enumerate([('9b8b83','c5b9ac'),('a49489','cdc0b7'),('92877e','c7b8b2'),('a18d82','cdbfb3'),('887973','a2958f')]):
    m=new('Bush hammered granite %d'%i,c,.63);surf(m,a,c,1.15,(.45,.82),.0021,('rock_01',1.45));pavers.append(m)
for repeat in range(3):
    ids=[]
    for j in range(32):
        for i in range(16):
            x=(i+.5)*1.25-10;y=(j+.5)*.625-10;h=rng.uniform(-.0005,.0005);w=.6232;d=.3106
            rings([[(x+a*X,y+b*Y,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for X,Y,z in [(w,d,-.027),(w,d,h-.003),(w-.003,d-.003,h)]])
            ids.extend([4 if j in (0,31) or i==0 else rng.choices([0,1,2,3],[4,4,2,3])[0]]*10)
    g=mesh('Slab field | module %d'%repeat,pavers[0],False)
    for m in pavers[1:]:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    for i in range(-9,9):
        for j in range(32):
            if (i+7*j+i*j*3)%3==repeat:put(g,(10+i*20,-146.6-20*j,0))
box(0,-456.6,-.051,360,640,.052);finish('Recessed joints','Recessed lime joints')
for side in [-1,1]:
    box(side*191.25,-463.1,-.017,22.5,653,.04)
    for j in range(64):
        for x in [185.5,196.85]:box(side*x,-143-j*10,.007,.14,4,.006)
    for x in [190.94,191.56]:box(side*x,-463,.009,.155,653,.006)
# Isolate the bitumen slabs from their road paint.
g=mesh('East and west roads','Ivory enamel',False);g.materials.append(M['Avenue | worn asphalt'])
for face in g.polygons:
    if face.index%(195*6)<6:face.material_index=1
put(g)
for side in (-1,1):
    for i in range(28):
        x=side*(2.25+4.5*i)
        for j in range(-6,7):
            if j:box(x*3.6,-104+4.5*j,.011,6,.16,.006)
    box(0,-104+side*.21,.012,971,.14,.007)
    for j in range(24):
        for y in [-135,-74]:box(side*(87+.78*j),y,.015,.46,2.4,.009)
finish('Thermoplastic road markings','Ivory enamel')
for sign in [-1,1]:
    for y in [-136.56,-71.44]:
        for j in range(166):box((j+.5)*sign*1.5,y,.058,1.493,.32,.143)
    for j in range(425):
        for x in [179.94,202.47]:box(x*sign,-137.4-1.52*j,.06,.24,1.514,.148)
ease(finish('Kerbs | dressed granite','Granite'),.012)
# Recessed grating and geometric metal rail along the central reservation.
for i in range(12):box(0,i*.061,0,.45,.031,.015)
cast=mesh('Storm drain | cast grille','Black lacquer',False)
for i in range(-20,21):
    for y in [-136.11,-71.89]:put(cast,(11*i,y,.013),pi/2)
for i in [-1,1]:
    turn(1.475*i,0,[(.018,.112),(.099,.106),(.147,.057),(.856,.046),(.95,.066),(1.01,.028)],12)
for z in [.165,.843,.928]:box(0,0,z,2.95,.044,.047)
for j in range(-9,10):
    u=j*.154;box(u,0,.493,.024,.027,.68)
    if j<9:
        tube([(u+.077-.069*cos(a),0,.716+.079*sin(a)) for a in np.linspace(0,pi,9)],.012,5)
rail=mesh('Median | arched pickets','Folded frame',False)
for i in range(-145,146):put(rail,(i*2.95,-104,.002))
col=group('28 | Lotus and cotton-bud standards')
metal=new('Light standards | oxidised gold','af8a55',.39);metal.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.56
opal=new('Opaline lamp glass','eae9df',.32);bs=opal.node_tree.nodes.get('Principled BSDF');bs.inputs['Coat Weight'].default_value=.23;bs.inputs['Transmission Weight'].default_value=.085
post=new('Light standards | warm stone','b4ac97',.54);surf(post,'97907c','ded4ba',2.3,(.45,.74),.0011,('rock_01',1.15))
for lotus in [True,False]:
    label='Lotus 9' if lotus else 'Cotton 13';parts=[]
    for z,w,h in [(.108,1.22,.212),(.277,1.14,.123),(.99,.875,1.39),(1.723,.986,.12),(1.831,1.031,.118)]:box(0,0,z,w,w,h)
    turn(0,0,[(1.86,.47),(2.03,.44),(2.13,.35),(2.28,.33),(2.31,.365),(2.36,.36),(2.46,.284),(9.94,.176),(10.09,.212),(10.17,.26),(10.45,.27),(10.54,.365),(10.68,.351),(10.75,.27)],32)
    for j in range(20):
        a=tau*j/20;tube([(.285*cos(a),.285*sin(a),2.51),(.174*cos(a),.174*sin(a),9.97)],.012,6)
    parts.append(mesh(label+' | fluted shaft',post))
    hubs=[]
    for d,z,n in [(1.77,11.95,8)]+([] if lotus else [(1.01,12.94,4)]):
        for j in range(n):
            a=tau*(j+.5)/n;u,v=cos(a),sin(a);x=u*d;y=v*d;hubs.append((x,y,z))
            tube([(u*r*d,v*r*d,10.58+(z-10.99)*r**2+.18*sin(r*pi)) for r in np.linspace(.062,1,18)],lambda t:.105-.035*t,10)
            tube([(u*r*d,v*r*d,10.83+(z-11.28)*r**1.5) for r in np.linspace(.07,.95,16)],.038,8)
            turn(x,y,[(z-.59,.069),(z-.493,.096),(z-.466,.2),(z-.412,.211),(z-.36,.24),(z-.3,.254)],20)
            for k in range(10):
                q=tau*k/10;tube([(x+cos(q)*r,y+sin(q)*r,h) for h,r in [(z-.495,.161),(z-.367,.277),(z-.228,.321)]],lambda t:.043*sin(pi*t)+.013,7)
    for h,r in [(2.05,.445),(2.34,.373),(9.94,.211),(10.17,.27),(10.56,.37)]:turn(0,0,[(h,r),(h+.033,r+.013),(h+.065,r)],32)
    turn(0,0,[(10.68,.212),(11.07,.232),(11.25,.18),(12.68 if lotus else 13.38,.143)],16)
    for i in range(4):
        a=i*pi/2
        for j in range(12):
            q=tau*j/12
            tube([(.449*cos(a)-sin(a)*.275*sin(q)*r,.449*sin(a)+cos(a)*.275*sin(q)*r,1+.397*cos(q)*r) for r in [.128,.56,1]],lambda t:.009+.037*sin(t*pi),6)
    if lotus:
        for h,r in [(12.12,.49),(12.23,.42),(13.19,.45),(13.28,.57)]:turn(0,0,[(h,r),(h+.078,r)],8)
        turn(0,0,[(13.35,.588),(13.49,.321),(13.62,.083),(13.75,.016)],8)
        for j in range(8):
            a=j*tau/8;turn(.416*cos(a),.416*sin(a),[(12.29,.013),(13.21,.013)],8)
    else:hubs.append((0,0,13.72))
    parts.append(mesh(label+' | swept arms, finials and mouldings',metal))
    for x,y,z in hubs:
        turn(x,y,[(z+.44*sin(q),.415*cos(q)*(1 if lotus else 1-.31*sin(q))) for q in np.linspace(-1.52,1.52,21)],24)
    if lotus:turn(0,0,[(12.276,.406),(13.22,.406)],8)
    parts.append(mesh(label+' | opaline shades',opal))
    if lotus:locations=[(sg*x,-158.2-j*31.49) for sg in [-1,1] for x in [176.76,204.1] for j in range(20) if x<200 or abs(-158.2-j*31.49+400)>66]+[(sg*(66.4+12.3*j),y) for y in [-143.2,-765.2] for sg in [-1,1] for j in range(5)]
    else:locations=[(sg*(50.7+j*37.12),y) for y in [-69.76,-139.28] for sg in [-1,1] for j in range(16)]
    for x,y in locations:
        for g in parts:put(g,(x,y,0))
col=group('29 | Planted borders and memorial gardens')
# Two 160 x 30 m lawns, with a separate memorial garden and an avenue of trees.
borders=[(sign*117.5,-304,30,160) for sign in [-1,1]]
for sign in [-1,1]:
    for y,h in [(-574,70),(-660,86),(-723,21)]:borders.append((sign*104,y,65,h))
    for z in [-427,-503]:borders.append((sign*39,z,20,22))
for x,y,w,d in borders:box(x,y,.032,w,d,.127)
finish('Sunken beds and turf','Lawn')
for x,y,w,d in borders:
    for sign in [-1,1]:
        for i in range(round(w)):box(x-w*.5+i+.5,y+.5*d*sign,.07,.994,.157,.156)
        for i in range(round(d)):box(x+.5*w*sign,y-d*.5+i+.5,.07,.157,.994,.156)
ease(finish('Garden | sawn edging','Limestone trim'),.01)
trees=[c for c in D.collections if c.name.startswith('Tree source')]
def tree(x,y,sf):
    o=D.objects.new('Avenue | canopy',None);col.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=rng.choice(trees);o.location=(x,y,-.024);o.rotation_euler.z=rng.uniform(0,tau);o.scale=(sf,sf,sf*rng.uniform(.89,1.28));o.empty_display_size=.1
for x,y,w,d in borders[2:]:
    for u in np.arange(-w/2+4,w/2-3,6.9):
        for v in np.arange(-d/2+4,d/2-2,7.94):
            if abs(u)<w*.36 and abs(v)<d*.34 and rng.random()<.79:continue
            tree(x+u+rng.uniform(-1.3,1.3),y+v+rng.uniform(-1.3,1.3),rng.uniform(.68,1.24))
for sign in [-1,1]:
    for j in range(80):
        y=-166-j*7.52
        if abs(y+400)>73:tree(sign*rng.uniform(158.6,161.3),y,rng.uniform(.69,1.11))
for i in range(4):
    for k in range(240):
        x,y=rng.uniform(-.66,.66),rng.uniform(-.41,.41);z=rng.uniform(.26,.47);a=rng.uniform(0,pi);r=rng.uniform(.027,.055)
        for j in range(6):
            q=tau*j/6;u,v=cos(q)*r,sin(q)*r;w=len(verts);verts.extend([(x,y,z),(x+.52*u-.31*v,y+.52*v+.31*u,z+.012),(x+u,y+v,z+.022+.013*cos(a+q)),(x+.52*u+.31*v,y+.52*v-.31*u,z+.011)]);faces.append((w,w+3,w+2,w+1))
    m=new('Garden flowers %d'%i,['b42a27','d7902f','d9aa3a','a84548'][i],.66);g=mesh('Flower border %d'%i,m,False)
    for x,y,w,d in borders[:2]:
        for sign in [-1,1]:
            for k in range(124):
                if (k//12+int(sign))%4!=i:continue
                put(g,(x+sign*(14.29+.16*sin(k*.4)),y+(k-61.5)*1.28,0),pi/2,(1.04,1.2,rng.uniform(.83,1.15)))
for x,y,w,d in borders[:2]:
    for sign in [-1,1]:
        box(x+sign*14.29,y,.165,.985,159.5,.28)
        for j in range(19):
            X=x+sign*12.88;Y=y-75+j*8.33;tree(X,Y,rng.uniform(.155,.254))
finish('Flower border | low foliage','Boxwood 1')
# Parterre cartouches share one continuous cap; the raised plantings cast on it.
def rug(i,j):
    x=i-14.5;y=(j+16)%32-16
    if abs(x)>12 or j<2 or j>157:
        a,b=(j,min(i,29-i)) if abs(x)>12 else (i,min(j,159-j))
        return 1 if (a%5 in (1,2))^(b==1) else 0
    f=abs(x);u=(f-5.2);r=hypot(u,y*.82);a=atan2(y*.82,u)
    if (r<6.45 and abs(sin(a+1.12*r))<.63) or abs(y-10.2+3*sin(x*.29))<1.37 or abs(y+10.2+3*sin(x*.29))<1.35:return 2
    return 0 if r<7.4 else 3
beds=[M['Garden flowers 0'],M['Garden flowers 1'],M['Garden flowers 2'],M['Boxwood 2']]
cols=[]
for j in range(160):
    for i in range(30):
        m=rug(i,j);height=.318+rng.uniform(-.011,.011);box(i-14.5,j-79.5,height*.5,1.002,1.002,height);cols.extend([m]*6)
g=mesh('Seasonal bedding | cloud scrolls',beds[0],False)
for m in beds[1:]:g.materials.append(m)
g.polygons.foreach_set('material_index',np.array(cols,dtype=np.int32))
for x,y,w,d in borders[:2]:put(g,(x,y,0))
# Retain actual heads above the bedding, varying colours and heights within each square metre.
heads=[]
for k in range(4):
    for i in range(28):
        x,y=rng.uniform(-.46,.46),rng.uniform(-.46,.46);z=rng.uniform(.005,.071);R=rng.uniform(.055,.126)
        rings([[(x+r*cos(q*tau/10),y+r*sin(q*tau/10),z+h+sin(pi*q*.6)*r*.23) for q in range(10)] for r,h in [(R*.76,-.094),(R,.005),(R*.65,.027),(R*.2,.053)]])
    heads.append(mesh('Groundcover | flowers '+str(k),beds[k]))
for x,y,w,d in borders[:2]:
    for j in range(160):
        for i in range(30):put(heads[rug(i,j)],(x+i-14.5,y+j-79.5,.3),rng.choice([0,pi/2,pi,3*pi/2]))
# Preserve the long views by grouping the principal lamps in separate verges.
col=group('30 | Landmark finishing')
for pole in [-1,1]:
    for x in [35,53,71,89,107,125,143,161,173]:
        for g in [g for g in D.meshes if g.name.startswith('Lotus 9 |') and g.users]:put(g,(pole*x,-523,0))
for o in list(col.objects):
    if 'Lotus 9 |' in o.name:
        D.collections['28 | Lotus and cotton-bud standards'].objects.link(o);col.objects.unlink(o)
# Stone fascias and bronze-framed openings on the two originally blank end elevations.
for sg in [-1,1]:
    for sign in [-1,1]:
        y=-400+165*sign
        for j in range(24):
            x=310*sg+(j-11.5)*5.78
            for z in [7,14.2,21.4,28.6]:box(x,y+sign*.068,z,4.1,.21,4.83)
        finish('End glazing | museum and hall','Recessed window glass')
        for j in range(24):
            x=310*sg+(j-11.5)*5.78
            for z in [7,14.2,21.4,28.6]:
                for dx in [-1.97,-.943,0,.943,1.97]:box(x+dx,y+sign*.223,z,.081,.15,4.99)
                for dz in [-2.38,.77,2.38]:box(x,y+sign*.223,z+dz,4.11,.141,.087)
        finish('End window bronze frames','Patinated bronze')
        for j in range(25):box(310*sg+(j-12)*5.78,y+sign*.33,18,.664,1.29,29.71)
        for z in [4.3,9.63,16.83,24.02,31.15,33.5,34.42,35.29]:box(310*sg,y+sign*.541,z,144,1.43,.265)
        finish('Stepped limestone string courses','Limestone trim')
    for j in range(14):
        x=sg*(246+j*10.06)
        for sign in [-1,1]:box(x,-400+sign*111,38.06,9.91,99,.145)
    for x in [236,386]:box(x*sg,-400,38.31,1.22,337,.76)
    for y in [-568,-232]:box(310*sg,y,38.31,153,1.21,.76)
    finish('Roof cladding and parapets','Blue-grey brick')
    for j in range(66):
        x=sg*rng.uniform(248,377);y=-400+rng.choice([-1,1])*rng.uniform(81,148)
        box(x,y,38.48,2.63,1.4,1.12);box(x,y,39.11,2.76,1.5,.15)
    finish('Low vents and louvers','Street masonry 0')
# Shallow raised metal lettering. Convert the individual glyphs to mesh before packing.
font=D.fonts.load('C:/Windows/Fonts/simkai.ttf')
def glyphs(word,origin,advance,size,rot,mat,vert=False):
    for k,ch in enumerate(word):
        cu=D.curves.new('Glyph','FONT');cu.body=ch;cu.font=font;cu.extrude=.017;cu.bevel_depth=.003;cu.bevel_resolution=2;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=10
        o=D.objects.new(ch,cu);col.objects.link(o);dg=b.context.evaluated_depsgraph_get();g=D.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);D.objects.remove(o,do_unlink=True);D.curves.remove(cu)
        assert len(g.vertices)>20
        lo=np.min([v.co[:] for v in g.vertices],axis=0);hi=np.max([v.co[:] for v in g.vertices],axis=0);mid=V((lo+hi)/2);factor=size/max((hi-lo)[:2]);g.name=ch;g.materials.append(M[mat])
        for v in g.vertices:
            a,h,t=v.co-mid;v.co=(a*factor,-t*size,h*factor)
        g.update();put(g,V(origin)+V(advance)*(k-(len(word)-1)/2),rot)
box(0,-593.22,26.08,23.5,.65,3.34);finish('Memorial | dark stone tablet','Mortar')
glyphs('毛主席纪念堂',(0,-592.79,26.08),(-3.43,0,0),2.61,pi,'Gilt bronze')
box(211.1,-400,32.56,.53,34.12,3.29);finish('Museum | name frieze','Limestone trim')
glyphs('中国国家博物馆',(210.71,-400,32.56),(0,-4.37,0),2.78,-pi/2,'Gilt bronze')
# Replace the rectangular white image patch with free-standing gilded characters.
D.objects.remove(D.objects['North inscription'],do_unlink=True)
glyphs('人民英雄永垂不朽',(0,-462.339,22.94),(0,0,-2.28),1.94,pi,'Gilt bronze',True)
if not font.users:D.fonts.remove(font)
for side in [-1,1]:
    for sg in [-1,1]:
        for j in range(5):
            z=12.84+j*4.95;box(2.92*sg,-465+2.445*side,z,.21,.222,.21)
    for j in range(56):
        a=j*tau/56
        for x in [-3.35,0,3.35]:
            r=.35*(.78+.21*sin(8*a));bead((x+r*cos(a),-465+4.116*side,9.26+r*sin(a)),(.087,.081,.087),8)
    for j in range(55):
        x=-8.13+.301*j;tube([(x-.127*cos(q),-465+6.68*side,6.64+.071*sin(q)) for q in np.linspace(0,pi,8)],.029,6)
finish('Stele | floral centres and key borders','Marble',True)
D.texts['Material sources'].write('\nPlanting: Beijing Municipal Forestry and Parks, April 2026 and July 2021. Pattern and positions interpreted, not surveyed.\nLighting standards: Beijing Tourism, lotus / cotton styles.\nLettering is a font approximation; no facsimile of calligraphy is claimed.\n')
s.camera=camera('Chang An | afternoon',(-20,-149,2.05),(0,-10,13.44),51)
camera('Parterre | summer',(-145,-239,5.67),(-78,-336,4.66),40)
camera('Huadeng | study',(34.5,-150.3,11.1),(50.7,-139.28,11.87),62)
camera('Axis | northern terrace',(80,-101,154),(0,-411,1),29)
camera('Jinshui | gallery',(-15.6,-63,1.72),(-9,-9,12.72),28)
s.render.engine='CYCLES';s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100;s.render.image_settings.color_depth='16';s.cycles.samples=128;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.013
s.render.filepath='//Stills/';b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Courtyard.blend'),compress=True)


