from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Tiananmen-Gardens.blend'
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];ids=[]
rng=random.Random(9236);rand=rng.uniform
col=group('62 | Spring | ruyi and petunias')
def slot(i):ids.extend([i]*(len(faces)-len(ids)))
def grow(label,materials):
    assert len(ids)==len(faces)
    g=mesh(label,materials[0],False)
    for m in materials[1:]:g.materials.append(m)
    g.polygons.foreach_set('material_index',np.array(ids,'i'));ids.clear()
    g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),bool));return g
def tissue(name,lo,hi):
    m=skin(name,lo,hi,33,(.47,.74),.000095);t=m.node_tree;p=shader(m)
    p.inputs['Specular IOR Level'].default_value=.203
    trans=node(t,'BsdfTranslucent',840,-583);drive(t,trans.inputs[0],p.inputs[0].links[0].from_socket)
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');n=node(t,'MixShader',1190,27)
    n.inputs[0].default_value=.214;drive(t,n.inputs[1],p.outputs[0]);drive(t,n.inputs[2],trans.outputs[0]);setlink(t,out.inputs[0],n.outputs[0]);return m
green=[M['Garden | leaves '+str(i)] for i in range(3)]
turf=[tissue('Mown lawn '+str(i),a,c) for i,(a,c) in enumerate([('364c0d','95aa33'),('324816','648522'),('4d6511','a9b74b')])]
sun=tissue('Anthers | pollen','c65b0b','ffcc35');core=tissue('Throat | petunia','290a1b','870f27')
petals=[tissue('Floral silk '+str(i),a,c) for i,(a,c) in enumerate([('ae031d','ff2141'),('db8002','fff131'),('92052f','ee326b'),('b92f0a','ff7521'),('702c68','ed91cf')])]
allm=green+turf+[sun,core]+petals
loam=skin('Planting | friable soil','291c10','52442a',9,(.69,.93),.004,('rock_01',.339))
up=V((0,0,1))
def blade(p,a,h,r,w,sag,shade,steps=4):
    u=V((cos(a),sin(a),0));v=up.cross(u);k=len(verts);bend=rand(-.39,.39)
    for j in range(steps+1):
        f=j/steps;c=p+r*f**1.62*(u+bend*f*v)+up*h*(f-sag*f**2.76)
        side=w*(1-.98*f**2.65)*(v+.47*f*u);verts.extend((c-side,c+side))
        if j:faces.append((k,k+1,k+3,k+2));k+=2
    slot(shade)
def foliage(p,u,v,n,h,tone):
    k=len(verts);fold=rand(.17,.37)*h
    verts.extend((p,p+h*(.41*u-.29*v),p+.54*h*u+fold*n,p+h*(.55*u+.26*v),p+h*u+.42*fold*n))
    faces.extend([(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+2),(k+2,k+4,k+3)]);slot(tone)
def flower(p,n,r,shade,close=False):
    u=n.orthogonal().normalized();v=n.cross(u);a=rand(0,tau)
    # Fluted joined throats below independent overlapping lobes.
    for layer in range(2 if shade==9 or close and rng.random()<.42 else 1):
        count=(8 if shade==9 else 5)-layer;w=sin(pi/count)*1.15
        for j in range(count):
            q=a+j*tau/count+rand(-.13,.13)+.62*layer;axis=u*cos(q)+v*sin(q);side=n.cross(axis)
            d=axis*r*rand(.85,1.18)*(1-.45*layer);l=side*w*r*(1-.4*layer);z=n*r*rand(.44,.84)*(1+.46*layer)
            if close:
                phase=rand(0,tau);twist=rand(-.23,.21);k=len(verts)
                for row in range(5):
                    f=(.018,.345,.664,.897,1)[row]
                    for j1 in range(7):
                        v1=(j1-3)/3;rib=.061*sin(10*v1+phase)*f**3
                        out=f*(1-.217*v1**2*f**3-.044*cos(v1*pi*1.56)*f**6)
                        verts.append(p+d*out+l*(v1*(.91*f+.22*sin(pi*f))+.14*f**2)+z*(1.027*f+.29*f*v1*v1-.29*f**4+twist*f*v1+rib))
                        if row*j1:
                            j2=len(verts)-1;faces.append((j2-8,j2-1,j2,j2-7))
                continue
            k=len(verts);verts.extend((p,p+.51*d-.64*l+.62*z,p+.48*d+.4*z,p+.52*d+.61*l+.59*z,
                p+.78*d-.63*l+.97*z,p+d+.83*z,p+.84*d+.59*l+z))
            faces.extend(((k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+5,k+2),(k+2,k+5,k+6,k+3)))
        slot(shade)
    k=len(verts);verts.append(p+n*r*.49)
    verts.extend(p+.23*r*((u*cos(q*tau/5)+v*sin(q*tau/5))+n) for q in range(5))
    faces.extend((k,k+j+1,k+(j+1)%5+1) for j in range(5));slot(6 if shade==9 or rng.random()<.41 else 7)
    if close:
        for j in range(3):
            q=a+j*2.094;start=p+.11*r*(u*cos(q)+v*sin(q));tube((start,start+rand(.47,.62)*r*n),r*.032,3)
        slot(6)

