from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(3816)
assert Path(D.filepath).name=='Beijing-Jinshui.blend'
old=D.objects.get('Bridge | staggered walking surface')
if old:old.hide_render=True;old.hide_viewport=True
col=group('70 | Reception | painted silk screens')
rose=M['Huanghuali | rubbed finish'];gold=M['Mineral gold'];ink=M['Patinated bronze']
matting=skin('Mount | silk damask','9e8154','ddcaa1',19,(.48,.72),.00012)
wood=skin('Screen | blackwood','210e0a','5e3222',4.1,(.31,.49),.00034,('fine_grained_wood',.72))
velvet=skin('Reception | yellow silk','a85509','f0b849',7.72,(.41,.64),.00019)
shader(velvet).inputs['Sheen Weight'].default_value=.297
def textile(name,carpet=False):
    im=D.images.load(str(root/'Hall-art'/(name+'.jpg')));im.pack()
    m=skin('Artwork | '+name,'88827b','e8dcc0',14,(.62,.92),.00033);t=m.node_tree;p=shader(m)
    texture=node(t,'TexImage',-1782,1600);texture.image=im;coord=node(t,'TexCoord',-2300,1680);drive(t,texture.inputs[0],coord.outputs['UV'])
    nap=grain(t,coord.outputs['Object'],372 if carpet else 711,-1521,1058)
    dye=remap(t,nap,.192,.798,.436 if carpet else .717,1.182,-1137,1198)
    pigment=mix(t,.88,texture.outputs[0],dye,'MULTIPLY',-762,1290);setlink(t,p.inputs[0],pigment)
    p.inputs['Sheen Weight'].default_value=.169 if carpet else .078
    bump=node(t,'Bump',327,-713);bump.inputs['Strength'].default_value=.47;bump.inputs['Distance'].default_value=.00082 if carpet else .00019
    drive(t,bump.inputs['Height'],nap);setlink(t,p.inputs['Normal'],bump.outputs[0]);return m
paintings=[textile('Misty peaks '+str(k)) for k in range(4)]
plums=[textile('Prunus '+str(k)) for k in range(2)];wool=textile('Madder rosettes',True)
def quad(name,corners,m):
    verts.extend(corners);faces.append((0,1,2,3));g=mesh(name,m,False)
    g.uv_layers.new(name='Silk').data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'));return put(g)
floor=13.87
for i,(x,width) in enumerate([(0,20.41),(-20.69,19.77),(20.69,19.77)]):
    box(x,0,13.843,width,7.86,.052);ease(finish('Rug | wool pile '+str(i),'Wool | madder and cochineal'),.009)
    quad('Rug | medallion '+str(i),[(x+a*width/2,b0*3.927,floor) for a,b0 in [(-1,-1),(1,-1),(1,1),(-1,1)]],wool)
    for side in (-1,1):
        for y in (-3.887,-3.913,3.887,3.913):tube([(x+side*width*.499,y,floor-.001),(x,y,floor-.001)],.004,6)
        for j in range(346):
            y=(j-172.5)*.0225;u=x+side*width*.5
            tube([(u,y,13.856),(u+.026*side,y,13.848),(u+side*rng.uniform(.076,.092),y+rng.uniform(-.004,.004),13.826)],.0045,5)
    finish('Rug | bound selvage and fringe',matting,True)

for index,x in enumerate((-10.51,10.51)):
    y0=0;z0=floor+2.123
    box(x,y0,z0,.142,7.18,3.108);box(x,y0,floor+.364,.164,7.043,.361)
    for j in range(-3,4):
        y=j*1.096
        for off in (-.49,.49):box(x,y+off,floor+.351,.187,.05,.437)
    for y in (-3.533,-2.393,2.393,3.533):
        box(x,y,floor+1.964,.238,.154,3.692)
        box(x,y,floor+.103,1.07,.222,.137);box(x,y,floor+.195,.686,.204,.07)
        for sign in (-1,1):
            box(x+.421*sign,y,floor+.038,.173,.228,.076)
            path=[(x+sign*(.08+.286*t),y,floor+.197+.43*(1-t)**2) for t in np.linspace(0,1,28)]
            tube(path,.044,12)
    for z,h,depth,w in [(.549,.079,.228,7.24),(.634,.055,.212,7.28),(3.635,.078,.217,7.26),(3.726,.092,.278,7.36),(3.788,.033,.309,7.43)]:
        box(x,0,floor+z,depth,w,h)
    ease(finish('Partition | mortised frame '+str(index),wood),.007)
    for side in (-1,1):
        for k,(y,w,h,m) in enumerate([(0,4.475,2.365,paintings[index*2+(side>0)]),(-2.967,.865,2.624,plums[0]),(2.967,.865,2.624,plums[1])]):
            u=x+side*.077
            box(u,y,z0,.011,w+.116,2.904);finish('Scroll | brocade mount',matting)
            quad('Scroll | landscape' if k==0 else 'Scroll | blossom',[(u+.0065*side,y+a*w*.5*side,z0+h*b0*.5) for a,b0 in [(-1,-1),(1,-1),(1,1),(-1,1)]],m)
            for sign in (-1,1):
                for dx,dy,l in [(.011,.017,.018),(.023,.041,.012)]:
                    box(u+side*dx,y+sign*(w*.5+dy),z0,.019,l,h+dy*2)
                    box(u+side*dx,y,z0+sign*(h*.5+dy),.019,w+dy*2,l)
            ease(finish('Scroll | raised lip',rose),.002)
            for sign in (-1,1):
                box(u+.035*side,y+sign*(w*.5+.041),z0,.004,.003,h+.081)
                box(u+.035*side,y,z0+sign*(h*.5+.041),.004,w+.081,.003)
            finish('Scroll | gold leaf',gold)
        for j in range(-3,4):
            for sign in (-1,1):
                path=[]
                for a in np.linspace(0,2.62*pi,59):
                    r=.028+.083*a/(2.62*pi);path.append((x+side*.094,j*1.096+sign*(.218+1.49*r*cos(a)),floor+.357+r*sin(a)))
                tube(path,.011,8)
            bead((x+side*.099,j*1.096,floor+.347),(.026,.046,.046),12)
        finish('Screen | scroll mounts',ink,True)

