from pathlib import Path
import ast
root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Handwork.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(9511)

# Remove the rectangular modules. The north gate shares some source meshes;
# retain its previous window assemblies and both solid east/west end walls.
col=group('54 | Gatehouse | vermilion linghua')
for ob in list(s.objects):
    if ob.type!='MESH':continue
    if ob.name.startswith('Glass | south lattice'):
        D.objects.remove(ob,do_unlink=True);continue
    if not ob.name.startswith('03W | Lattice and floor'):continue
    m=ob.data.materials[0].name
    if m=='Polished brick':continue
    if m=='Lacquer':
        ob.data=ob.data.copy();cut(ob,lambda x,y,z:8.1<abs(y)<8.99)
    else:D.objects.remove(ob,do_unlink=True)
lac=skin('Red ochre | polished muntins','601a18','852720',3.13,(.278,.487),.00033,('fine_grained_wood',1.81),.053)
shader(lac).inputs['Coat Weight'].default_value=.162
width=1.75
for x in (-.821,.821):box(x,0,17.049,.099,.203,6.431)
for z,h in [(13.94,.194),(15.362,.143),(15.54,.119),(18.637,.144),(18.881,.12),(19.606,.125),(20.313,1.29)]:box(0,0,z,1.548,.201,h)
for z,h in [(14.656,1.261),(15.46,.128),(18.762,.135),(19.241,.621)]:box(0,0,z,1.549,.087,h)
frame=mesh('Linghua | panelled leaf',lac,False)
for face in (-1,1):
    for sign in (-1,1):
        for z,h in [(14.656,1.205),(19.241,.534)]:
            box(sign*.741,.073*face,z,.066,.075,h)
            box(0,.073*face,z+sign*(h-.066)/2,1.445,.075,.066)
    for z in (15.6,18.553):box(0,.068*face,z,1.575,.083,.034)
    for x in (-.763,.763):box(x,.068*face,17.084,.041,.083,2.984)
trim=mesh('Linghua | stepped reveals','Rosewood',False)

# Two crossing systems of diagonal tenons, then a quatrefoil at alternating junctions.
def slat(x0,z0,x1,z1,d,w):
    x=x1-x0;z=z1-z0;r=hypot(x,z);dx=w*z/(2*r);dz=-w*x/(2*r)
    rings([[(a-dx,-d/2,h-dz),(a+dx,-d/2,h+dz),(a+dx,d/2,h+dz),(a-dx,d/2,h-dz)] for a,h in [(x0,z0),(x1,z1)]])
pa=.249;pb=.244;z0=15.612
for j in range(12):
    for i in range(6):
        for sign in (-1,1):
            x=(i-3)*pa;z=z0+j*pb
            slat(x,z+(.5-.5*sign)*pb,x+pa,z+(.5+.5*sign)*pb,.064,.028)
for v in (-1,1):box(.371*v,0,17.072,.022,.069,2.938)
sticks=mesh('Linghua | crossed red cedar bars',lac,False)
for i in range(6):
    for j in range(12):
        x=(i-2.5)*pa;z=z0+(j+.5)*pb
        for k in range(4):
            q=k*pi/2
            tube([(x+.052*cos(q)*sin(a)+.023*sin(q)*cos(a),0,z+.052*sin(q)*sin(a)-.023*cos(q)*cos(a)) for a in np.linspace(0,pi,9)],.0101,6)
flowers=mesh('Linghua | carved four-leaf knots',lac)
for face in (-1,1):
    for i in range(6):
        for j in range(12):
            x=(i-2.5)*pa;z=z0+(j+.5)*pb
            bead((x,.033*face,z),(.022,.013,.022),8)
    for sign in (-1,1):
        for z,h in [(14.656,1.117),(19.241,.449)]:
            box(sign*.697,.059*face,z,.009,.014,h)
            box(0,.059*face,z+sign*h/2,1.402,.014,.009)
    for z in (15.468,18.763):box(0,.056*face,z,1.534,.02,.017)
    for i in range(-4,5):
        tube([(.143*i+.068*cos(q)**3,.067*face,19.241+.134*sin(q)**3) for q in np.linspace(0,tau,41)],.006,6)
gilt=mesh('Linghua | gilded hearts and key fret','Mineral gold')
for face in (-1,1):
    for k in range(8):
        a=tau*k/8;bead((.083*cos(a),.115*face,15.365+.083*sin(a)),(.036,.022,.036),9)
    bead((0,.125*face,15.365),(.093,.034,.093),18)
    tube([(0,.142*face,15.371),(0,.217*face,15.371)],.026,10)
    tube([(.097*cos(q),.19*face,15.28+.098*sin(q)) for q in np.linspace(0,tau,37)],.013,9)
