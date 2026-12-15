from pathlib import Path
import ast
root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py','relief_finish.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Tiananmen.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(531)
old=D.collections['56 | Eaves | fired ridge sculpture']
col=group('58 | Tiananmen | immortals and nine guardians')
fire='Imperial yellow | pooled glaze'
def ell(x,y,z,a,d,h):bead((x,y,z),(a,d,h),16)
def sweep(points,r0,r1):
    p=list(map(V,points));xyz=[]
    for i in range(len(p)-1):
        a,c,d,e=p[max(0,i-1)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for t in np.linspace(0,1,6)[:-1]:xyz.append((2*c+(d-a)*t+(2*a-5*c+4*d-e)*t*t+(-a+3*c-3*d+e)*t**3)*.5)
    tube(xyz+[p[-1]],lambda t:r0+(r1-r0)*t,10)
def wings(z,flared):
    for k in (-1,1):
        ell(-.022,k*.076,z,.116,.04,.061)
        for j in range(6):
            h=z+.012*j-.04
            sweep([(.049,k*.083,h),(-.063,k*.107,h-.012),(-.164,k*(.123+.006*j),h+.016+j*.01),(-.22+.018*j,k*(.123+.012*j),h+flared*(.45+j*.13))],.022,.005)
def bird(rider):
    ell(0,0,.392,.153,.092,.104)
    top=.565 if rider else .705
    sweep([(.057,0,.394),(.125,0,.442),(.142,0,top-.074),(.135,0,top)],.072,.035)
    ell(.145,0,top,.053,.045,.048)
    sweep([(.175,0,top+.004),(.217,0,top-.001),(.239,0,top-.023)],.024,.003)
    for k in (-1,1):
        ell(.158,k*.04,top+.015,.013,.009,.013)
        sweep([(.013,k*.05,.291),(-.017,k*.049,.342),(.024,k*.052,.389)],.022,.035)
        for j in range(-1,2):sweep([(.01,k*.052,.285),(.09,k*.052+.022*j,.271)],.013,.007)
        for j in range(3):sweep([(.147,0,top+.024),(.104,k*.011*j,top+.067),(.059,k*.017*j,top+.04+.027*j)],.013,.004)
    wings(.407,.061 if rider else .211)
    for j in range(-3,4):
        h=.532+.032*cos(j) if rider else .655+.061*cos(j)
        sweep([(-.066,0,.382),(-.148,j*.016,.445),(-.211,j*.021,h),(-.256,j*.017,h-.036)],.023,.006)
    if rider:
        ell(-.019,0,.556,.081,.08,.102);ell(-.022,0,.672,.056,.051,.066)
        ell(-.014,0,.73,.07,.059,.025);ell(-.034,0,.751,.044,.04,.024)
        ell(.033,0,.665,.012,.01,.014)
        sweep([(.012,0,.645),(.046,0,.613),(.058,0,.563)],.026,.005)
        for k in [-1,1]:
            sweep([(-.044,0,.515),(.038,k*.075,.468),(.013,k*.108,.383)],.051,.032)
            sweep([(-.042,k*.05,.584),(.006,k*.087,.55),(.072,k*.019,.572)],.038,.022)
            for j in range(4):sweep([(-.069,k*.046,.555),(-.053,k*.085,.479),(-.09+j*.029,k*.107,.412)],.013,.007)
def quadruped(kind):
    horse=kind in (4,5);ox=kind==9;lion=kind in (3,6);horn=kind==8;fish=kind==7
    h=.488 if horse else .448 if ox else .421
    ell(-.024,0,h,.169,.092 if horse else .112,.102 if horse else .121)
    for k in [-1,1]:
        for i in [-1,1]:
            x=.1*i;y=.063*k
            ell(x,y,h-.024,.077,.047,.1)
            xx=x+.021*k*i
            sweep([(x,y,h),((x-.028*i),k*.081,h-.086),(xx,k*.076,.297),(xx+.014,k*.074,.268)],.049,.022 if horse else .034)
            ell(xx+.024,k*.074,.28,.047,.036,.026)
            if not horse:
                for r in [-1,0,1]:ell(xx+.059,k*.074+.018*r,.282,.019,.012,.016)
    head=.676 if horse else .514 if ox else .573 if lion else .537
    sweep([(.04,0,h-.024),(.084,0,h+.033),(.088,0,head-.042),(.117,0,head)],.113,.061 if horse else .085)
    ell(.122,0,head,.076,.062 if horse else .089,.076)
    sweep([(.132,0,head),(.167,0,head-.017),(.216,0,head-.069 if horse else head-.028)],.062,.042 if horse else .053)
    if not horse:ell(.196,0,head-.068,.062,.061,.026)
    for k in [-1,1]:
        ell(.157,k*(.056 if horse else .077),head+.012,.016,.014,.015)
        ell(.233,.026*k,head-(.055 if horse else .023),.011,.011,.013)
        sweep([(.097,k*.03,head+.041),(.074,k*.046,head+.081),(.05,k*.068,head+(.126 if horse else .079))],.025,.005)
        if ox:sweep([(.103,k*.044,head+.06),(.069,k*.125,head+.091),(.088,k*.165,head+.148),(.136,k*.135,head+.194)],.031,.003)
        if lion:
            for j in range(10):
                a=j*.47+.17
                u=.104-.106*sin(a);z=head+.092*cos(a)
                tube([(u+.022*cos(q),k*(.074+.014*sin(q/2)),z+.021*sin(q)) for q in np.linspace(0,1.91*pi,19)],.013,7)
                ell(u,k*.065,z,.031,.025,.029)
        if horse:
            for j in range(7):
                z=head+.032-j*.028
                sweep([(.081,k*.031,z),(.018,k*.043,z+.017),(-.062,k*.044,z-.045)],.019,.006)
    if horn:sweep([(.137,0,head+.04),(.145,0,head+.125),(.112,0,head+.216)],.031,.003)
    if kind in (4,6):wings(h+.045,.126)
    if fish:
        for j in range(7):
            x=-.149+j*.036
            sweep([(x,0,h+.035),(x-.014,0,h+.124),(x-.025,0,h+.173+.028*sin(j))],.025,.005)
        for k in [-1,1]:
            for j in range(6):
                u=-.119+j*.035
                tube([(u+.021*cos(t),k*.107,h+.041*sin(t)) for t in np.linspace(-pi/2,pi/2,19)],.008)
    if horse:
        for j in [-1,0,1]:sweep([(-.136,j*.011,h+.028),(-.208,j*.021,h),(-.23,j*.018,h-.091),(-.199,j*.014,.303)],.023,.009)
    else:
        sweep([(-.135,0,h),(-.218,0,h+.079),(-.178,0,h+.174),(-.123,0,h+.158)],.028,.014)
        if fish:
            for k in (-1,1):sweep([(-.199,0,h+.127),(-.213,k*.044,h+.19),(-.186,k*.056,h+.267)],.025,.006)
        else:ell(-.128,0,h+.16,.035,.026,.042)
labels=['Rider','Dragon','Phoenix','Lion','Winged horse','Sea horse','Suanni','Yayu','Xiezhi','Douniu']
cohort=[]
for k in range(10):
    if k==1:
        cohort.append(next(o.data for o in old.objects if o.name.startswith('Ridge guardian | pose 0')));continue
    box(0,0,.219,.405,.234,.085)
    if k in (0,2):bird(k==0)
    else:quadruped(k)
    g=mesh(labels[k]+' | unfired',fire)
    cohort.append(polish('Hip | '+labels[k],[(g,Matrix.Identity(4))],.00365,fire,4,.000952))
for ob in list(old.objects):
    if ob.location.y<80:D.objects.remove(ob,do_unlink=True)
assert len(old.objects)==72
for W,Y,Z,H,L,stop in [(37,14.5,22,4.35,24,1),(34,11.5,26.2,6.7,28.25,.5)]:
    for side in [-1,1]:
        for end in [-1,1]:
            rot=atan2(side*Y,end*(W-L)/stop)
            for k,g in enumerate(cohort):
                q=(1+k)*.035;u=q/stop
                h=Z+H*(.38*q+.62*q*q)+1.55*(1-u)**2
                x=end*(W+(L-W)*u);y=side*Y*(1-q)
                ob=put(g,(x,y,h),rot);ob.name='Tiananmen | '+str(k).zfill(2)+' '+labels[k];ob['order']=k
                if k==9:
                    box(0,0,.147,.441,.273,.151)
                    ease(put(mesh('Final bed',fire,False),(x,y,h),rot),.008)
for k in range(10):assert sum(o.get('order')==k for o in col.objects)==8
# Reduce the uniform specular lobe on repeated tiles, preserving the polished edges.
for name in [fire,'Glazed roll']+[m.name for m in M if m.name.startswith('Fired glaze | kiln')]:
    p=shader(M[name]);p.inputs['Coat Weight'].default_value=.157;p.inputs['Coat Roughness'].default_value=.298
    t=M[name].node_tree;rough=p.inputs['Roughness'];base=rough.links[0].from_socket if rough.is_linked else rough.default_value
    pos=node(t,'NewGeometry',-1705,-3955).outputs['Position'];n=grain(t,pos,2.137,-1516,-3814);f=remap(t,n,.273,.743,-.041,.139,-1210,-3932)
    v=node(t,'Math',-785,-3710);v.operation='ADD';drive(t,v.inputs[0],base);drive(t,v.inputs[1],f);setlink(t,rough,v.outputs[0])
notes=D.texts['Material sources'];notes.write('\nReference: Beijing Tourism, Ancient Capital Culture: Tiananmen, article 47QkX2gIVKG. Eight rows, each a rider and nine different ceramic guardians. Order here follows that account. Sculpture and glaze reconstructed by eye. CNR 2022-01-27 t20220127_525727796 confirms the 36 front leaves, 17 lamps, 2.8 and 2.2m diameters. Rear leaf count remains an interpretation.\n')
cam=lens('Hip | profile',(37.98,-21.17,27.8),(32.08,-9.62,27.742),81,9,.71)
s.render.resolution_percentage=100;s.cycles.samples=128;s.render.image_settings.color_depth='16';b.context.preferences.filepaths.save_version=0
target=root/'Axis-Beijing-Courts.blend';b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert s.render.engine=='CYCLES' and not D.actions and len([o for o in s.objects if 'order' in o and o.name.startswith('Tiananmen | ')])==80
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
print('Verified',len(s.objects),len(D.cameras),len(D.images),target.stat().st_size,flush=True)
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.render.use_persistent_data=True;s.cycles.samples=52;s.cycles.adaptive_threshold=.018
for k,name in enumerate(['Hip | profile','Tiananmen | elevation','Golden Water | west']):
    s.camera=D.objects[name];s.view_settings.exposure=s.camera['exposure_ev'];s.render.filepath=str(root/'Stills'/'Courts'/('ABC'[k]+'-'+name.replace(' | ','-')+'.png'));b.ops.render.render(write_still=True)