col=group('71 | Reception | carved seating')
# Local chair faces -Y; feet, curved arm rails and pierced backs remain editable.
for sign in (-1,1):
    for y in (-.341,.341):
        u=sign*.37;box(u,y,.271,.082,.083,.506);box(u,y,.04,.103,.112,.072)
        tube([(u,y,.148),(u*.95,y,.214),(u*.762,y,.301),(u*.569,y,.336)],.028,10)
    box(0,sign*.341,.378,.79,.063,.112);box(sign*.362,0,.373,.072,.726,.111)
    tube([(sign*.362,.329,.441),(sign*.365,.349,.851),(sign*.364,.394,1.32),(sign*.387,.385,1.411)],.047,14)
    tube([(sign*.371,-.309,.431),(sign*.365,-.302,.679),(sign*.372,-.191,.723),(sign*.373,.158,.72),(sign*.364,.353,.823)],.044,14)
    for j in (-1,0,1):box(.366*sign,j*.127,.576,.041,.058,.227)
    for y in (-.33,.33):box(0,y,.205,.702,.035,.041)
box(0,0,.448,.858,.803,.083)
for z in (.813,1.231,1.32):box(0,.364,z,.731,.075,.068)
for j in range(-4,5):box(.07*j,.364,.97,.038,.047,.664)
tube([(q*.429,.382+.027*q*q,1.392+.082*q**4) for q in np.linspace(-1,1,31)],.055,16)
frame=mesh('Yoke chair | carved rails',wood,False)
for sign in (-1,1):
    for j in range(2):
        t=np.linspace(0,pi*2.64,44);tube([(sign*(.111+(.01+.012*q)*cos(q)),.31,1.314+(.01+.005*q)*sin(q)) for q in t],.009,7)
    for y in (-.341,.341):box(.37*sign,y,.074,.092,.094,.016)
    box(.423*sign,0,.448,.011,.764,.008);box(0,.398*sign,.448,.842,.012,.009)
brass=mesh('Yoke chair | engraved ferrules',gold,True)
def cushion(w,d,h,z,y):
    def power(x):return copysign(abs(x)**.41,x)
    rings([[(w*power(cos(a))*scale,y+d*power(sin(a))*scale,z+h*dz+.002*sin(7*a)) for a in np.linspace(0,tau,65)[:-1]] for dz,scale in [(-1,.81),(-.77,.978),(0,1),(.72,.969),(.91,.85),(.94,.43),(1,.062)]])
cushion(.373,.322,.068,.548,-.015)
pad=mesh('Yoke chair | brocade seat',velvet,True)
cushion(.298,.289,.047,0,0)
back=mesh('Yoke chair | silk back',velvet,True)
from mathutils import Matrix
back.transform(Matrix.Translation((0,.281,.927))@Matrix.Rotation(1.436,4,'X'))
for sign in (-1,1):
    for u in (-.217,.217):box(u,.214*sign,.305,.053,.052,.61)
    box(0,.23*sign,.529,.506,.036,.117);box(.236*sign,0,.521,.042,.506,.109)
