from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-Model-v12.blend'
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
stone=('rock_01',1.73);plaster=('white_plaster_02',2.8);wood=('fine_grained_wood',1.57)
for name,a,c,k,rough,depth,scan,occ in [
 ('Lime plaster | gate wall','813b36','a25246',.48,(.64,.91),.0035,plaster,.42),('Granite','81796e','c6bca8',1.5,(.46,.87),.004,stone,.18),('Marble','a9a393','e8e4d9',1.94,(.42,.74),.00175,stone,.17),('Carved limestone','999385','e4e2d7',3.38,(.48,.8),.0024,stone,.11),('Imperial yellow','86450c','d89528',1.65,(.2,.49),.0012,plaster,0),('Glazed roll','a86111','eeba59',3.0,(.18,.45),.0009,plaster,0),('Lacquer','541813','982a20',2.7,(.22,.46),.00062,wood,0),('Rosewood','2b1816','722f1d',1.7,(.25,.52),.00086,wood,0),('Malachite','122e2b','376051',4,(.45,.81),.0014,plaster,0),('Painted turquoise','2e5045','648976',5,(.4,.72),.001,plaster,0),('Azurite','112233','344758',6,(.47,.73),.0018,plaster,0),('Silk','911506','d5391b',5,(.42,.63),.00055,None,0),('Polished brick','352e2d','63524b',.91,(.23,.47),.0014,stone,0),('Lawn','344622','85904b',.25,(.68,.98),.024,stone,0),('Cinnabar','74211d','922f21',2.5,(.58,.85),.001,plaster,0),('Mineral gold','936029','dbb05c',6,(.34,.62),.001,plaster,0),('Gilt bronze','975421','dfb568',4,(.24,.48),.00055,None,0),('Red enamel','aa1b1b','bf2422',.85,(.34,.53),.00031,None,0)]:
    p=surf(name,a,c,k,rough,depth,scan,occ)
    if name in ('Imperial yellow','Glazed roll','Rosewood','Lacquer'):p.inputs['Coat Weight'].default_value=.24;p.inputs['Coat Roughness'].default_value=.27
    if 'gold' in name or 'bronze' in name:p.inputs['Metallic'].default_value=.66
    if name=='Silk':p.inputs['Sheen Weight'].default_value=.32
for i,m in enumerate([m for m in M if m.name.startswith('Paving')]):surf(m,['918a80','988f84','958e83','8e877c'][i],'b4aca0',1.4,(.41,.78),.00275,stone)
for m in M:
    if m.name.startswith('Street masonry'):surf(m,'817d74','b0a79a',.35,(.55,.93),.004,plaster)
for l in D.lights:
    if l.type=='POINT':l.energy*=.27;l.color=(1,.635,.32)
# Calibrated for a low afternoon sun; keep the full spherical light field.
t=s.world.node_tree;t.nodes.clear();env=node(t,'TexEnvironment',-440,15);env.image=D.images.load(str(root/'hilly_terrain_01_puresky_4k.hdr'));env.interpolation='Linear'
coord=node(t,'TexCoord',-1020,40);mapping=node(t,'Mapping',-770,40);mapping.inputs['Rotation'].default_value[2]=1.98;t.links.new(coord.outputs['Generated'],mapping.inputs[0]);t.links.new(mapping.outputs[0],env.inputs[0]);back=node(t,'Background',-80,15);back.inputs[1].default_value=.6;t.links.new(env.outputs[0],back.inputs[0]);t.links.new(back.outputs[0],node(t,'OutputWorld',200,15).inputs[0]);s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=2048
next(n for n in M['Dry winter air'].node_tree.nodes if n.type=='VOLUME_SCATTER').inputs['Density'].default_value=.00036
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
col=D.collections['23 | Stone columns'];sculpt='Carved limestone'
for o in list(col.objects):
    if o.name.startswith('Carved spiral'):D.objects.remove(o,do_unlink=True)
def pillars(g):
    for x in [-22,22]:
        for y in [-26,-67]:put(g,(x,y,.03),pi if y==-26 else 0)
