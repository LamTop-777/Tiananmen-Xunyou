from pathlib import Path
import ast
root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Porticos.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(932)

# Preserve vertical post corners, smooth the barrel facets and break up the bright arris.
for ob in s.objects:
    if not ob.name.startswith(('04A | Canal and avenue | Marble','08 | Split balusters','09 | Lotus hearts','19 | Lotus','06 | Bridge relief')) or ob.type!='MESH':continue
    g=ob.data;g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool));g.set_sharp_from_angle(angle=1.13)
    for mod in ob.modifiers:
        if mod.type=='BEVEL':mod.segments=3
for name in ['Marble','Carved limestone','Fangshan | satin cut stone','Huanghuali | rubbed finish','Rosewood']:
    if name not in M:continue
    t=M[name].node_tree;p=shader(M[name]);n=node(t,'Bevel',537,-1518);n.samples=4;n.inputs['Radius'].default_value=.00168 if name in ['Rosewood','Huanghuali | rubbed finish'] else .0031
    if p.inputs['Normal'].is_linked:drive(t,n.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],n.outputs[0]);p.inputs['Specular IOR Level'].default_value=.315

# Local sediment collects inside carved recesses, not uniformly across the white stone.
for name in ['Marble','Carved limestone']:
    t=M[name].node_tree;p=shader(M[name]);base=p.inputs[0].links[0].from_socket
    pos=node(t,'NewGeometry',-1760,1808).outputs['Position'];porosity=grain(t,pos,28.9,-1452,1735)
    ao=node(t,'AmbientOcclusion',-1228,2182);ao.samples=4;ao.inputs['Distance'].default_value=.061
    mask=remap(t,ao.outputs['AO'],.13,.937,.92,0,-925,2261)
    mass=remap(t,porosity,.241,.79,.245,.99,-953,1731)
    dirt=mix(t,1,mask,mass,'MULTIPLY',-649,2090)
    setlink(t,p.inputs[0],mix(t,dirt,base,(.319,.284,.194,1),'MULTIPLY',322,1721))
    grainHeight=grain(t,mapped(t,pos,(.83,.93,1.13),-859,2702),82,-557,2714)
    n=node(t,'Bump',202,2322);n.inputs['Strength'].default_value=.35;n.inputs['Distance'].default_value=.00147;drive(t,n.inputs['Height'],grainHeight);drive(t,n.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);setlink(t,p.inputs['Normal'],n.outputs[0])

col=group('52 | Jinshui | hand-cut mouldings')
rails=D.collections['20 | Carved lotus and vines'];assert len(rails.objects)==196
for g in {o.data for o in rails.objects}:
    size=len(g.vertices);v=np.empty(size*3,np.float32);g.vertices.foreach_get('co',v);u=v.reshape(-1,3);x,y,z=u.T
    phase=rng.random()*tau
    # Keep the back of the carving buried in the panel while varying its projecting face.
    w=np.clip((np.abs(x)-.058)/.017,0,1);amp=rng.uniform(.004,.008)
    x+=np.sign(x)*w*amp*(.54*np.sin(y*51+z*26+phase)+.37*np.cos(z*103+y*14)+.26*np.sin(y*133-z*116))
    y+=w*.0034*np.sin(z*58+phase);z+=w*.0029*np.sin(y*31+phase)
    g.vertices.foreach_set('co',v);g.update()
print('CARVING',[(o.name,list(o.location),list(o.dimensions)) for o in list(rails.objects)[:2]],flush=True)
stations=sorted({(round(o.location.x,4),round(o.location.y,4)) for o in rails.objects})
assert len(stations)==196
def height(y):return .071+.68*sin(pi*(y+61)/28)**2
for x,y in stations:
    for side in (-1,1):
        for j in (-1,1):
            z=.452+.127*j
            tube([(x+.062*side,y+q,height(y+q)+z+.0018*sin(q*25+x)) for q in np.linspace(-.872,.872,18)],.0075,7)
        for j in (-1,1):
            tube([(x+.064*side,y+j*.856,height(y+j*.856)+.452+q) for q in [-.127,.127]],.0075,7)
