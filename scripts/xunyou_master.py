import bpy as b
from collections import Counter, defaultdict
from pathlib import Path
import sys, hashlib

root=Path(__file__).resolve().parent
folder=root/'Film-Xunyou'/'R5'
music=root/'Film-Xunyou'/'R4'/'music'
folder.mkdir(exist_ok=True)
master=folder/'Xunyou.blend'
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
D=b.data
s=b.context.scene

def run(module,scope='__main__'):
    path=root/f'xunyou_{module}.py'
    exec(compile(path.read_bytes(),str(path),'exec'),{'__file__':str(path),'__name__':scope})

def paint():
    # Colour only the original lacquer, before the separate glazing and trim shaders.
    palette=[(1,1,1,1),(.33,.51,.70,.22),(.33,.34,.36,.08),(.81,.75,.62,.17),(.49,.55,.62,.05),(.26,.37,.42,.23)]
    cars=defaultdict(list)
    for name in ('77 | Chang An | afternoon street life','98 | Shicheng | through traffic'):
        for o in D.collections[name].objects:
            if o.type!='MESH' or not o.data.name.startswith('Avenue | '):continue
            variant=D.meshes.get(o.data.name+' | Fleet')
            if variant and 'lane' in o:o.data=variant
            cars[o.data.materials[0]].append(o)
    for mat,obs in cars.items():
        tree=mat.node_tree
        shader=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED' and n.inputs[0].is_linked and n.inputs['Roughness'].is_linked),None)
        if shader is None:continue
        base=shader.inputs[0].links[0].from_socket
        info=tree.nodes.new('ShaderNodeObjectInfo');info.location=(-850,3100)
        tint=tree.nodes.new('ShaderNodeHueSaturation');tint.location=(-560,3010)
        tree.links.new(info.outputs['Alpha'],tint.inputs['Saturation'])
        tree.links.new(base,tint.inputs['Color'])
        mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-335,3010)
        mix.inputs[0].default_value=.83
        tree.links.new(tint.outputs[0],mix.inputs[1]);tree.links.new(info.outputs['Color'],mix.inputs[2]);tree.links.new(mix.outputs[0],shader.inputs[0])
        for i,o in enumerate(sorted(obs,key=lambda o:(o.location.x,o.location.y))):o.color=palette[i%len(palette)]
        print('FINISH',mat.name,len(obs),flush=True)

if mode=='build':
    assert Path(D.filepath).name=='Tiananmen-Xunyou-R3.blend' and not master.exists()
    s.frame_set(1)
    paint()
    run('rolling');run('life');run('vista')
    s.frame_set(1)
    s.render.use_simplify=True;s.cycles.texture_limit_render='OFF'
    s.cycles.use_camera_cull=True;s.cycles.camera_cull_margin=1.15
    for o in s.objects:
        if o.type=='MESH' and o.name.startswith(('Garden |','Walk |','Petunia |','Jinshui | individual pavers','Avenue |')):o.cycles.use_camera_cull=True
    s.render.filepath='//frames/';s.render.image_settings.compression=15
    s.render.use_sequencer=False
    ed=s.sequence_editor or s.sequence_editor_create()
    assert not len(ed.strips)
    score=ed.strips.new_sound('Xunyou | Axis',str(music/'Axis.wav'),1,1)
    score.sound.pack();s.render.use_sequencer=True
    s['score_sha256']=hashlib.sha256((music/'Axis.wav').read_bytes()).hexdigest()
    score.sound.filepath='//Xunyou-score.wav'
    assert score.frame_final_duration==1440
    s.cycles.device='GPU'
    s.render.fps_base=1
    s.render.use_persistent_data=True
    info=D.texts.new('00 | Xunyou')
    D.texts.new('Music | Axis').write((music/'sources.txt').read_text(encoding='utf8')+'\n\n'+(music/'VSCO'/'LICENSE').read_text(encoding='utf8'))
    info.write('Xunyou | Tiananmen Square\n60 seconds, 24 fps, 3840 x 2160. F12: Cycles.\nTimeline markers switch physical cameras. Select a marker and use the active camera view.\nSound is packed on channel 1. See Material sources for credits.\n')
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False)
    b.ops.wm.open_mainfile(filepath=str(master));D=b.data;s=b.context.scene