handle=mesh('Linghua | bronze ring pull','Bell metal | touched edges')
box(0,0,17.079,1.538,.005,2.961);south=mesh('Linghua | drawn glazing','Drawn window glass',False)
box(0,0,17.079,1.538,.004,2.961);north=mesh('Linghua | paper backing','Translucent mulberry paper',False)
for side in (-1,1):
    for k in range(36):
        x=(k-17.5)*width;y=side*8.6
        for g in [frame,trim,sticks,flowers,gilt]:
            o=put(g,(x,y,0))
            if g in (frame,trim):ease(o,.005)
        put(handle,(x+(.626 if k%2==0 else -.626),y,0))
        put(south if side<0 else north,(x,y-.047*side,0))
    for k in range(10):
        x=(k-4.5)*7;turn(x,side*8.642,[(13.821,.346),(13.922,.35),(14.116,.304),(19.93,.303),(20.518,.334)],48)
finish('Bay posts | polished red cedar',lac,True)
for side in [-1,1]:
    for k in range(10):
        x=(k-4.5)*7
        for z in (14.106,19.576,19.673):turn(x,side*8.642,[(z,.311),(z+.021,.312)],48)
finish('Bay posts | foil rings','Mineral gold',True)

# Scale each lantern around its own suspension centre, leaving all ceiling attachment points intact.
from mathutils import Matrix
lamps=[c for c in D.collections if c.name.startswith('03L | Lantern ')]
assert len(lamps)==17
for c in lamps:
    obs=[o for o in c.objects if o.type=='MESH']
    body=next(o for o in obs if o.data.materials[0].name=='Amber glass')
    x,y,z=sum((V(v) for v in body.bound_box),V())/8
    main=abs(x)<1.0;k=(2.8 if main else 2.2)/max(o.dimensions.x for o in obs)
    assert 1.05<k<2
    print('Lantern',c.name,tuple(round(q,2) for q in (x,y,z)),round(k,3),flush=True)
    for o in obs:
        if o.data.users>1:o.data=o.data.copy()
        o.data.transform(Matrix.Translation((x,y,z))@Matrix.Diagonal((k,k,1.074 if main else 1.255,1))@Matrix.Translation((-x,-y,-z)))
        o.data.update()
for ob in s.objects:
    if ob.type=='LIGHT' and ob.name.startswith('Lattice | sky return'):
        ob.visible_glossy=False
        ob.visible_camera=False
        ob.data.energy*=1.07
        ob.data.spread=radians(139)
        ob.location.y*=1.037
glass=M['Drawn window glass'];p=shader(glass);p.inputs['Roughness'].default_value=.113
for n in glass.node_tree.nodes:
    if n.type=='MIX_SHADER':n.inputs[0].default_value=.116
for name in ('Lacquer','Red ochre | polished muntins'):
    p=shader(M[name]);p.inputs['Specular IOR Level'].default_value=.255
p=shader(M['Amber glass']);p.inputs['Emission Strength'].default_value*=.586
for name in ('Tower hall','Hall','Under lanterns','Reading corner','Porcelain'):
    ob=D.objects[name];ob['exposure_ev']=ob.get('exposure_ev',1.83)+.09
lens('South gallery | lattice',(-21.169,-12.91,15.744),(-20.28,-8.625,16.719),34,5.6,1.27)
lens('Hall | screen',(-6.044,-5.236,15.797),(-4.562,-8.6,16.537),50,6.3,2.14)
s.camera=D.objects['Jinshui | procession'];s.view_settings.exposure=s.camera['exposure_ev']
s.render.filepath='//Stills/';s.render.resolution_percentage=100;s.cycles.samples=128;s.render.image_settings.color_depth='16'
D.texts['Material sources'].write('\nLinghua screens and fittings: visual reconstruction. Leaf counts, lantern dimensions and joinery are design assumptions, not verified survey measurements.\n')
b.context.preferences.filepaths.save_version=0;target=root/'Axis-Linghua.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert len(D.collections['20 | Carved lotus and vines'].objects)==196 and len(D.collections['21 | Raised characters'].objects)==18
assert len([o for o in s.objects if o.name.startswith('Flying silk | ') and o.dimensions.x<3.5])==8
assert not D.actions and s.render.engine=='CYCLES'
print('REOPENED',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
check=compile((root/'inspect_axis.py').read_text(encoding='utf8'),'inspect_axis.py','exec')
sys.argv=['blender','--','35','18','Hall | screen','South gallery | lattice','Tower hall','Reading corner','Jinshui | procession','Under lanterns','Imperial Way']
exec(check)
sys.argv=['blender','--','100','56','Jinshui | procession','Tower hall','South gallery | lattice','Under lanterns']
exec(check)
