from pathlib import Path
import ast

root=Path(__file__).parent
for mod in ['court_finish.py','daylight.py']:
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Daylight.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(4210)
for name in ['05 | Visitors','31 | Visitors - independent street figures']:
    c=D.collections[name];c.hide_render=True;c.hide_viewport=True
    c['usage']='Scale references only. Excluded from the architectural render.'

# Keep the light direction and sun disk of the spherical capture. Shape the high cloud layer in sky space.
t=s.world.node_tree;bg=t.nodes['Background'];hdr=t.nodes['Environment Texture'].outputs[0]
dirn=node(t,'TexCoord',-2210,1180).outputs['Generated'];sep=node(t,'SeparateXYZ',-1970,1180);drive(t,sep.inputs[0],dirn)
high=remap(t,sep.outputs[2],-.05,.58,0,1,-1700,1330)
cloud=grain(t,mapped(t,dirn,(1.6,2.75,5.5),-1930,870),1.35,-1610,870)
mask=remap(t,cloud,.407,.632,.0,.59,-1300,892)
hemi=mix(t,high,(.99,.99,.96,1),(.4,.648,1.034,1),'MIX',-1000,1216)
sky=mix(t,.84,hdr,hemi,'MULTIPLY',-745,957)
sky=mix(t,mask,sky,(.695,.75,.821,1),'ADD',-507,798)
setlink(t,bg.inputs[0],sky);bg.inputs[1].default_value=.59
bg.location=(0,758);t.nodes['World Output'].location=(298,790)
if s.view_settings.view_transform=='AgX':s.view_settings.look='AgX - Medium High Contrast'
fog=next(n for n in M['Dry winter air'].node_tree.nodes if n.type=='VOLUME_SCATTER');fog.inputs['Density'].default_value=.00017
fog.inputs['Color'].default_value=(.734,.828,.98,1)
print('Sky',s.view_settings.view_transform,s.view_settings.look,flush=True)

# Thin dirt in sheltered creases, flaked calcite grains and long faint mineral veins.
for m in [m for m in M if m.name in ('Marble','Carved limestone','Granite','Fangshan | satin cut stone') or m.name.startswith(('Paving','Bush hammered granite'))]:
    t=m.node_tree;p=shader(m);src=p.inputs[0]
    if not src.is_linked:continue
    pos=node(t,'NewGeometry',-1935,-1503).outputs['Position']
    base=src.links[0].from_socket
    mineral=grain(t,mapped(t,pos,(.886,1.462,2.95),-1650,-1447),3.1,-1390,-1435)
    line=node(t,'Math',-1127,-1418);line.operation='PINGPONG';drive(t,line.inputs[0],mineral);line.inputs[1].default_value=.435
    edge=remap(t,line.outputs[0],.417,.435,0,.128,-865,-1390)
    veins=mix(t,edge,base,(.319,.37,.432,1),'MULTIPLY',-443,-1254)
    pores=grain(t,pos,246,-1540,-1833);pit=remap(t,pores,.175,.39,.97,0,-1225,-1835)
    speckle=mix(t,pit,veins,(.541,.513,.485,1),'MULTIPLY',-233,-1183)
    ao=node(t,'AmbientOcclusion',-720,-917);ao.inputs['Distance'].default_value=.28;ao.samples=4
    worn=mix(t,.39,speckle,ao.outputs[0],'MULTIPLY',273,-1024)
    setlink(t,src,worn);n=node(t,'Bump',190,-1694);n.inputs['Distance'].default_value=.00051;n.inputs['Strength'].default_value=.43;n.invert=True;drive(t,n.inputs['Height'],pit)
    if p.inputs['Normal'].is_linked:drive(t,n.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],n.outputs[0]);p.inputs['Specular IOR Level'].default_value=.29
for name in ['Gilt bronze','Mineral gold','Lacquer','Silk','Red enamel']:
    p=shader(M[name]);p.inputs['Specular IOR Level'].default_value=.345
    if name=='Silk':p.inputs['Sheen Weight'].default_value=.23