cloud=np.load(root/'clouds.npy');h,w=cloud.shape;theta=np.arange(w)*tau/w;v=np.linspace(0,1,h)[:,None];rad=.6-.103*v+cloud*.066
coords=np.stack((rad*np.cos(theta),rad*np.sin(theta),np.broadcast_to(1.72+v*6.24,rad.shape)),axis=-1)
rings(coords.tolist(),True);pillars(mesh('Relief | layered ruyi clouds',sculpt))
def spine(t):
    a=2.84*tau*t-1.21+.24*sin(6*pi*t);z=1.87+5.15*t+.19*sin(11*pi*t+.42);r=.606-.087*t
    return V((r*cos(a),r*sin(a),z))
def frame(t):
    p=spine(t);u=V((p.x,p.y,0)).normalized();v=(spine(t+.0001)-spine(t-.0001)).normalized().cross(u).normalized();return p,u,v
def radius(t):return .032+.136*sin(t*pi*.78)**.67
rows=[]
for j in range(481):
    t=j/480;p,u,v=frame(t);rows.append([p+radius(t)*(u*cos(q*tau/32)+v*sin(q*tau/32)) for q in range(32)])
rings(rows);pillars(mesh('Dragon | sinuous trunk',sculpt))
for j in range(154):
    for i in range(-3,4):
        path=[]
        for k in range(9):
            q=k/8;t=.025+.0062*(j+.5*(i%2)-.62*sin(pi*q));a=(i+q-.5)*.39;p,u,v=frame(t);path.append(p+(radius(t)+.003)*(u*cos(a)+v*sin(a)))
        tube(path,.0075,6)
    if j%2==0:
        t=.029+.0062*j;p,u,v=frame(t);a=radius(t);tube([p+v*a*.77+u*a*.48,p+v*a*1.24+u*a*.62,spine(t-.007)+v*a*1.47+u*a*.53],lambda k:.034*(1-.94*k))
pillars(mesh('Dragon | overlapping scales and dorsal spines',sculpt))
for t,sg in [(.24,-1),(.38,1),(.74,-1),(.88,1)]:
    p,u,v=frame(t);v*=sg;d=u.cross(v);A=p+u*.094;B=A+v*.25-d*.12;C=B+v*.16+d*.21-u*.078
    tube([A,(A+B)*.5,B,(B+C)*.5,C],lambda f:.092-.032*f,14);bead(C,(.095,.084,.08))
    for j in range(-2,3):
        e=v*cos(j*.55)+d*sin(j*.55);tube([C,C+.109*e+.025*u,C+.145*e,C+.17*e-u*.053],lambda f:.029*(1-.89*f),8)
p,u,v=frame(1);d=v.cross(u);d=-d if d.dot(spine(1)-spine(.99))<0 else d
# Model facial lobes and curled antlers in the tangent frame.
def head(x,y,z):return p+d*x+u*y+v*z
for x,y,z,r in [(0,.084,0,.23),(.155,.157,0,.172),(.304,.138,0,.126),(.281,.061,.02,.108)]:bead(head(x,y,z),(r,r*.9,r),24)
for sign in [-1,1]:
    bead(head(.12,.26,.109*sign),(.064,.063,.063),18);bead(head(.33,.226,.062*sign),(.048,.047,.052),14)
    tube([head(x,y,z*sign) for x,y,z in [(.18,.278,.086),(.11,.318,.15),(.03,.295,.17),(-.09,.26,.231),(-.21,.178,.226)]],lambda k:.044*(1-.92*k),12)
    tube([head(x,y,z*sign) for x,y,z in [(.0,.169,.128),(-.112,.27,.164),(-.23,.28,.211),(-.31,.244,.29),(-.458,.219,.32)]],lambda k:.053*(1-.89*k),12)
    tube([head(-.23,.28,.211*sign),head(-.28,.35,.22*sign),head(-.376,.38,.203*sign)],lambda k:.03*(1-.9*k))
    for j in range(8):
        tube([head(.045-.045*j-.32*q,.16+.079*sin(q*pi+j*.45),sign*(.1+.021*j+.13*sin(pi*q)+.14*q)) for q in np.linspace(0,1,16)],lambda k:.033*(1-.94*k))
    tube([head(.31+.25*sin(q*4),.205+.03*sin(q*tau),sign*(.05+.5*q)) for q in np.linspace(0,1,25)],lambda k:.017*(1-.88*k))
