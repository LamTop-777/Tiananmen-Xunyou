from pathlib import Path
import bpy as b
import math as m
import random
from mathutils import Vector

root=Path(__file__).resolve().parent
D=b.data
s=b.context.scene
assert Path(D.filepath).name=='Axis-Model-v4.blend'
out=root/'Study-v5'
out.mkdir(exist_ok=True)
rng=random.Random(5718)

def surface(material,scale,grain,depth,tones,variation,rough,streak=False):
    graph=material.node_tree
    def node(kind,x,y):
        a=graph.nodes.new('ShaderNode'+kind)
        a.location=(x,y)
        return a
    link=graph.links.new
    p=graph.nodes.get('Principled BSDF')
    p.location=(600,120)
    graph.nodes.get('Material Output').location=(920,120)
    for key in ('Base Color','Normal','Roughness'):
        for edge in list(p.inputs[key].links):graph.links.remove(edge)
    for a in list(graph.nodes):
        if a.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):graph.nodes.remove(a)
    geo=node('NewGeometry',-1340,190)
    uv=geo.outputs['Position']
    if streak:
        vec=node('VectorMath',-1120,300);vec.operation='MULTIPLY'
        vec.inputs[1].default_value=(1,1,.18)
        link(uv,vec.inputs[0]);uv=vec.outputs[0]
    def noise(f,x,y,coords):
        n=node('TexNoise',x,y);link(coords,n.inputs['Vector'])
        n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=5.5
        n.inputs['Roughness'].default_value=.67
        return n.outputs['Fac']
    field=noise(scale,-890,530,uv)
    fine=noise(grain,-890,-210,geo.outputs['Position'])
    patina=node('MixRGB',-620,490);patina.inputs[0].default_value=variation
    link(field,patina.inputs[1]);link(geo.outputs['Random Per Island'],patina.inputs[2])
    ramp=node('ValToRGB',-362,480);link(patina.outputs[0],ramp.inputs[0])
    for k,color in enumerate(tones):
        e=ramp.color_ramp.elements[k] if k<2 else ramp.color_ramp.elements.new(.5)
        e.position=[.21,.79,.5][k];e.color=tuple((i/255)**2.2 for i in bytes.fromhex(color))+(1,)
    link(ramp.outputs[0],p.inputs['Base Color'])
    mr=node('MapRange',-345,100);mr.inputs[1].default_value=.23;mr.inputs[2].default_value=.77
    mr.inputs[3].default_value=rough[0];mr.inputs[4].default_value=rough[1]
    link(fine,mr.inputs[0]);link(mr.outputs[0],p.inputs['Roughness'])
    for j,(val,distance,strength) in enumerate([(field,depth*3,.16),(fine,depth,.37)]):
        bump=node('Bump',-335+j*225,-265);bump.inputs['Distance'].default_value=distance
        bump.inputs['Strength'].default_value=strength;link(val,bump.inputs['Height'])
        if j:link(prev,bump.inputs['Normal'])
        prev=bump.outputs['Normal']
    link(prev,p.inputs['Normal'])

for name,config in {
    'Marble':(2.2,66,.0021,['988e80','f1ebdf','d2c9ba'],.14,(.41,.79)),
    'Granite':(1.7,110,.0031,['675f56','d0c8b9','a59c8c'],.17,(.53,.84)),
    'Cinnabar':(1.15,49,.0024,['722820','b84a34','a33828'],.02,(.62,.89),True),
    'Lacquer':(7,145,.00031,['581914','aa2d1f','852319'],.06,(.22,.44),True),
    'Rosewood':(18,185,.00042,['281410','80402a','51251a'],.13,(.26,.53),True),
    'Imperial yellow':(3.6,98,.00076,['99531a','e7a032','c77b1d'],.19,(.2,.4)),
    'Glazed roll':(3.1,90,.00052,['a05c1e','eeb440','d9922b'],.12,(.18,.36)),
    'Polished brick':(1.8,97,.00084,['302a2a','66564d','473d39'],.27,(.18,.43)),
    'Gilt bronze':(8,166,.00022,['88602b','f8d383','d69f50'],.08,(.21,.49)),
    'Silk':(12,215,.00028,['910d08','e6361b','be190f'],.02,(.5,.78),True)
}.items():surface(D.materials[name],*config)
for a in D.materials:
    if a.name.startswith('Paving'):surface(a,2.5,74,.0016,['898276','d4ccbf','b5ad9f'],.26,(.46,.74))

stone=D.materials['Marble'];sand=D.materials['Granite']
limestone=stone.copy();limestone.name='Carved limestone'
verts=[];faces=[];slots=[]
def polygon(points,mat):
    n=len(verts);verts.extend(points);faces.append(tuple(range(n,n+len(points))));slots.append(mat)
def solid(a,b,mat=0):
    n=len(verts);k=len(a);verts.extend(a);verts.extend(b)
    faces.extend([tuple(reversed(range(n,n+k))),tuple(range(n+k,n+2*k))]);slots.extend([mat,mat])
    for j in range(k):
        u=n+j;v=n+(j+1)%k;faces.append((u,v,v+k,u+k));slots.append(mat)
