from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(62941)
assert Path(D.filepath).name=='Tiananmen-Avenues.blend'
street=D.collections['64 | Qianmen | lanes and walled courts']
for o in street.objects:
    x=abs(o.location.x)
    if not 20<x<118:continue
    if o.name.startswith('Hutong | residential compound'):
        o.location.x=copysign(32.5+(x-21)*.88,o.location.x);o.scale.x*=.88
    elif o.name.startswith('Hutong | garden tree'):o.location.x=copysign(32.5+(x-21)*.88,o.location.x)
streetmesh=next(o.data for o in street.objects if o.name.startswith('Qianmen | shade and shopfronts'))
plots={i for f in streetmesh.polygons if f.material_index==13 and abs(f.center.x)<118 for i in f.vertices}
for i in plots:
    v=streetmesh.vertices[i];v.co.x=copysign(32.5+(abs(v.co.x)-21)*.88,v.co.x)
streetmesh.update()
vis=D.collections['66 | Square | visitors']
cameras=[o for o in s.objects if o.type=='CAMERA' and o.location.z<4]
figures=sorted({o.data for o in vis.objects},key=lambda g:g.name)
used={g:[] for g in figures}
for o in list(vis.objects):
    x,y,z=o.location
    if any(hypot(x-c.location.x,y-c.location.y)<28 for c in cameras):
        D.objects.remove(o,do_unlink=True);continue
    def clearance(g):return min((hypot(x-u,y-v) for u,v in used[g]),default=500)
    if clearance(o.data)<31:o.data=max(figures,key=lambda g:min(clearance(g),39)+rng.random()*6)
    used[o.data].append((x,y));o.location.z=-.0016
for g in figures:
    for m in g.materials:
        t=m.node_tree;hue=next(n for n in t.nodes if n.type=='HUE_SAT');base=hue.inputs['Color'].links[0].from_socket
        # Shift cool dyed fabrics without recolouring faces, hair and leather.
        split=node(t,'SeparateColor',-1583,491);drive(t,split.inputs[0],base)
        delta=node(t,'Math',-1291,416);delta.operation='SUBTRACT';drive(t,delta.inputs[0],split.outputs[2]);drive(t,delta.inputs[1],split.outputs[0]);mask=remap(t,delta.outputs[0],.012,.122,0,1,-1094,370)
        value=node(t,'ObjectInfo',-1643,972).outputs['Random'];h=remap(t,value,0,1,.18,.84,-1280,797)
        drive(t,hue.inputs['Hue'],mix(t,mask,.5,h,'MIX',-665,894));hue.inputs['Saturation'].default_value=.739
print('Grounded',len(vis.objects),flush=True)
ball=next(o for o in s.objects if o.name.startswith('Petunia | planted globe') and abs(o.location.x-128.252)<.05 and abs(o.location.y+245.8)<.05)
cam=D.objects['Garden | petal'];cam.location=(126.683,-247.121,1.862);cam.rotation_euler=(ball.location-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=85
b.context.view_layer.update();inv=ball.matrix_world.inverted();eye=inv@cam.location
ok,hit,normal,index=ball.ray_cast(eye,-eye.normalized());assert ok
cam.data.dof.focus_distance=(ball.matrix_world@hit-cam.location).length;cam.data.dof.aperture_fstop=13;cam['exposure_ev']=.883
print('Petal distance',cam.data.dof.focus_distance,flush=True)
cam=D.objects['Square | across the flower beds'];cam.location.y=-296.24;cam.rotation_euler=(V((1.8,-448,14.17))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.dof.focus_distance=203
cam=D.objects['Garden | spring border'];cam.data.lens=42
for label in ['Square | west promenade','Square | north axis','Square | spring light','Square | stone and light']:
    cam=D.objects[label];cam.data.dof.aperture_fstop=9;cam['exposure_ev']+=.107
# Add a subtle crystal grain and bands of rubbed stone at paving height.
for m in M:
    if not m.name.startswith(('Bush hammered granite ','Lime plaster | gate wall','Fangshan | satin cut stone','Huanghuali | rubbed finish','Rosewood','Lacquer')):continue
    p=shader(m);t=m.node_tree
    if not p.inputs[0].is_linked:continue
    coord=node(t,'NewGeometry',-2200,3370).outputs['Position'];base=p.inputs[0].links[0].from_socket
    timber=m.name.startswith(('Huanghuali','Rosewood','Lacquer'));paved=m.name.startswith('Bush');wall=m.name.startswith('Lime')
    stretch=(1.3,1.3,.058) if timber else (1,1,.153) if wall else (1.8,.783,1)
    pos=mapped(t,coord,stretch,-1950,3180);fine=grain(t,pos,194 if timber else 112,-1650,3212);large=grain(t,pos,12.6 if timber else 1.36 if wall else .355,-1650,3711)
    speck=remap(t,fine,.252,.668,.54,1.27,-1334,3120);wear=remap(t,large,.244,.745,.8 if paved else .874,1.184,-1334,3620)
    base=mix(t,.82,base,wear,'MULTIPLY',-1034,3644);setlink(t,p.inputs[0],mix(t,.552,base,speck,'MULTIPLY',-616,3409))
    if timber:
        p.inputs['Specular IOR Level'].default_value=.279
        scuff=remap(t,fine,.24,.75,.32,.53,-970,3048);setlink(t,p.inputs['Roughness'],scuff)
    bump=node(t,'Bump',-367,3119);bump.inputs['Strength'].default_value=.241;bump.inputs['Distance'].default_value=.00019 if timber else .000949
    drive(t,bump.inputs['Height'],fine)
    if p.inputs['Normal'].is_linked:drive(t,bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],bump.outputs[0])
s.camera=D.objects['Golden Water | west'];s.view_settings.exposure=s.camera.get('exposure_ev',.7)
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.fps=24
s.render.filepath='//Stills/';s.cycles.samples=128;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.011
target=root/'Tiananmen-Beijing.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert s.render.engine=='CYCLES' and all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80
assert sum(o.name.startswith('Petunia | planted globe') for o in s.objects)==18 and not D.actions
assert len(D.collections['66 | Square | visitors'].objects)>300
print('Verified',s.render.engine,len(s.objects),len(D.cameras),len(D.images),target.stat().st_size,flush=True)
