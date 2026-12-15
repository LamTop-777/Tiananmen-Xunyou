from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-Ceramic.blend'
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
# North axis context, linked to existing woodwork and roof meshes.
old=D.collections['04 | Square and bridges']
assert len(old.objects)==6 and all(o.bound_box[0][1]>80 for o in old.objects)
for o in list(old.objects):D.objects.remove(o,do_unlink=True)
Y=175.5
for o in list(s.objects):
    if o.instance_type!='COLLECTION' or not o.instance_collection or not o.instance_collection.name.startswith('Tree source'):continue
    x,y,z=o.location
    if 19<y<390 and abs(x)<445:D.objects.remove(o,do_unlink=True)
col=group('39 | Duanmen - north gate')
# Link only the traditional fabric. The portrait, display panels, flags and emblems belong to the front gate only.
for c in list(D.collections):
    if not c.name.startswith(('01 |','02A |','02B |','03A |','03W |','07 |','10 |','11 |','24 |','35 |','37 |')):continue
    for ob in c.objects:
        if ob.type!='MESH':continue
        if c.name.startswith('01 |') and ob.data.materials[0].name in ('Silk','Gilt bronze'):continue
        q=ob.copy();q.name='Duanmen | '+ob.name.split(' | ')[-1];q.location.y+=Y;col.objects.link(q)
# Blue and gilt vertical tablet, separate from the masonry.
box(0,Y-12.05,24.04,2.17,.49,3.72);ease(finish('Lacquer panel','Azurite'),.029)
for side in [-1,1]:
    box(side*1.066,Y-12.31,24.04,.085,.088,3.75);box(0,Y-12.31,24.04+side*1.849,2.19,.09,.086)
ease(finish('Tablet | frame','Mineral gold'),.011)
font=D.fonts.load('C:/Windows/Fonts/simkai.ttf')
for j,ch in enumerate('端门'):
    cu=D.curves.new('Calligraphy','FONT');cu.body=ch;cu.font=font;cu.size=1.53;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.018;cu.bevel_depth=.003;cu.resolution_u=10
    ob=D.objects.new(ch,cu);col.objects.link(ob);dg=b.context.evaluated_depsgraph_get();g=D.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg);D.objects.remove(ob,do_unlink=True);D.curves.remove(cu);assert len(g.polygons)>15;g.materials.append(M['Gilt bronze']);ob=put(g,(0,Y-12.337,24.86-1.63*j));ob.rotation_euler.x=pi/2
if not font.users:D.fonts.remove(font)
col=group('40 | Imperial walk and court wings')
for z,w,d in [(.018,10,Y-37),(.006,117,Y-37)]:
    box(0,Y*.5,z-.044,w,d,.085)
    finish('Walk | lime bed','Blue-grey brick')
for c in range(4):
    for j in range(139):
        for i in range(8):
            if (j*7+i*3+j*i)%4==c:box((i-3.5)*1.25,19+j*.993,.025,1.245,.988,.023)
    finish('Walk | flags '+str(c),'Paving'+('.%03d'%c if c else ''))
for sign in [-1,1]:
    for j in range(69):box(5.159*sign,19.55+j*2,.033,.314,1.992,.109)
    for x in [12,25,41,52]:box(sign*x,Y*.5,.013,.198,Y-37,.018)
    for j in range(28):box(30.9*sign,20+j*5,.013,51.13,.173,.019)
finish('Walk | borders and drainage','Granite')
# A single detailed bay with fitted lattice, plinth, purlins, tapers and curved interlocking roof runs.
components=[]
def part(name,m,smooth=False):components.append(mesh('Court bay | '+name,m,smooth))
width=3.58
box(0,0,.204,width,8.56,.48)
for j in range(3):box(0,-4.72+j*.232,.078+j*.122,width,.26,.152)
for a in [-1,1]:turn(width/2,a*3.58,[(.432,.28),(.532,.276),(.565,.229),(.622,.244),(.667,.184)],16)
part('Footings','Granite')
for a in [-1,1]:
    turn(width/2,3.58*a,[(.643,.177),(3.67,.167),(4.36,.171)],20)
    box(0,a*2.91,1.036,width-.033,.146,1.2);box(0,a*2.91,3.866,width,.204,.438)
    for k in range(5):box((k-2)*.833,a*2.911,2.366,.088,.207,3.91)