# Ripples on the Jinshui: two wavelengths at oblique angles, with a quieter wind shadow near the banks.
water=M['Jinshui'];t=water.node_tree;t.nodes.clear();p=node(t,'BsdfPrincipled',725,0);out=node(t,'OutputMaterial',1085,0);drive(t,out.inputs[0],p.outputs[0])
pos=node(t,'NewGeometry',-1510,20).outputs['Position'];small=grain(t,mapped(t,pos,(1,3.9,1),-1260,300),7.85,-906,314)
big=grain(t,mapped(t,pos,(1.7,1,1),-1314,-133),1.66,-920,-166)
mixwaves=mix(t,.244,big,small,'ADD',-524,-191)
wave=node(t,'Bump',205,-278);wave.inputs['Distance'].default_value=.039;wave.inputs['Strength'].default_value=.59;drive(t,wave.inputs['Height'],mixwaves);drive(t,p.inputs['Normal'],wave.outputs[0]);p.inputs['IOR'].default_value=1.333
p.inputs['Metallic'].default_value=0;drive(t,p.inputs[0],mix(t,big,rgb('132e2c'),rgb('43635b'),'MIX',246,395));drive(t,p.inputs['Roughness'],remap(t,small,.25,.71,.044,.118,181,113))

# Make the tenon, layered wreath, ribbons and five arched openings of the crest legible from the gallery.
col=group('46 | Tower | enamel crest and grain sheaves')
gold=skin('Repousse | gold leaf','94601d','f3ca69',4.1,(.241,.37),.000245);shader(gold).inputs['Metallic'].default_value=.71
enamel=skin('Repousse | cinnabar','9e1315','bc2221',3.1,(.371,.481),.00017)
for ob in list(D.collections['02 | Double eaves'].objects):
    if ob.type!='MESH':continue
    if ob.data.materials[0].name in ['Mineral gold','Gilt bronze','Silk']:
        cut(ob,lambda x,y,z:abs(x)<1.67 and -12.6<y<-11.92 and z>22.85 and z<26.15)
cy=-12.247;cz=24.55
def crest_arc(radius,yy,thick,a=0,c=tau,n=128):
    tube([(radius*cos(q),cy+yy,cz+radius*sin(q)) for q in np.linspace(a,c,n+1)],thick,9)
tube([(0,cy+.254,cz),(0,cy+.03,cz)],1.465,144);finish('Crest | chased metal backing',gold,True)
tube([(0,cy+.026,cz),(0,cy-.017,cz)],1.365,144);finish('Crest | enamel ground',enamel,True)
for radius,yy,thick in [(1.48,.02,.031),(1.19,-.038,.021),(1.114,-.044,.014)]:crest_arc(radius,yy,thick)
for side in [-1,1]:
    for j in range(39):
        a=-1.32+j*.0689
        for row in (0,1,2):
            r=1.224+row*.092;x=side*r*cos(a);z=cz+r*sin(a);b0=a+(.44 if row==0 else -.33 if row==2 else .03)
            tube([(x-side*sin(b0)*v,cy-.038-.018*row-.032*sin(pi*v/.15),z+cos(b0)*v) for v in np.linspace(0,.15,9)],lambda u:.0025+.031*sin(pi*u)**.72,8)
    for j in range(4):
        tube([(side*(.068+q*.948),cy-.063-j*.005,cz-1.313+q*q*.479+j*.03) for q in np.linspace(0,1,32)],.011,6)
for j in range(5):
    x=(j-2)*.369;z=cz+.757-abs(j-2)**1.69*.115;r=.237 if j==2 else .119
    a=pi/2-(j-2)*.315
    k=len(verts);verts.extend([(x+r*(1 if i%2==0 else .404)*cos(q),cy-.071,z+r*(1 if i%2==0 else .404)*sin(q)) for i,q in enumerate(np.linspace(a,a+tau,11)[:-1])]);verts.append((x,cy-.126,z))
    for i in range(10):faces.append((k+10,k+i,k+(i+1)%10))