box(0,0,.619,.607,.58,.065);box(0,0,.584,.564,.537,.033);box(0,0,.146,.503,.501,.033)
table=mesh('Tea stand | apron and shelf',rose,False)
turn(0,0,[(.652,.052),(.66,.105),(.677,.106),(.68,.048),(.704,.038),(.763,.062),(.786,.067),(.79,.058),(.796,.058),(.811,.026),(.815,.012),(.825,.011),(.831,.017)],52)
glaze=skin('Tea stand | warm porcelain','cdc6af','fff9e9',37,(.183,.292),.000047)
shader(glaze).inputs['Coat Weight'].default_value=.334
tea=mesh('Tea stand | lidded cup',glaze,True)
for z,r in [(.678,.099),(.779,.066),(.797,.057)]:tube([(r*cos(q),r*sin(q),z) for q in np.linspace(0,tau,53)],.0017,6)
rim=mesh('Tea stand | cobalt lines',skin('Tea stand | cobalt','0d2447','204d79',61,(.21,.36),.000041),True)
def chair(x,y,a):
    for g in (frame,pad,back,brass):
        o=put(g,(x,y,floor),a)
        if g==frame:ease(o,.0058)
def stand(x,y,a):
    ease(put(table,(x,y,floor),a),.0045)
    for g in (tea,rim):put(g,(x,y,floor),a)
for side in (-1,1):
    for x in (side*8.955,side*12.21):
        a=side*(-pi/2 if abs(x)<10 else pi/2)
        for j in (-1,0,1):chair(x,1.571*j,a)
        for j in (-1,1):stand(x, .786*j,a)
    for x0 in (0,-20.69,20.69):
        for j in (-2,-1,0,1,2):
            x=x0+2.601*j;chair(x-.727,side*3.216,0 if side==1 else pi);chair(x+.727,side*3.216,0 if side==1 else pi);stand(x,side*3.225,0)

col=group('72 | Reception | glazed planters')
glaze=skin('Claret | glazed pots','5b0a0c','a91f19',9,(.231,.413),.00012);shader(glaze).inputs['Coat Weight'].default_value=.245
turn(0,0,[(0,.196),(.031,.216),(.052,.227),(.276,.31),(.336,.337),(.358,.34),(.381,.339),(.393,.313),(.384,.297),(.289,.275)],64)
pot=mesh('Planter | glazed bowl',glaze)
turn(0,0,[(.293,.284),(.321,.288)],44);dirt=mesh('Planter | loam',M['Planting | friable soil'])
for h,r in [(.044,.222),(.336,.338),(.373,.341)]:tube([(r*cos(q),r*sin(q),h) for q in np.linspace(0,tau,75)],.003,8)
trim=mesh('Planter | gilt lip',gold)
sprigs=[]
for k in range(3):
    for j in range(37):
        q=j*2.4+k*.93;r=rng.uniform(.042,.156);H=rng.uniform(.435,1.286);span=rng.uniform(.167,.504);side=V((-sin(q),cos(q),0));u=V((cos(q),sin(q),0));p=u*r+V((0,0,.305));start=len(verts)
        for step in range(14):
            f=step/13;t=p+u*span*f**1.68+V((0,0,H*f*(1-.51*f*f)))
            for a in (-1,-.24,0,.24,1):
                w=.047*(sin(pi*f)**.79+.027);verts.append(t+side*a*w+V((0,0,(1-abs(a))*.29*w)))
                n=len(verts)-1
                if step and a!=-1:faces.append((n-6,n-5,n,n-1))
    sprigs.append(mesh('Planter | arching leaves '+str(k),M['Garden | leaves '+str(k)]))
for side in (-1,1):
    for x in (-11.66,-9.25,9.25,11.66):
        a=rng.random()*tau
        for g in [pot,dirt,trim]+sprigs:put(g,(x,side*2.93,floor),a)

main=lens('Reception | Great Wall',(-7.36,-.243,15.312),(10.41,0,15.992),33,8,2.14)
lens('Reception | east salon',(12.95,-1.39,15.413),(23.35,3.06,15.383),34,6.3,2.22)
lens('Reception | brocade',(4.553,.931,15.196),(8.973,1.357,14.763),55,5.6,2.13)
lens('Reception | silk and timber',(-1.945,-3.246,15.512),(10.362,.469,15.712),38,7.1,2.18)
for sign in (-1,1):
    for dx in (-1,1):
        lamp=D.lights.new('Reception | bounced window light','AREA');lamp.energy=89;lamp.shape='RECTANGLE';lamp.size=4.13;lamp.size_y=1.4;lamp.color=(1,.857,.693)
        o=D.objects.new(lamp.name,lamp);col.objects.link(o);o.location=(10.51*sign+dx*2.39,0,18.55);o.rotation_euler=V((-dx*2.39,0,-2.63)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False
notes=D.texts['Material sources'];notes.write('\nReception rooms: architectural interpretation based on the Great and Small reception room photographs (Wikimedia Commons, Interior of Tiananmen). All paintings, mounts and wool carpet designs here are new artwork, not reproductions. Furniture dimensions and room positions are estimates.\n')
s.camera=main;s.view_settings.exposure=main['exposure_ev'];s.render.filepath='//Stills/Reception/'
target=root/'Beijing-Reception.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert s.render.engine=='CYCLES' and all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
assert sum(o.name.startswith('Yoke chair | carved rails') for o in s.objects)==72
print('Reopened',len(s.objects),len(D.images),s.render.engine,flush=True)