pillars(mesh('Dragon | head, antlers, whiskers and talons',sculpt))
shaft=next(o.data for o in col.objects if o.name.startswith('Tapered shaft'))
for vtx in shaft.vertices:
    if 1.715<vtx.co.z<7.97:
        vtx.co.x*=.967;vtx.co.y*=.967
shaft.update()
# Fuse overlapping relief parts, then soften tool ridges without erasing the carving.
parts=[o for o in col.objects if o.name.startswith(('Dragon |','Relief |')) and o.location.x==22 and o.location.y==-67]
source=parts[0];base=source.data
for o in list(col.objects):
    if o.name.startswith(('Dragon |','Relief |')) and o not in parts:D.objects.remove(o,do_unlink=True)
b.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
b.context.view_layer.objects.active=source;b.ops.object.join();g=source.data;g.name='Cloud dragon | continuous stone carving';g.remesh_voxel_size=.008;g.remesh_voxel_adaptivity=.12;g.use_remesh_preserve_volume=True
b.ops.object.voxel_remesh();mod=source.modifiers.new('Stone polish','SMOOTH');mod.iterations=5;mod.factor=.57;b.ops.object.modifier_apply(modifier=mod.name)
g=source.data;g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool));source.name=g.name
for x,y in [(-22,-67),(-22,-26),(22,-26)]:put(g,(x,y,.03),pi if y==-26 else 0)
print('Fused relief:',len(g.polygons),flush=True)
col=group('24 | Painted carpentry and eave tiles')
for o in list(D.collections['18 | Painted tie beams'].objects):
    if o.type=='MESH' and o.name.startswith('Floral beam panel'):D.objects.remove(o,do_unlink=True)
def hexi(i):
    m=new('Hexi | mineral paint %d'%i,'5d6352',.57);t=m.node_tree;p=t.nodes.get('Principled BSDF');tex=node(t,'TexImage',-690,340);tex.image=D.images.load(str(root/('hexi_%d.png'%i)));link=t.links.new;link(tex.outputs[0],p.inputs[0]);bump=node(t,'Bump',-252,0);bump.inputs['Distance'].default_value=.008;bump.inputs['Strength'].default_value=.48;link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
    box(0,.069,0,1,.138,1);g=mesh('Tie beam | %d'%i,m,False);uv=g.uv_layers.new()
    for loop in g.loops:
        x,y,z=g.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(x+.5,z+.5)
    return g
beams=[hexi(j) for j in range(3)]
for sign in (-1,1):
    for i in range(9):
        for y,z,h,k in [(10.99,19.59,.69,0),(8.85,19.95,.61,0),(8.36,19.94,.62,1),(10.21,24.19,.64,0)]:
            wide=6.59 if z>23 else 63.6/9;put(beams[2 if z>23 else i%2],((i-4)*wide,y*sign,z),(pi if sign>0 else 0)+pi*k,(wide,1,h))
    for i in range(5):put(beams[i%2],(sign*32.04,(i-2)*4.28,19.64),sign*pi/2,(4.28,1,.68))
for sign in [-1,1]:
    for h,w in [(0,1.39),(-.065,1.26),(-.13,1.03),(-.195,.91),(-.26,.74),(-.325,.65),(-.39,.53)]:box(sign*w/2,0,h,w,.32,.066)
corbel=mesh('Carved spandrel | body','Rosewood',False)
for sign in [-1,1]:
    for j in range(4):
        a=.45+.209*j;z=-.301+.065*j;r=.13-.016*j
        tube([(sign*(a+r*(1-t)*cos(t*9)),-.17,z+r*(1-t)*sin(t*9)) for t in np.linspace(0,1,28)],lambda t:.026-.014*t)
    tube([(sign*x,-.163,-.44+.406*(x/1.39)**2) for x in np.linspace(.29,1.39,24)],.024)
trim=mesh('Carved spandrel | gilt scroll','Mineral gold')
for sign in [-1,1]:
    for j in range(10):
        for part in [corbel,trim]:put(part,((j-4.5)*63.6/9,sign*10.67,19.21),pi if sign>0 else 0)
