from pathlib import Path
import ast
from mathutils import Matrix
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(7356)
assert Path(D.filepath).name=='Beijing-Reception.blend'
col=D.collections['71 | Reception | carved seating']
velvet=M['Reception | yellow silk'];p=surf(velvet,'b87e30','e9b558',3.7,(.48,.69),.00016)
t=velvet.node_tree;p.inputs['Sheen Weight'].default_value=.268;p.inputs['Specular IOR Level'].default_value=.194
pos=node(t,'TexCoord',-1618,1900).outputs['Object']
warp=grain(t,mapped(t,pos,(.09,1,1),-1364,2044),448,-1111,2014)
weft=grain(t,mapped(t,pos,(1,.15,.14),-1376,1505),535,-1111,1502)
fibres=mix(t,.49,warp,weft,'MIX',-671,1659)
nap=remap(t,fibres,.277,.708,.77,1.14,-417,1641)
setlink(t,p.inputs[0],mix(t,.84,p.inputs[0].links[0].from_socket,nap,'MULTIPLY',-97,1581))
bump=node(t,'Bump',315,1184);bump.inputs['Distance'].default_value=.00036;bump.inputs['Strength'].default_value=.44
drive(t,bump.inputs['Height'],fibres);setlink(t,p.inputs['Normal'],bump.outputs[0])
cord=skin('Cord | twisted ochre','85501e','d99c40',135,(.4,.69),.00016)
thread=skin('Cord | top stitch','c28639','ffd79a',117,(.49,.76),.00009)
def upholstery(w,d,h,back,variant):
    transform=(Matrix.Translation((0,.281,.925))@Matrix.Rotation(1.436,4,'X')) if back else Matrix.Translation((0,-.015,.548))
    # Rounded box by a continuous projection from each face. Shared boundary indices avoid a split in shading.
    N=52;K=12;lookup={};phase=variant*1.79
    def pos(i,j,k):
        x=i/N;y=j/N;z=k/K
        l=(abs(x)**7+abs(y)**7+abs(z)**5)**(1/6)
        a=x/l;b0=y/l;c=z/l;radius=max(abs(a),abs(b0))
        e=exp(-((radius-.807)/.179)**2)
        c+=abs(c)*(.013*sin(7*a+phase)*cos(8*b0)+e*(.023*sin(37*a+7*b0+phase)+.026*cos(39*b0-3*a+phase)))
        if c>0:c-=.034*exp(-3*(a*a+b0*b0))
        return transform@V((w*a,d*b0,h*c))
    def idx(key):
        if key not in lookup:lookup[key]=len(verts);verts.append(pos(*key))
        return lookup[key]
    for ax in range(3):
        lim=(N,N,K);u=(ax+1)%3;v=(ax+2)%3
        for side in (-1,1):
            for i in range(-lim[u],lim[u],2):
                for j in range(-lim[v],lim[v],2):
                    face=[]
                    for a,b0 in [(0,0),(2,0),(2,2),(0,2)]:
                        q=[0,0,0];q[u]=i+a;q[v]=j+b0;q[ax]=side*lim[ax];face.append(idx(tuple(q)))
                    faces.append(tuple(face[::side]))
    g=mesh('Satin | '+('back' if back else 'seat')+' '+str(variant),velvet,True)
    def border(t0,z):
        x=cos(t0);y=sin(t0);a=max(abs(x),abs(y));return pos(x*N/a,y*N/a,z)
    tube([border(q,0) for q in np.linspace(0,tau,251)],.0036,9)
    g1=mesh('Cord | welt',cord,True)
    for q in np.linspace(0,tau,338,endpoint=False):
        tube([border(q+offset,2.16) for offset in (0,.0097)],.00064,4)
    return g,g1,mesh('Cord | stitches',thread,False)
sets=[[upholstery(w,d,h,back,i) for i in range(3)] for back,(w,d,h) in enumerate([(.357,.32,.064),(.303,.295,.054)])]
chairs=[o for o in col.objects if o.data and o.data.name=='Yoke chair | carved rails']
assert len(chairs)==72
for o in list(col.objects):
    if not o.data:continue
    name=o.data.name
    if name in ('Yoke chair | silk back','Yoke chair | brocade seat'):
        g,hem,sew=rng.choice(sets[int(name.endswith('silk back'))]);o.data=g
        for piece in (hem,sew):
            ob=put(piece);ob.parent=o
    if name=='Tea stand | apron and shelf':o.scale.x=.934
    if name=='Yoke chair | engraved ferrules':o.location.z-=.0037
for o in chairs:
    o.location.z-=.0037
    for mod in o.modifiers:
        if mod.type=='BEVEL':mod.segments=4;mod.width=.0068
g=chairs[0].data;g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),bool));g.set_sharp_from_angle(angle=.79)
for j in range(12):
    q=tau*j/12
    for side in (-1,1):
        path=[]
        for a in np.linspace(0,pi,10):
            z=.737+.014*cos(a);r=.038+(z-.704)*.024/.059+.0013;u=q+.14*side*sin(a)
            path.append((r*cos(u),r*sin(u),z))
        tube(path,.00079,5)
blue=mesh('Tea stand | blue petals',M['Tea stand | cobalt'],True)
for o in [o for o in col.objects if o.data and o.data.name=='Tea stand | lidded cup']:
    floret=put(blue);floret.parent=o
for o in [o for o in col.objects if o.data and o.data.name.startswith('Tea stand |')]:
    if o.data.name!='Tea stand | apron and shelf' and not o.parent:o.location.z-=.00045
# The original floor runner was covered by the new carpets. Remove the short pieces still peeking between them.
for o in s.objects:
    if o.name.startswith(('Wool | border palmette','Carpet | silk cord inlay','03 | Reception hall | Cinnabar','03 | Reception hall | Silk embroidery')):
        o.hide_render=True;o.hide_viewport=True
for o in s.objects:
    if o.name.startswith('Reception | bounced window light'):o.data.energy=64
main=lens('Jinshui | afternoon',(-16.97,-86.64,1.71),(0,-8.2,13.707),29.1,9,.582)
lens('Reception | west guest',(-6.194,-1.366,15.382),(10.37,.156,16.024),31,8,2.053)
s.camera=main;s.view_settings.exposure=main['exposure_ev'];s.render.filepath='//Stills/ChangAn/'
s.render.resolution_percentage=100;s.render.image_settings.color_depth='16';s.cycles.samples=128
s.render.fps=24;s.render.fps_base=1;s.render.engine='CYCLES'
for screen in D.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
target=root/'Beijing-ChangAn.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
assert sum(o.type=='MESH' and o.data.name.startswith('Satin | ') for o in s.objects)==144
print('Reopened',len(s.objects),len(D.images),len(D.cameras),s.render.engine,flush=True)
