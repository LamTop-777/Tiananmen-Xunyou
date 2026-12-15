import bpy as b
import numpy as np
from math import sin,cos,radians,pi,hypot,floor
from random import Random
from collections import defaultdict

D=b.data;s=b.context.scene;r=Random(44517)
def drive(o,index,formula):
    fc=o.driver_add('location',index);fc.driver.expression=formula
def periodic(x,speed,phase,mid,span,amp):
    move=f'{x:.6f}+({speed:.6f})*(frame-1)/24+{amp}*(sin(frame*.027+{phase:.6f})-sin(.027+{phase:.6f}))'
    # The time sample is constant for the whole exposure at the off-set wrap.
    t=f'{x:.6f}+({speed:.6f})*(floor(frame+.5)-1)/24'
    return f'{move}-{span}*floor((({t})-({mid})+{span/2})/{span})'
lanes=defaultdict(list)
for name in ['77 | Chang An | afternoon street life','98 | Shicheng | through traffic']:
    for o in D.collections[name].objects:
        if 'lane' in o:lanes[o['lane']].append(o)
        else:
            sign=1 if sin(o.rotation_euler.z)>0 else -1
            drive(o,1,periodic(o.location.y,sign*7.71,r.random()*6,-460,614,.26))
assert len(lanes)==12
low=1e3
for lane,stream in lanes.items():
    stream.sort(key=lambda o:o.location.x);prev=None
    for coach in list(stream):
        if coach.data.name!='Transit | twelve metre low floor' or not -161<coach.location.x<-79 or lane>=0:continue
        gap=next((i for i in range(len(stream)-1) if stream[i+1].location.x<-192 and stream[i+1].location.x-stream[i].location.x>31),None)
        if gap is not None:
            coach.location.x=.5*(stream[gap].location.x+stream[gap+1].location.x)
    stream.sort(key=lambda o:o.location.x)
    for o in stream:
        if prev and prev.data==o.data and 'Fleet' not in o.data.name and o.data.name.startswith('Avenue |'):
            choices=[g.data for g in stream if g.data!=o.data and 'Fleet' not in g.data.name and g.data.name.startswith('Avenue |')]
            if choices:o.data=r.choice(choices)
        expr=periodic(o.location.x,o['speed_mps'],r.random()*6,0,1010,.63)
        o.animation_data.drivers[0].driver.expression=expr
        if prev:low=min(low,o.location.x-prev.location.x-(prev.dimensions.x+o.dimensions.x)/2)
        prev=o
assert low>3
print('MINIMUM SPACING BOUND',round(low-4*.63,3),'m',flush=True)

vis=D.collections['97 | Shicheng | walking parties']
actors=D.collections.new('Xunyou | strolling couples');s.collection.children.link(actors)
models=sorted({o.data for o in vis.objects if 'casual' in o.data.name or 'middle-aged' in o.data.name or 'white-t-shirt' in o.data.name},key=lambda g:g.name)
def make_stride(src,index):
    g=src.copy();g.name='Moving | '+src.name
    o=D.objects.new(g.name,g);actors.objects.link(o);o.shape_key_add(name='Rest')
    xyz=np.empty(3*len(g.vertices),'f');g.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
    x,y,z=xyz.T;h=z/z.max();side=np.tanh(x*48);leg=np.clip((.493-h)/.41,0,1);arm=np.clip((abs(x)-.141)/.083,0,1)*np.clip((.81-h)*4.4,0,1)*np.clip((h-.35)*13,0,1)
    phase=index*1.319;speed=.86+.059*index;cycle=2*pi*speed/(24*1.17)
    for j in range(12):
        t=j*pi/6;pose=xyz.copy();stride=sin(t)*side;swing=cos(t)*side
        pose[:,1]+=stride*(.246*leg-.145*arm)-.069*np.maximum(0,-swing)*np.exp(-((h-.245)/.108)**2)
        pose[:,2]+=.078*leg*np.maximum(0,-swing)**2+.019*(1-leg)*cos(t)**2
        pose[:,0]+=.014*(1-leg)*cos(t)
        k=o.shape_key_add(name='Step %02d'%j,from_mix=False);k.data.foreach_set('co',pose.astype('f').ravel())
        k.driver_add('value').driver.expression=f'max(0,1-fabs(fmod(frame*{cycle*6/pi:.8f}+{18+phase-j:.6f},12)-6))'
    return o,speed
sources=[make_stride(g,i) for i,g in enumerate(models)]
used=set();grid=defaultdict(list)
for c in (vis,D.collections['66 | Square | visitors']):
    for o in c.objects:grid[floor(o.location.x),floor(o.location.y)].append(tuple(o.location.xy))
def free(x,y):return all(hypot(x-a,y-c)>.91 for i in range(floor(x)-1,floor(x)+2) for j in range(floor(y)-1,floor(y)+2) for a,c in grid.get((i,j),()))
for d in [-1,1]:
    for left,right,y,delta in [(38,78,-259,-1),(43,91,-339,1),(136,171,-298,1),(136,171,-410,1),(107,166,-420,-1),(69,121,-478,-1),(7,66,-499,-1)]:
        for _ in range(49):
            x=d*r.uniform(left,right);sy=y+r.uniform(-5,5);src,speed=r.choice(sources)
            if abs(x)<30 and y>-500 and y<-390:continue
            route=[(x,sy+delta*.42*k) for k in range(1+int(speed*60/.42))]
            if not all(free(a,c) for a,c in route):continue
            for a,c in route:grid[floor(a),floor(c)].append((a,c))
            if src in used:o=src.copy();o.animation_data_clear();actors.objects.link(o)
            else:o=src;used.add(src)
            o.rotation_euler.z=pi if delta>0 else 0
            o.location=(x,sy,-.001);o.color=r.choice(list(vis.objects)).color;o.scale=(r.uniform(.96,1.05),)*3
            drive(o,1,f'{sy:.6f}+({delta*speed:.6f})*(frame-1)/24');o.cycles.use_camera_cull=True
for o,speed in sources:
    if o not in used:D.objects.remove(o,do_unlink=True)
print('WALKING FIGURES',len(actors.objects),'shared walk cycles',len(used),flush=True)
assert len(actors.objects)>10
for frame in (1,7,900,1440,1):
    s.frame_set(frame);b.context.view_layer.update()
    for o in used:
        keys=o.data.shape_keys
        assert all(fc.driver.is_valid for fc in keys.animation_data.drivers)
        assert abs(sum(k.value for k in keys.key_blocks[1:])-1)<.001
    print('STRIDE',frame,tuple(round(k.value,3) for k in actors.objects[0].data.shape_keys.key_blocks[1:]),flush=True)