finish('Lotus borders | bead and fillet','Carved limestone',True)
for x,y in stations:
    for side in (-1,1):
        n=rng.choice([5,6,7]);phase=rng.random()*tau
        for end in [-1,1]:
            for k in range(n):
                a=k*tau/n+phase;yc=y+end*.783;z=height(yc)+.451
                tube([(x+side*(.059+.013*sin(q*pi)),yc+(.009+.065*q)*cos(a+.2*q),z+(.009+.065*q)*sin(a+.2*q)) for q in np.linspace(0,1,7)],lambda q:.003+.011*sin(pi*q),5)
            bead((x+side*.065,yc,z),(.015,.016,.016),8)
finish('Cut stone | corner florets','Carved limestone',True)

# Separate the bridge walk into gently crowned granite slabs with staggered longitudinal joints.
stone=[]
for i,h in enumerate(['b4aea5','b8b2a8','b2ada5','aca79f','bbb3a9']):
    stone.append(skin('Bridge granite | lot '+str(i),'898780',h,.851,(.39,.797),.00236,('rock_01',1.786),.076))
spans=sorted({x for x,y in stations});assert len(spans)==14
for left,right in zip(spans[::2],spans[1::2]):
    a=left+.169;c=right-.169;steps=round((c-a)/1.01)
    for j in range(56):
        y=-61+.5*j;cuts=[a]+[a+(c-a)*(k-.5*(j%2))/steps for k in range(1,steps+j%2)]+[c]
        for x1,x2 in zip(cuts,cuts[1:]):
            points=[(x1+.0027,y+.0025),(x2-.0027,y+.0025),(x2-.0027,y+.4975),(x1+.0027,y+.4975)]
            dz=rng.uniform(.006,.008);rings([[(u,v,height(v)+dz+h) for u,v in points] for h in [-.023,0]])
