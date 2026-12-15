from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(709)
assert Path(D.filepath).name=='Beijing-ChangAn.blend'
col=group('73 | South apron | mortar, thresholds and links')
bed=skin('Apron | lime sand','59534e','877e72',21,(.68,.86),.0011,('rock_01',.472))
box(0,-25.916,-.017,126.91,13.998,.062);finish('Apron | recessed pointing',bed)
for j in range(108):
    x=(j-53.5)*1.18
    box(x,-18.719,-.009,1.174,.398,.068)
    box(x,-32.958,-.009,1.174,.074,.069)
ease(finish('Apron | threshold returns',M['Chiselled granite 1']),.003)
for x in (-53,-29,-15,0,15,29,53):
    n=9 if not x else 6
    for i in range(n):
        u=x+(i+.5-n*.5)*.955
        rings([[(u+v*.474,y,z+off) for v,y,z in [(-1,-32.998,.081),(1,-32.998,.081),(1,-32.36,.024),(-1,-32.36,.024)]] for off in (-.093,0)])
ease(finish('Apron | transition slopes',M['Chiselled granite 2']),.004)
for x in (-29,-14,0,14,29):
    w=3.086 if x==0 else 2.352
    for j in range(4):
        u=x+w*(j-1.5)*.5
        rings([[(u+v*(w/4-.003),y,z+off) for v,y,z in [(-1,-18.913,.026),(1,-18.913,.026),(1,-18.5,.044),(-1,-18.5,.044)]] for off in (-.066,0)])
ease(finish('Apron | portal sills',M['Chiselled granite 4']),.0027)

enamel=skin('Apron | warm ivory enamel','b1a586','e4d9af',11,(.38,.58),.00012)
shader(enamel).inputs['Metallic'].default_value=.235
steel=skin('Apron | brushed nickel','837861','c9bda5',73,(.31,.52),.000066)
shader(steel).inputs['Metallic'].default_value=.78
brass=M['Gilt bronze']
for h,r in [(0,.179),(.018,.18),(.036,.161),(.064,.124),(.114,.062),(.132,.047),(.151,.047),(.165,.035),(.666,.034),(.685,.042),(.698,.044),(.719,.038),(.764,.043),(.788,.034),(.804,.014)]:
    if h==0:profile=[]
    profile.append((h,r))
turn(0,0,profile,32);post=mesh('Forecourt | spun stanchion',enamel)
for sign in (-1,1):
    tube([(.048*sign+.018*cos(q),0,.692+.021*sin(q)) for q in np.linspace(0,tau,21)],.0042,7)
for h,r in [(.13,.049),(.158,.041),(.674,.04),(.716,.043),(.763,.045)]:turn(0,0,[(h,r),(h+.005,r)],28)
for j in range(10):
    a=tau*j/10;tube([(.041*cos(a),.041*sin(a),.723),(.044*cos(a),.044*sin(a),.758),(.035*cos(a),.035*sin(a),.784)],.0021,6)
collar=mesh('Forecourt | chain eyes',brass)
floor=.0225
# A catenary with alternating oval links. Instances share meshes on equal-length adjacent runs.
links={}
def strand(span,drop):
    key=round(span,5),drop
    if key in links:return links[key]
    half=(span-.11)*.5;lo=.09;hi=150.
    for _ in range(26):
        a=(lo+hi)*.5
        if a*(cosh(half/a)-1)>drop:lo=a
        else:hi=a
    length=2*a*sinh(half/a);count=round(length/.0317)
    for j in range(count):
        arc=(j+.5)*length/count-length*.5;u=a*asinh(arc/a);f=sinh(u/a)
        v=V((1,0,f)).normalized();side=V((0,1,0));up=v.cross(side);q=j*pi/2+.37+.086*sin(.18*j)
        cross=side*cos(q)+up*sin(q);point=V((u+span*.5,0,.692+a*(cosh(u/a)-cosh(half/a))))
        tube([point+v*(.021*cos(angle))+cross*(.0093*sin(angle)) for angle in np.linspace(0,tau,15)],.00226,5)
    links[key]=mesh('Forecourt | hanging chain '+str(len(links)),steel);return links[key]
def row(start,end,n,drop):
    p=V((*start,floor));q=V((*end,floor));d=(q-p)/n;angle=atan2(d.y,d.x);g=strand(d.length,drop)
    for i in range(n+1):
        here=p+i*d
        for piece in (post,collar):put(piece,here,angle)
        if i<n:put(g,here,angle)
for sign in (-1,1):
    for x1,x2,n in [(3.55,11.07,4),(16.98,26.2,5),(31.91,51.91,10)]:row((sign*x1,-19.936),(sign*x2,-19.936),n,.209)
    for x in (11.92,16.08,26.922,31.078):row((sign*x,-20.54),(sign*x,-32.06),6,.191)
row((-2.84,-19.95),(2.84,-19.95),3,.237)
for sign in (-1,1):
    for x in (4.2,18.5,25.45,32.45):
        box(sign*x,-19.093,.079,.184,.141,.106)
