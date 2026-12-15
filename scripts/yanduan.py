from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py','yijiao.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;M=D.materials;s=b.context.scene;verts=[];faces=[]
assert Path(D.filepath).name=='Tiananmen-Guancheng.blend'
col=group('91 | Tower | ceramic transitions and finial repairs')

def strip(g,match):
    bm=bmesh.new();bm.from_mesh(g);remove=[];count=0
    for v in bm.verts:
        if v.tag:continue
        v.tag=True;part=[v]
        for a in part:
            for e in a.link_edges:
                q=e.other_vert(a)
                if not q.tag:q.tag=True;part.append(q)
        if match(part):remove.extend(part);count+=1
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(g);bm.free();g.update()
    return count

def old_rafter(part):
    if len(part)!=20:return False
    ring=sorted(part,key=lambda v:v.index)[:10]
    center=sum((v.co for v in ring),V())*.1
    return abs((ring[0].co-center).length-.088)<.0001

roof='02A | Tile courses and roof crests | '
count=strip(D.objects[roof+'Rosewood'].data,old_rafter)
assert count==1544,count
eaves=D.collections['89 | Guancheng | hips, soffits and bearing timbers']
discs=0
for g in {o.data for o in eaves.objects if o.name.startswith('Flying eaves | raised')}:
    # The plain caps covered the six-petal paintings just behind them.
    discs+=strip(g,lambda part:len(part)==20)
assert discs==1544,discs
print('RAFTERS',count,'ROSETTES',discs,flush=True)

# One diagonal assembly per hip. Two interim fan pieces overlapped the last
# complete unit on both returns and at the upper corner post.
removed=0;corners=0
for o in list(eaves.objects):
    if not o.name.startswith('Bracket |'):continue
    x,y,z=o.location;a=abs(o.rotation_euler.z);a=min(a,abs(pi-a))
    if .31<a<.44 or 1.17<a<1.25 or abs(abs(x)-30.78)<.001:
        D.objects.remove(o,do_unlink=True);removed+=1
    elif abs(a-pi/4)<.002:
        upper=z>23
        o.location.x=copysign(30.657 if upper else 32.681,x)
        o.location.y=copysign(10.745 if upper else 12.012,y)
        o.scale.x=.968;corners+=1
    elif abs(a-pi/2)<.001 and z>23:
        o.location.y*=.956
assert (removed,corners)==(120,48),(removed,corners)
print('CORNERS',removed,corners,flush=True)

paint=M['Beam | ground azurite']
for z,w,d in ((20.58,32.681,12.012),(24.88,30.657,10.745)):
    for side in (-1,1):
        for end in (-1,1):
            x=w*end;y=d*side
            for along,breadth,base,height in ((.44,.52,-.061,.13),(.38,.62,.055,.093),(.36,.569,.133,.124)):
                rings([[(x+end*(-q+a*breadth*.5),y+side*(-q-a*breadth*.5),z+base+c*height) for a,c in ((-1,0),(1,0),(1,1),(-1,1))] for q in (along-.36,along+.74)])
install('Corner | scarf blocks',paint,.005)

guardians=D.collections['58 | Tiananmen | immortals and nine guardians']
fire=M['Imperial yellow | pooled glaze'];wire=M['Ridge | weathered copper']
for o in list(eaves.objects):
    if o.name.startswith('Hip | finial conductors'):D.objects.remove(o,do_unlink=True)

def extent(o):
    a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel())
    return float(a[:,0].min()),float(a[:,0].max()),float(a[:,2].max())

bounds={int(o['order']):extent(o) for o in guardians.objects if 'order' in o}
assert len(bounds)==10
for size in [(37,14.5,22,4.35,24),(34,11.5,26.2,6.7,28.25)]:
    W,Y,Z,H,L=size;upper=Z>25;stop=.5 if upper else 1
    run=hypot(Y,(W-L)/stop)
    ranges=[(.035*(k+1)-bounds[k][1]/run,.035*(k+1)-bounds[k][0]/run) for k in range(10)]
    pins=[.009]+[(a[1]+c[0])*.5 for a,c in zip(ranges,ranges[1:]) if (c[0]-a[1])*run>.047]+[.378]
    assert len(pins)>=5 and min(abs(q-t) for q in pins for span in ranges for t in span)*run>.019,pins
    print('SADDLES',Z,len(pins),round(max(b[2] for b in bounds.values()),3),flush=True)
    for side in (-1,1):
        for end in (-1,1):
            point=trace(size,side,False)
            def height(t):return .947+.032*cos(17*t)+.108*exp(-((t-.386)/.029)**2)
            for q in pins:
                tube([point(end,q,h) for h in (.163,.215,height(q))],.0091,9)
                for za,zb,r in ((.192,.229,.032),(.219,.252,.019)):
                    tube([point(end,q,za),point(end,q,zb)],r,12)
            path=[V(point(end,t,height(t))) for t in np.linspace(.004,.382,90)]
            path.extend(V(point(end,t,.285+.76*(1+cos((t-.382)/.045*pi))*.5)) for t in np.linspace(.383,.427,24))
            path.append(V(point(end,.427,.153)))
            tube(path,.0093,9)
    install('Hip | curved fine return and sockets',wire,0,True)
    for side in (-1,1):
        for end in (-1,1):
            point=trace(size,side,False)
            axis=(V(point(end,.09))-V(point(end,0)));axis.z=0;axis.normalize()
            cross=V((-axis.y,axis.x,0))
            for q in (.035*j for j in range(1,11)):
                # Small level fillets fill the abrupt square-foot-to-curve transition.
                center=V(point(end,q));span=.218 if q<.347 else .235
                for sign in (-1,1):
                    tube([center+axis*u+cross*sign*.125+V((0,0,.217+.007*cos(pi*u/span))) for u in np.linspace(-span,span,13)],.018,9)
                rings([[center+axis*u*span+cross*v*width+V((0,0,dz)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    for dz,width in ((.137,.145),(.193,.153),(.205,.138),(.223,.128),(.233,.119))])
    install('Hip | profiled ceramic shoe',fire,0,True)

# Separate mineral films at the foot of the tile from the polished high spots.
for m in [fire,M['Glazed roll']]+[m for m in M if m.name.startswith('Fired glaze | kiln')]:
    t=m.node_tree;p=shader(m);geo=node(t,'NewGeometry',-2552,14214)
    pt=geo.outputs['Position'];n=grain(t,pt,63,-2260,14098);clay=grain(t,pt,7.41,-2260,14423)
    film=remap(t,clay,.282,.687,.74,1.12,-1904,14459)
    salt=remap(t,n,.229,.38,.47,1,-1904,14114)
    multip=mix(t,.82,film,salt,'MULTIPLY',-1597,14317)
    c=p.inputs[0];input0=c.links[0].from_socket if c.is_linked else tuple(c.default_value)
    setlink(t,c,mix(t,.81,input0,multip,'MULTIPLY',-1244,14294))
    b0=node(t,'Bump',-1342,13937);b0.inputs['Strength'].default_value=.31;b0.inputs['Distance'].default_value=.00064
    drive(t,b0.inputs['Height'],n)
    if p.inputs['Normal'].is_linked:drive(t,b0.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],b0.outputs[0])

print('YANDUAN',len(s.objects),len(eaves.objects),len(col.objects),flush=True)
