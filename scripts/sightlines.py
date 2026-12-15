import ast
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(8234)
assert Path(D.filepath).name=='Tiananmen-Capital.blend'
lamps=[o for o in s.objects if o.name.startswith(('Cotton 13 |','Lotus 9 |')) and -150<o.location.y<0 and abs(o.location.x)<115]
assert lamps
col=D.collections['77 | Chang An | afternoon street life']
cars=list(col.objects)
def frame(cam,x,y,z,aim,h,mm):
    eye=V((x,y,z));delta=V((aim,-15,z))-eye
    cam.location=eye;cam.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
    cam.data.lens=mm;cam.data.shift_y=(h-z)*mm/(36*delta.length);cam.data.dof.focus_distance=delta.length
    b.context.view_layer.update()
    def span(points):
        ndc=[world_to_camera_view(s,cam,V(pt)) for pt in points]
        return min(p.x for p in ndc),max(p.x for p in ndc),min(p.z for p in ndc)
    a,c,_=span([(u,-19.27,9.5) for u in [-49,49]]+[(u,-13,21) for u in [-39,39]])
    clear=1
    for o in lamps:
        l,r,d=span([o.matrix_world@V(p) for p in o.bound_box])
        if d>0:clear=min(clear,max(a-r,l-c))
    print(cam.name,'eye',x,y,'span',round(a,3),round(c,3),'lamp margin',round(clear,4),flush=True)
    return clear>.009 and a>.017 and c<.983 and all((o.location-eye).length>31 for o in cars)
west,front,east=[D.objects['Capital | '+n] for n in ('west light','axial panorama','east walk')]
for cam,side,y,mm in [(west,-1,-148.6,43.3),(east,1,-157.23,46.9)]:
    assert any(frame(cam,side*x,y,1.673,side*3.2,14.32,mm) for x in [34.7,32.8,30.2,28,26,23,18])
assert frame(front,0,-165.3,2.025,0,14.57,48.2)
deps=b.context.evaluated_depsgraph_get()
for cam in (west,front,east):
    for target in [(0,-19.4,10.6),(0,-13.1,24.5),(-34,-12.7,28),(34,-12.7,28)]+[(x,-19.3,9.5) for x in range(-48,49,2) if abs(x)>15]:
        ray=V(target)-cam.location
        hit,pt,_,_,o,_=s.ray_cast(deps,cam.location,ray.normalized(),distance=ray.length-.03)
        if hit:
            assert o not in lamps
            if abs(target[0])<1:print('CENTRE',cam.name,o.name,pt,flush=True)
models=sorted({o.data for o in cars},key=lambda g:g.name)
print('Motor pool',[g.name for g in models],flush=True)
eyes=[o for o in s.objects if o.type=='CAMERA' and o.location.z<4.4]
def intrudes(cam,x,y):
    v=cam.matrix_world.inverted()@V((x,y,.8))
    return v.length<6 or (v.length<30.1 and v.z<0 and abs(v.x)<2.65-v.z*18/cam.data.lens)
for x,y,i in [(-16.3,-88.19,4),(18.37,-83.93,0),(-28.49,-110.72,1),(33.67,-97.3,6),(-44.19,-97.18,2),(49.24,-115.26,3),(-59.13,-83.78,5),(67.23,-88.19,1),(-21.7,-83.74,5),(23.9,-92.74,6),(-32.8,-101.77,0),(-12.4,-83.76,2),(16.21,-97.36,3),(-20.3,-106.21,1),(-25.72,-115.22,6),(28.87,-119.74,5)]:
    if any(intrudes(q,x,y) for q in eyes) or any(hypot(x-car.location.x,y-car.location.y)<6.28 for car in col.objects):continue
    hit,pt,_,_,o,_=s.ray_cast(deps,V((x,y,.39)),V((0,0,-1)),distance=.5)
    if hit and o.name.startswith('04A | Canal and avenue | Mortar'):
        if x==-28.49:i=5
        vehicle=put(models[i],(x,y,pt.z-.0034),pi if y>-104 else 0);vehicle['pavement_z']=pt.z
        print('Vehicle',x,y,vehicle.name,flush=True)
for cam in (front,west,east):
    print('PROXIMITY',cam.name,min((o.location-cam.location).length for o in col.objects),flush=True)
