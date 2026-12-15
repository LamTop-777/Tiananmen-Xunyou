from pathlib import Path
from collections import Counter
import sys,bpy as b

root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
def run(module,scope='__main__'):
    f=root/('xunyou_'+module+'.py')
    print('APPLY',f,flush=True)
    exec(compile(f.read_bytes(),str(f),'exec'),{'__name__':scope,'__file__':str(f)})
D=b.data;s=b.context.scene
folder=root/'Film-Xunyou';folder.mkdir(exist_ok=True)
out=folder/('frames' if mode=='frames' else 'proof');out.mkdir(exist_ok=True)
if mode in ('gate','build','inspect'):
    assert Path(D.filepath).name=='Tiananmen-Shicheng.blend'
    run('gate')
    if mode!='gate':
        for module in ('facades','green','lamps','motion'):run(module)
    run('camera')
    if mode=='build':
        dest=root/'Tiananmen-Xunyou-R3.blend';assert not dest.exists()
        b.context.preferences.filepaths.save_version=0
        b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
        b.ops.wm.open_mainfile(filepath=str(dest));D=b.data;s=b.context.scene
if mode not in ('gate','inspect'):
    assert Path(D.filepath).name=='Tiananmen-Xunyou-R3.blend'
    assert not D.libraries and all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
    weak=Counter(b.path.abspath(x.library_weak_reference.filepath) for series in (D.images,D.meshes,D.materials) for x in series if x.library_weak_reference)
    assert not Counter(b.utils.blend_paths(absolute=True,packed=False))-weak
    assert s.frame_end==1440 and s.render.fps==24 and s.render.resolution_x==3840 and s.render.resolution_y==2160
    assert len(s.timeline_markers)==10 and s.render.engine=='CYCLES'
    if mode in ('verify','build'):
        run('gate','verify')
        for m in sorted(s.timeline_markers,key=lambda m:m.frame):
            a,z=m.camera['range'];assert a==m.frame
            s.frame_set(a);assert s.camera==m.camera
            eye=s.camera.location.copy();s.frame_set(z);assert s.camera==m.camera
            assert (eye-s.camera.location).length>1
            print('TRACK',m.name,a,z,round((eye-s.camera.location).length,3),flush=True)
        s.frame_set(1)
        print('REOPENED',len(s.objects),sum(bool(i.packed_file) for i in D.images),len(D.cameras),flush=True)
if mode not in ('verify','build'):
    prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
    for dev in prefs.get_devices_for_type('OPTIX'):dev.use=dev.type=='OPTIX'
    s.cycles.device='GPU';s.render.use_simplify=True;s.cycles.texture_limit_render='OFF'
    s.cycles.use_camera_cull=True;s.cycles.camera_cull_margin=1.15
    for o in s.objects:
        if o.type=='MESH' and o.name.startswith(('Garden |','Walk |','Petunia |','Jinshui | individual pavers','Avenue |')):o.cycles.use_camera_cull=True
    if mode in ('gate','inspect','study'):
        s.render.resolution_percentage=25;s.render.image_settings.color_depth='8'
        s.render.use_motion_blur=False;s.cycles.samples=12;s.cycles.adaptive_threshold=.05
    frames=range(int(args[1]),int(args[2])+1) if mode=='frames' else map(int,args[1:])
    for f in frames:
        s.frame_set(f);a,z=s.camera['range'];assert a<=f<=z
        filename=out/f'{f:04}.png'
        if mode=='frames' and filename.exists():continue
        s.render.filepath=str(out/f'{f:04}.work.png')
        print('FRAME',f,s.camera.name,flush=True)
        b.ops.render.render(write_still=True)
        Path(s.render.filepath).replace(filename)
        print('COMMITTED',filename,flush=True)