assert Path(D.filepath)==master and s.render.engine=='CYCLES'
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1440,24,1)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(3840,2160,100)
assert s.render.use_motion_blur and len(s.timeline_markers)==10
assert not D.libraries and all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len(D.sounds)==1 and D.sounds[0].packed_file
assert hashlib.sha256(D.sounds[0].packed_file.data).hexdigest()==s['score_sha256']
weak=Counter(b.path.abspath(x.library_weak_reference.filepath) for series in (D.images,D.meshes,D.materials) for x in series if x.library_weak_reference)
weak[b.path.abspath(D.sounds[0].filepath)]+=1
assert s.sequence_editor.strips[0].sound==D.sounds[0]
weak[str(music/'Axis.wav')]+=1
missing=Counter(b.utils.blend_paths(absolute=True,packed=False))-weak
assert not missing,missing
if mode in ('build','verify'):
    run('gate','verify')
    last=0
    for m in sorted(s.timeline_markers,key=lambda m:m.frame):
        lo,hi=m.camera['range'];assert lo==m.frame==last+1
        s.frame_set(lo);assert s.camera==m.camera
        pos=s.camera.location.copy();s.frame_set(hi);assert s.camera==m.camera
        distance=(s.camera.location-pos).length;assert distance>1
        print('TRACK',m.name,lo,hi,round(distance,3),flush=True);last=hi
    assert last==1440
    pivots=[o for o in s.objects if o.name.startswith('Xunyou | rolling axle')]
    assert pivots and len(pivots)%2==0
    for frame in (2,120,320,841,1440):
        s.frame_set(frame)
        assert all(abs(o.rotation_euler.y)>.1 and o.animation_data.drivers[0].driver.is_valid for o in pivots)
    print('MOTION',len(pivots),'live axles; packed score',s['score_sha256'],flush=True)
    if mode=='verify':
        import io, wave, numpy as np
        audio=D.sounds[0].packed_file.data
        with wave.open(io.BytesIO(audio),'rb') as f:
            assert f.getnchannels()==2 and abs(f.getnframes()/f.getframerate()-60)<.01
            assert np.frombuffer(f.readframes(f.getframerate()*10),dtype='<i2').std()>100
        (folder/'score.wav').write_bytes(audio)
        print('PACKED PCM VERIFIED',flush=True)
    s.frame_set(1)
    bad=[(o.name,fc.data_path) for o in s.objects if o.animation_data for fc in o.animation_data.drivers if not fc.is_valid]
    assert not bad,bad[:10]
    print('VERIFIED',len(s.objects),'objects',sum(bool(i.packed_file) for i in D.images),'packed images',len(D.sounds),'sound',len(D.cameras),'cameras',flush=True)
else:
    assert mode in ('frames','proof')
    prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
    devices=prefs.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
    for d in devices:d.use=d.type=='OPTIX'
    s.render.use_sequencer=False
    if mode=='frames' and len(args)>3 and args[3]=='CPU':
        s.cycles.device='CPU';s.render.use_persistent_data=False
    if mode=='proof':
        s.render.use_persistent_data=False
        s.render.resolution_percentage=25;s.render.image_settings.color_depth='8';s.cycles.samples=12;s.cycles.adaptive_threshold=.05
    dest=folder/mode;dest.mkdir(exist_ok=True)
    for i in (range(int(args[1]),int(args[2])+1) if mode=='frames' else map(int,args[1:])):
        target=dest/f'{i:04}.png'
        if mode=='frames' and target.exists():continue
        s.frame_set(i);a,z=s.camera['range'];assert a<=i<=z
        s.render.filepath=str(dest/f'{i:04}.work.png')
        print('FRAME',i,s.camera.name,flush=True)
        b.ops.render.render(write_still=True)
        Path(s.render.filepath).replace(target)
        print('COMMITTED',target,flush=True)
