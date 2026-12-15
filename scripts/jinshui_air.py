from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(912251)
assert Path(D.filepath).name=='Tiananmen-Guangying.blend'
col=group('84 | Changan | herringbone carriageway')
def channel(sock):
    return sock.links[0].from_socket if sock.is_linked else sock.default_value
def mathnode(t,mode,a,c,x,y):
    n=node(t,'Math',x,y);n.operation=mode;drive(t,n.inputs[0],a);drive(t,n.inputs[1],c);return n.outputs[0]
def bump(t,p,h,depth,strength,x,y):
    n=node(t,'Bump',x,y);n.inputs['Distance'].default_value=depth;n.inputs['Strength'].default_value=strength
    drive(t,n.inputs['Height'],h)
    if p.inputs['Normal'].is_linked:drive(t,n.inputs['Normal'],channel(p.inputs['Normal']))
    setlink(t,p.inputs['Normal'],n.outputs[0])
def crystal(m,contrast,depth):
    p=shader(m);t=m.node_tree;geo=node(t,'NewGeometry',-2292,6821);pt=geo.outputs['Position']
    n=grain(t,pt,174,-2020,6734);band=grain(t,mapped(t,pt,(1.3,4.8,1.4),-2218,6072),2.8,-1998,6072)
    feldspar=remap(t,n,.509,.653,1.,1+contrast,-1740,6755)
    mica=remap(t,n,.337,.455,.32,1.,-1740,6474)
    shade=mix(t,1.,feldspar,mica,'MULTIPLY',-1508,6690)
    shade=mix(t,1.,shade,remap(t,geo.outputs['Random Per Island'],0,1,.88,1.129,-1615,7140),'MULTIPLY',-1260,6813)
    shade=mix(t,.55,shade,remap(t,band,.24,.76,.82,1.143,-1583,6115),'MULTIPLY',-960,6777)
    setlink(t,p.inputs[0],mix(t,.89,channel(p.inputs[0]),shade,'MULTIPLY',-600,6859))
    bump(t,p,n,depth,.43,-697,6353)
    return p

# The 392 m historic section ends at regular asphalt. Keep the existing curbs and crossing widths.
road=D.objects['04A | Canal and avenue | Mortar'];material=road.data.materials[0]
assert abs(road.dimensions.x-1700)<.02 and abs(road.dimensions.y-65)<.02
for v in road.data.vertices:
    if v.co.z>0:v.co.z=-.0016
road.data.update()
for sign in (-1,1):box(sign*523,-104,-.006,654,65,.026)
put(mesh('Asphalt | outer approaches',material,False))
D.objects.remove(D.objects['Bitumen | filled hairline joints'],do_unlink=True)
granite=skin('Changan | flamed blue granite','4f5051','85817e',1.55,(.45,.746),.00153,('rock_01',1.93))
p=crystal(granite,.59,.00107);t=granite.node_tree
geo=node(t,'NewGeometry',-2433,8700).outputs['Position'];axes=node(t,'SeparateXYZ',-2203,8800);drive(t,axes.inputs[0],geo)
slip=grain(t,mapped(t,geo,(.049,.305,1),-2190,8279),1,-1966,8312)
pos=mathnode(t,'ADD',axes.outputs[1],104,-1940,8772)
pos=mathnode(t,'ADD',pos,remap(t,slip,.18,.82,-.24,.24,-1752,8308),-1500,8726)
stripe=mathnode(t,'PINGPONG',pos,2.25,-1277,8692)
offset=mathnode(t,'SUBTRACT',stripe,1.46,-1049,8699)
rubber=remap(t,mathnode(t,'ABSOLUTE',offset,0,-841,8664),.032,.605,1,0,-619,8571)
rub=grain(t,mapped(t,geo,(.17,4.71,1),-1277,7954),1,-1038,7883)
polish=mathnode(t,'MULTIPLY',rubber,remap(t,rub,.27,.77,.3,1,-730,8057),-393,8400)
setlink(t,p.inputs[0],mix(t,polish,channel(p.inputs[0]),(.74,.746,.76,1),'MULTIPLY',-170,8430))
setlink(t,p.inputs['Roughness'],mix(t,polish,channel(p.inputs['Roughness']),.374,'MIX',-123,8194))
def clip(points,k,bound,sign):
    result=[]
    for a,c in zip(points[-1:]+points[:-1],points):
        v=(a[k]-bound)*sign;w=(c[k]-bound)*sign
        if (v<0)!=(w<0):result.append(tuple(a[q]+(c[q]-a[q])*v/(v-w) for q in range(2)))
        if w>=0:result.append(c)
    return result
