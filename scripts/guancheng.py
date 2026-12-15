from pathlib import Path
import ast
from mathutils import Matrix

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    tree=ast.parse((root/mod).read_text(encoding='utf8'))
    tree.body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(tree,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(77191)
assert Path(D.filepath).name=='Tiananmen-Jinshui-revised.blend'

# Fit to the arch feet and crowns, frame corners and crest in reference.jpg.
# These are photographic estimates. Panel corners were excluded from the pose fit.
cam=lens('Guancheng | photo register',(13.954581,-47.592193,1.767473),(0,-18.5,10.61),24.24,9,.64)
cam.rotation_euler=Matrix(((.91269778,.07813925,.40109477),(.40828995,-.21472077,-.88723971),(.01679513,.97354468,-.22787864))).to_euler()
cam['source_aspect']='4:3, 1500 by 1125 for reference comparison only'
if 'raw' not in sys.argv:
    col=group('87 | Gate | measured enamel returns')
    center=27.24;z0=10.163;width=32.4;height=3.205
    sx=width/33.69;sz=height/4
    def horizontal(x):return copysign(center+(abs(x)-32)*sx,x)
    def vertical(z):return z0+(z-9.5)*sz
    # Retain the milled lip widths, scaling only the long spans.
    for ob in D.collections['22 | Enamel panels'].objects:
        ob.location.x=horizontal(ob.location.x);ob.location.z=vertical(ob.location.z)
        if ob.dimensions.x>1:ob.scale.x*=sx
        if ob.dimensions.z>1:ob.scale.z*=sz
        ob.location.y+=.218
    fix=D.objects['Fascia | fasteners and folded joints']
    for v in fix.data.vertices:
        v.co.x=horizontal(v.co.x);v.co.z=vertical(v.co.z);v.co.y+=.218
    fix.data.update()
    wall=D.objects['01 | Gate | Marble'];assert wall.data.users==1
    count=0;rail=0
    for v in wall.data.vertices:
        x,y,z=v.co
        if abs(y+18.75)<.25 and abs(z-9.5)<2.05 and abs(abs(x)-32)<16.86:
            v.co=(horizontal(x),-18.648+(y+18.75)*.56,vertical(z));count+=1
        elif y < -16.875 and z>13.737 and abs(x)<64.26:
            # Ease the side returns into the first post instead of shearing the corner.
            v.co.y+=.923*min(1,max(0,(-16.99-y)/1.55));rail+=1
    assert count==16 and rail>500,(count,rail)
    wall.data.update()
    for i in (-1,1):
        box(i*center,-18.519,z0,width-.25,.065,height-.135)
    ease(finish('Enamel | folded backing returns','Folded frame'),.006)

    # Convert the outlines immediately. No installed font is needed to reopen the scene.
    letters=D.collections['21 | Raised characters'];font=D.fonts.load('C:/Windows/Fonts/STSONG.TTF')
    meshes={};glyphs=sorted(letters.objects,key=lambda ob:ob.location.x)
    assert len(glyphs)==18
    for j,o in enumerate(glyphs):
        key=o.name.split('.')[0]
        if key not in meshes:
            cu=D.curves.new('Temporary character','FONT');cu.font=font;cu.body=key;cu.size=3
            cu.offset=.026;cu.extrude=.043;cu.bevel_depth=.006;cu.bevel_resolution=3;cu.resolution_u=10
            ref=D.objects.new('Outline',cu);col.objects.link(ref)
            dg=b.context.evaluated_depsgraph_get();g=D.meshes.new_from_object(ref.evaluated_get(dg),depsgraph=dg)
            D.objects.remove(ref,do_unlink=True);D.curves.remove(cu)
            assert len(g.vertices)>100,key
            a=np.empty((len(g.vertices),3),'f');g.vertices.foreach_get('co',a.ravel())
            a-=.5*(a.min(0)+a.max(0));span=np.ptp(a,axis=0)
            points=np.stack((a[:,0]*2.551/span[0],-a[:,2],a[:,1]*2.075/span[1]),1)
            g.vertices.foreach_set('co',points.astype('f').ravel());g.update()
            g.name='Enamel | Song | '+key;g.materials.append(M['Ivory enamel']);meshes[key]=g
        o.data=meshes[key];o.location=((-1 if j<9 else 1)*center+((j%9)-4)*3.412,-18.93,z0)
    assert len(meshes)==14,len(meshes)
    assert all(o.type=='MESH' for o in glyphs)
    assert not any(c.font==font for c in D.curves if isinstance(c,b.types.TextCurve))
    D.fonts.remove(font,do_unlink=True)
    field=shader(M['Red enamel']);setlink(M['Red enamel'].node_tree,field.inputs[0],rgb('ae2024'))
    print('ENAMEL',len(glyphs),len(meshes),count,rail,flush=True)

    # The real hedge sits ahead of the parapet. Keep both visible from the gallery.
    sprays=[o for o in D.collections['43 | Gate | cap, plaster returns and planting'].objects if o.name.startswith('Privet |')]
    col=group('88 | Gate | trimmed privet and terracotta beds')
    heights={}
    for ob in sprays:
        x=ob.location.x
        if x not in heights:heights[x]=1.404+.054*sin(.92*x)+rng.uniform(-.048,.036)
        ob.location.y=-18.62;ob.location.z=14.008;ob.scale.z=heights[x];ob.scale.y=1.054
    hedge=D.objects['Hedge | deep foliage']
    D.objects.remove(hedge,do_unlink=True)
    soil=skin('Privet | loam','1c1610','393123',9,(.68,.91),.0039)
    for x in heights:
        box(x,-18.62,13.973,.998,.51,.327)
    finish('Privet | planting soil',soil)
    for x in heights:
        for d in (-.279,.279):box(x,-18.62+d,13.967,.994,.054,.368)
        for d in (-.472,.472):box(x+d,-18.62,13.967,.052,.51,.368)
    ease(finish('Privet | bed rims','Tile mortar | washed ash'),.006)
    buds=[M['Privet | '+str(i)] for i in range(5)]
    for m in buds:
        t=m.node_tree;p=shader(m);pos=node(t,'NewGeometry',-1650,1440).outputs['Position']
        f=remap(t,grain(t,pos,1.3,-1427,1475),.28,.73,.64,1.419,-1147,1427)
        setlink(t,p.inputs[0],mix(t,.94,tuple(p.inputs[0].default_value),f,'MULTIPLY',-793,1442))
        p.inputs['Sheen Weight'].default_value=.034
    # Opposite leaves grow in alternating pairs from lateral shoots. The centre
    # is open between trunks, not an opaque imitation of the outer foliage.
    stems=skin('Privet | lenticels','33291a','675234',24,(.59,.83),.0006)
    def lateral(n,end=False):
        colors=[];twigs=[];u=rng.uniform
        for side in ((1,) if end else (-1,1)):
            for j in range(116 if end else 192):
                x=u(-.3,.3) if end else u(-.51,.51)
                z=u(.18,.79);y=side*(u(.219,.342)+.018*cos(16*x+n)+.021*sin(12*z))
                foot=V((x*.87,y*.29,.099));fork=V((x+u(-.065,.065),y*.56,z*.78))
                tip=V((x,y,z));twigs.append((foot,fork,tip))
                angle=side*pi*.5+u(-.64,.64)
                for k in range(5):
                    p=fork.lerp(tip,(k+u(.14,1))/5)
                    for sign in (-1,1):
                        leaf(p,angle+sign*(.38+(k%2)*.833+u(-.24,.34)),u(.045,.097),u(-1.01,1.15))
                        colors.append(rng.choice((0,1,1,2,2,3,4)) if k>2 else rng.choice((0,0,1,4)))
        g=mesh('Privet | paired leaves',buds[0],False)
        for m in buds[1:]:g.materials.append(m)
        g.polygons.foreach_set('material_index',np.repeat(np.array(colors,dtype='i'),4))
        for branch in twigs:tube(branch,lambda t:.0041-.0025*t,4)
        return g,mesh('Privet | lateral stems',stems)
    sides=[lateral(j) for j in range(9)]
    for x,h in heights.items():
        rot=rng.choice([0,pi]);scale=(1,rng.uniform(.95,1.04),h/1.405)
        for g in rng.choice(sides):put(g,(x,-18.62,14.008),rot,scale)
    ends=lateral(8,True)
    for x in (-62,-3,3,62):
        sign=1 if x in (-3,62) else -1
        for g in ends:put(g,(x-sign*.296,-18.62,14.008),-sign*pi/2)
    print('PARAPET',len(heights),len(sides),flush=True)

    # Keep the glass transmissive. The four tilted diffuse fill cards must not
    # be directly visible through a refracted ray from the street.
    for ob in s.objects:
        if ob.type=='LIGHT' and ob.name.startswith('Reception | bounced window light'):
            ob.visible_glossy=False;ob.visible_transmission=False;ob.visible_camera=False
    col=group('90 | Tower | turned bronze and cloth tension')
    poles=D.objects['01 | Gate | Gilt bronze']
    if poles.data.users>1:poles.data=poles.data.copy()
    centers=[i*(41+6*j) for i in (-1,1) for j in range(4)]
    original=len(poles.data.vertices)
    cut(poles,lambda x,y,z:abs(y+17)<.13 and min(abs(x-a) for a in centers)<.13 and z>13.69)
    assert original-len(poles.data.vertices)==8*(32+6*24)
    bronze=skin('Staff | brushed gilt brass','a26731','d0a553',3.65,(.29,.48),.00025,('white_plaster_02',.46))
    shader(bronze).inputs['Metallic'].default_value=.74
    for x in centers:
        turn(x,-17,[(13.738,.175),(13.81,.175),(13.843,.159),(13.854,.121),(13.919,.108),
                    (14.039,.097),(14.054,.082),(14.223,.074),(19.618,.059),(19.632,.076),
                    (19.651,.077),(19.662,.063),(19.689,.061),(19.714,.089),(19.738,.088)],64)
        turn(x,-17,[(19.82-.119*cos(a),.119*sin(a)) for a in np.linspace(.02,pi-.02,36)],64)
        for z,r in ((19.651,.079),(19.708,.089),(19.821,.119),(14.102,.088),(14.126,.086)):
            tube([(x+r*cos(a),-17+r*sin(a),z) for a in np.linspace(0,tau,65)],.0041,8)
        for z in (17.767,19.71):
            tube([(x+.067+.032*cos(a),-17,z+.043*sin(a)) for a in np.linspace(0,tau,33)],.006,8)
    finish('Staff | finial, ferrules and lacing eyes',bronze,True)
    for j in range(8):
        for name in ('Flying silk | '+str(j),'Flag | rolled selvage'+('.%03d'%j if j else '')):
            g=D.objects[name].data;ks=g.shape_keys.key_blocks;n=len(g.vertices)
            p=np.empty((n,3),'f');ks[0].data.foreach_get('co',p.ravel())
            u=np.clip((p[:,0]-centers[j]-.055)/3.146,0,1);v=(19.851-p[:,2])/2.08
            da=np.zeros_like(p);angle=26*u-12*v+1.54*j+2.8*np.sin(4*u+.56*j)
            da[:,1]=np.minimum(u*6,1)*(.025*np.sin(angle)+.010*np.sin(2.7*angle+7*v)+.016*np.sin(28*v+7*u)*np.exp(-5.6*u))
            da[:,2]=.011*u**1.5*np.sin(29*u+13*v+.85*j)
            assert not np.any(da[u==0])
            for key in ks:
                key.data.foreach_get('co',p.ravel());key.data.foreach_set('co',(p+da).ravel())
            ks[0].data.foreach_get('co',p.ravel());g.vertices.foreach_set('co',p.ravel());g.update()
    m=M['Flag silk | madder'];p=shader(m);t=m.node_tree
    uv=node(t,'TexCoord',-2010,5098).outputs['Generated']
    ridges=grain(t,mapped(t,uv,(1,.18,5.4),-1760,5022),54,-1490,5034)
    rub=remap(t,ridges,.248,.769,.784,1.157,-1240,5014)
    setlink(t,p.inputs[0],mix(t,.84,p.inputs[0].links[0].from_socket,rub,'MULTIPLY',-988,5102))
    p.inputs['Sheen Weight'].default_value=.096;p.inputs['Specular IOR Level'].default_value=.207
    setlink(t,p.inputs['Roughness'],remap(t,ridges,.28,.71,.57,.799,-707,4984))
    print('FLAGS',len(centers),flush=True)
