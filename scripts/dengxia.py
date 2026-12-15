from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    tree=ast.parse((root/mod).read_text(encoding='utf8'))
    tree.body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(tree,mod,'exec'))
D=b.data;M=D.materials;s=b.context.scene;verts=[];faces=[]
col=group('96 | Dengxia | southern lanterns')
centres=(-28,-21,-14,-7,7,14,21,28)
old=[D.objects['02 | Double eaves | '+n] for n in ('Silk','Silk embroidery','Gilt bronze','Patinated bronze')]+[D.objects['Gold | rim braid']]
assert [len(o.data.vertices) for o in old]==[75264,124416,3792,1792,30880]
assert all(o.data.users==1 and not o.parent and o.location.length<.001 for o in old)

# Red textile under natural light, without an emissive fill. Texture units
# are metres measured across each gore and along the meridian of the frame.
red=new('Dengxia | madder gauze','bb231b',.66);t=red.node_tree;p=shader(red)
uv=node(t,'UVMap',-2380,480);uv.uv_map='Cloth cut'
def yarn(freq,y):
    coord=mapped(t,uv.outputs[0],freq,-2120,y)
    n=node(t,'TexNoise',-1880,y);drive(t,n.inputs[0],coord)
    n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=1.4
    return n.outputs[0]
warp=yarn((790,47,1),-110);weft=yarn((36,642,1),-525)
slub=yarn((284,13,1),350);dye=yarn((6,5.1,1),855)
folds=node(t,'Attribute',-1650,1380);folds.attribute_name='Panel tension'
vari=remap(t,folds.outputs['Fac'],0,1,.83,1.086,-1370,1430)
cloth=mix(t,.42,warp,weft,'MIX',-1450,-449)
weave=mix(t,.53,cloth,slub,'MIX',-1140,-166)
pigment=mix(t,remap(t,dye,.18,.87,.04,.97,-1520,885),rgb('a21812'),rgb('d53221'),'MIX',-1180,763)
pigment=mix(t,1,pigment,vari,'MULTIPLY',-843,975)
fibre=remap(t,weave,.32,.68,.648,1.201,-823,402)
color=mix(t,.78,pigment,fibre,'MULTIPLY',-517,787)
drive(t,p.inputs[0],color);p.inputs['Sheen Weight'].default_value=.162
p.inputs['Sheen Roughness'].default_value=.52;p.inputs['Specular IOR Level'].default_value=.218
p.inputs['Sheen Tint'].default_value=(.522,.157,.096,1)
drive(t,p.inputs['Roughness'],remap(t,slub,.28,.69,.523,.77,-660,-113))
bump=node(t,'Bump',-309,-281);bump.inputs['Strength'].default_value=.433
bump.inputs['Distance'].default_value=.000361;drive(t,bump.inputs['Height'],weave)
drive(t,p.inputs['Normal'],bump.outputs[0]);p.location=(30,254)
back=node(t,'BsdfTranslucent',86,737);drive(t,back.inputs[0],color);drive(t,back.inputs['Normal'],bump.outputs[0])
trans=node(t,'MixShader',559,480);drive(t,trans.inputs[1],p.outputs[0]);drive(t,trans.inputs[2],back.outputs[0])
drive(t,trans.inputs[0],remap(t,folds.outputs['Fac'],.06,.74,.065,.238,207,1142))
out=t.nodes['Material Output'];out.location=(874,474);setlink(t,out.inputs[0],trans.outputs[0])

foil=skin('Dengxia | gilt paper edging','ae762c','efbf68',24,(.425,.677),.00032)
shader(foil).inputs['Metallic'].default_value=.267
metal=skin('Dengxia | weathered gilt tin','94541e','e9b765',8.2,(.294,.498),.00024,('white_plaster_02',.48))
shader(metal).inputs['Metallic'].default_value=.763
bronze=skin('Dengxia | bronze backing','4f3620','966636',11,(.409,.56),.00029)
shader(bronze).inputs['Metallic'].default_value=.704
rod=skin('Dengxia | inner steel','45251d','733831',11,(.42,.65),.00025)
shader(rod).inputs['Metallic'].default_value=.414