bed=D.collections['60 | Garden | scroll planting']
for o in list(bed.objects):
    if o.name.startswith(('Flower ball |','Garden | tapered')):D.objects.remove(o,do_unlink=True)
    elif o.name.startswith('Seasonal planting | earth mound'):o.data.materials[0]=loam
for k in range(3):
    bead((0,0,0),(.873,.873,.873),48);slot(2)
    for j in range(3260):
        z=rand(-1,1);a=rand(0,tau);r=sqrt(1-z*z);n=V((r*cos(a),r*sin(a),z));u=n.orthogonal().normalized();v=n.cross(u)
        p=n*(rand(.917,.988)+.016*sin(12*a+8*z));q=rand(0,tau);side=u*cos(q)+v*sin(q);stem=.78*n
        tube([stem,p],.0026,3);slot(0)
        for sign in (-1,1):foliage(stem.lerp(p,rand(.57,.74)),sign*side+.18*n,sign*n.cross(side),n,rand(.05,.092),rng.randrange(3))
        if rng.random()<.082:continue
        flower(p,(n+rand(-.53,.51)*side+up*.19).normalized(),rand(.025,.046),10+k,True)
    g=grow('Petunia | planted globe '+str(k),allm)
    for sign in (-1,1):
        for y in (-245.8,-304,-362.2):
            radius=(.805,.998,.848)[k];x=sign*(129.012-.76*(k==1));y+=3.98*(k-1)
            put(g,(x,y,radius+.202),rand(0,tau),(radius,)*3)
            turn(x,y,[(.074,.241),(.17,.224),(.22,.169),(.41,.147)],27)
    finish('Petunia | low spindle',green[2],True)
print('Spheres complete',flush=True)

def pattern(x,y):
    u=abs(x)-117.5;v=abs(y)-304;edge=min(15-abs(u),80-abs(v))
    if edge<.88:return 8
    if edge<1.78:return 3
    t=(v+16)%32-16;d=hypot(u+1.26,t*.769);theta=atan2(t*.769,u+1.26)
    curl=abs(sin(theta+.54*d))*min(4,d)
    if d>10.13:return 3
    if d>8.57:return 9
    return 3 if d>1.24 and curl<1.24 else 8

# Keep each plant a single species across the curved bed boundaries.
plan=D.images['Jinshui | spring bedding plan'];plan.use_fake_user=True
pixels=np.empty((4096,768,4),'f');palette={3:rgb('648421'),8:rgb('db153b'),9:rgb('ffd622')}
for j in range(640):
    for i in range(120):pixels[round(j*6.4):round((j+1)*6.4),round(i*6.4):round((i+1)*6.4)]=palette[pattern(102.625+i*.25,224.125+j*.25)]