part('Pillars and stiles','Lacquer',True)
box(0,0,2.542,width-.027,5.706,4.21);part('Deep window recesses','Black lacquer')
for a in [-1,1]:
    for k in range(24):box((k-11.5)*.139,2.944*a,2.644,.018,.086,2.047)
    for k in range(12):box(0,2.944*a,1.626+.181*k,3.381,.096,.021)
    for z in [1.573,3.706,4.076]:box(0,2.994*a,z,width,.217,.101)
    for k in range(4):
        x=(k-1.5)*.832
        for h in [.63,1.435]:box(x,a*3.008,h,.641,.061,.029)
        for sign in [-1,1]:box(x+.321*sign,3.008*a,1.032,.029,.061,.811)
    for k in range(14):box((k-6.5)*width/14,a*3.675,4.57,.127,1.9,.159)
part('Lattice and rafters','Rosewood')
for a in [-1,1]:
    for z in [4.09,4.41]:box(0,3.583*a,z,width,.281,.245)
    for k in range(7):box((k-3)*.507,a*3.829,4.267,.261,.784,.177)
part('Brackets','Malachite')
for a in [-1,1]:
    for z in [3.954,4.234,4.523]:box(0,3.736*a,z,width,.032,.035)
    for k in range(7):box((k-3)*.507,4.232*a,4.267,.164,.033,.081)
part('Polychrome','Mineral gold')
for a in [-1,1]:
    for k in range(14):
        x=width*((k+.5)/14-.5)
        def eave(t):return (x,4.6*a*(1-t),4.83+2.22*(.53*t+.47*t*t))
        tube([eave(t) for t in np.linspace(0,1,14)],.083,8)
        tube([eave(-.021),eave(.031)],.128,12)
        for j in range(13):
            v=V(eave(j/13));u=V(eave((j+1)/13));v.z-=.039;u.z-=.048
            l=len(verts);verts.extend([v+V((-.13,0,0)),v+V((.13,0,0)),u+V((.13,0,0)),u+V((-.13,0,0))]);faces.append((l,l+1,l+2,l+3) if a<0 else (l+3,l+2,l+1,l))
tube([(-width/2,0,7.109),(width/2,0,7.109)],.218,16);part('Glazed tiles','Imperial yellow',True)
for sign in [-1,1]:
    for gap in [-1,1]:
        center=Y*.5+gap*33.3
        for i in range(15):
            for g in components:put(g,(sign*55,center+(i-7)*width,0),-sign*pi/2)
        for side in [-1,1]:
            y=center+side*7.5*width;box(sign*55,y,2.46,7.72,.33,4.91)
            rings([[(sign*55+u,y+a*.17,z) for u,z in [(-4.54,4.71),(4.54,4.71),(3.47,5.161),(1.881,5.96),(0,7.039),(-1.881,5.96),(-3.47,5.161)]]for a in [1,-1]])
            finish('Court | gable','Cinnabar')
    box(sign*60,Y*.5,2.16,.86,Y-37,4.5);finish('Court | rear wall','Lime plaster | gate wall')
    box(sign*60,Y*.5,4.48,1.18,Y-37,.27);finish('Court | yellow cap','Glazed roll')
# Secondary compounds use linked courtyard wings, hipped roof masses and tree cover, not a regular grid of generic houses.
col=group('41 | Gardens and low courtyard context')
variants=[c for c in D.collections if c.name.startswith('Tree source')]
def tree(x,y,scale):
    ob=D.objects.new('Garden | deciduous',None);col.objects.link(ob);ob.instance_type='COLLECTION';ob.instance_collection=rng.choice(variants);ob.location=(x,y,-.08);ob.rotation_euler.z=rng.uniform(0,tau);ob.scale=(scale,scale,scale*rng.uniform(.89,1.31));ob.empty_display_size=.13
