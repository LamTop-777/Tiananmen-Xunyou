from pathlib import Path
import ast
root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Tiananmen.blend'
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(202612);gen=np.random.default_rng(704)

# Reuse the individually bevelled stone geometry without a dark border at asset boundaries.
fields=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Slab field | module')]
assert len(fields)==576
slabs=[M['Bush hammered granite '+str(i)] for i in range(5)]
for i,g in enumerate(sorted({o.data for o in fields},key=lambda g:g.name)):
    assert len(g.polygons)==5120
    idx=gen.choice(5,512,p=(.31,.23,.21,.18,.07)).astype('i');g.polygons.foreach_set('material_index',np.repeat(idx,10))
    for o in fields:
        if o.data==g:o.rotation_euler.z=pi*rng.randint(0,1)
for m,lo,hi in zip(slabs,['9e938d','a49791','9d9089','aa9a93','958b86'],['c7bcb5','cfc0b8','c8b8b0','c9bdb4','bdb3a8']):
    p=surf(m,lo,hi,1.17,(.494,.796),.00141,('rock_01',1.84))
    t=m.node_tree;pos=node(t,'NewGeometry',-1582,-988).outputs['Position'];n=grain(t,pos,.096,-1293,-1319)
    sand=grain(t,pos,268,-1324,-926);pit=remap(t,sand,.183,.349,.884,0,-996,-901)
    variation=remap(t,n,.17,.79,.784,1.127,-949,-1326);base=p.inputs[0].links[0].from_socket
    dry=mix(t,1,base,variation,'MULTIPLY',-566,-1131);color=mix(t,pit,dry,(.392,.341,.344,1),'MULTIPLY',-271,-1088)
    setlink(t,p.inputs[0],color);relief=node(t,'Bump',244,-871);relief.invert=True;relief.inputs['Strength'].default_value=.541;relief.inputs['Distance'].default_value=.00071
    drive(t,relief.inputs['Height'],pit);drive(t,relief.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);setlink(t,p.inputs['Normal'],relief.outputs[0]);p.inputs['Specular IOR Level'].default_value=.285
print('Rebalanced paving',len(fields),flush=True)

# A continuous, metre-scaled planting plan. The colour follows the actual 3D plantings, not camera UVs.
col=group('60 | Garden | scroll planting')
old=D.collections['29 | Planted borders and memorial gardens']
flowers=[];trees=[]
for o in list(old.objects):
    if o.instance_type=='COLLECTION':
        if 101<abs(o.location.x)<134 and -385<o.location.y<-223:D.objects.remove(o,do_unlink=True)
        else:trees.append(o)
    elif o.data.name.startswith('Groundcover | flowers'):flowers.append(o)
    elif o.data.name.startswith(('Flower border','Seasonal bedding | cloud scrolls')):D.objects.remove(o,do_unlink=True)
assert len(flowers)==9600
plan=D.images.new('Jinshui | spring bedding plan',width=768,height=4096,alpha=True,float_buffer=False)
plan.colorspace_settings.name='Non-Color'
px=np.empty((4096,768,4),'f');palette=np.array([rgb(h) for h in ['43512b','a91a1d','ffbc31','e4662e','758931','f6de7b']],dtype='f')
def planting(x,y):
    u=np.abs(x);v=np.abs(y);edge=np.minimum(15-u,80-v);a=(y+15.6)%31.2-15.6
    f=u-4.98;r=np.hypot(f,a*.96);theta=np.arctan2(a*.96,f)
    stem=np.abs(np.sin(theta+1.086*r))*np.minimum(r,2.22)
    stream=np.abs(np.abs(a)-10.21+1.87*np.cos(x*.393))
    curl=(r<6.56)&(stem<.818);gap=(r<6.86)&(stem<1.19)
    pattern=np.where(r<6.73,1,0);pattern=np.where(gap,3,pattern);pattern=np.where(curl,2,pattern)
    pattern=np.where(stream<1.55,1,pattern);pattern=np.where(stream<.676,2,pattern)
    pattern=np.where((stream>.87)&(stream<1.056),5,pattern)
    pattern=np.where((r>6.62)&(r<7.023),4,pattern)
    # Key fret with continuous returns at the four corners.
    d=np.where(15-u<80-v,y+80,x+15);q=d%4.24
    key=((q<.39)&(edge<1.996))|((q<3.45)&(np.abs(edge-2.01)<.19))|((q>3.03)&(q<3.45)&(edge>.93)&(edge<2.01))|((q>1.02)&(q<3.45)&(np.abs(edge-.948)<.18))
    pattern=np.where(edge<2.623,np.where(key,2,1),pattern)
    pattern=np.where((edge<.35)|(np.abs(edge-2.5)<.159),2,pattern)
    return np.where(edge<.122,0,pattern)
