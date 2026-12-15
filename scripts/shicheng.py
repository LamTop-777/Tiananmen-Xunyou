from math import sin,cos,pi,tau,atan2,hypot,floor
from collections import defaultdict,Counter
from random import Random
from pathlib import Path
import bpy as b
import bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

D=b.data;s=b.context.scene
assert Path(D.filepath).name=='Tiananmen-Dengxia.blend'
r=Random(27123);u=r.uniform
def collection(name):
    group=D.collections.new(name);s.collection.children.link(group);return group
def put(group,g,xyz,rot=0,name=None):
    o=D.objects.new(name or g.name,g);group.objects.link(o);o.location=xyz;o.rotation_euler.z=rot
    return o

plaza=collection('97 | Shicheng | walking parties')
street=collection('98 | Shicheng | through traffic')
edges=collection('99 | Shicheng | street edges')
def camera(name,eye,look,mm,shift,ev):
    g=D.cameras.new(name);g.lens=mm;g.shift_y=shift;g.clip_end=3500
    o=put(edges,g,eye);o.rotation_euler=(V(look)-o.location).to_track_quat('-Z','Y').to_euler()
    o['exposure_ev']=ev
camera('Shicheng | flag and gate',(-37,-293,1.68),(0,-10,1.68),64,.192,.44)
camera('Shicheng | across the avenue',(94,-153,1.71),(3,-18,1.71),45,.119,.45)
camera('Shicheng | from the terrace',(8,-18.09,15.49),(0,-240,3.7),28,.001,.33)
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
slabs={};apron=[];trees={}
for c in ('27 | Stone paving and cross streets','04A | Canal and avenue'):
    for o in D.collections[c].objects:
        if not o.name.startswith(('Slab field','04A | Canal and avenue | Paving')):continue
        if o.data not in trees:trees[o.data]=BVHTree.FromObject(o,deps)
        entry=(o.matrix_world.inverted(),trees[o.data])
        if o.name.startswith('Slab field'):
            slabs[round((o.location.x+170)/20),round((-146.6-o.location.y)/20)]=[entry]
        else:apron.append(entry)
assert len(slabs)==576 and len(apron)==4

# The four paving materials end on a serrated edge. Test each landing against the original surface.
old=list(D.collections['66 | Square | visitors'].objects)
for o in old:
    if abs(o.location.x)<34 and o.location.y>-204:o.location.y-=37
models=sorted({o.data for o in old},key=lambda g:g.name)
assert len(models)==14
walk=[g for g in models if any(k in g.name for k in ('walking','hiker','shopping'))]
photo=next(g for g in models if 'camera' in g.name)
grid=defaultdict(list)
def remember(x,y):grid[floor(x),floor(y)].append((x,y))
for o in old+list(D.collections['78 | Jinshui | crossing the bridges'].objects):remember(*o.location.xy)
eyes=[o.location.copy() for o in s.objects if o.type=='CAMERA' and o.location.z<5 and o.location.y<-61]
lamps={tuple(o.location.xy) for o in s.objects if o.name.startswith(('Cotton 13 |','Lotus 9 |'))}
def landing(x,y):
    ax=abs(x)
    if y>-100:
        if not (-70.5<y<-61.9 and ax<86) or (abs(ax-20.3)<1.85 and y>-65.4):return
    elif not (ax<173 and -579<y<-138.6):return
    if ax<33.52 and y>-203.6:return
    if abs(ax-87.5)<2.25 and min(abs(y+406),abs(y+522))<2.25:return
    if 100.8<ax<134.5 and -386.5<y<-221.6:return
    if ax<27 and abs(y+465)<25:return
    if 24<ax<68 and -509<y<-398:return
    if any(hypot(x-X,y-Y)<1.25 for X,Y in lamps):return
    if any((x-e.x)**2+(y-e.y)**2<15**2 for e in eyes):return
    if hypot(x+37,y+293)<29:return
    for i in range(floor(x)-1,floor(x)+2):
        for j in range(floor(y)-1,floor(y)+2):
            if any((x-X)**2+(y-Y)**2<.79**2 for X,Y in grid.get((i,j),())):return
    candidates=apron if y>-100 else slabs[round((x+170)/20),round((-146.6-y)/20)]
    for inv,tree in candidates:
        p,normal,_,_=tree.ray_cast(inv@V((x,y,2.6)),(0,0,-1),2.66)
        if p is not None and normal.z>.98:return p.z

