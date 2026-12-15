from pathlib import Path
import ast
root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Beijing-Courts.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(8318)
col=group('59 | Drip tiles and painted rafter ends')
caps=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Tile caps | eight petals')]
ends=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Flying rafter | painted end')]
print('Linked eaves',len(caps),len(ends),flush=True)
assert len(caps)>1400 and len(caps)==len(ends)
fire='Imperial yellow | pooled glaze'
def pendant(x,z,w,h,depth):
    profile=[(-1,.051),(-1,-.181),(-.96,-.348),(-.775,-.506),(-.49,-.696),(-.24,-.85),(0,-1),(.24,-.85),(.49,-.696),(.775,-.506),(.96,-.348),(1,-.181),(1,.051)]
    def contour(f):return [(x+a*w*f,z+(b+.31)*h*f-.31*h) for a,b in profile]
    rings([[(u,y,v) for u,v in contour(f)] for y,f in [(-.056,.881),(-depth+.009,.995),(-depth,.987),(-depth-.004,.914),(-depth+.002,.864)]])
    return contour
def drip(h,dx):
    prof=pendant(.125,-.026+dx,.116,h,.158)
    for ratio,radius in [(.901,.0045),(.763,.0027)]:
        tube([(a,-.161,b) for a,b in prof(ratio)],radius,7)
    for sign in (-1,1):
        tube([(.125+sign*(.049+.041*(1-t)*cos(9*t)),-.166,-.026+dx-h*(.294+.207*(1-t)*sin(9*t))) for t in np.linspace(0,1,23)],.0048,6)
        tube([(.125+.064*sign*sin(t*pi),-.164,-.026+dx-h*(.255+.504*t)) for t in np.linspace(0,1,15)],lambda t:.0026+.003*sin(pi*t),6)
    bead((.125,-.166,-.026+dx-h*.4),(.014,.009,.019),10)
    tube([(0,-.158,0),(0,-.171,0)],.101,32)
    for r in (.086,.097):tube([(r*cos(q),-.179,r*sin(q)) for q in np.linspace(0,tau,41)],.0051,6)
    for i in range(8):
        a=i*tau/8
        tube([(.046*cos(a)+.026*sin(t)*cos(a+.69*cos(t)),-.177-.009*sin(t),.046*sin(a)+.026*sin(t)*sin(a+.69*cos(t))) for t in np.linspace(0,pi,13)],.005,6)
        bead((.075*cos(a+.39),-.177,.075*sin(a+.39)),(.004,.006,.004),6)
    bead((0,-.181,0),(.019,.01,.019),10)
    return mesh('Drip tile | cloud tongue',fire)
forms=[drip(.141,.0),drip(.145,-.001),drip(.138,.002)]
for o in caps:o.data=rng.choice(forms)
box(0,-.011,-.388,.119,.232,.126)
for sign in [-1,1]:
    box(sign*.048,-.132,-.388,.007,.012,.098)
    box(0,-.132,-.388+sign*.048,.098,.012,.007)
for i in range(6):
    a=i*tau/6
    tube([(.033*sin(t)*cos(a+.472*cos(t)),-.134,-.388+.033*sin(t)*sin(a+.472*cos(t))) for t in np.linspace(0,pi,12)],.0027,6)
bead((0,-.137,-.388),(.011,.005,.011),10)
g=mesh('Flying rafter | blue and green cut end','Malachite',False)
g.materials.append(M['Mineral gold']);g.materials.append(M['Painted turquoise'])
for i,p in enumerate(g.polygons):
    if i>=6:p.material_index=2 if i<30 else 1
for o in ends:o.data=g

# Close the corner of each hip with a painted flying beam and a shaped, glazed terminal.
def terminal():
    rows=[]
    for x,r,z in [(-.38,.166,.0),(-.12,.204,.048),(.0,.213,.086),(.09,.213,.115),(.159,.203,.15),(.183,.174,.174),(.195,.144,.179),(.197,.087,.181)]:
        rows.append([(x,r*cos(a),z+.78*r*sin(a)) for a in np.linspace(0,tau,41)[:-1]])
    rings(rows)
    for i in [0,1]:tube([(.178+i*.019,(.192-.028*i)*cos(a),.164+.78*(.192-.028*i)*sin(a)) for a in np.linspace(0,tau,49)],.011,8)
    for j in range(9):
        a=j*tau/9;tube([(.202+.012*sin(t),.104*sin(t)*cos(a+.312*cos(t)),.177+.081*sin(t)*sin(a+.312*cos(t))) for t in np.linspace(0,pi,14)],.008,7)
    bead((.221,0,.177),(.016,.024,.024),11)
    return mesh('Hip | moulded terminal',fire)