for lo in range(0,4096,128):
    shape=(128,768);x=np.arange(768)[None,:]/25.6-15+gen.normal(0,.037,shape);y=np.arange(lo,lo+128)[:,None]/25.6-80+gen.normal(0,.038,shape)
    px[lo:lo+128]=palette[planting(x,y)]
plan.pixels.foreach_set(px.ravel());plan.update();plan.pack();del px
def botanical(label,amount,rough):
    m=new(label,'896b2a',rough);t=m.node_tree;p=shader(m);pos=node(t,'NewGeometry',-1391,376).outputs['Position']
    norm=node(t,'VectorMath',-1150,399);norm.operation='ABSOLUTE';drive(t,norm.inputs[0],pos)
    sc=mapped(t,norm.outputs[0],(1/30,1/160,0),-953,461);off=node(t,'VectorMath',-749,465);off.operation='ADD';drive(t,off.inputs[0],sc);off.inputs[1].default_value=(-102.5/30,-224/160,0)
    tex=node(t,'TexImage',-521,413);tex.image=plan;tex.interpolation='Linear';tex.extension='EXTEND';drive(t,tex.inputs[0],off.outputs[0]);n=grain(t,pos,26.284,-1092,-68);brightness=remap(t,n,.22,.831,amount*.54,amount*1.31,-691,-57)
    petals=mix(t,1,tex.outputs[0],brightness,'MULTIPLY',-261,395);drive(t,p.inputs[0],petals)
    p.inputs['Sheen Weight'].default_value=.149;p.inputs['Specular IOR Level'].default_value=.225
    trans=node(t,'BsdfTranslucent',91,-321);drive(t,trans.inputs[0],petals);mixer=node(t,'MixShader',432,114);mixer.inputs[0].default_value=.155;drive(t,mixer.inputs[1],p.outputs[0]);drive(t,mixer.inputs[2],trans.outputs[0]);setlink(t,t.nodes['Material Output'].inputs[0],mixer.outputs[0]);return m
petals=botanical('Calyx | petal colours',1.24,.59);growth=botanical('Calyx | shadowed florets',.657,.76)
leafm=[skin('Garden | leaves '+str(i),a,c,6.6,(.45,.768),.000164) for i,(a,c) in enumerate([('1c351b','516337'),('233c20','748248'),('1c2d13','425631')])]
def leaf(x,y,z,angle,L,dip):
    u=cos(angle)*L;v=sin(angle)*L;i=len(verts)
    verts.extend([(x,y,z),(x+.48*u-.25*v,y+.48*v+.25*u,z+dip*.47),(x+.49*u,y+.49*v,z+dip*.52+.105*L),(x+.54*u+.25*v,y+.54*v-.25*u,z+dip*.51),(x+u,y+v,z+dip)])
    faces.extend([(i,i+3,i+2,i+1),(i+1,i+2,i+4),(i+2,i+3,i+4)])
def blossom(x,y,z,r,count):
    a=rng.random()*tau
    for j in range(count):
        q=a+tau*j/count;u=r*cos(q);v=r*sin(q);i=len(verts);h=r*rng.uniform(.07,.32)
        verts.extend([(x,y,z),(x+.53*u+.38*v,y+.53*v-.38*u,z+h*.58),(x+u+.24*v,y+v-.24*u,z+h),(x+u-.24*v,y+v+.24*u,z+h),(x+.53*u-.38*v,y+.53*v+.38*u,z+h*.66)])
        faces.append((i,i+1,i+2,i+3,i+4))
cover=[]
for k in range(9):
    slots=[]
    for j in range(6):
        for i in range(6):
            x=(i+.5)/6-.5+rng.uniform(-.04,.04);y=(j+.5)/6-.5+rng.uniform(-.04,.04);z=rng.uniform(-.037,.056)
            for a in range(6):
                leaf(x,y,z-.048,a*2.4+rng.random(),rng.uniform(.077,.149),rng.uniform(-.023,.049));slots.extend([rng.choice([2,3,4])]*3)
            for a in range(3):
                q=a*2.09+rng.random();r=rng.uniform(.028,.051);u=x+.042*cos(q);v=y+.042*sin(q);h=z+rng.uniform(-.014,.021);blossom(u,v,h,r,6);slots.extend([rng.choice([0,0,0,1])]*6)
    g=mesh('Flowering groundcover | '+str(k),petals,False)
    for m in [growth]+leafm:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.asarray(slots,'i'));cover.append(g)
for o in flowers:
    o.data=rng.choice(cover);o.location.z=rng.uniform(.247,.287);o.rotation_euler.z+=rng.uniform(-.044,.044)