stats=Counter()
def party(x,y,angle,n,kind,pose=False):
    bag=models.copy();r.shuffle(bag);last=None
    width=r.choice([2,2,3,4]) if n>3 else n
    for i in range(n):
        side=(i%width-(width-1)/2)*u(.98,1.34)+u(-.19,.19)
        front=-(i//width)*u(1.25,1.73)+u(-.38,.38)
        if n>6:side+=u(-.63,.63);front+=u(-.39,.39)
        a=x+front*cos(angle)-side*sin(angle);c=y+front*sin(angle)+side*cos(angle)
        z=landing(a,c)
        if z is None:continue
        yaw=angle+u(-.28,.28)
        if pose:yaw+=pi if i and r.random()<.55 else u(-.3,.3)
        elif n>1 and r.random()<.26:yaw+=.57 if side<0 else -.57
        g=photo if pose and i==0 and r.random()<.38 else r.choice(walk) if i==0 and not pose and r.random()<.64 else bag[i%len(bag)]
        if g==last:g=next(m for m in bag if m!=last)
        last=g
        h=u(.928,1.059);w=h*u(.944,1.064)
        o=put(plaza,g,(a,c,z-.001),yaw+pi/2,'Walk | '+kind)
        o.scale=(w,w,h);o.cycles.use_camera_cull=True
        remember(a,c);stats[kind]+=1

def path(p,q,count,spread,kind):
    dx,dy=q[0]-p[0],q[1]-p[1];angle=atan2(dy,dx)
    for _ in range(count):
        t=r.random();off=r.gauss(0,spread)
        x=p[0]+dx*t-off*sin(angle);y=p[1]+dy*t+off*cos(angle)
        party(x,y,angle+(pi if r.random()<.43 else 0),r.choice([1,2,2,2,3,3,4,6,9]),kind)

for d in (-1,1):
    path((d*84,-66.9),(d*10,-66),66,1.52,'Golden Water')
    path((d*166,-146),(d*12,-148),91,3.1,'Chang An')
    path((d*151,-178),(d*18,-195),49,5,'North promenade')
    path((d*12,-192),(d*31,-418),84,8,'Axis')
    path((d*91,-224),(d*85,-391),47,4.8,'Garden')
    path((d*150,-209),(d*148,-439),68,4.2,'Colonnades')
    path((d*145,-396),(d*22,-428),47,5,'Crossing')
    path((d*16,-426),(d*85,-514),28,5,'Monument')
    path((d*86,-511),(d*26,-569),49,4,'Memorial')
    path((d*6,-542),(d*135,-528),31,4,'South promenade')
    for _ in range(36):
        x=d*u(14,106);y=u(-210,-154)
        party(x,y,atan2(-y,-x),r.choice([2,3,4,6,11]),'Photographs',True)
    for _ in range(15):
        x=d*u(20,130);y=u(-415,-222)
        party(x,y,atan2(-y,-x),r.randint(5,17),'Excursion',True)
for _ in range(114):
    if r.random()<.47:x,y=u(-34,34),-204-abs(r.gauss(0,2.15))
    else:x,y=r.choice([-1,1])*(34+abs(r.gauss(0,2.24))),u(-201,-140)
    party(x,y,atan2(-174-y,-x),r.choice([2,3,3,4,6]),'Flag terrace',True)
print('PEOPLE',len(plaza.objects),stats,flush=True)

# Tint the upper clothing only. The existing generated-height mask keeps faces unchanged.
palette=[(.112,.16,.23),(.21,.18,.16),(.113,.134,.152),(.27,.39,.44),(.66,.225,.189),(.39,.177,.235),(.205,.351,.246),(.73,.61,.48),(.58,.615,.71),(.9,.83,.76),(.89,.95,.98)]
colors=Random(7358)
for o in plaza.objects:
    o.color=(*colors.choice(palette),1)
    if hypot(o.location.x+37,o.location.y+293)<82 and ('hiker' in o.data.name or 'camera' in o.data.name):
        o.data=colors.choice([g for g in models if 'casual' in g.name or 'walking' in g.name or 'hoodie' in g.name])
for g in models:
    t=g.materials[0].node_tree;nodes=t.nodes;link=t.links.new
    p=nodes['Principled BSDF'];socket=p.inputs['Base Color'];base=socket.links[0].from_socket
    z=next(n for n in nodes if n.type=='SEPXYZ').outputs[2]
    info=next(n for n in nodes if n.type=='OBJECT_INFO')
    top=nodes['Map Range.003'].outputs[0]
    hem=nodes.new('ShaderNodeMapRange');hem.location=(-660,2340);hem.inputs[1].default_value=.34;hem.inputs[2].default_value=.505;link(z,hem.inputs[0])
    mask=nodes.new('ShaderNodeMath');mask.operation='MULTIPLY';mask.location=(-400,2190);link(hem.outputs[0],mask.inputs[0]);link(top,mask.inputs[1])
    tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.location=(-184,2040);link(mask.outputs[0],tint.inputs[0]);link(base,tint.inputs[1]);link(info.outputs['Color'],tint.inputs[2]);link(tint.outputs[0],socket)

# Build one shared city bus mesh. Window band, recessed wheels, low doors and roof plant read at street scale.
def finish(name,color,metal=0,rough=.45):
    m=D.materials.new('Transit | '+name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
paint=finish('blue enamel',(.009,.118,.32),.23,.28);ivory=finish('pale alloy',(.62,.69,.7),.27,.3)
rubber=finish('tyres',(.014,.016,.019),0,.79);trim=finish('frames',(.009,.013,.018),.3,.32)
windows=finish('smoked glass',(.023,.048,.061),.46,.125);alloy=finish('hubs',(.31,.34,.35),.66,.32)
red=finish('red lenses',(.48,.006,.005),.19,.2);amber=finish('yellow plates',(.76,.38,.035),.15,.33)
v=[];f=[];ids=[];materials=[]
def rings(m,a,c):
    if m not in materials:materials.append(m)
    n=len(a);k=len(v);v.extend(a);v.extend(c)
    f.append(tuple(reversed(range(k,k+n))));f.append(tuple(range(k+n,k+2*n)))
    for i in range(n):
        j=(i+1)%n;f.append((k+i,k+j,k+j+n,k+i+n))
    ids.extend([materials.index(m)]*(n+2))
def box(m,x,y,z,w,d,h):
    def rect(l):return [(x+i*w/2,y+j*d/2,l) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    rings(m,rect(z-h/2),rect(z+h/2))
def mesh(name):
    g=D.meshes.new(name);g.from_pydata(v,[],f)
    for m in materials:g.materials.append(m)
    g.polygons.foreach_set('material_index',ids);g.update()
    v.clear();f.clear();ids.clear();materials.clear();return g
box(trim,0,0,.83,11.76,2.24,1.01)
box(paint,0,0,1.251,11.91,2.48,.334)
box(trim,0,0,2.206,11.87,2.466,1.58)
box(ivory,0,0,3.023,11.88,2.49,.164)
box(ivory,-.93,0,3.216,5.65,1.91,.287)
box(alloy,3.5,0,3.15,1.13,1.02,.104)
for d in [-1,1]:
    box(windows,5.942*d,0,2.051,.034,2.334,1.198)
    box(ivory,5.949*d,0,.768,.066,2.45,.694)
    box(paint,5.957*d,0,.4,.08,2.478,.18)
    box(amber,6.002*d,0,.573,.025,.438,.151)
    box(trim,5.998*d,0,.883,.02,1.47,.228)
    for y in (-1,1):box(ivory if d>0 else red,5.993*d,y,.813,.046,.287,.203)
    for x0,x1 in [(-5.92,-4.07),(-2.83,2.36),(3.62,5.92)]:
        box(ivory,(x0+x1)/2,1.177*d,.747,x1-x0,.128,.689)
        box(paint,(x0+x1)/2,1.191*d,.431,x1-x0,.131,.222)
    for x in (-3.45,2.99):
        for rad,depth,length,m in [(.503,1.032,.32,rubber),(.31,1.19,.062,alloy),(.209,1.224,.027,trim),(.134,1.241,.039,alloy)]:
            def rim(y):return [(x+rad*cos(tau*j/32),y,.503-rad*sin(tau*j/32)) for j in range(32)]
            rings(m,rim(depth*d-length/2),rim(depth*d+length/2))
    for i in range(9):
        x=-5.247+1.306*i
        if d<0 and i in [4,8]:
            box(trim,x,-1.254,1.568,1.246,.05,2.402)
            for j in [-1,1]:box(windows,x+j*.292,-1.286,1.7,.518,.02,1.926)
        else:
            box(windows,x,d*1.24,2.117,1.24,.022,1.26)
            box(trim,x,d*1.256,2.438,1.242,.023,.036)
    box(trim,5.536,d*1.352,2.591,.079,.34,.059)
    box(trim,5.552,d*1.517,2.441,.201,.115,.356)
    for j in range(20):box(trim,-3.25+.079*j,d*.958,3.221,.032,.02,.154)
bus=mesh('Transit | twelve metre low floor')
fleet=D.collections['77 | Chang An | afternoon street life']
road=D.objects['East and west roads'].data
for face in road.polygons:
    if face.area>10000:face.material_index=1
cars=[o for o in fleet.objects if o.location.y>-137]
pool=sorted({o.data for o in cars if 'Fleet' not in o.data.name},key=lambda g:g.name)
r=Random(8182);lanes=defaultdict(list)
def lane(y):return round((y+104)/4.5-.5)
for o in cars:lanes[lane(o.location.y)].append(o)
assert len(lanes)==12
for k,vehicles in sorted(lanes.items()):
    direction=1 if k<0 else -1;center=-104+(k+.5)*4.5
    speed=u(8.9,10.9)+.48*(5-abs(k))
    def spawn(g,x):
        half=6.04 if g==bus else 2.59
        if k<=-4 and -121<x<-72:return False
        if k<=-4 and 60<x<113:return False
        if any(abs(x-o.location.x)<half+(6.04 if o.data==bus else 2.64)+3.85 for o in vehicles):return False
        o=put(street,g,(x,center+u(-.163,.163),.005),pi if k>=0 else 0,'Transit | city service' if g==bus else 'Avenue | through traffic')
        if g==bus:
            bev=o.modifiers.new('Formed panels','BEVEL');bev.width=.039;bev.segments=3;bev.limit_method='ANGLE';bev.harden_normals=True
        else:o.scale=(u(.967,1.03),)*3
        vehicles.append(o);return True
    if k in [-6,-5,4,5]:
        for target in {-6:[-244,176],-5:[-134,284],4:[-202,126],5:[53,-337]}[k]:
            for offset in (0,13,-13,26,-26,39,-39):
                if spawn(bus,target+offset):break
    if k in (-4,-2,0,2,5):
        x={-4:8.6,-2:-11.2,0:1.8,2:10.7,5:-6.1}[k]
        spawn(pool[k%len(pool)],x)
    x=-461+u(0,49)
    while x<462:
        for _ in range(r.choice([2,2,3,4,5])):
            if abs(x)>88 or k not in [-6,-5] or x<-46 or x>52:spawn(r.choice(pool),x)
            x+=u(14,29)
        x+=u(41,107)
    for o in vehicles:
        o['lane']=k;o['speed_mps']=direction*speed
        fc=o.driver_add('location',0);fc.driver.expression=f'{o.location.x:.7f}+({direction*speed:.6f})*(frame-1)/24'
        o.cycles.use_camera_cull=True
print('TRAFFIC',len(street.objects),bus.users,flush=True)

# Keep the kerb line continuous under the pedestrians, including the outside of the seven bridges.
for x in (-108,108):box(D.materials['Paving'],x,-66.04,-.038,94,10.77,.124)
put(edges,mesh('Promenade | outer pavements'),(0,0,0))
metal=finish('warm railings',(.287,.189,.075),.54,.425)
for z in (.176,.865,1.02):box(metal,0,0,z,2.5,.036,.04)
for j in range(15):box(metal,-1.155+j*.165,0,.521,.02,.02,.689)
box(metal,-1.25,0,.56,.063,.062,1.09);box(metal,-1.25,0,.063,.21,.232,.126)
rail=mesh('Promenade | bronze sections')
for j in range(-61,61):
    put(edges,rail,(2.5*j+1.25,-71.13,.03))
    put(edges,rail,(2.5*j+1.25,-136.97,0))
for j in range(-13,13):put(edges,rail,(2.5*j+1.25,-201.97,0))
for d in (-1,1):
    for j in range(26):put(edges,rail,(d*32.5,-200.72+2.5*j,.001),pi/2)
D.objects['Median | arched pickets'].data.materials[0]=metal
stone=D.materials['Marble'];wall=D.materials['Lime plaster | gate wall']
for o in list(s.objects):
    if not o.name.startswith(('Mixed garden canopy','Courtyard tree')):continue
    if 66<abs(o.location.x)<217 and -35<o.location.y<-19:o.location.y+=29
# Two pairs of receding stands with split stair aisles and limestone parapets.
steps=D.materials['Granite'];seat=finish('terrace seating',(.186,.041,.025),.08,.49)
box(wall,0,5.72,2.705,64,.56,5.41)
for j in range(13):
    y=-5.54+j*.87;h=.52+j*.355
    box(steps,0,y,h*.5,63.72,.87,h)
    for x in (-24,-8,8,24):
        box(seat,x,y+.137,h+.172,14.02,.37,.345)
        box(wall,x,y+.328,h+.332,14.02,.074,.381)
    for d in (-1,1):
        box(wall,d*31.9,y,(h+.66)*.5,.44,.87,h+.66)
        box(stone,d*31.9,y,h+.68,.53,.87,.086)
for x in (-24,-8,8,24):
    box(wall,x,-6.03,.61,14.33,.35,1.22)
    box(stone,x,-6.03,1.263,14.51,.422,.086)
box(stone,0,5.72,5.43,64.25,.72,.153)
stand=mesh('Tribune | terraced bays')
for d in (-1,1):
    for x in (102,177):put(edges,stand,(d*x,-26.15,.057))
def pole(z,h,low,high):
    def ring(r,z):return [(r*cos(i*tau/20),r*sin(i*tau/20),z) for i in range(20)]
    rings(alloy,ring(low,z),ring(high,z+h))
pole(.01,1.55,.65,.56);pole(1.56,26.75,.436,.235)
for j in range(6):
    a=tau*j/6;co,si=cos(a),sin(a)
    for k in range(4):
        z=28.51+k*.654
        for i in (-1,0,1):
            x=1.64*co-.599*i*si;y=1.64*si+.599*i*co
            box(alloy,x,y,z,.51,.46,.553)
            box(trim,x+.18*co,y+.18*si,z,.35,.32,.412)
    pole(28.13+.618*j,.082,2.03,2.03)
pole(31.35,1.27,.055,.027)
tower=mesh('Square | floodlight crowns')
for d in (-1,1):
    for y in (-406,-522):put(edges,tower,(d*87.5,y,0))
for d in (-1,1):
    for j in range(25):
        g=D.collections['Tree source '+str(r.randrange(4))]
        o=put(edges,None,(d*(141+9.26*j+u(-1,1)),(8 if j<9 else -27)+u(-3.5,3.5),-.066),u(0,tau),'Avenue | plane tree')
        o.instance_type='COLLECTION';o.instance_collection=g;o.scale=(u(1.04,1.47),)*3

# Staggered low-rise blocks behind Zhengyangmen, clear of both historic gate towers.
glass=D.materials['Recessed window glass'];brick=D.materials['Blue-grey brick']
for row in range(3):
    x=-916+u(0,53)
    while x<925:
        w=u(28,68);depth=u(24,43);levels=r.randint(3,7)+row*2
        x+=w*.5+u(8,38);y=-942-99*row+u(-22,22);h=levels*3.27+.84
        stone=D.materials['Street masonry '+str(r.randrange(5))]
        box(stone,x,y,h/2-.21,w,depth,h+.42)
        box(brick,x,y,h+.117,w+.74,depth+.74,.287)
        box(stone,x+u(-.28,.24)*w,y,h+1.43,w*.247,depth*.375,2.86)
        for fno in range(levels):
            z=2.3+3.27*fno
            box(glass,x,y+depth/2,z,w-2,.23,1.665)
            for d in [-1,1]:box(glass,x+d*w/2,y,z,.163,depth-1.5,1.665)
        for j in range(1,int(w/3.6)):
            box(stone,x-w/2+j*3.6,y+depth/2,h*.5,.795,.46,h)
        x+=w*.5
put(edges,mesh('South | distant roofline and side streets'),(0,0,0))

# Replace the finite box's two sharp corners on the horizon with a continuous oblate boundary.
air=D.objects['17 | Air perspective | Dry winter air']
bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=112,v_segments=56,radius=1)
for pt in bm.verts:pt.co=V((pt.co.x*3240,pt.co.y*3240,pt.co.z*563-60))
bm.to_mesh(air.data);bm.free();air.data.update()
for cam in D.cameras:
    if cam.type=='PERSP':cam.clip_end=max(5200,cam.clip_end)
sun=D.objects['Sun | late afternoon'].data;sun.energy=3.93;sun.angle=.0128
s.world.node_tree.nodes['Background'].inputs[1].default_value=.45
next(n for n in D.materials['Dry winter air'].node_tree.nodes if n.type=='VOLUME_SCATTER').inputs['Density'].default_value=.000255
s.render.use_motion_blur=False
s.frame_set(1);b.context.view_layer.update()
s.view_settings.exposure=s.camera.get('exposure_ev',.5)
D.texts['Material sources'].write('\nShicheng: interpretive weekday traffic, shared low-floor bus, linked walking parties. These are staged architectural figures, not pedestrian animation. Vehicle speeds use 24 fps.\n')