# Each eave has a curved drip tile, moulded lip, painted endgrain and raised bosses.
for a in np.linspace(0,tau,9)[:-1]:
    tube([(.044*cos(a)+.023*cos(q),-.191,.044*sin(a)+.023*sin(q)) for q in np.linspace(0,tau,11)],.006,5)
tube([(.088*cos(q),-.188,.088*sin(q)) for q in np.linspace(0,tau,25)],.01,6)
tube([(.125+.105*cos(q),-.143,-.026-.135*sin(q)) for q in np.linspace(0,pi,16)],.025,7)
flower=mesh('Tile caps | eight petals and drip','Glazed roll')
box(0,-.012,-.39,.118,.23,.127);end=mesh('Flying rafter | painted end','Mineral gold',False)
for W,Y,Z in [(37,14.5,22),(34,11.5,26.2)]:
    for side in [-1,1]:
        for swap in [True,False]:
            a=Y if swap else W;rot=side*pi/2 if swap else (pi if side>0 else 0)
            for i in range(-int(a*4)+1,int(a*4)):
                x,y=(side*W,i/4) if swap else (i/4,side*Y);z=Z+1.55*abs(i/(4*a))**9
                put(flower,(x,y,z),rot);put(end,(x,y,z),rot)
# Glazing and upholstered seat profiles.
col=group('25 | Glazing, seating and fittings')
glass=new('Drawn window glass','dadfdc',.065);t=glass.node_tree;bs=t.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=1;bs.inputs['IOR'].default_value=1.508
tr=node(t,'BsdfTransparent',38,-290);mix=node(t,'MixShader',380,72);mix.inputs[0].default_value=.18;t.links.new(tr.outputs[0],mix.inputs[1]);t.links.new(bs.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes.get('Material Output').inputs[0]);t.nodes.get('Material Output').location=(610,120)
for j in range(-31,32):box(j,-8.551,17.1,.928,.005,3.375)
put(mesh('Glass | south lattice',glass,False))
cloth=new('Woven brocade','731e19',.72);bs=surf(cloth,'621715','9f3427',5,(.48,.82),.0012);bs.inputs['Sheen Weight'].default_value=.38
rows=[]
for z,w,d in [(-.057,.368,.36),(-.054,.408,.391),(-.042,.42,.414),(-.006,.423,.418),(.039,.419,.407),(.056,.407,.394),(.069,.365,.346),(.076,.24,.23),(.067,.085,.084)]:
    rows.append([(w*copysign(abs(cos(a))**.29,cos(a)),d*copysign(abs(sin(a))**.29,sin(a)),z+.002*sin(7*a)) for a in np.linspace(0,tau,65)[:-1]])
rings(rows);cushion=mesh('Brocade cushion',cloth);tube(rows[5]+[rows[5][0]],.005);cord=mesh('Corded piping','Silk embroidery')
for o in list(s.objects):
    if o.type=='MESH' and o.name.startswith('03F |') and o.data.materials[0].name=='Silk':D.objects.remove(o,do_unlink=True)
for sign in [-1,1]:
    for i in range(-4,5):
        for a in [-1,1]:
            x=i*7+a*1.55;y=sign*6.4
            for g in [cushion,cord]:
                put(g,(x,y,14.45),rng.uniform(-.006,.006));o=put(g,(x,y+sign*.326,14.91),0,(.9,.84,.77));o.rotation_euler.x=sign*1.51
            for dx in [-.398,.398]:
                tube([(x+dx,y-sign*.36,14.57),(x+dx,y-sign*.21,14.655),(x+dx,y+sign*.18,14.654),(x+dx,y+sign*.4,14.76)],.038,12)
            for dx in [-.39,.39]:
                for dz in [14.23,14.61]:bead((x+dx,y-sign*.466,dz),(.02,.014,.02))
put(mesh('Chair scrollwork and metal pins','Patinated bronze'))
for o in list(s.objects):
    if o.type=='MESH' and o.name.startswith(('03F |','02B |','03W |','03P |','25-not-used')) and len(o.data.polygons)<52000:
        mod=o.modifiers.new('Hand eased arris','BEVEL');mod.width=.004 if o.name.startswith('03') else .011;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.85;mod.harden_normals=True
