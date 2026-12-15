from pathlib import Path
import ast
root=Path(__file__).parent
for mod in ['court_finish.py','daylight.py']:
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Atmosphere.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(4446)

# Colonnades face the square. Positive local depth points into each building.
col=group('48 | East and west | bronze door bays')
alloy=skin('Oxidised brass | window members','5a432c','977f53',4,(.241,.535),.000274);shader(alloy).inputs['Metallic'].default_value=.68
metal=skin('Enamel | bronze black','1b1d1a','3e3528',1.47,(.272,.443),.000112);shader(metal).inputs['Metallic'].default_value=.44
gran=skin('Pale granite | plucked','998f84','c9beb0',1.75,(.49,.86),.00141,('rock_01',1.87),.16)
light=skin('Travertine | face bed','c2bcab','e2dbc7',.76,(.45,.71),.00132,('rock_01',2.34),.09)
dark=skin('Basalt | honed steps','484542','76706a',3.22,(.358,.612),.001,('rock_01',1.02),.09)
glasses=[]
for k,h in enumerate(['485052','434d51','303e43','2b3438','584d40','495258']):
    m=new('Bronze glass | bay '+str(k),h,.12);p=shader(m);p.inputs['Metallic'].default_value=.245;p.inputs['Coat Weight'].default_value=.65;p.inputs['Coat Roughness'].default_value=.049
    t=m.node_tree;q=node(t,'NewGeometry',-890,211).outputs['Position'];n=grain(t,q,.392,-654,312);bump=node(t,'Bump',-272,162);bump.inputs['Strength'].default_value=.152;bump.inputs['Distance'].default_value=.042;drive(t,bump.inputs['Height'],n);drive(t,p.inputs['Normal'],bump.outputs[0]);glasses.append(m)