for i in range(-5,6):box(i*.138,cy-.064,cz-.332,.044,.062,.21)
for w,h,z in [(2.026,.059,-.564),(1.81,.056,-.475),(1.659,.037,-.248),(1.21,.054,-.038)]:box(0,cy-.078,cz+z,w,.073,h)
for z,w in [(-.21,.862),(-.054,.676)]:
    for j in range(-25,26):
        xx=w*j/25;box(xx,cy-.082,cz+z+.084*(j/25)**6,2.06*w/50,.084,.091)
for sign in [-1,1]:
    for j in range(2):
        box(sign*(.178+j*.36),cy-.061,cz-.659,.245,.055,.18)
    box(sign*.797,cy-.061,cz-.644,.129,.055,.148)
for i in range(-2,3):
    x=i*.349;tube([(x+.073*cos(a),cy-.093,cz-.673+.075*sin(a)) for a in np.linspace(0,pi,19)],.017)
for i in range(14):
    a=tau*i/14;tube([(.208*cos(a),cy-.126,cz-1.141+.208*sin(a)),(.274*cos(a),cy-.126,cz-1.141+.274*sin(a))],.033,8)
for r in [.116,.181,.21]:tube([(r*cos(q),cy-.119,cz-1.141+r*sin(q)) for q in np.linspace(0,tau,58)],.025)
finish('Crest | ears, stars, battlements and wheel',gold,True)
for sign in [-1,1]:
    for j in range(2):
        tube([(sign*(.17+t*.724),cy-.148-j*.004,cz-1.17-.226*t+.092*sin(t*tau+j*.4)-j*.067) for t in np.linspace(0,1,47)],lambda u:.043+.015*sin(pi*u),10)
finish('Crest | bound ribbon',enamel,True)

# Flags are unique pieces of fabric with a bound seam and folds radiating from the two hoist points.
col=group('47 | Tower | flag hems and halyards')
old=D.objects['01 | Gate | Silk'];print('Flags',list(old.dimensions),[(round(v.co.x,2),round(v.co.y,2),round(v.co.z,2)) for v in list(old.data.vertices)[:4]],flush=True)
flags=[]
for side in (-1,1):
    for j in range(4):
        x=side*(41+6*j);y=-17
        pole=[v.co.z for v in D.objects['01 | Gate | Gilt bronze'].data.vertices if abs(v.co.x-x)<.18 and abs(v.co.y-y)<.18]
        assert pole
        flags.append((x,y,max(pole)-.091))
print('Poles',flags,flush=True)
old.hide_render=True;old.hide_viewport=True
red=skin('Flag silk | madder','9c0911','c42926',5.64,(.52,.69),.00014);p=shader(red);p.inputs['Sheen Weight'].default_value=.27
t=red.node_tree;q=node(t,'BsdfTranslucent',810,-697);q.inputs[0].default_value=rgb('ce251c');layer=node(t,'MixShader',1137,-137);layer.inputs[0].default_value=.22;drive(t,layer.inputs[1],p.outputs[0]);drive(t,layer.inputs[2],q.outputs[0]);setlink(t,next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0],layer.outputs[0])
for j,(x,y,z) in enumerate(flags):
    phase=.77*j;wind=.139*cos(j*1.59)
    def flag(u,v):
        q=10.76*u+.65*v+phase;d=(.23+.17*u)*sin(q)+.125*sin(1.81*q-2.98*v)+.066*sin(6*v+1.76*q)+.027*sin(5.21*q+v*4)
        return (x+.043+3.146*u+.11*u*v*sin(6*u+phase),y+wind*u+.51*u+tanh(6*u)*d,z-2.08*v-.33*u**.65+.189*u*sin(6*u+phase)+.131*u*u*sin(11*u-3*v+phase))
    for i in range(85):
        for k in range(39):
            verts.append(flag(i/84,k/38));a=i*39+k
            if i and k:faces.append((a-40,a-39,a,a-1))
    g=mesh('Flying silk | '+str(j),red,True);put(g)
    assert len(g.vertices)==85*39 and len(g.polygons)==84*38
    assert max(v.co.x for v in g.vertices)-min(v.co.x for v in g.vertices)<3.5
    for v in [0,1]:tube([flag(i/84,v) for i in range(85)],.009,6)
    for u in [0,1]:tube([flag(u,k/38) for k in range(39)],.009,6)
    for v in [0,1]:tube([(x,y,z-2.08*v),flag(0,v)],.022,8)
    finish('Flag | rolled selvage',red,True)
    tube([(x+.073,y+.012,14.21),(x+.107,y+.029,z-.51),(x+.072,y+.01,z)],.007)
    finish('Halyards','Silk embroidery',True)

