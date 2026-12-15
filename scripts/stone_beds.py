from pathlib import Path
import ast
root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Jinshui.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(731)

# Horizontal fillets in the former relief were emitted once for each end.
col=D.collections['55 | Jinshui | carved balustrades']
frames=[o for o in col.objects if o.name.startswith('Wangzhu | recessed')]
assert len(frames)==184
for face in [-1,1]:
    for sign in [-1,1]:
        box(.123*face,.093*sign,.608,.012,.013,.619)
        box(.093*sign,.123*face,.608,.013,.012,.619)
    for z in (.295,.925):
        box(.123*face,0,z,.012,.199,.014)
        box(0,.123*face,z,.199,.012,.014)
    for k in range(4):
        a=k*pi/2
        for axis in (0,1):
            curve=[]
            for t in np.linspace(0,pi,21):
                u=.056*sin(t)*cos(a+.58*cos(t));v=.608+.131*sin(t)*sin(a+.58*cos(t));curve.append((u,.125*face,v) if axis else (.125*face,u,v))
            tube(curve,.006,7)
g=mesh('Wangzhu | mortised trim','Carved limestone',True)
for ob in frames:ob.data=g;ease(ob,.0019)

# Model the sloping bed and lapped side caps under both rows of figures.
col=group('57 | Roof | ridge bedding and saddles')
def hood(W,Y,Z,H,L,stop,side,end,q):
    u=q/stop
    return V((end*(W+(L-W)*u),side*Y*(1-q),Z+H*(.38*q+.62*q*q)+1.55*(1-u)**2))
for dims in [(37,14.5,22,4.35,24,1),(34,11.5,26.2,6.7,28.25,.5)]:
    for side in [-1,1]:
        for end in [-1,1]:
            def at(q):return hood(*dims,side,end,q)
            along=at(.01)-at(0);perp=V((-along.y,along.x,0)).normalized();up=V((0,0,1))
            def cross(q,dz,w):return at(q)+perp*w+up*dz
            for j in range(13):
                rows=[]
                for t in [0,.046,.093,.941,1]:
                    q=.002+(j+t)*.0272
                    profile=[(-.163,.004),(-.159,.124),(-.144,.148),(-.153,.175),(-.147,.194),(-.133,.201),(.133,.201),(.147,.194),(.153,.175),(.144,.148),(.159,.124),(.163,.004)]
                    rows.append([cross(q,dz+(.007 if t==.046 else 0),w) for w,dz in profile[::-1]])
                rings(rows)
            for k in range(1,10):
                rows=[]
                for t in (-1,1):
                    q=k*.035+.204*t/hypot(dims[1],(dims[0]-dims[4])/dims[5]);z=at(k*.035).z+.174
                    rows.append([cross(q,h,w) for h,w in [(.011,-.114),(.011,.114),(z-at(q).z,.114),(z-at(q).z,-.114)]])
                rings(rows)
g=mesh('Saddles | individual level beds','Imperial yellow | pooled glaze',False)
for y in (0,175.5):ease(put(g,(0,y,0)),.003)

# Optical compression keeps the entire gate and lettering in the frame. Correct verticals at eye level.
def shift(name,xyz,aim,mm,ev):
    origin=V(xyz);target=V(aim);level=V((target.x,target.y,origin.z));cam=lens(name,origin,level,mm,8,ev)
    cam.data.shift_y=mm*(target.z-origin.z)/(36*(level-origin).length);return cam
main=shift('Tiananmen | elevation',(0,-102.26,1.713),(0,-12,13.71),26.34,.8)
shift('Golden Water | west',(-29.49,-70.368,1.65),(-1.82,-12.42,13.876),21.16,.762)
shift('Southern gallery',(-30.86,-15.471,15.52),(-14.81,-10.03,17.088),35,1.136)
for name in ('Stone dragon','Stonework','Eave detail','Lantern hall','Jinshui | carved frieze','Reading corner'):
    cam=D.objects[name];cam.data.dof.aperture_blades=9
s.camera=main;s.view_settings.exposure=s.camera['exposure_ev']
s.cycles.use_denoising=True;s.cycles.samples=128;s.cycles.adaptive_threshold=.012
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
s.render.filepath='//Stills/';s.render.fps=24
notes=D.texts['Material sources'];src=notes.as_string().split('Evidence checked:')[0];notes.clear();notes.write(src+'Five main bridges and screens are architectural interpretations, not measured drawings. The camera property exposure_ev records the Cycles exposure used per view. All exterior reconstructions and the reception room are editable.\n')
b.context.preferences.filepaths.save_version=0;target=root/'Axis-Tiananmen.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len([o for o in s.objects if o.get('bridge')==0])==38
assert len([o for o in s.objects if o.get('bridge') in (-29,-15,15,29)])==136
assert sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum(o.name.startswith('Wangzhu | recessed') for o in s.objects)==184
assert len(D.collections['21 | Raised characters'].objects)==18 and not D.actions and s.render.engine=='CYCLES'
assert s.camera.name=='Tiananmen | elevation' and s.render.resolution_percentage==100
print('VERIFIED',s.render.engine, len(s.objects),len(D.images),len(D.cameras),target.stat().st_size,flush=True)
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
folder=root/'Stills'/'Courts';folder.mkdir(parents=True,exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=52;s.cycles.adaptive_threshold=.018
for i,name in enumerate(['Tiananmen | elevation','Lantern hall','Stonework','Eave detail','Golden Water | west','Southern gallery']):
    s.camera=D.objects[name];s.view_settings.exposure=s.camera['exposure_ev'];s.render.filepath=str(folder/(str(i+1)+'-'+name.replace(' | ','-')+'.png'));b.ops.render.render(write_still=True)