top=terminal()
for z,w,h in [(-.203,.347,.227),(-.343,.391,.082),(-.418,.34,.076)]:box(-.484,0,z,1.272,w,h)
beam=mesh('Corner | lacquered beam','Malachite',False)
for side in (-1,1):
    for j in (-1,1):box(-.484,side*.175,-.203+j*.084,1.265,.014,.013)
    for k in range(9):
        u=-.98+k*.117
        tube([(u+.052*cos(t),side*.176,-.202+.048*sin(t)) for t in np.linspace(0,tau,13)],.005,6)
    box(.158,0,-.203+.086*side,.02,.304,.014)
    box(.158,.142*side,-.203,.02,.014,.18)
for i in range(6):
    a=i*pi/3;tube([(.171,.085*sin(t)*cos(a+.401*cos(t)),-.204+.066*sin(t)*sin(a+.401*cos(t))) for t in np.linspace(0,pi,15)],.005,6)
dec=mesh('Corner | gold outline','Mineral gold')
for W,Y,Z in [(37,14.5,22),(34,11.5,26.2)]:
    for side in (-1,1):
        for end in (-1,1):
            q=atan2(side,end);x=W*end
            for y in [side*Y,side*Y+175.5]:
                for part in [top,beam,dec]:
                    o=put(part,(x,y,Z+1.55),q)
                    if part!=top:o.rotation_euler.y=-.367
                    if part==beam:ease(o,.011)

# Separate fine-scale pigment loss from broad colour variation on the outer finish.
for name in ['Lacquer','Red ochre | polished muntins','Huanghuali | rubbed finish','Malachite','Mineral gold']:
    m=M[name];t=m.node_tree;p=shader(m);c=p.inputs[0]
    if not c.is_linked:continue
    pos=node(t,'NewGeometry',-1880,-4739).outputs['Position'];fine=grain(t,mapped(t,pos,(1.4,1.4,.428),-1547,-4682),73,-1290,-4712)
    coarse=grain(t,pos,3.65,-1317,-5124);pock=remap(t,fine,.29,.756,.681,1.159,-946,-4694)
    mark=remap(t,coarse,.267,.814,.354,.841,-900,-5119);existing=c.links[0].from_socket
    setlink(t,c,mix(t,mark,existing,pock,'MULTIPLY',-402,-4651))
    bump=node(t,'Bump',-273,-5018);bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.00038;drive(t,bump.inputs['Height'],fine)
    if p.inputs['Normal'].is_linked:drive(t,bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],bump.outputs[0])
s.camera=D.objects['Tiananmen | elevation'];s.view_settings.exposure=s.camera['exposure_ev']
s.render.resolution_percentage=100;s.cycles.samples=128;s.render.image_settings.color_depth='16';b.context.preferences.filepaths.save_version=0
target=root/'Tiananmen.blend'
if target.exists():raise FileExistsError(target)
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert s.render.engine=='CYCLES' and not D.actions
assert len([o for o in s.objects if 'order' in o and o.name.startswith('Tiananmen | ')])==80
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum(o.name.startswith('Drip tile') or (o.type=='MESH' and o.data.name.startswith('Drip tile')) for o in s.objects)>1400
print('Verified',len(s.objects),len(D.cameras),len(D.images),target.stat().st_size,flush=True)
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.render.use_persistent_data=True;s.cycles.samples=64;s.cycles.adaptive_threshold=.014
out=root/'Stills'/'Tiananmen';out.mkdir(exist_ok=True)
for k,name in enumerate(['Hip | profile','Tiananmen | elevation','Golden Water | west','Lantern hall','Southern gallery','Stonework','Reading corner','Square']):
    s.camera=D.objects[name];s.view_settings.exposure=s.camera.get('exposure_ev',.7);s.render.filepath=str(out/(str(k+1)+'-'+name.replace(' | ','-')+'.png'));b.ops.render.render(write_still=True)