for side in (-1,1):
    for k in range(-7,8):
        cy=-400+7.45*k
        for sign in (-1,1):
            box(side*235.19,cy+sign*3.617,16.36,.83,.198,24.73)
            box(side*235.12,cy+sign*3.544,4.168,1.084,.381,.336)
        for z in [4.038,8.74,10.28,15.22,20.3,25.27,28.77]:box(side*235.216,cy,z,.71,7.215,.16)
    ease(finish('Entrance | deep jambs',gran),.011)
    for k in range(-7,8):
        cy=-400+7.45*k
        for j in range(-3,4):box(side*235.14,cy+1.15*j,16.3,.241,.081,24.65)
        for j in range(6):
            y=cy+(j-2.5)*1.15
            for z in [4.43,7.718,8.31,9.46,12.734,17.78,22.843,26.92]:box(side*235.075,y,z,.087,1.146,.055)
            box(side*235.073,y,4.237,.091,1.11,.339)
        for z in [8.62,10.164,15.104,20.18,25.16]:box(side*234.87,cy,z,.142,7.215,.093)
    ease(finish('Entrance | anodised bronze',alloy),.006)
    for k in range(-7,8):
        cy=-400+7.45*k
        for j in range(6):
            y=cy+(j-2.5)*1.15
            for a,c in [(4.21,8.7),(8.83,10.23),(10.36,15.14),(15.3,20.25),(20.37,25.22),(25.35,28.7)]:box(side*235.31,y,(a+c)/2,.088,1.136,c-a)
    g=mesh('Entrance | separate reflecting lights',glasses[0],False)
    for m in glasses[1:]:g.materials.append(m)
    idx=np.repeat(np.random.default_rng(65+side).choice(6,len(g.polygons)//6,p=(.17,.19,.24,.17,.069,.161)).astype('i'),6);g.polygons.foreach_set('material_index',idx);put(g)
    for k in range(-7,8):
        for j in (-1,0,1):
            y=-400+7.45*k+2.30*j
            for sign in (-1,1):
                u=y+sign*.107;tube([(side*x,u,z) for x,z in [(235.302,5.026),(235.004,5.026),(234.947,5.081),(234.947,5.891),(235.004,5.946),(235.302,5.946)]],.032,9)
    finish('Entrance | paired pulls',alloy,True)
    for j in range(20):
        x=side*(202.63+.71*j);h=.2*(j+1)
        box(x,-400,h-.051,.066,123.988,.106)
        for k in range(-14,15):box(x+side*.35,-400+k*4.136,h+.004,.706,.011,.012)
    finish('Stair | cut nosings and joints',dark)
    for k in (-1,1):
        for j in range(20):
            x=side*(203+.71*j);h=.2*(j+1)
            box(x,-400+k*61.678,.5*h+.143,.708,.678,h+.29)
        for j in range(11):box(side*212.501,-400+k*(48.18+1.364*j),17.5,.134,.018,26.14)
    ease(finish('Stair | stepped cheek',gran),.012)
    for k in [-59.1,-37.4,-18.75,18.75,37.4,59.1]:
        for j in range(0,20,3):
            x=side*(203+.71*j);z=.2*(j+1);tube([(x,-400+k,z),(x,-400+k,z+.954)],.028,8)
        for dz in (.46,.96):tube([(side*202.57,-400+k,dz+.078),(side*216.68,-400+k,dz+4.051),(side*217.22,-400+k,dz+4.051)],.038,9)
    finish('Stair | brushed rail',alloy,True)

col=group('49 | Hall | fluted capitals and soffits')
for j in range(12):
    y=-400+(j-5.5)*9.35
    for z,r,h in [(4.095,2.24,.177),(4.51,2.12,.092),(4.676,2.045,.102),(4.98,1.97,.091),(5.43,1.663,.067),(5.56,1.619,.045),(27.168,1.459,.112),(27.42,1.59,.146),(27.69,1.577,.116),(28.315,1.941,.153),(28.657,2.033,.122),(28.847,2.106,.102)]:
        turn(-221,y,[(z-h/2,r-.024),(z-h*.28,r),(z+h*.22,r),(z+h/2,r-.024)],72)
    for k in range(32):
        a=k*tau/32
        tube([(-221+cos(a)*(1.56+.417*t),y+sin(a)*(1.56+.417*t),27.768+t*.672) for t in np.linspace(0,1,8)],lambda t:.06+.067*sin(t*pi),8)
    for z in [7.97,10.98,13.99,17,20.01,23.02,26.03]:
        r=1.56-.17*(z-6)/21.22;turn(-221,y,[(z-.007,r+.0015),(z+.007,r+.0015)],72)
finish('West | turned stone collars',light,True)
for j in range(79):
    y=-400+(j-39)*1.47
    for z in [30.06,32.51]:box(-215.71,y,z,.37,.474,.149)
    for z in [33.39,36.53]:box(-215.242,y,z,.775,.834,.289)
for z,x,w,h in [(29.633,214.887,.39,.16),(29.93,215.603,.46,.207),(32.669,215.421,.912,.098),(33.167,215.169,1.43,.089),(34.205,214.528,.71,.13),(36.267,215.773,1.44,.081)]:box(-x,-400,z,w,118.97,h)
ease(finish('West | dentils and returns',light),.009)
for i in range(3):
    for j in range(-12,13):
        x=-218.52-6.13*i;y=-400+j*4.66
        for v in (-1,1):
            box(x+v*2.772,y,29.22,.172,4.51,.29);box(x,y+v*2.109,29.22,5.44,.167,.29)
ease(finish('West | portico coffers',gran),.027)
for g0 in list(D.collections['46 | Tower | enamel crest and grain sheaves'].objects):
    from mathutils import Matrix
    ob=g0.copy();col.objects.link(ob)
    ob.matrix_world=Matrix.Translation((-212.37,-400,34.56))@Matrix.Rotation(pi/2,4,'Z')@Matrix.Scale(2.355,4)@Matrix.Translation((0,12.247,-24.55))

col=group('50 | Museum | lintel, bronze fretwork and granite')
for o in s.objects:
    if o.type!='MESH':continue
    if o.name.startswith('Museum | name frieze'):
        o.location.x-=1.957;o.location.z-=1.13
    elif 210.43<o.location.x<210.95 and 32.45<o.location.z<32.71 and -420<o.location.y<-380:
        o.location.x-=2.011;o.location.z-=1.13
for k in range(-24,25):
    if -7<=k<=7:continue
    y=-400+2.49*k
    for sign in (-1,1):
        box(210.367,y+sign*.919,30.602,.304,.092,3.27)
        for j in range(4):
            z=29.431+.779*j;box(210.246,y+sign*.571,z,.152,.698,.083);box(210.228,y+sign*.268,z+.141,.134,.074,.358)
    for dz in [-1.567,1.567]:box(210.337,y,30.602+dz,.311,2.491,.116)
ease(finish('Museum | bronze thunder fret',alloy),.009)
for k in range(-6,7):
    y=-400+7*k
    for z,w,h in [(4.263,2.842,.451),(5.429,2.61,.12),(5.619,2.263,.188),(27.308,2.217,.204),(27.612,2.764,.226)]:box(224,y,z,8.35,w,h)
    for j in range(10):box(220.46,y,6.162+j*2.263,.174,2.008,.026)
    for k0 in [-1,1]:box(220.479,y+.908*k0,16.589,.128,.115,21.711)
for side in [-1,1]:
    for j in range(12):
        for k in range(5):box(212.848,-400+side*(49.023+3*k),5.38+j*2.44,.395,2.982,2.389)
ease(finish('Museum | ashlar and column bases',light),.022)

# Natural joints leading up to the gate, staggered paving, and warm reflected light inside each arch.
col=group('51 | Gate | bluestone aprons and reveals')
pa=[]
for n,c in enumerate(['a4a29a','acaba1','a29f98','93938e','aeaaa2']):pa.append(skin('Chiselled granite '+str(n),'787772',c,.77,(.538,.782),.00167,('rock_01',2.69)))
for j in range(17):
    for i in range(108):box((i-53.5+.5*(j%2))*1.18,-32.51+j*.824,-.035,1.174,.817,.115)
g=mesh('Approach | trimmed bluestone setts',pa[0],False)
for m in pa[1:]:g.materials.append(m)
g.polygons.foreach_set('material_index',np.repeat(np.random.default_rng(1947).integers(0,len(pa),len(g.polygons)//6,dtype='i'),6));ease(put(g),.003)
for x in (-29,-14,0,14,29):
    for side in (-1,1):
        l=D.lights.new('Portal | indirect bounce','AREA');l.shape='RECTANGLE';l.size=3.75;l.size_y=3.19;l.energy=32.4 if x else 58.6;l.color=(.952,.925,.835)
        ob=D.objects.new('Reveals | diffuse return',l);col.objects.link(ob);ob.location=(x,side*17.998,2.607);ob.rotation_euler=V((.024,-side,.102)).to_track_quat('-Z','Y').to_euler();l.specular_factor=.11
for ob in s.objects:
    if ob.type=='LIGHT' and ob.name.startswith('Lattice | sky return'):ob.data.specular_factor=.21
main=D.objects['Jinshui vista'];s.camera=main;s.view_settings.exposure=main['exposure_ev'];s.render.resolution_percentage=100
for name,sign in [('Portico east',1),('Portico west',-1)]:
    lens(name,(sign*156.8,-426.3,1.67),(sign*221,-401,16.3),33,8,.87 if sign>0 else 1.17)
for name in ['East','West']:D.objects[name]['exposure_ev']=.81 if name=='East' else 1.28
s.render.filepath='//Stills/';s.cycles.samples=128;s.render.image_settings.color_depth='16'
D.texts['Material sources'].write('\nPorticos: door lights, granite joints, capitals, coffers and bronze work modelled as interpretive construction. East and west interiors not surveyed.\n')
b.context.preferences.filepaths.save_version=0
project=root/'Axis-Porticos.blend';b.ops.wm.save_as_mainfile(filepath=str(project),compress=True)
b.ops.wm.open_mainfile(filepath=str(project));D=b.data;s=b.context.scene
assert s.render.engine=='CYCLES' and (s.render.resolution_x,s.render.resolution_y)==(3840,2160)
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len(D.collections['21 | Raised characters'].objects)==18 and not D.actions
assert len([o for o in s.objects if o.name.startswith('Flying silk | ') and o.dimensions.x<3.5])==8
print('VERIFIED',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
check=compile((root/'inspect_axis.py').read_text(encoding='utf8'),'inspect_axis.py','exec')
sys.argv=['blender','--','33','16','Gate on axis','Jinshui vista','Wall and bridge','Portico west','Portico east','East','West','East opening','Passage','Hall','Bridge','Imperial Way']
exec(check)
sys.argv=['blender','--','100','48','Jinshui vista','Tower hall','Bridge']
exec(check)