# Scale down repeated real-estate lighting and introduce age variation to the gallery timbers.
for l in D.lights:
    if l.type=='AREA':l.energy*=.71
for m in [m for m in M if m.name in ('Woven brocade','Wool | runner','Silk embroidery') or m.name.startswith(('Wool','Rug','Carpet'))]:
    print('Fabric',m.name,flush=True)
    t=m.node_tree;p=shader(m);c=p.inputs[0];base=c.links[0].from_socket if c.is_linked else tuple(c.default_value)
    uv=node(t,'NewGeometry',-1952,1314).outputs['Position'];pos=node(t,'SeparateXYZ',-1671,1287);drive(t,pos.inputs[0],uv)
    def coswave(sock,freq,x,y):
        v=node(t,'Math',x,y);v.operation='MULTIPLY';v.inputs[1].default_value=freq;drive(t,v.inputs[0],sock)
        h=node(t,'Math',x+193,y);h.operation='SINE';drive(t,h.inputs[0],v.outputs[0]);return h.outputs[0]
    waves=[coswave(pos.outputs[k],tau*f,-1396,1447+k*188) for k,f in enumerate((9,11,9))]
    a=mix(t,.5,waves[1],waves[2],'MIX',-916,1667);weave=mix(t,1,a,waves[0],'MULTIPLY',-680,1517)
    ratio=remap(t,weave,-.56,.536,.697,1.196,-417,1605);setlink(t,c,mix(t,.55,base,ratio,'MULTIPLY',418,1204));p.inputs['Sheen Weight'].default_value=.198
for ob in s.objects:
    if ob.type=='CAMERA':ob['exposure_ev']=ob.get('exposure_ev',.45)+.18
main=lens('South arcade',(-16.68,-65.56,1.657),(1,-9.2,13.76),26.4,8,.85)
main=lens('Jinshui vista',(-13.4,-73.28,1.71),(1,-9.2,14.76),25.2,8,.9)
lens('Wall and bridge',(-8.1,-59.8,1.68),(-2.9,-12,12.78),22.3,8,.86)
lens('Gate on axis',(0,-116.4,1.72),(0,-9,12.72),41,8,.8)
lens('East opening',(10.75,-29.21,1.59),(14.8,-16.56,2.49),36,8,.96)
lens('Emblem',(5,-33.36,22.2),(0,-12.4,24.47),117,8,.82)
lens('Canal edge',(7.16,-59.78,1.53),(13.17,-28,4.732),38,8,.82)
lens('Under lanterns',(-22.2,-16.34,15.56),(-10.9,-11.29,17.94),39,5.6,1.12)
lens('Tower hall',(-24.41,-1.213,15.415),(0,.41,16.275),27,7.1,1.86)
for name in ['East','West','Monument N','Square','Imperial Way','Hall','Gallery','Huabiao','Tea','Bridge']:
    ob=D.objects.get(name)
    if ob:print(name,tuple(round(v,2) for v in ob.location),ob.data.lens)
s.camera=main;s.view_settings.exposure=main['exposure_ev'];s.render.filepath='//Stills/'
D.texts['Material sources'].write('\nArchitectural study. Figures kept as disabled scale guides. Repousse insignia and other ornament are reconstructed approximations. World lighting combines the original spherical HDRI with a procedural upper sky.\n')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Atmosphere.blend'),compress=True)
b.ops.wm.open_mainfile(filepath=str(root/'Axis-Atmosphere.blend'));D=b.data;s=b.context.scene
assert len(D.collections['21 | Raised characters'].objects)==18 and not D.actions
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
print('VERIFIED',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