# Leaf-gold fillets and key fret follow the individual beam faces.
for sign in [-1,1]:
    for i in range(9):
        for Y,Z,h,L in [(10.99,19.59,.69,63.6/9),(8.85,19.95,.61,63.6/9),(8.36,19.94,.62,63.6/9),(10.21,24.19,.64,6.59)]:
            X=(i-4)*L;y=sign*(Y+(-.004 if Y==8.36 else .004))
            for a in [-1,1]:
                for tr in [.416,.463]:box(X,y,Z+a*h*tr,L-.017,.009,.009)
                for u in [.142,.319,.43]:
                    tube([(X+a*(L*u+.076*cos(pi*q*2)),y,Z+h*.42*q) for q in np.linspace(-1,1,19)],.008,5)
                for j in range(11):
                    t=-1+j*.2;u=X+.81*t;v=Z+a*(.124-.052*t*t);tube([(u+.052*cos(k),y,v+.027*sin(k)) for k in np.linspace(0,tau,9)],.006,5)
put(mesh('Gilt outlines | beam cartouches','Mineral gold',False))
# Vary the wind across the eight independent banners.
flags=D.objects['01 | Gate | Silk']
for point in flags.data.vertices:
    x,y,z=point.co;pole=min([k*(41+j*6) for k in [-1,1] for j in range(4)],key=lambda q:abs(x-q-1.59));u=(x-pole)/3.283
    point.co.y+=u*(.23*sin(pole+u*6.1+.46*z)+.11*sin(11*u+.31*pole+z*1.8));point.co.z+=u*(.17*sin(.73*pole+4*u)+.065*sin(z+u*7))
for poly in flags.data.polygons:poly.use_smooth=True
# Resolve the narrow rim and body of each cup with a glazed cobalt border.
for sign in [-1,1]:
    for i in range(-4,5):
        for a in [-1,1]:
            x=i*7+a*.276;y=sign*6.4
            for z,r in [(.032,.092),(.064,.061),(.154,.084),(.159,.085),(.203,.045)]:tube([(x+r*cos(q),y+r*sin(q),14.575+z) for q in np.linspace(0,tau,49)],.00146,6)
            for j in range(18):
                path=[]
                for q in np.linspace(0,tau,15):
                    z=.096+.018*sin(q);r=.061+(z-.065)*.019/.066+.001;ang=j*tau/18+.081*cos(q);path.append((x+r*cos(ang),y+r*sin(ang),14.575+z))
                tube(path,.0013,5)
put(mesh('Cobalt | underglaze vines','Azurite'))
col=group('26 | Plaza stonework and landscaping')
for n in range(4):
    for i in range(-100,100):
        for j in range(101):
            y=-585-2*j;x=2*i+1
            if (i*41+j*53+i*j*11)%4!=n or (abs(x)<56 and abs(y+646)<56) or (101<abs(x)<179 and abs(y+711)<48):continue
            box(x,y,-.034,1.984,1.984,.06)
    put(mesh('South plaza | sandstone %d'%n,'Paving' if n==0 else 'Paving.%03d'%n,False))
for i in range(-200,201,20):box(i,-685,-.002,.29,202,.01)
for j in range(13):box(0,-584-j*16,-.002,400,.29,.01)
put(mesh('Southern joints','Granite',False))
for sign in [-1,1]:
    for z,h,d,m in [(1.41,.094,.16,'Marble'),(1.32,.052,.198,'Granite'),(.32,.11,.157,'Marble'),(.255,.052,.19,'Granite')]:
        for a,c in [(-64,-31.53),(-26.47,-16.54),(-11.46,-3.24),(3.24,11.46),(16.54,26.47),(31.53,64)]:box((a+c)/2,sign*18.74,z,c-a,d,h)
        put(mesh('Dressed plinth | water table',m,False))
    for j in range(164):box((j-81.5)*.782,sign*19.018,13.51,.776,.131,.115)
    put(mesh('Coping | fired slips','Imperial yellow',False))