u=sqrt(.125);span=40*u
def bond(section):
    count=0;total=0
    for line in range(-96,95,2):
        for i in range(-20,20):
            x=(i+.5)*2*u+(.5 if line%4==0 else -.5)*u
            y=(line+1.5)*u
            if section==0 and not (-span/2<=x<span/2):continue
            x+=section*(13.5*span)
            if section and x*section<13*span:continue
            a=pi/4 if line%4==0 else 3*pi/4
            w=.4981-rng.random()*.0007;h=.2481-rng.random()*.0006
            poly=[(x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)) for dx,dy in [(-w,-h),(w,-h),(w,h),(-w,h)]]
            for k,r in ((0,196),(1,32.5)):
                if abs((x,y)[k])>r-.6:
                    poly=clip(clip(poly,k,-r,1),k,r,-1)
            if len(poly)<3:continue
            cx=sum(q[0] for q in poly)/len(poly);cy=sum(q[1] for q in poly)/len(poly)
            z=.00678+rng.uniform(-.00059,.00055);bevel=rng.uniform(.00174,.00355)
            rows=[]
            for f,dz in ((0,-.004),(0,z-bevel),(1,z)):
                row=[]
                for px,py in poly:
                    dx=(cx-px)*cos(a)+(cy-py)*sin(a);dy=-(cx-px)*sin(a)+(cy-py)*cos(a)
                    row.append((px+f*bevel*(2*dx*cos(a)-4*dy*sin(a)),py-104+f*bevel*(2*dx*sin(a)+4*dy*cos(a)),dz))
                rows.append(row)
            rings(rows);count+=1
            total+=.5*abs(sum(p0[0]*p1[1]-p1[0]*p0[1] for p0,p1 in zip(poly,poly[1:]+poly[:1])))
    return mesh('Changan | dressed stone '+str(section),granite,False),count,total
g,count,area=bond(0)
for i in range(-13,13):put(g,((i+.5)*span,0,0))
area*=26;count*=26
for side in (-1,1):
    g,num,footprint=bond(side);put(g);count+=num;area+=footprint
print('CHANGAN',count,'footprint m2',area,'coverage',area/(392*65),flush=True)
assert .979<area/(392*65)<.994
for i in range(5):
    mat=M['Bush hammered granite '+str(i)];p=crystal(mat,.55,.00086);t=mat.node_tree
    setlink(t,p.inputs[0],mix(t,1,channel(p.inputs[0]),(1.015,.978,.965,1),'MULTIPLY',231,7161))

col=group('85 | Golden Water | moving light')
def driver(socket,expr):
    f=socket.driver_add('default_value');f.driver.expression=expr
    return f
water=M['Jinshui'];p=shader(water);t=water.node_tree
out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
for n in list(t.nodes):
    if n not in (p,out):t.nodes.remove(n)
p.inputs[0].default_value=rgb('649384');p.inputs['IOR'].default_value=1.333;p.inputs['Transmission Weight'].default_value=.847
p.inputs['Specular IOR Level'].default_value=.5
pt=node(t,'NewGeometry',-2380,147).outputs['Position']
def drift(y,rate,slope,scale):
    c=node(t,'CombineXYZ',-2124,y);driver(c.inputs[0],f'-frame*{rate/24:.7f}');driver(c.inputs[1],f'-frame*{slope/24:.7f}')
    a=node(t,'VectorMath',-1892,y);a.operation='ADD';drive(t,a.inputs[0],pt);drive(t,a.inputs[1],c.outputs[0])
    return grain(t,mapped(t,a.outputs[0],scale,-1620,y),1,-1404,y)