# A soft, planted support surface under the blossoms replaces the former cubic bedding.
for side in [-1,1]:
    X=117.5*side
    for j in range(801):
        for i in range(151):
            x=i/5-15;y=j/5-80;z=.19+.014*sin(2.31*x+.49*y)*cos(3.12*y)+rng.uniform(-.006,.006)
            z-=.081*max(0,1-min(15-abs(x),80-abs(y))/.352)
            verts.append((X+x,y-304,z));p=len(verts)-1
            if i*j:faces.append((p-152,p-151,p,p-1))
    finish('Seasonal planting | earth mound',growth,True)
print('Continuous beds',len(flowers),flush=True)

# Layered flower balls sit in groups, held above the low beds by tapered planted feet.
gold=skin('Daisy | butter','c47612','ffda52',16.17,(.51,.76),.00012)
red=skin('Salvia | scarlet','92141d','f0382c',18.32,(.54,.77),.00012)
white=skin('Daisy | ivory','e6c899','fff4d0',18.2,(.53,.81),.00012)
heads=[]
for k,m in enumerate([gold,red,white]):
    bead((0,0,0),(.622,.622,.62),36)
    slots=[1]*len(faces)
    for j in range(1580):
        t=1-2*(j+.5)/1580;a=j*2.399963;r=sqrt(1-t*t);n=V((r*cos(a),r*sin(a),t));p=n*rng.uniform(.617,.667);u=n.orthogonal().normalized();v=n.cross(u);radius=rng.uniform(.024,.045)
        for i in range(6):
            q=tau*i/6;e=(cos(q)*u+sin(q)*v)*radius;f=n.cross(e);j0=len(verts);verts.extend([p,p+.5*e-.39*f+.005*n,p+e+.012*n,p+.49*e+.35*f+.008*n]);faces.append((j0,j0+1,j0+2,j0+3));slots.append(0 if rng.random()>.073 else 1)
    g=mesh('Flower ball | '+str(k),m,False);g.materials.append(leafm[k]);g.polygons.foreach_set('material_index',np.asarray(slots,'i'));heads.append(g)
for side in (-1,1):
    for j in range(6):
        y=-230-29.6*j
        for xoff in [-10.86,10.86]:
            for k,(dx,dy,r,z) in enumerate([(0,0,1.4,1.887),(-.43,1.38,.85,1.03),(.425,-1.28,.726,.944)]):
                x=side*117.5+xoff+dx
                turn(x,y+dy,[(.162,r*.351),(.275,r*.343),(z-.41*r,r*.168),(z-.28*r,r*.407)],18)
                put(heads[(k+j)%3],(x,y+dy,z),rng.uniform(0,tau),(r,r,r))
finish('Garden | tapered topiary feet',leafm[0],True)

col=group('61 | Verger | trunks and leaf sprays')
bark=skin('Ash bark | silver furrows','463f32','91846c',4.31,(.64,.91),.0031,('rock_01',.76),.113)
for mat in leafm:
    t=mat.node_tree;p=shader(mat);trans=node(t,'BsdfTranslucent',710,-795);drive(t,trans.inputs[0],p.inputs[0].links[0].from_socket)
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');mixn=node(t,'MixShader',1174,113);mixn.inputs[0].default_value=.274;drive(t,mixn.inputs[1],p.outputs[0]);drive(t,mixn.inputs[2],trans.outputs[0]);setlink(t,out.inputs[0],mixn.outputs[0]);p.inputs['Sheen Weight'].default_value=.124
sources=[]
for variant in range(5):
    source=D.collections.new('Sophora | crown '+str(variant));sources.append(source)
    def part(g):
        ob=D.objects.new(g.name,g);source.objects.link(ob)
    rows=[];sprays=[];tilt=rng.uniform(-.12,.13)
    for z,r in [(-.06,.314),(.097,.292),(.38,.231),(1.617,.19),(2.43,.162),(3.75,.124),(4.71,.085),(5.65,.029)]:
        rows.append([(.031*z*sin(z)+tilt*z*.21+r*(1+.095*cos(7*q+z*.69))*cos(q),.039*z*cos(z)+r*(1+.074*sin(5*q+z*.54))*sin(q),z) for q in np.linspace(0,tau,41)[:-1]])
    rings(rows)
    for j in range(22):
        a=j*2.39996+.257*variant;h=2.29+j*.126;radius=rng.uniform(1.614,3.448);b0=V((.031*h*sin(h)+tilt*h*.21,.039*h*cos(h),h))
        p=b0+V((radius*cos(a),radius*sin(a),rng.uniform(1.44,3.517)));elbow=b0.lerp(p,.43)+V((.28*sin(a),-.303*cos(a),.485))
        tube([b0,b0.lerp(elbow,.44)+V((-.167,.135,.177)),elbow,elbow.lerp(p,.57)+V((.113,.021,-.069)),p],lambda t:.018+.084*(1-t)**1.4,11)
        for k in range(7):
            q=k*2.31+a;start=p.lerp(elbow,rng.uniform(0,.47));direction=V((cos(q),sin(q),rng.uniform(.12,1.3)));tip=start+direction*rng.uniform(.559,1.282);mid=start.lerp(tip,.438)+V((-.086,.094,.211))
            tube([start,mid,tip],lambda t:.008+.021*(1-t),6)
            for n in range(5):
                b1=mid.lerp(tip,(n+.4)/5);u=q+n*2.45;end=b1+V((.459*cos(u),.459*sin(u),rng.uniform(-.111,.587)))
                tube([b1,end],lambda t:.002+.009*(1-t),5);sprays.append((b1,end,u))
    part(mesh('Sophora | branch architecture',bark))
    ids=[]
    for p,q,a in sprays:
        for j in range(11):
            u=a+j*2.4;L=rng.uniform(.147,.346);centre=p.lerp(q,(j+.5)/11);v=V((L*cos(u),L*sin(u),rng.uniform(-.17,.129)));tone=rng.choices([0,1,2],[4,2,3])[0]
            for side in [-1,1]:
                mid=centre+v*.351;leaf(*mid,u+side*.526,rng.uniform(.119,.206),v.z*.48);ids.extend([tone]*3)
            leaf(*(centre+v*.7),u,rng.uniform(.101,.186),v.z*.368);ids.extend([tone]*3)
    g=mesh('Sophora | compound leaves',leafm[0],False)
    for m in leafm[1:]:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.asarray(ids,'i'));part(g)