ease(finish('Forecourt | low stone stops',M['Chiselled granite 3']),.007)
print('LINK RUNS',len(links),len(col.objects),flush=True)

# Thin sediment under the projecting base moulding; keep the original coursed stone geometry.
plinth=D.objects['07 | Masonry plinth'];g=plinth.data
if g.users>1:plinth.data=g.copy();g=plinth.data
stone=skin('Apron | aged limestone','96917f','d9d5ca',2.85,(.61,.86),.0022,('rock_01',1.76),.143)
t=stone.node_tree;p=shader(stone);pos=node(t,'NewGeometry',-1931,2025).outputs['Position'];z=node(t,'SeparateXYZ',-1620,1965);drive(t,z.inputs[0],pos)
damp=remap(t,z.outputs[2],.018,.344,.763,0,-1254,1990);streak=grain(t,mapped(t,pos,(2,2,.128),-1700,1535),5.1,-1291,1500)
rain=remap(t,streak,.273,.71,.35,1.09,-941,1648);factor=mix(t,1,damp,rain,'MULTIPLY',-686,1744)
setlink(t,p.inputs[0],mix(t,factor,p.inputs[0].links[0].from_socket,(.373,.319,.264,1),'MULTIPLY',89,1356))
g.materials.append(stone);slot=len(g.materials)-1
for face in g.polygons:
    if face.center.y<0 and face.center.z<1.24:face.material_index=slot

# Use the corollas' existing botanical UVs for lateral veins and edge tint.
for k in (0,1):
    leaf=M['Garden | leaves '+str(k)].copy();leaf.name='Petunia | veined leaf '+str(k);p=shader(leaf);t=leaf.node_tree
    uv=node(t,'TexCoord',-2520,2820).outputs['UV'];xy=node(t,'SeparateXYZ',-2351,2758);drive(t,xy.inputs[0],uv)
    def mathnode(op,a,c,x,y):
        n=node(t,'Math',x,y);n.operation=op;drive(t,n.inputs[0],a);drive(t,n.inputs[1],c);return n.outputs[0]
    x=mathnode('SUBTRACT',xy.outputs[0],.5,-2104,2993);x=mathnode('ABSOLUTE',x,0,-1902,3021)
    central=remap(t,x,.001,.022,1,0,-1592,3255)
    offset=mathnode('MULTIPLY',x,.459,-1686,2787);along=mathnode('SUBTRACT',xy.outputs[1],offset,-1444,2793)
    ribs=mathnode('PINGPONG',along,.074,-1170,2771);ribs=remap(t,ribs,.0001,.0049,.712,0,-923,2781)
    mask=mathnode('MAXIMUM',central,ribs,-635,3067);fall=remap(t,x,.087,.497,1,.112,-1069,3328)
    vein=mathnode('MULTIPLY',mask,fall,-318,2977);original=p.inputs[0].links[0].from_socket
    colour=mix(t,vein,original,rgb('a3a456'),'MIX',41,2863);setlink(t,p.inputs[0],colour)
    for n in t.nodes:
        if n.type=='BSDF_TRANSLUCENT':setlink(t,n.inputs[0],colour)
    bump=node(t,'Bump',-175,2427);bump.inputs['Strength'].default_value=.51;bump.inputs['Distance'].default_value=.00032;drive(t,bump.inputs['Height'],vein)
    drive(t,bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);setlink(t,p.inputs['Normal'],bump.outputs[0])
    for j in range(3):D.meshes['Petunia | trumpet '+str(j)].materials[3+k]=leaf

# Avoid the oblique huabiao blocking the main inscription on the opening architectural view.
def level(name,eye,target,mm,ev):
    straight=(target[0],target[1],eye[2]);c=lens(name,eye,straight,mm,8,ev)
    c.data.shift_y=(target[2]-eye[2])*mm/(36*(V(straight)-V(eye)).length);return c
main=level('Changan | tower and bridges',(-4.13,-124.12,1.719),(0,-11.45,14.29),35.1,.59)
level('Changan | arrival',(8.72,-41.65,1.66),(1.86,-16.5,7.63),23.4,.637)
lens('Changan | limestone and bronze',(7.516,-21.5,1.093),(6.147,-19.948,.596),54,6.3,.709)
s.camera=main;s.view_settings.exposure=main['exposure_ev'];s.render.filepath='//Stills/Forecourt/'
for area in b.context.screen.areas if b.context.screen else []:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
target=root/'Beijing-Forecourt.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
assert sum(o.type=='MESH' and o.data.name.startswith('Satin | ') for o in s.objects)==144
deps=b.context.evaluated_depsgraph_get()
for x in (0,.006,.12,4.0):
    ok,pt,n,idx,o,mat=s.ray_cast(deps,V((x,-22.95,1)),V((0,0,-1)),distance=1.5)
    print('SURFACE',x,pt.z,o.name,flush=True);assert ok and .013<pt.z<.024
print('REOPENED',len(s.objects),len(D.images),len(D.cameras),s.render.engine,flush=True)