long=drift(441,.434,.081,(3.16,1.44,1));short=drift(-204,.232,-.086,(12.25,5.3,1))
edge=node(t,'SeparateXYZ',-1677,-777);drive(t,edge.inputs[0],pt)
bank=mathnode(t,'ABSOLUTE',mathnode(t,'ADD',edge.outputs[1],47,-1327,-781),0,-1094,-756)
mask=remap(t,bank,9.85,12.53,1,.19,-850,-677)
waves=mix(t,.28,long,short,'ADD',-742,355)
bump(t,p,mathnode(t,'MULTIPLY',waves,mask,-389,265),.043,.83,180,53)
setlink(t,p.inputs['Roughness'],remap(t,short,.23,.76,.023,.069,-188,-361))
sink=node(t,'VolumeAbsorption',665,-772);sink.inputs['Color'].default_value=rgb('589b92');sink.inputs['Density'].default_value=6.5
setlink(t,out.inputs['Volume'],sink.outputs[0])
# The background terrain lies 15 cm below the visible water. Layer the silt over it, not behind it.
bed=skin('Golden Water | sediment','1b2b28','536359',.715,(.61,.82),.009,('rock_01',3.67))
box(0,-47,-1.117,900,25,.013);put(mesh('Jinshui | soft submerged bed',bed,False))
for m in M:
    if not m.name.startswith(('Fired glaze | kiln','Imperial yellow | pooled glaze','Glazed roll')):continue
    p=shader(m);t=m.node_tree;geo=node(t,'NewGeometry',-2031,8128);point=geo.outputs['Position']
    pool=grain(t,point,12.7,-1775,8208);firing=grain(t,point,.319,-1797,7681)
    glaze=remap(t,pool,.21,.77,.135,.351,-1488,8244)
    setlink(t,p.inputs['Coat Roughness'],glaze);p.inputs['Coat IOR'].default_value=1.49
    setlink(t,p.inputs['Coat Weight'],remap(t,firing,.249,.725,.095,.35,-1470,7544))
    pits=remap(t,grain(t,point,357,-1267,7228),.301,.409,.19,1,-835,7212)
    bump(t,p,pits,.00021,.36,-571,7657)
    patina=remap(t,firing,.256,.751,.773,1.078,-1064,8015)
    setlink(t,p.inputs[0],mix(t,.83,channel(p.inputs[0]),patina,'MULTIPLY',-530,8165))

# Two travelling wave pairs on each flag. The same mapping is applied to both the fabric and stitched edge.
def flutter(ob,j,x):
    n=len(ob.data.vertices);points=np.empty((n,3),'f');ob.data.vertices.foreach_get('co',points.ravel())
    u=np.clip((points[:,0]-x-.055)/3.146,0,1.06);v=(19.851-points[:,2])/2.08
    basis=ob.shape_key_add(name='Hoist');envelope=u**.91
    for idx,(k,freq,amp) in enumerate([(8.37,3.17,.194),(15.2,5.62,.088)]):
        a=k*u+(.71-idx*2.6)*v+j*.927
        for phase,fn in ((0,'cos'),(pi/2,'sin')):
            key=ob.shape_key_add(name='Breeze '+str(idx)+' '+fn,from_mix=False);key.slider_min=-1
            delta=envelope*amp;xyz=points.copy()
            xyz[:,0]-=delta*.154*np.sin(a-phase+.72)
            xyz[:,1]+=delta*np.sin(a-phase)
            xyz[:,2]+=delta*.444*np.cos(a-phase+.23*v)
            key.data.foreach_set('co',xyz.ravel())
            fc=key.driver_add('value');fc.driver.expression=f'{fn}({freq}*frame/24 + 0.23*sin(frame*0.061+{j*.45:.4f}))*(0.83+0.16*sin(frame*0.047-{j*.49:.4f}))'
    assert np.max(np.abs(xyz[u==0]-points[u==0]))==0
for j in range(8):
    flag=D.objects['Flying silk | '+str(j)];hem=D.objects['Flag | rolled selvage'+('.%03d'%j if j else '')]
    x=(-1 if j<4 else 1)*(41+(j%4)*6)
    for ob in (flag,hem):flutter(ob,j,x)
    mod=flag.modifiers.new('Woven return','SOLIDIFY');mod.thickness=.00069;mod.offset=0