for sign in [-1,1]:
    for j in range(18):
        for a in [1,2]:
            x=sign*(22+a*7.85);y=28+j*7.15
            if abs(y-Y*.5)<6:continue
            tree(x,y,rng.uniform(.697,1.08));box(x,y,.083,2.01,2.02,.182)
    for y in (27,153):
        for j in range(9):tree(sign*(9+4.1*j),y,rng.uniform(.534,.805))
finish('Tree beds | court','Distant park')
for sign in [-1,1]:
    for x,y,w,d in [(145,91,162,148),(315,98,169,165),(168,291,206,184),(364,294,144,162),(0,301,111,177)]:
        if not x and sign<0:continue
        x*=sign;box(x,y,-.048,w,d,.077)
        for k in range(183 if x else 36):
            X=rng.uniform(-w/2+3,w/2-3);Q=rng.uniform(-d/2+3,d/2-3)
            if x==0 and abs(X)<27:continue
            if abs(Q)<d*.37 and abs(X)<w*.357 or abs(Q)<5 or abs(X)<6:continue
            tree(x+X,y+Q,rng.uniform(.7,1.77))
finish('Garden | turf','Distant park')
for sg in [-1,1]:
    for x,y,w,d in [(145,91,158,145),(315,98,163,159),(168,291,201,178),(364,294,139,158)]:
        x*=sg
        for sign in [-1,1]:
            box(x+sign*w/2,y,1.81,.84,d,3.72);box(x+sign*(w+8)*.25,y+d*.5,1.81,(w-8)*.5,.84,3.72);box(x+sign*(w+8)*.25,y-d*.5,1.81,(w-8)*.5,.84,3.72)
        finish('Walled court | red render','Lime plaster | gate wall')
        for sign in [-1,1]:
            box(x+sign*w/2,y,3.82,1.19,d,.32);box(x+sign*(w+8)*.25,y+d*.5,3.82,(w-8)*.5,1.15,.32);box(x+sign*(w+8)*.25,y-d*.5,3.82,(w-8)*.5,1.15,.32)
        finish('Court | tile edge','Grey ceramic')
        for k in [-1,1]:
            for j in range(9):
                for g in components:put(g,(x+width*(j-4)*1.36,y+k*.24*d,.006),0 if k>0 else pi,(1.36,1.59,1.3))
            for j in range(11):
                for g in components:put(g,(x+k*w*.26,y+(j-5)*width*1.25,.006),-k*pi/2,(1.25,1.12,.88))
# Central monument context north of Duanmen, deliberately kept subordinate to the main gate.
for j in range(2):
    for k in range(17):
        for g in components:put(g,((k-8)*width*1.21,346+j*25,.015),0,(1.21,1.38,1.27))
# Correct the four close review cameras for natural window exposure.
for name in ['Hall | tea table','Hall | prunus']:
    ob=D.objects[name];ob.data.dof.use_dof=True;ob.data.dof.aperture_fstop=6.3;ob.data.dof.focus_distance=(V((0,-6.4,14.74) if 'tea' in name else (29.59,2.47,15.42))-ob.location).length
camera('Imperial Way',(3.6,28,1.74),(0,Y,12.83),47)
camera('Courtyard | Duanmen',(-24,30,16.43),(3,128,7.32),34)
camera('Court | wing',(41.81,58.5,1.81),(54,80,3.11),48)
camera('Court | orientation',(-142,-63,137),(0,120,5),36)
D.texts['Material sources'].write('\nThe northern courtyards are interpretive architecture, not a survey. Duanmen uses linked tower modules; outlying compounds represent massing and tree cover.\n')
s.camera=D.objects['Chang An | afternoon'];s.render.filepath='//Stills/';s.render.resolution_percentage=100
b.context.preferences.filepaths.save_version=0;b.ops.file.pack_all();target=root/'Axis-North.blend';b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert len(D.collections['04 | Square and bridges'].objects)==0 and len(D.collections['39 | Duanmen - north gate'].objects)>1000
assert len([o for o in D.collections['37 | Ceramic roof fields'].objects if 'roll_count' in o])==8
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert not D.actions and s.render.engine=='CYCLES'
print('REOPENED',len(D.images),len(s.objects),len(D.cameras),sum(len(m.polygons) for m in D.meshes if m.users),flush=True)