print('Trees',len(trees),flush=True)
for ob in trees:
    ob.instance_collection=rng.choice(sources);ob.scale*=rng.uniform(.896,1.137);x,y,z=ob.location
    if abs(x)<150:continue
    for sign in [-1,1]:
        box(x+sign*1.45,y,.078,.141,3.037,.153);box(x,y+sign*1.45,.078,2.759,.141,.153)
ease(finish('Tree pits | granite rim','Granite'),.009)
for ob in trees:
    x,y,z=ob.location
    if abs(x)>150:box(x,y,.031,2.766,2.766,.047)
finish('Tree pits | humus',bark)
for i in range(4):
    for j in range(780):
        x=rng.uniform(-1.367,1.367);y=rng.uniform(-1.367,1.367);h=rng.uniform(.127,.317)
        if x*x+y*y<.118:continue
        leaf(x,y,.052,rng.random()*tau,rng.uniform(.031,.137),h)
    g=mesh('Tree pits | liriope '+str(i),leafm[i%3],False)
    for ob in trees[i::4]:
        if abs(ob.location.x)>150:put(g,(ob.location.x,ob.location.y,0),rng.randint(0,3)*pi/2)

def shift(name,origin,aim,mm,ev):
    eye=V(origin);target=V(aim);level=V((target.x,target.y,eye.z));cam=lens(name,origin,level,mm,8,ev);cam.data.shift_y=mm*(target.z-eye.z)/(36*(level-eye).length);return cam
shift('Square | north axis',(-12.26,-235.8,1.647),(0,-13.82,14.751),68,.74)
shift('Square | west promenade',(-147.43,-259.74,1.64),(-158.4,-367.24,5.73),43,.81)
shift('Square | stone and light',(88.374,-345.013,1.489),(119.666,-297.2,5.38),41,.826)
lens('Garden | scrolls',(-93.98,-252.81,38.87),(-118.07,-307.13,.15),39,9,.87)
lens('Garden | eye level',(-102.02,-227.74,1.384),(-106.996,-231.512,.871),50,7.1,.79)
lens('Square | footway',(151.4,-289.24,1.18),(156.25,-294.54,.153),37,7.1,.804)
s.render.filepath='//Stills/';s.render.resolution_percentage=100;s.cycles.samples=128;s.render.image_settings.color_depth='16';s.cycles.device='GPU'
notes=D.texts['Material sources'];notes.write('\nSpring planting, interpreted cloud scrolls and tiered floral groups. Plant distribution and species forms are artistic reconstructions. The packed plan drives the physical flower surfaces with world-space coordinates.\n')
target=root/'Tiananmen-Gardens.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert D.images['Jinshui | spring bedding plan'].packed_file
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert len([o for o in s.objects if 'order' in o and o.name.startswith('Tiananmen | ')])==80
assert len([o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Flowering groundcover |')])==9600
assert not D.actions and s.render.engine=='CYCLES'
print('REOPENED',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