m=M['Flag silk | madder'];p=shader(m);t=m.node_tree
local=node(t,'TexCoord',-2109,4515).outputs['Generated']
thread=grain(t,mapped(t,local,(1.2,.29,8.1),-1869,4372),135,-1546,4415)
bump(t,p,thread,.00011,.34,-1153,4415);p.inputs['Sheen Weight'].default_value=.185
fog=next(n for n in M['Dry winter air'].node_tree.nodes if n.type=='VOLUME_SCATTER')
fog.inputs['Density'].default_value=.000318;fog.inputs['Anisotropy'].default_value=.297
sun=D.objects['Sun | late afternoon'];sun.data.angle=radians(.637);sun.data.energy=3.33;sun.data.color=(1,.869,.709)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.539
for ob in s.objects:
    if ob.type=='LIGHT' and ob.name.startswith('Lattice | sky return'):
        ob.data.energy*=.59
        ob.visible_glossy=False
        ob.visible_transmission=False
    if ob.type=='LIGHT' and ob.name.startswith('Lantern'):
        ob.data.energy*=.85
        ob.visible_transmission=False
# Mineral bloom and runoff are finer at the base than the broad colour washes.
for name in ('Lime plaster | gate wall','Apron | aged limestone','Fangshan | satin cut stone','Carved limestone','Marble'):
    m=M[name];p=shader(m);t=m.node_tree;wall=name.startswith('Lime')
    pt=node(t,'NewGeometry',-2020,9539).outputs['Position']
    runs=grain(t,mapped(t,pt,(14,14,1.5),-1820,9524),1,-1595,9514)
    infill=grain(t,pt,59,-1600,8970)
    patina=remap(t,runs,.22,.73,.81 if wall else .66,1.1,-1339,9501)
    speck=remap(t,infill,.28,.7,.76 if wall else .64,1.17,-1330,8925)
    value=mix(t,.72,patina,speck,'MULTIPLY',-1020,9439)
    if wall:value=mix(t,1.,value,(.95,1.014,.963,1),'MULTIPLY',-810,9421)
    setlink(t,p.inputs[0],mix(t,.73,channel(p.inputs[0]),value,'MULTIPLY',-557,9433))
    bump(t,p,infill,.00083 if wall else .0015,.39,-393,9029)
for m in M:
    if not m.name.startswith('Fired glaze | kiln'):continue
    p=shader(m);t=m.node_tree;pt=node(t,'NewGeometry',-1947,10100).outputs['Position']
    west=node(t,'SeparateXYZ',-1721,10100);drive(t,west.inputs[0],pt)
    wear=remap(t,west.outputs[0],-38,27,1,.18,-1469,10105)
    wash=remap(t,grain(t,pt,2.714,-1654,9703),.32,.74,.11,.71,-1411,9769)
    stain=mathnode(t,'MULTIPLY',wear,wash,-1134,10022)
    setlink(t,p.inputs[0],mix(t,stain,channel(p.inputs[0]),(.705,.797,.88,1),'MULTIPLY',-867,10115))
new_views=[('Jinshui | breeze',(-7.51,-60.19,1.68),(-9.26,-40.2,.917),34,.73),('Changan | granite',(-30.1,-137.68,.81),(-28.37,-130.83,.007),52,.65),('Tower | silk',(-48,-36.32,17.5),(-44,-17.45,18.87),79,.515)]
for name,eye,aim,mm,ev in new_views:lens(name,eye,aim,mm,9,ev)
west=D.objects['Capital | west light'];west.location=(-104.5,-138.35,1.72)
aim=V((-14.0,-18,1.72))-west.location
west.rotation_euler=aim.to_track_quat('-Z','Y').to_euler();west.data.lens=48.9
west.data.dof.focus_distance=aim.length;west.data.shift_y=.099
lens('Gate | foot of the bridge',(14.31,-55,2.37),(-3.71,-17,12.06),26,9,.62)
lens('Gate | painted lintel',(-22.41,-47.27,7.73),(-6.04,-12,22.91),53,8,.75)
bird=lens('Jinshui | plaza from above',(24,-679,253),(0,-310,4.9),29.5,10,.64)
assert bird.name=='Jinshui | plaza from above'
s.frame_set(1)
print('WIND / WATER',len(D.shape_keys),len(water.node_tree.animation_data.drivers),flush=True)
