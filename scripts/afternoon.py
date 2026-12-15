from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(49202)
assert Path(D.filepath).name=='Beijing-Forecourt.blend'
col=group('74 | Gate | painted linen and folded frames')
for name,gloss,r0,r1 in [('panel',.146,.62,.79),('Ivory enamel',.265,.364,.506),('Red enamel',.192,.426,.568),('Folded frame',.273,.402,.589)]:
    m=M[name];p=shader(m);t=m.node_tree
    p.inputs['Specular IOR Level'].default_value=gloss
    pos=node(t,'NewGeometry',-1958,2141).outputs['Position']
    weave=grain(t,mapped(t,pos,(1.58,1.1,.76),-1710,2100),308 if name=='panel' else 112,-1431,2113)
    glossiness=remap(t,weave,.23,.81,r0,r1,-999,2195)
    setlink(t,p.inputs['Roughness'],glossiness)
    if name=='panel':
        tone=node(t,'Gamma',-304,2581);tone.inputs[1].default_value=1.24
        drive(t,tone.inputs[0],p.inputs[0].links[0].from_socket)
        setlink(t,p.inputs[0],mix(t,.78,tone.outputs[0],remap(t,weave,.23,.76,.863,1.1,-933,2627),'MULTIPLY',291,2485))
    n=node(t,'Bump',227,2151);n.inputs['Distance'].default_value=.00018;n.inputs['Strength'].default_value=.286
    drive(t,n.inputs['Height'],weave)
    if p.inputs['Normal'].is_linked:drive(t,n.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],n.outputs[0])
wood=skin('Portrait | burnished edge','93652a','d6ab53',3.1,(.33,.46),.00033,('fine_grained_wood',1.082));shader(wood).inputs['Metallic'].default_value=.45
for u,v,y,w,d in [(2.529,3.145,-19.283,.048,.063),(2.61,3.218,-19.267,.111,.037),(2.704,3.295,-19.292,.052,.087)]:
    for sign in (-1,1):
        box(sign*u,y,10.61,w,d,2*v+w);box(0,y,10.61+sign*v,2*u-w,d,w)
ease(finish('Painted linen | stepped gilt moulding',wood),.006)
for sign in (-1,1):
    for x in (-32,32):
        for j in range(52):
            u=x-16.41+32.82*j/51;z=9.5+sign*1.932
            tube([(u,-19.164,z),(u,-19.176,z)],.015,12)
        for j in range(-5,6):box(x+j*2.96,-19.169,9.5+sign*1.927,.008,.008,.125)
finish('Fascia | fasteners and folded joints','Folded frame',True)

# Keep the axial line open and the closest figure clear of each architectural lens.
col=group('75 | Gate | side passage visitors')
pool=sorted({o.data for o in D.collections['66 | Square | visitors'].objects},key=lambda g:g.name)
assert len(pool)==14
deps=b.context.evaluated_depsgraph_get();positions=[]
for j,axis in enumerate((-29,-14,14,29)):
    order=rng.sample(pool,len(pool))
    for k,y in enumerate((-8.24,-12.73,-15.34,-17.72,-20.89,-22.44,-24.08,-25.23,-27.91,-29.8)):
        if j==1 and k>4:break
        if j==2 and k in (6,8):continue
        x=axis+rng.uniform(-1.01,1.01);y+=rng.uniform(-.24,.24)
        if any((o.location.x-x)**2+(o.location.y-y)**2<22 for o in s.objects if o.type=='CAMERA' and o.location.z<3):continue
        hit,pt,normal,_,support,_=s.ray_cast(deps,V((x,y,.38)),V((0,0,-1)),distance=.6)
        if not hit or pt.z<.012 or pt.z>.074:continue
        z=pt.z-.002;scale=rng.uniform(.934,1.051);angle=(pi if axis>0 else 0)+rng.uniform(-.44,.48)
        positions.append((order[k],(x,y,z),angle,(scale,)*3))
for item in positions:put(*item)
print('Grounded figures',len(positions),flush=True)

# Sharpen grazing light on uneven limestone, with dark inclusions confined to small pores.
for name in ['Carved limestone','Apron | aged limestone','Marble']+[f'Jinshui | deck granite {i}' for i in range(4)]:
    m=M[name];t=m.node_tree;p=shader(m);pos=node(t,'NewGeometry',-1820,4467).outputs['Position']
    sand=grain(t,pos,102,-1438,4261);pits=remap(t,sand,.218,.372,.464,1,-1054,4251)
    silt=grain(t,mapped(t,pos,(1.7,1.9,.412),-1592,4702),3.8,-1254,4733)
    mottled=remap(t,silt,.245,.719,.689,1.054,-855,4710)
    colour=mix(t,.85,p.inputs[0].links[0].from_socket,pits,'MULTIPLY',-483,4519)
    setlink(t,p.inputs[0],mix(t,.61,colour,mottled,'MULTIPLY',-99,4551))
    n=node(t,'Bump',257,4180);n.inputs['Distance'].default_value=.00071;n.inputs['Strength'].default_value=.432
    drive(t,n.inputs['Height'],pits);drive(t,n.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);setlink(t,p.inputs['Normal'],n.outputs[0])

cam=D.objects['Changan | tower and bridges'];cam.location.x=0;cam.rotation_euler=(0,0,0);cam.rotation_euler=V((0,1,0)).to_track_quat('-Z','Y').to_euler();cam.data.lens=32.7
cam.data.shift_y=.112;cam.data.dof.focus_distance=106;cam['exposure_ev']=.48
s.camera=cam;s.view_settings.exposure=cam['exposure_ev'];s.render.filepath='//Stills/ChangAn-Light/'
for screen in D.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.camera=cam;area.spaces.active.overlay.show_overlays=False;area.spaces.active.region_3d.view_perspective='CAMERA'
for o in s.objects:
    if o.select_get():o.select_set(False)
b.context.view_layer.objects.active=cam
target=root/'Tiananmen-ChangAn.blend';b.context.preferences.filepaths.save_version=0
assert not target.exists()
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
assert len(D.collections['21 | Raised characters'].objects)==18 and len(D.collections['75 | Gate | side passage visitors'].objects)>12
assert len([o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Satin | ')])==144
assert s.camera.name=='Changan | tower and bridges' and s.render.engine=='CYCLES'
print('REOPENED',len(s.objects),len(D.images),len(D.cameras),s.render.engine,sum(len(g.polygons) for g in D.meshes if g.users),target.stat().st_size,flush=True)