g=mesh('Bridge | staggered walking surface',stone[0],False)
for m in stone[1:]:g.materials.append(m)
g.polygons.foreach_set('material_index',np.repeat(np.random.default_rng(26).integers(0,5,len(g.polygons)//6,dtype='i'),6));ease(put(g),.0021)

col=group('53 | Hall | joinery and silk piping')
wood='Huanghuali | rubbed finish'
for o in list(s.objects):
    if not o.name.startswith('03F | Tea setting') or o.type!='MESH':continue
    if o.data.materials[0].name==wood:
        # The single backboard is replaced with pierced rails and a bowed top.
        cut(o,lambda x,y,z:abs(abs(y)-6.84)<.066 and (abs(z-15.38)<.004 or abs(z-14.34)<.004))
    elif o.data.materials[0].name=='Cinnabar':D.objects.remove(o,do_unlink=True)
for sign in [-1,1]:
    for i in range(-4,5):
        for side in (-1,1):
            x=i*7+side*1.55;y=sign*6.4
            for v in [-1,1]:
                tube([(x+v*(.429-.019*sin(q*pi)),y+sign*(.39+.058*q),14.307+q*1.129) for q in np.linspace(0,1,21)],lambda q:.045+.008*cos(q*pi*2),16)
                for j in range(3):
                    box(x+v*(.407-j*.037),y+sign*.434,15.25+.043*j,.042,.082,.17-.066*j)
                for u in (-1,1):
                    tube([(x+v*(.414-.153*q),y+u*.407,14.053+.224*sqrt(q)) for q in np.linspace(0,1,19)],lambda q:.022+.021*(1-q),9)
            tube([(x+v*.51,y+sign*(.455+.043*sin(pi*v*.5)**2),15.376+.096*(abs(v)**3)-.009*cos(6*v)) for v in np.linspace(-1,1,43)],lambda q:.053+.012*sin(pi*q)**2,18)
            for z in [14.555,15.238]:box(x,y+sign*.428,z,.811,.081,.081)
            for j in range(7):box(x+(j-3)*.095,y+sign*.432,14.907,.056,.046,.686)
ease(finish('Bentwood | crests and splats',wood,True),.0043)
for sign in (-1,1):
    for i in range(-4,5):
        for side in (-1,1):
            x=i*7+side*1.55;y=sign*6.4
            for v in [-1,1]:
                for u in [-1,1]:box(x+.42*v,y+.4*u,13.865,.096,.099,.066)
                for q in (14.611,15.299,15.343):
                    a=x+v*(.429-.019*sin((q-14.307)/1.129*pi));tube([(a,y+sign*(.39+.058*(q-14.307)/1.129),q+h) for h in [-.004,.004]],.053,16)
            tube([(x+.398*v,y+sign*.385,15.353+.032*v*v) for v in np.linspace(-1,1,25)],.0045,7)
ease(finish('Chair | chased shoes and gold stringing','Mineral gold'),.0021)
for sign in [-1,1]:
    for i in range(-4,5):
        for side in [-1,1]:
            x=i*7+side*1.55;y=sign*6.4
            for v in (-1,1):
                for u in range(6):
                    a=(u-2.5)*.079
                    tube([(x+v*(.215+.064*sin(q)),y+sign*(.278-.003*cos(2*q)),14.914+a+.037*cos(q)) for q in np.linspace(0,tau,16)],.00135,5)
finish('Silk | side braid','Silk embroidery',True)

# Rendered threads are driven by working coordinates so the pattern survives camera changes.
for name in ['Woven brocade','Wool | madder and cochineal']:
    m=M[name];t=m.node_tree;p=shader(m);pos=node(t,'NewGeometry',-1812,2926).outputs['Position'];xyz=node(t,'SeparateXYZ',-1564,3007);drive(t,xyz.inputs[0],pos)
    def op(key,a,c,x,y):
        h=node(t,'Math',x,y);h.operation=key;drive(t,h.inputs[0],a);drive(t,h.inputs[1],c);return h.outputs[0]
    freq=13.71 if name.startswith('Woven') else 4.2
    def wave(k,f,y):return op('COSINE',op('MULTIPLY',xyz.outputs[k],tau*f,-1344,y),0,-1121,y)
    a=wave(0,freq,3304);c=wave(1,freq,3069);d=wave(2,freq,2828)
    q=op('ADD',a,op('ADD',c,d,-858,2865),-612,3123)
    outline=op('ABSOLUTE',op('SUBTRACT',q,.64,-396,3164),0,-184,3164)
    ratio=remap(t,outline,0,.29,.32,0,39,3118)
    base=p.inputs[0].links[0].from_socket;setlink(t,p.inputs[0],mix(t,ratio,base,(1.94,2.56,1.42,1),'MULTIPLY',354,2950))
    nap=grain(t,pos,462,-616,2438);thread=node(t,'Bump',298,2371);thread.inputs['Strength'].default_value=.39;thread.inputs['Distance'].default_value=.00036;drive(t,thread.inputs['Height'],nap)
    if p.inputs['Normal'].is_linked:drive(t,thread.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],thread.outputs[0]);p.inputs['Sheen Weight'].default_value=.239
s.camera=lens('Jinshui | procession',(-2.76,-79.54,1.714),(1.27,-8.55,14.564),25.41,8,.78)
lens('Reading corner',(-3.78,-4.021,15.258),(-1.096,-6.325,14.818),48,5.6,2.51)
lens('West parapet',(-10.49,-58.147,1.57),(-10.28,-48.203,1.289),48,5.6,.81)
s.view_settings.exposure=s.camera['exposure_ev'];s.render.filepath='//Stills/';s.render.resolution_percentage=100;s.cycles.samples=128;s.render.image_settings.color_depth='16'
b.context.preferences.filepaths.save_version=0;target=root/'Axis-Handwork.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len(D.collections['20 | Carved lotus and vines'].objects)==196 and len(D.collections['21 | Raised characters'].objects)==18
assert len([o for o in s.objects if o.name.startswith('Flying silk | ') and o.dimensions.x<3.5])==8
assert not D.actions and s.render.engine=='CYCLES'
print('REOPENED',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
check=compile((root/'inspect_axis.py').read_text(encoding='utf8'),'inspect_axis.py','exec')
sys.argv=['blender','--','34','20','West parapet','Reading corner','Porcelain','Hall | tea table','Jinshui | procession','Emblem','Imperial Way','East','West','Monument N']
exec(check)
sys.argv=['blender','--','100','56','Jinshui vista','Tower hall','Bridge']
exec(check)
