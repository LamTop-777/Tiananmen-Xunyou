from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(63895)
assert Path(D.filepath).name=='Tiananmen-Springtime.blend'
col=group('77 | Chang An | afternoon street life')
with D.libraries.load(str(root/'Traffic-CC0'/'sources.blend'),link=False) as (src,dst):
    dst.meshes=sorted(n for n in src.meshes if n.startswith('Avenue | '))
models=dst.meshes
assert len(models)==7
notes=D.texts['Material sources'];notes.write('\nStreet life: CC0 1.0 Mint vehicle meshes and packed textures, retouched for distant exterior views. Placement is illustrative.\n')
for g in models:
    label=g.name.split(' | ')[1];notes.write('https://mint.gg/free-3d-models/'+label+'\n')
    m=g.materials[0];m.name='Traffic | '+label;p=shader(m);t=m.node_tree
    p.inputs['Specular IOR Level'].default_value=.32
    tc=node(t,'TexCoord',-2301,1960).outputs['Generated'];xyz=node(t,'SeparateXYZ',-2110,1960);drive(t,xyz.inputs[0],tc)
    # Keep rough rubber low on the body, glaze the glass belt below the roof.
    tire=remap(t,xyz.outputs[2],.117,.324,1.,0.,-1758,2155)
    window=remap(t,xyz.outputs[2],.548,.662,0.,1.,-1758,1802);roof=remap(t,xyz.outputs[2],.857,.972,1.,0.,-1758,1496)
    glass=mix(t,1,window,roof,'MULTIPLY',-1484,1650)
    c=p.inputs[0].links[0].from_socket
    lacquer=mix(t,glass,c,(.19,.238,.279,1),'MULTIPLY',-1086,1790)
    jitter=node(t,'ObjectInfo',-1448,2704).outputs['Random']
    v=remap(t,jitter,0,1,.62,1.07,-1189,2552);setlink(t,p.inputs[0],mix(t,1,lacquer,v,'MULTIPLY',-865,2471))
    rough=mix(t,glass,.271,.145,'MIX',-1049,1494);setlink(t,p.inputs['Roughness'],mix(t,tire,rough,.633,'MIX',-831,1458))
    setlink(t,p.inputs['Coat Weight'],remap(t,tire,0,1,.322,.015,-788,2058));p.inputs['Coat Roughness'].default_value=.173
    g.update()
    assert abs(min(v.co.z for v in g.vertices))<.00003
    print('MODEL',label,len(g.polygons),flush=True)

def shift(name,eye,target,mm,ev):
    c=lens(name,eye,(target[0],target[1],eye[2]),mm,9,ev)
    c.data.shift_y=mm*(target[2]-eye[2])/(36*hypot(target[0]-eye[0],target[1]-eye[1]));return c
main=shift('Capital | west light',(-52.2,-147.9,1.674),(-1,-12,14.32),40.5,.549)
shift('Capital | east walk',(77.3,-162.88,1.672),(5,-9.671,13.233),49.5,.677)
shift('Capital | axial panorama',(0,-165.3,2.19),(0,-12.68,14.123),42.1,.568)
deps=b.context.evaluated_depsgraph_get()
cameras=[o.location.copy() for o in s.objects if o.type=='CAMERA' and o.location.z<4.4]
occupied=[];counts={};previous=None
def add(x,y,a):
    global previous
    if any(hypot(x-q.x,y-q.y)<30 for q in cameras):return
    if any(hypot(x-u,y-v)<5.45 for u,v in occupied):return
    hit,pt,normal,_,surface,_=s.ray_cast(deps,V((x,y,.46)),V((0,0,-1)),distance=.56)
    if not hit or not surface.name.startswith(('04A | Canal and avenue | Mortar','East and west roads')):return
    g=rng.choices(models,[4,1,2,1,3,5,4])[0]
    if previous==g:g=rng.choice([v for v in models if v!=g])
    previous=g;size=rng.uniform(.943,1.024)
    obj=put(g,(x,y,pt.z-.0034),a+rng.uniform(-.007,.007),(size,)*3)
    obj['pavement_z']=pt.z;occupied.append((x,y));counts[surface.name]=counts.get(surface.name,0)+1
for side in (-1,1):
    for lane in range(6):
        x=rng.uniform(-390,-336)
        while x<376:
            y=-104+side*(2.25+lane*4.5)+rng.uniform(-.26,.26)
            if abs(x)>9 and abs(abs(x)-96)>12:add(x,y,pi if side>0 else 0)
            x+=rng.uniform(18,58) if rng.random()<.75 else rng.uniform(62,114)
    for lane in (-8.4,-2.91,2.91,8.4):
        y=rng.uniform(-764,-695)
        while y< -164:
            add(191.25*side+lane+rng.uniform(-.22,.22),y,pi/2 if lane>0 else -pi/2)
            y+=rng.uniform(33,98)
print('TRAFFIC',counts,len(occupied),flush=True)
assert len(occupied)>74 and len(counts)==2
for g in models:assert g.users
for name in ['Capital | west light','Capital | axial panorama','Capital | east walk']:
    cam=D.objects[name];p=cam.matrix_world.inverted();inview=[]
    for o in col.objects:
        x,y,z=p@o.location
        if z<0 and abs(x/z)<18/cam.data.lens:inview.append(round(-z,1))
    print('Visible road depth',name,sorted(inview)[:10],flush=True)
s.camera=main;s.view_settings.exposure=main['exposure_ev'];s.render.filepath='//Stills/Capital/'
for screen in D.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.camera=main
b.context.view_layer.objects.active=main
target=root/'Tiananmen-Capital.blend';b.context.preferences.filepaths.save_version=0
assert not target.exists()
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert len(D.collections['77 | Chang An | afternoon street life'].objects)==len(occupied)
assert not D.libraries and all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.type=='MESH' and o.data.name.startswith('Petunia | curved trumpets') for o in s.objects)==18
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
assert len(D.collections['21 | Raised characters'].objects)==18 and s.render.engine=='CYCLES'
print('REOPENED',len(s.objects),len(D.images),len(D.cameras),sum(len(g.polygons) for g in D.meshes if g.users),target.stat().st_size,flush=True)