def relief(points,x0,x1,mat=0):
    solid([(x0,y,z) for y,z in points],[(x1,y,z) for y,z in points],mat)
def flush(label,width=0):
    col=D.collections.new(label);s.collection.children.link(col)
    g=D.meshes.new(label);g.from_pydata(verts,[],faces)
    for mat in [stone,sand,limestone]:g.materials.append(mat)
    g.polygons.foreach_set('material_index',slots);g.update()
    o=D.objects.new(label,g);col.objects.link(o)
    if width:
        bevel=o.modifiers.new('Dressed edge','BEVEL');bevel.width=width;bevel.segments=2;bevel.angle_limit=.58;bevel.harden_normals=True
        o.modifiers.new('Weighted highlights','WEIGHTED_NORMAL')
    verts.clear();faces.clear();slots.clear()
    return o

for x in (-53,-29,-15,0,15,29,53):
    for sign in (-1,1):
        side=x+sign*(4.5 if x==0 else 3)
        for j in range(48):
            def arch(t,h):return (-47+t,-1.6+1.77*m.sqrt(max(0,1-(t/12)**2))+h)
            a=-12+j*.5+.004;c=a+.492
            relief([arch(a,-.018),arch(c,-.018),arch(c,.263),arch(a,.263)],side-.068,side+.068,2)
        def top(t):return .071+.68*m.sin(m.pi*t/28)**2
        for j in range(14):
            y=-60+2*j
            def point(t,h):return y+t,top(y+t+61)+h
            def rect(l,r,b,t):return [point(l,b),point(r,b),point(r,t),point(l,t)]
            relief(rect(-.896,.896,.27,.63),side-.059,side+.059)
            for h in [.295,.61]:relief(rect(-.908,.908,h-.024,h+.024),side-.078,side+.078,2)
            for u in [-.59,0,.59]:
                for k in range(8):
                    a=k*m.pi/4
                    petal=[point(u+r*m.cos(a+q)*1.54,.451+r*m.sin(a+q)) for r,q in [(.018,0),(.086,-.32),(.136,0),(.086,.32)]]
                    relief(petal,side-.086,side+.086,2)
            for u in [-.29,.29]:
                outline=[point(u+.062*m.cos(k*m.pi/4),.45+.098*m.sin(k*m.pi/4)) for k in range(8)]
                relief(outline,side-.084,side+.084,2)
    flush('06 | Bridge relief %d'%x,.004)

intervals=[(-64,-31.42),(-26.58,-16.42),(-11.58,-3.15),(3.15,11.58),(16.42,26.58),(31.42,64)]
for side in [-1,1]:
    for lo,hi in intervals:
        for j in range(4):
            x=lo;z=.006+j*.302
            while x<hi-.002:
                x2=min(hi,x+(rng.uniform(.6,1.04) if x==lo and j%2 else rng.uniform(1.3,1.86)))
                if hi-x2<.55:x2=hi
                d=18.737+rng.uniform(.0,.012)
                relief([(18.65,z),(d,z),(d,z+.293),(18.65,z+.293)] if side>0 else [(-d,z),(-18.65,z),(-18.65,z+.293),(-d,z+.293)],x+.004,x2-.004,1)
                x=x2
        for j in range(2):
            z=12.74+j*.115
            relief([(side*y,h) for y,h in [(18.45,z),(18.54+j*.06,z),(18.6+j*.06,z+.062),(18.45,z+.062)]][::side],lo,hi,0)
flush('07 | Masonry plinth',.006)

# Preserve hard cap normals while smoothing turned profiles without welding separate parts.
for o in s.objects:
    if o.type!='MESH' or not o.name.startswith(('02 |','02B |','03F','03P','03L')):continue
    if o.data.materials[0].name not in ('Silk','Porcelain','Lacquer','Gilt bronze'):continue
    o.data.set_sharp_from_angle(angle=m.radians(32))
    for poly in o.data.polygons:poly.use_smooth=True

def cam(name,xyz,look,lens):
    c=D.cameras.new(name);o=D.objects.new(name,c);s.collection.objects.link(o);o.location=xyz
    o.rotation_euler=(Vector(look)-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=3500
cam('Carving',(-8.35,-52.4,1.15),(-4.5,-48,.94),55)
cam('Masonry',(-7.6,-26.2,1.85),(-3.5,-18.5,2.79),47)
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.camera=D.objects['Gallery'];s.view_settings.exposure=-1.72;s.cycles.samples=48
s.render.filepath='//Study-v5/';s.render.use_persistent_data=True
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='MATERIAL';space.region_3d.view_perspective='CAMERA'
b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Model-v5.blend'),compress=True)
s.cycles.samples=20
for name in ['Carving','Masonry','Gallery','Bridge','Gate','Hall','Tea','Eaves','Lantern study','Square','Rear','West','East','Gable']:
    s.camera=D.objects[name];s.view_settings.exposure=-.63 if name in ['Tea','Lantern study','Hall'] else -1.72
    s.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