plan.pixels.foreach_set(pixels.ravel());plan.update();plan.pack();del pixels
cover={}
def patch(grid,width,k):
    key=(grid,k)
    if key in cover:return cover[key]
    for j,shade in enumerate(grid):
        x=(j%width+.5-width*.5)*.25;y=(j//width+.5-width*.5)*.25
        if shade==3:
            for i in range(174):
                p=V((x+rand(-.13,.13),y+rand(-.13,.13),.156));blade(p,rand(0,tau),rand(.064,.111),rand(.01,.051),rand(.002,.005),.11,rng.randint(3,5),2)
            continue
        p=V((x+rand(-.024,.024),y+rand(-.024,.024),.104));h=rand(.151,.243)
        for m in range(7):
            a=rand(-.41,.41)+m*2.4;u=V((cos(a),sin(a),0));d=rand(.053,.128) if m else .019
            tip=p+d*u+up*(h+rand(-.036,.043)+.024*(shade==9));tube([p,tip],.0028,3);slot(0)
            for sign in (-1,1):
                e=u+sign*up.cross(u)+rand(-.18,.67)*up;foliage(p.lerp(tip,rand(.47,.81)),e,up.cross(e),up,rand(.065,.098),rng.randrange(3))
            flower(tip,(up+u*rand(.16,.99)).normalized(),rand(.035,.058),shade)
    g=grow('Flowering groundcover | rooted '+str(len(cover)),allm);cover[key]=g;return g

obs=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Flowering groundcover |')];assert len(obs)==9600
for o in obs:
    x,y,_=o.location;grid=tuple(pattern(x+.25*(j%4-1.5),y+.25*(j//4-1.5)) for j in range(16))
    o.scale=(1,)*3;o.rotation_euler=(0,0,0);o.location.z=0
    if len(set(grid))==1:
        o.data=patch(grid,4,rng.randrange(6));o.rotation_euler.z=rng.randrange(4)*pi/2
    else:
        for j in (0,2,8,10):
            data=patch(tuple(grid[j+i] for i in (0,1,4,5)),2,0);pos=(x+(.25 if j%4 else -.25),y+(.25 if j>=8 else -.25),0)
            if j:put(data,pos)
            else:o.data=data;o.location=pos
print('Physical planting modules',len(cover),flush=True)

col=group('63 | Verger | understorey')
bark=M['Ash bark | silver furrows'];p=shader(bark);t=bark.node_tree
pos=node(t,'NewGeometry',-1680,-1250).outputs['Position'];co=mapped(t,pos,(1,1,.122),-1410,-1250)
ridged=grain(t,co,21,-1150,-1250);mask=remap(t,ridged,.361,.529,.27,1.14,-840,-1250)
setlink(t,p.inputs[0],mix(t,.84,p.inputs[0].links[0].from_socket,mask,'MULTIPLY',249,747))
bump=node(t,'Bump',281,-1023);bump.inputs['Strength'].default_value=.78;bump.inputs['Distance'].default_value=.009
drive(t,bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);drive(t,bump.inputs['Height'],mask);setlink(t,p.inputs['Normal'],bump.outputs[0])
for variant in range(5):
    source=D.collections['Sophora | crown '+str(variant)]
    for j in range(8):
        a=(j+rand(-.32,.32))*pi/4;u=V((cos(a),sin(a),0));v=up.cross(u)
        tube([.11*u+up*rand(.38,.94),.18*u+.278*up,.281*u+.097*up,rand(.41,.54)*u+rand(-.126,.115)*v+.029*up,.618*u-.026*up],lambda f:.025+.089*(1-f)**.71,11)
    g=mesh('Sophora | root flares',bark);source.objects.link(D.objects.new(g.name,g))
dead=tissue('Verger | leaf litter','70502a','bf8d44')
under=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Tree pits | liriope')]
for o in s.objects:
    if o.name.startswith('Tree pits | humus'):o.data.materials[0]=loam
for k in range(5):
    for j in range(154):
        x=rand(-1.275,1.275);y=rand(-1.275,1.275)
        if x*x+y*y<.13:continue
        b0=V((x,y,.046));h=rand(.17,.406);a=rand(0,tau)
        for i in range(17):
            arch=rand(.086,.82);q=i*2.4+a
            blade(b0+V((.021*cos(q),.021*sin(q),0)),q,h*rand(.71,1.19),.28*arch+.023,rand(.004,.011),arch,rng.choice((0,1,1,2,3,4)) if rng.random()>.06 else 6,7)
    for j in range(157):
        q=rand(0,tau);u=V((cos(q),sin(q),0));foliage(V((rand(-1.277,1.277),rand(-1.277,1.277),.057)),u,up.cross(u),up,rand(.043,.105),6)
    g=grow('Verger | tufted liriope '+str(k),green+turf+[dead]);
    for o in under[k::5]:o.data=g
print('Tufted tree pits',len(under),flush=True)
lens('Garden | spring border',(132.7,-248.75,1.05),(128.43,-245.8,1.097),56,5.6,.97)
lens('Garden | petal',(127.26,-246.72,1.74),(128.21,-246.24,1.42),78,8,1.08)
lens('Garden | west beds',(-133.18,-274.18,1.56),(-114,-304,.68),39,9,.954)
D.texts['Material sources'].write('\nSpring planting study. Visual references only, no press photographs embedded: Beijing Daily, April 28, 2025, https://xinwen.bjd.com.cn/content/s680f61bee4b0ec1c3d966983.html . Six groups of three globes. Local plant layout and scrolls interpreted.\n')
target=root/'Tiananmen-Spring.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert sum(o.name.startswith('Petunia | planted globe') for o in s.objects)==18
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80
print('Reopened',len(s.objects),len(D.images),flush=True)