col=group('78 | Jinshui | crossing the bridges')
people=sorted({o.data for o in D.collections['66 | Square | visitors'].objects},key=lambda g:g.name)
positions=[]
for axis in (-53,-29,-15,15,29,53):
    order=rng.sample(people,len(people))
    for center in (-57.5,-52.7,-48.6,-43.4,-39.3,-35.1):
        if rng.random()<.21:continue
        direction=pi if axis<0 else 0
        lane=rng.uniform(-1.32,1.21);base_y=center+rng.uniform(-1.4,1.4)
        for offset in rng.choice([(-.42,.42),(-.48,.43),(-.82,0,.81),(0,)]):
            x=axis+lane+offset+rng.uniform(-.042,.043);y=base_y+rng.uniform(-.61,.69)
            if any(hypot(x-q.location.x,y-q.location.y)<7.4 for q in eyes) or any(hypot(x-a,y-c)<.75 for a,c in positions):continue
            hit,pt,n,_,obj,_=s.ray_cast(deps,V((x,y,3.2)),V((0,0,-1)),distance=3.4)
            if not hit or not obj.name.startswith('Jinshui | individual pavers'):continue
            if not order:order=rng.sample(people,len(people))
            model=order.pop();scale=rng.uniform(.921,1.042);angle=direction+rng.uniform(-.41,.42)
            soles=sorted((v.co for v in model.vertices if v.co.z<.071),key=lambda p:p.z)
            floor=[]
            for point in soles[::max(1,len(soles)//32)]:
                xx=x+scale*(point.x*cos(angle)-point.y*sin(angle));yy=y+scale*(point.x*sin(angle)+point.y*cos(angle))
                ok,contact,_,_,paver,_=s.ray_cast(deps,V((xx,yy,3.2)),V((0,0,-1)),distance=3.4)
                if ok and paver==obj:floor.append(contact.z-point.z*scale)
            if not floor:continue
            person=put(model,(x,y,max(floor)-.0032),angle,(scale,)*3);person['bridge_axis']=axis
            positions.append((x,y))
print('BRIDGE GUESTS',len(positions),flush=True)
col=group('79 | Avenue | repairs and traffic wear')
def scalar(t,op,a,b,x,y):
    v=node(t,'Math',x,y);v.operation=op;drive(t,v.inputs[0],a);drive(t,v.inputs[1],b);return v.outputs[0]
m=M['Avenue | worn asphalt'];p=shader(m);t=m.node_tree;geo=node(t,'NewGeometry',-1356,2302).outputs['Position']
split=node(t,'SeparateXYZ',-1110,2387);drive(t,split.inputs[0],geo)
skew=grain(t,mapped(t,geo,(.041,.22,1),-1123,1931),1,-918,1881)
skew=remap(t,skew,.25,.76,-.16,.16,-660,1939)
along=scalar(t,'ADD',split.outputs[1],104,-884,2321);along=scalar(t,'ADD',along,skew,-606,2299)
lane=scalar(t,'PINGPONG',along,2.25,-412,2299);delta=scalar(t,'SUBTRACT',lane,1.46,-190,2299)
track=remap(t,scalar(t,'ABSOLUTE',delta,0,12,2270),.045,.565,1,0,225,2264)
band=remap(t,split.outputs[1],-134.2,-131.8,1,0,-135,1577)
edge=remap(t,split.outputs[1],-76,-73.8,0,1,-135,1337);dust=scalar(t,'MAXIMUM',band,edge,118,1462)
rubber=grain(t,mapped(t,geo,(.162,3.55,1),6,1908),1,234,1893)
wear=scalar(t,'MULTIPLY',track,remap(t,rubber,.22,.81,.026,.39,452,1865),498,2235)
base=p.inputs[0].links[0].from_socket
variation=remap(t,grain(t,geo,.091,512,1317),.24,.78,.66,1.13,756,1329)
colour=mix(t,1,base,variation,'MULTIPLY',948,1870)
colour=mix(t,wear,colour,(.17,.183,.21,1),'MULTIPLY',1190,1991)
setlink(t,p.inputs[0],mix(t,dust,colour,(1.34,1.27,1.17,1),'MULTIPLY',1483,2077))
setlink(t,p.inputs['Roughness'],mix(t,track,p.inputs['Roughness'].links[0].from_socket,.446,'MIX',1535,1603))
paint=skin('Avenue | aged thermoplastic','9e9c8c','efece4',4.18,(.52,.83),.0016,('asphalt_02',2.77))
for name in ['Thermoplastic road markings','Lane stripes | centre','East and west roads']:D.objects[name].data.materials[0]=paint
bitumen=skin('Avenue | sealed joint','26282b','3a3939',15,(.43,.69),.00048)
for i in range(28):
    x=rng.uniform(-118,118);y=rng.uniform(-135.82,-72.21);angle=rng.choice((0,pi/2))+rng.uniform(-.12,.12);points=[]
    for j in range(rng.randint(22,101)):
        x+=.1*cos(angle)+rng.uniform(-.022,.022);y+=.1*sin(angle)+rng.uniform(-.021,.021)
        if y> -72.2:break
        points.append((x,y,.005))
    if len(points)>3:tube(points,rng.uniform(.006,.014),6)
put(mesh('Bitumen | filled hairline joints',bitumen))
col=group('80 | Monument | stonework and gilding')
stone=skin('Stele | stone flowers','c0bdb4','e4dfd3',3.24,(.54,.81),.0013,('rock_01',1.44),.118)
cut(D.objects['Carved plinths | Marble'],lambda x,y,z:abs(x)<5.57)
cut(D.objects['Stele | floral centres and key borders'],lambda x,y,z:8<z<10.3)
assert len(D.objects['Carved plinths | Marble'].data.vertices)==36
gilt=skin('Inscription | warm gold leaf','be822e','ffcf64',6.4,(.285,.46),.00017)
gold=shader(gilt);gold.inputs['Metallic'].default_value=.732
letters=[o for o in D.collections['30 | Landmark finishing'].objects if o.type=='MESH' and abs(o.location.y+462.266)<.01]
assert len(letters)==8
for o in letters:
    o.location.y=-462.277;o.data.materials[0]=gilt
    edge=o.modifiers.new('Gilt return','BEVEL');edge.width=.0035;edge.segments=3;edge.limit_method='ANGLE'

# Work in a local south-facing stone plane. The raised keel and folded margins cast separate shadows.
def petal(x,z,a,length,width,base,depth,power=.72):
    rows=[]
    for u in np.linspace(.006,.994,9):
        taper=sin(pi*u)**power;row=[]
        for j in range(10):
            q=j*tau/10;v=cos(q);across=width*taper*v*(.67+.48*u)
            along=length*u;lift=base+depth*(.42*sin(pi*u)+.35*u+.32*sin(q)*taper+.21*v*v*taper)
            row.append((x+along*cos(a)-across*sin(a),-lift,z+along*sin(a)+across*cos(a)))
        rows.append(row)
    rings(rows)
def blossom(x,z,r,d,kind):
    for i,(k,scale) in enumerate([(13 if kind==0 else 9 if kind==1 else 17,1),(9,.68),(6,.43)]):
        for j in range(k):
            a=tau*j/k+i*.394+rng.uniform(-.036,.036)
            petal(x,z,a,r*scale*rng.uniform(.94,1.045),r*scale*3.65/k,d+i*r*.112,.34*r,(.49,.95,.66)[kind])
    for j in range(9):
        a=tau*j/9;bead((x+r*.14*cos(a),-d-.46*r,z+r*.14*sin(a)),(.064*r,.09*r,.064*r),7)
    bead((x,-d-.461*r,z),(.117*r,.122*r,.117*r),10)
def mount(g,face,u,z,depth):
    a=face*pi/2
    return put(g,(u*cos(a)+depth*sin(a),-465+u*sin(a)-depth*cos(a),z),a)
for kind,label in enumerate(('Peony','Lotus','Chrysanthemum')):
    for offset,r in ((0,.064),(-.102,.032),(.105,.029)):
        tube([((.603+offset)*cos(a),-.031,(.603+offset)*sin(a)) for a in np.linspace(0,tau,113)],r,10)
    for j in range(15):
        a=tau*j/15+.06*kind
        for sign in (-1,1):
            petal(.584*cos(a),.584*sin(a),a+pi/2+sign*.72,.267,.064,.056,.084)
        if j%3==0:blossom(.584*cos(a),.584*sin(a),.136,.087,kind)
    for j in range(7):
        a=tau*j/7+.21;petal(.1*cos(a),.1*sin(a),a,.397,.119,.009,.096)
    blossom(0,0,.406,.069,kind)
    g=mesh('Garland | '+label,stone)
    if kind==0:
        for face in (0,2):mount(g,face,0,9.272,4.025)
    elif kind==1:
        for face in (0,2):
            for x in (-3.35,3.35):mount(g,face,x,9.272,4.025)
    else:
        for face in (1,3):mount(g,face,0,9.272,5.575)
for side in (0,1):
    width=5.575 if side==0 else 4.025;depth=4.025 if side==0 else 5.575
    anchors=[-width+.08,-3.35,0,3.35,width-.08] if side==0 else [-width+.08,0,width-.08]
    for start,end in zip(anchors,anchors[1:]):
        u=start+(.01 if start==anchors[0] else .54);v=end-(.01 if end==anchors[-1] else .54)
        for j in range(7):
            path=[(u+(v-u)*f,-.05-.041*sin(pi*f)-.018*sin(pi*j/6),.24-(.391+.057*j)*sin(pi*f)-j*.025) for f in np.linspace(0,1,40)]
            tube(path,.044 if j in (0,6) else .036,9)
        for j in range(1,12):
            f=j/12;x=u+(v-u)*f;z=.081-.735*sin(pi*f)
            bead((x,-.082,z),(.035,.048,.054),8)
    for row in (-.805,.804):tube([(-width,-.018,row),(width,-.018,row)],.031,9)
    g=mesh('Festoons | pleated stone drapery',stone)
    for f in (side,side+2):mount(g,f,0,9.27,depth)
for z,w,d,h in [(11.12,4.232,2.798,.034),(11.32,4.232,2.798,.029),(34.153,3.69,2.49,.042),(35.394,4.32,3.124,.043),(35.607,4.32,3.124,.038),(36.56,4.463,3.265,.045),(36.701,4.462,3.264,.031)]:
    tube([(x*w,-465+y*d,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]],h,12)
put(mesh('Stele | rolled mouldings','Granite'))
for face in range(4):
    w,d=(4.115,2.92) if face%2==0 else (2.92,4.115)
    for i in range(2):
        side=1-2*i
        for j in range(8):
            path=[]
            for a in np.linspace(0,pi*3.8,44):
                r=.133-.0098*a
                path.append((side*((j+.5)*w/8+r*sin(a)),-.018,r*cos(a)))
            tube(path,.017,7)
    mount(mesh('Stele | cloud scroll frieze','Granite'),face,0,36.03,d)
for sign in (-1,1):
    for j in range(27):
        q=-1+j/13
        tube([(q*(4.445-2.31*f),-465+sign*(3.25-2.315*f),36.77+f) for f in np.linspace(0,1,9)],.033,9)
    for j in range(1,14):
        q=-1+j/7
        tube([(sign*(4.445-2.31*f),-465+q*(3.25-2.315*f),36.77+f) for f in np.linspace(0,1,9)],.031,9)
put(mesh('Stele | hipped crown and corner ridges','Granite'))
for n in ('Stele | Granite','Stele | Marble','Carved plinths | Marble'):
    ob=D.objects[n];edge=ob.modifiers.new('Stone arris','BEVEL');edge.width=.012;edge.segments=3;edge.harden_normals=True
mon=lens('Stone | tribute',(19.8,-372.1,4.17),(0,-465,4.17),45,9,1.04)
mon.data.shift_y=45*(17.92-4.17)/(36*hypot(19.8,92.9))
lens('Stone | festoons',(2.93,-454.98,8.51),(.54,-460.974,9.246),61,9,1.25)
for mat in M:
    if not mat.name.startswith(('Hexi | mineral paint','Fired glaze | kiln','Flag silk | madder','Lime plaster | gate wall')):continue
    p=shader(mat);t=mat.node_tree;socket=p.inputs[0]
    if not socket.is_linked:continue
    if mat.name.startswith('Hexi'):factor=(1.32,1.46,1.44,1)
    elif mat.name.startswith('Flag'):factor=(1.14,.86,.77,1)
    elif mat.name.startswith('Lime'):factor=(.863,.923,.98,1)
    else:
        variation=node(t,'NewGeometry',-811,4296).outputs['Random Per Island']
        factor=remap(t,variation,0,1,.774,1.071,-506,4310)
    setlink(t,socket,mix(t,1,socket.links[0].from_socket,factor,'MULTIPLY',725,4113))
sky=s.world.node_tree.nodes['Background'];sky.inputs[1].default_value=.535
next(n for n in M['Dry winter air'].node_tree.nodes if n.type=='VOLUME_SCATTER').inputs['Density'].default_value=.000286
for cam in (west,front,east):cam['exposure_ev']=.517
s.camera=front;s.view_settings.exposure=front['exposure_ev'];s.render.filepath='//Stills/Beijing-Afternoon/'
for screen in D.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.camera=front;area.spaces.active.region_3d.view_perspective='CAMERA'
b.context.view_layer.objects.active=front;b.context.view_layer.update()
assert len([o for o in col.objects if o.name.startswith('Garland |')])==8
assert all(min((ob.matrix_world@V(v)).y for v in ob.bound_box)<-462.301 for ob in letters)
D.texts['Material sources'].write('\nMonument: eight floral garlands, pleats, stone mouldings and crown are interpretive carvings, not scans. People and vehicles are illustrative, intended for architectural distances.\n')
s.cycles.samples=96;s.cycles.adaptive_threshold=.009;s.render.use_persistent_data=False
target=root/'Tiananmen-Afternoon.blend';assert not target.exists()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target))
D=b.data;s=b.context.scene
assert s.render.engine=='CYCLES' and s.camera.name=='Capital | axial panorama'
assert not D.libraries and not D.actions and all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len([o for o in s.objects if o.name.startswith('Garland |')])==8
assert sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum(o.type=='MESH' and o.data.name.startswith('Satin | ') for o in s.objects)==144
print('PACKED',target.stat().st_size,len(s.objects),len(D.images),len(D.cameras),sum(len(g.polygons) for g in D.meshes if g.users),flush=True)