# Small leaf sprays and nested clipped foliage. Reuse four meshes for all parterres.
shrubs=[]
for k in range(4):
    for j in range(700):
        x,y,z=[rng.uniform(-1,1) for i in range(3)];c=V((x*.56,y*.39,z*.32));a=rng.random()*tau;u=V((cos(a),sin(a),rng.uniform(-1,1)))*rng.uniform(.028,.067);v=V((-sin(a),cos(a),.21))*.027
        l=len(verts);verts.extend([c-u,c+v,c+u,c-v,c+V((0,0,.012))]);faces.extend([(l,l+1,l+4,l+3),(l+1,l+2,l+3,l+4)])
    shrubs.append(mesh('Boxwood shoots %d'%k,'Boxwood %d'%k,False))
for sign in [-1,1]:
    for i in range(-76,77):put(rng.choice(shrubs),(i*.79,sign*17.82,14.22+rng.uniform(-.039,.043)),rng.uniform(-.4,.4),(1,1,1.21))
    for j in range(5):
        for a in (-1,1):
            for i in range(-46,47,2):put(rng.choice(shrubs),(140*sign+37.55*a,-235-119*j+i,.82),pi/2+rng.uniform(-.13,.13),(2.1,1.65,.83))
            for i in range(-36,37,2):put(rng.choice(shrubs),(140*sign+i,-235-119*j+47.54*a,.82),rng.uniform(-.13,.13),(2.06,1.55,.92))
variants=[c for c in D.collections if c.name.startswith('Tree source')]
for sign in (-1,1):
    for i in range(140):
        x=rng.uniform(82,410)*sign;y=rng.choice([15,31,54,86,132,-28])+rng.uniform(-6,6)
        if abs(x)<157 and y<0:continue
        o=D.objects.new('Mixed garden canopy',None);col.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=rng.choice(variants);o.location=(x,y,-.07);k=rng.uniform(.62,1.48);o.scale=(k,k,k*rng.uniform(.82,1.23));o.rotation_euler.z=rng.random()*tau;o.empty_display_size=.12
# Roof plant and parapets follow the actual extents of the old background blocks.
for c in D.collections:
    if not c.name.startswith('16 | Lateral'):continue
    for o in c.objects:
        if not o.name.split('|')[-1].strip().startswith('Street masonry'):continue
        coords=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',coords)
        for block in coords.reshape(-1,8,3):
            low=block.min(axis=0);high=block.max(axis=0);w,d,h=high-low
            if w<32 or d<22 or low[2]>0:continue
            x,y,z=(low+high)/2;z=high[2]
            for a in [-1,1]:box(x+a*w*.497,y,z+.64,.29,d,1.3);box(x,y+a*d*.497,z+.64,w,.29,1.3)
            for i in range(rng.randint(2,6)):
                u=x+rng.uniform(-.37,.37)*w;v=y+rng.choice([-.36,.36])*d;box(u,v,z+1.04,2.2,1.6,1.26);box(u,v,z+1.74,2.27,1.66,.14)
if verts:put(mesh('Roof parapets and services','Street masonry 2',False))
def camera(name,loc,target,lens):
    d=D.cameras.new(name);d.lens=lens;d.clip_end=10500;o=D.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
s.camera=camera('Jinshui | approach',(-12,-73,2.2),(1,-5,13.8),36)
camera('Dragon | inspection',(24.15,-70.4,6.1),(22,-67,5.8),59)
camera('Joinery | inspection',(-22,-18.1,17.06),(-13,-10.8,19.6),52)
camera('Tea | reading room',(-3.01,-3.94,15.31),(-.2,-6.33,14.99),49)
D.texts['Material sources'].write('\nWorld: Poly Haven, hilly_terrain_01_puresky, CC0.\nTie beam details: perspective-corrected samples of local reference.jpg.\nCloud relief and dragon geometry are interpretive, not survey data.\n')
s.render.engine='CYCLES';s.cycles.device='GPU';s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100;s.cycles.samples=128;s.cycles.use_denoising=True;s.view_settings.exposure=.45;s.render.filepath='//Stills/';s.render.image_settings.file_format='PNG';s.render.fps=24
b.ops.file.pack_all();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Working.blend'),compress=True)