# Upper socket, turned lip, narrow returns, and bell seat. Old hanging rods
# ended at Z=20.86. Keep that contact and the knot at Z=17.83 unchanged.
for sign in (-1,1):
    edge=[(.853,.347),(.854,.394),(.858,.405),(.864,.411),(.875,.411),(.881,.406),
          (.886,.397),(.893,.395),(.926,.395),(.931,.398),(.935,.405),(.941,.405),
          (.945,.398),(.948,.358),(.951,.339)]
    turn(0,0,[(z*sign,r) for z,r in edge[::sign]],160)
    step=[(.985,.315),(.987,.35),(.992,.357),(1.007,.357),(1.012,.354),(1.016,.347),
          (1.018,.271),(1.022,.264),(1.024,.116),(1.031,.102)]
    turn(0,0,[(z*sign,r) for z,r in step[::sign]],144)
    for j in range(24):
        a=j*tau/24
        bead((.394*cos(a),.394*sin(a),sign*.908),(.0058,.0058,.0058),10)
turn(0,0,[(-1.14,.112),(-1.136,.131),(-1.12,.132),(-1.112,.129),(-1.096,.112),(-1.084,.088),
          (-1.078,.058),(-1.069,.051),(-1.026,.05)],112)
turn(0,0,[(1.026,.091),(1.046,.091),(1.053,.078),(1.065,.062),(1.084,.052),(1.09,.045)],96)
plates=mesh('Dengxia | rolled plates and bosses',metal)
for sign in (-1,1):
    profile=[(.944,.32),(.947,.355),(.954,.357),(.959,.351),(.962,.338),(.98,.338),(.99,.326)]
    turn(0,0,[(sign*z,r) for z,r in profile[::sign]],128)
turn(0,0,[(1.077,.036),(1.094,.051),(1.108,.051),(1.117,.031),(1.916,.031),(1.94,.046)],48)
stem=mesh('Dengxia | suspension and recesses',bronze)

segments=48;cols=segments*12;rows=125
theta=np.linspace(-np.arcsin(.87/.906),np.arcsin(.87/.906),rows)[:,None]
z=.906*np.sin(theta);r=1.12*np.cos(theta)**.89
arc=np.r_[0,np.cumsum(np.hypot(np.diff(r[:,0]),np.diff(z[:,0])))]
angles=np.arange(cols)*tau/cols
def surface(a,k):
    phi=.714*k
    sa=a+.00097*np.sin(5*z+phi+3*a)+.00044*np.sin(14*z-8*a+phi)
    bay=.5-.5*np.cos(48*a)
    pleat=np.exp(-((np.abs(z)-.805)/.124)**2)
    shrink=bay*(.008+.002*np.cos(8*a+phi)+.0018*np.sin(7*z+12*a))
    darts=pleat*bay*(.0046*np.sin(93*a+phi+7*z)+.00246*np.sin(141*a+19*z-phi))
    wrinkle=.00081*np.sin(81*z+3*np.sin(12*a+phi))+.00113*np.cos(13*a-21*z+phi)
    rad=r*(1-shrink+darts+wrinkle)
    return np.stack((rad*np.cos(sa),rad*np.sin(sa),np.broadcast_to(z,rad.shape)),axis=-1)

def grid(name,pts,material,wrap):
    nr,nc=pts.shape[:2];ids=np.arange(nr*nc,dtype='i').reshape(nr,nc)
    a=ids[:-1];q=np.roll(a,-1,axis=1)
    if not wrap:a=a[:,:-1];q=q[:,:-1]
    faces=np.stack((a,q,q+nc,a+nc),axis=-1).reshape(-1,4)
    g=D.meshes.new('Dengxia | '+name);g.vertices.add(nr*nc)
    g.vertices.foreach_set('co',pts.astype('f').ravel());g.loops.add(faces.size)
    g.loops.foreach_set('vertex_index',faces.ravel());g.polygons.add(len(faces))
    g.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype='i'))
    g.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    g.materials.append(material);g.update(calc_edges=True)
    assert not g.validate();return g

def shell(k):
    pts=surface(angles,k);g=grid('red cloth '+str(k),pts,red,True)
    u=np.arange(cols)%48
    local=np.stack((u,u+1,u+1,u),axis=-1)[None,:,:]
    gore=np.arange(cols)[None,:,None]//48
    radii=np.stack((r[:-1],r[:-1],r[1:],r[1:]),axis=-1)
    x=(local-24)*tau/cols*radii+.679*gore+k*.811
    y=np.stack((arc[:-1],arc[:-1],arc[1:],arc[1:]),axis=-1)[:,None,:]+.042*k
    uv=np.stack((x,np.broadcast_to(y,x.shape)),axis=-1)
    g.uv_layers.new(name='Cloth cut').data.foreach_set('uv',uv.astype('f').ravel())
    tension=.628+.11*np.sin(angles*12+.63*k)+.069*np.cos(4*angles+7*z+k)
    tension-=.52*np.exp(-10*(1-np.cos(48*angles)))
    g.attributes.new('Panel tension','FLOAT','POINT').data.foreach_set('value',tension.astype('f').ravel())
    return g,pts

def radial(points,distance):
    out=points.copy();xy=out[...,:2];xy*=1+distance/np.linalg.norm(xy,axis=-1,keepdims=True)
    return out

def trim(pts,k):
    # Folded paper ribbons straddle the same ridge vertices as the gauze.
    # The concealed structural ribs lie just behind them and block transmitted light.
    strips=[];bones=[]
    for j in range(segments):
        mid=pts[:,12*j];radius=np.linalg.norm(mid[:,:2],axis=1)
        wide=.006 if j%4 else .0086
        for side in (-1,1):
            d=pts[:,(12*j+side)%cols]-mid
            edge=mid+d*(wide/np.linalg.norm(d,axis=1))[:,None]
            if side<0:
                strips.extend([radial(edge,-.00024),radial(mid+.80*(edge-mid),.00091),radial(mid,.00153)])
            else:strips.extend([radial(mid+.80*(edge-mid),.00091),radial(edge,-.00024)])
        bones.append(radial(mid,-.0064))
    # Separate strips: no spans across the intervening cloth.
    tape=separate('folded gilt strips '+str(k),np.array(strips).reshape(48,5,rows,3).transpose(0,2,1,3),foil)
    for path in bones:tube(path,.0051,6)
    frame=mesh('Dengxia | spring ribs '+str(k),rod)
    for top in (-1,1):
        for base in (.764,.785):
            u=np.searchsorted(z[:,0],base*top);weight=(base*top-z[u-1,0])/(z[u,0]-z[u-1,0])
            line=pts[u-1]+weight*(pts[u]-pts[u-1])
            path=radial(line,.0014)
            tube(np.vstack((path,path[0])),.0034,6)
    return tape,frame,mesh('Dengxia | paired bound hems '+str(k),foil)

def separate(label,pts,m):
    count,nr,nc,_=pts.shape;idx=np.arange(count*nr*nc).reshape(count,nr,nc)[:,:-1,:-1]
    q=np.stack((idx,idx+1,idx+nc+1,idx+nc),axis=-1).reshape(-1,4)
    g=D.meshes.new('Dengxia | '+label);g.from_pydata(pts.reshape(-1,3).tolist(),[],q.tolist())
    g.materials.append(m);g.polygons.foreach_set('use_smooth',np.ones(len(q),bool));g.update()
    return g

for k,x0 in enumerate(centres):
    cover,pts=shell(k);strips,frame,rims=trim(pts,k)
    carrier=D.objects.new('Dengxia | lantern '+str(k+1),None);carrier.location=(x0,-12.24,18.92)
    carrier.empty_display_size=.24;col.objects.link(carrier)
    for piece in (cover,strips,frame,rims,plates,stem):put(piece).parent=carrier
    print('DENGXIA',k,round(float(np.ptp(pts[:,:,0])),4),flush=True)
for oldpart in old:D.objects.remove(oldpart,do_unlink=True)
assert len(col.objects)==56
lens('Dengxia | lamp foot',(-26.55,-14.63,18.03),(-27.69,-12.84,18.258),57,7.1,.981)
if 'Material sources' in D.texts:
    D.texts['Material sources'].write('\nExterior lanterns: People.cn 2019-02-04, China News 2014-09-30. Steel structure and red cloth; 48 ribs and 12 gores per lantern are a reconstruction based on descriptions of the historical model. The existing hanging points were retained.\n')
b.context.view_layer.update()
