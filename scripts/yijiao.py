from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;M=D.materials;s=b.context.scene;verts=[];faces=[]
col=group('89 | Guancheng | hips, soffits and bearing timbers')
assert Path(D.filepath).name=='Tiananmen-Jinshui-revised.blend'
blue=skin('Beam | ground azurite','28323e','606e77',3.41,(.5,.73),.0011,('white_plaster_02',.65))
green=skin('Beam | ground malachite','283a38','648672',3.38,(.51,.72),.0012,('white_plaster_02',.72))
red=skin('Beam | cinnabar fascia','701f24','aa3733',2.27,(.42,.64),.00078,('white_plaster_02',1.71))
gold=skin('Beam | rubbed leaf','95622e','f1c970',4.2,(.31,.51),.00028,('white_plaster_02',.78))
shader(gold).inputs['Metallic'].default_value=.39
shadow=skin('Beam | inner boarding','232022','502421',1.3,(.56,.74),.0009)
iron=skin('Ridge | weathered copper','443f36','9c9172',7,(.45,.63),.0005)
def install(name,paint,fillet=0,smooth=False):
    g=mesh(name,paint,smooth)
    for y in (0,175.5):
        ob=put(g,(0,y,0))
        if fillet:ease(ob,fillet)

# Shorten only the three original ends that overran their outermost bearer.
for key in ('Malachite','Azurite','Gilt bronze'):
    g=D.objects['02B | Brackets and gallery | '+key].data
    tips=[v for v in g.vertices if abs(abs(v.co.x)-34)<.0001 and 21.19<v.co.z<21.75]
    assert len(tips)==16,(key,len(tips))
    for v in tips:v.co.x=copysign(32.714,v.co.x)
    g.update()

# Retain the interlocking bracket assemblies. The original set stopped before
# the hip and left unbacked openings in the upper bay when seen from below.
brackets=[D.meshes['Bracket | '+n] for n in ('tier 0','tier 1','tier 2','painted bearing faces','leaf and gilded bosses','diagonal ties')]
def timber(g,paint,fillet):
    g.clear_geometry();g.from_pydata(verts,[],faces);verts.clear();faces.clear()
    g.materials[0]=paint
    bm=bmesh.new();bm.from_mesh(g)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if fillet:
        bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle()>.39],
                        offset=fillet,segments=3,affect='EDGES',clamp_overlap=True)
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle()<.43
    bm.to_mesh(g);bm.free();g.update()

# Through-tenoned arms, bearing blocks and stepped seats share one bevelled
# master per tier. Make the shallow painted marks flush to the timber.
ochre=skin('Beam | aged ochre','795629','c29b4c',6,(.48,.72),.00054)
for k in range(3):
    L=.315+.128*k;y=-.245*k;z=.356*k
    half=[(0,-.138),(.086,-.138),(.116,-.108),(L-.161,-.108),
          (L-.124,-.087),(L-.101,-.061),(L-.059,-.061),(L-.029,-.045),(L,-.008),(L,.095)]
    prof=[(-a,h) for a,h in half[:0:-1]]+half
    rings([[(a,y+t,z+h) for a,h in prof] for t in (-.132,.132)])
    for x in (L-.104,-L+.104):
        rings([[(x+.098*a*factor,y+.135*c*factor,z+h) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]
               for h,factor in ((.091,.68),(.132,.95),(.142,1),(.161,1),(.167,.961),(.248,.961),(.265,.91))])
    box(0,y+.303,z,.165,1.068,.166)
    box(0,y-.049,z+.168,.191,.398,.193)
    rings([[(a*w,y+t,z+r+h*c) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]
           for t,w,h,r in ((-.219,.089,.078,.0),(-.243,.079,.075,-.004),(-.251,.067,.064,-.004))])
    timber(brackets[k],blue if k!=1 else green,.0054)
for k in range(3):
    L=.315+.128*k;y=-.245*k;z=.356*k
    for a in (-1,1):
        x=a*(L-.104)
        box(x,y-.13,z+.206,.166,.007,.069)
        box(x,y-.134,z+.15,.17,.008,.011)
        box(a*(L+.096)/2,y-.134,z+.064,L-.111,.007,.013)
    box(0,y-.25,z-.003,.121,.006,.113)
timber(brackets[3],green,.0011)
for k in range(3):
    L=.315+.128*k;y=-.245*k;z=.356*k
    for a in (-1,1):
        x=a*(L-.104)
        for j in range(3):
            dx=x+.049*(j-1)
            tube([(dx+.024*cos(t),y-.134,z+.204+.024*sin(t)) for t in np.linspace(0,tau,16)],.0024,5)
            bead((dx,y-.136,z+.204),(.009,.003,.011),6)
        for h in (.079,.05):box(a*(L+.1)/2,y-.133,z+h,L-.116,.004,.004)
        for j in range(k+1):
            xx=.121+(L-.14)*(j+.5)/(k+1)
            tube([(a*(xx+.061*(1-t)*cos(8.3*t)),y-.133,z-.003+.044*(1-t)*sin(8.3*t)) for t in np.linspace(0,1,24)],lambda t:.0049-.003*t,5)
        tube([(a*r,y-.134,z-.019+.026*sin(2*pi*(r-.104)/(L-.154))) for r in np.linspace(.099,L-.051,24)],.0036,5)
    for j in range(6):
        a=j*pi/3
        tube([(.043*sin(t)*cos(a+.502*cos(t)),y-.253,z-.004+.043*sin(t)*sin(a+.502*cos(t))) for t in np.linspace(0,pi,13)],.0029,5)
    for r in (.051,.054):tube([(r*cos(q),y-.254,z-.004+r*sin(q)) for q in np.linspace(0,tau,22)],.0021,5)
    box(0,y-.25,z+.189,.129,.006,.014)
timber(brackets[4],gold,0)
for k in (0,1):
    y=-.245*k;z=.356*k
    for sign in (-1,1):
        rings([[(sign*x+a*w,y+t,z+r+c*h) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]
               for x,t,r,w,h in ((.121,.06,.084,.049,.058),(.145,-.107,.126,.042,.044),(.207,-.197,.202,.045,.05),(.227,-.236,.24,.05,.05),(.227,-.266,.241,.037,.035))])
timber(brackets[5],ochre,.004)

# Abrasion along the grain, pinholes in the gesso and small pigment losses.
for m in (blue,green,red,ochre,gold):
    t=m.node_tree;p=shader(m);coord=node(t,'NewGeometry',-1750,2420)
    pos=coord.outputs['Position'];local=node(t,'ObjectInfo',-1580,3040).outputs['Random']
    pore=grain(t,mapped(t,pos,(.23,1,1.78),-1420,2100),124,-1200,2100)
    wash=grain(t,pos,24,-1200,2500)
    wear=remap(t,pore,.261,.758,.42,1.33,-990,2100)
    variation=remap(t,local,0,1,.872,1.134,-908,3010)
    tint=mix(t,.69,variation,wear,'MULTIPLY',-534,2250)
    color=mix(t,.96,p.inputs[0].links[0].from_socket,tint,'MULTIPLY',-81,2400)
    chip=remap(t,wash,.629,.754,0,.82,-378,2780)
    setlink(t,p.inputs[0],mix(t,chip,color,rgb('8e6d4c'),'MIX',158,2600))
    bump=node(t,'Bump',413,2120);bump.inputs['Strength'].default_value=.46;bump.inputs['Distance'].default_value=.00097
    drive(t,bump.inputs['Height'],pore);drive(t,bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
    setlink(t,p.inputs['Normal'],bump.outputs[0])
for h,w,d,z in ((20.58,31.92,12.15,19.93),(24.88,30.44,10.46,24.46)):
    upper=h>24;depth=10.03 if upper else 11.327
    for side in (-1,1):
        for height,offset,thick in ((.38,.18,.431),(.68,.696,.193),(.36,1.19,.422)):
            box(0,side*(depth+offset*.21),z+offset,2*w+.18,thick,height)
            box(side*(w-.07+offset*.128),0,z+offset,thick,depth*2+.25,height)
    install('Framing | back lintel',shadow)
    for side in (-1,1):
        for offset,reach,size in ((.031,.35,.134),(.213,.249,.088),(.886,.45,.162),(1.31,.538,.116)):
            box(0,side*(depth+reach),z+offset,2*w+.36,.173,size)
            box(side*(w+reach*.73),0,z+offset,.184,depth*2+.78,size)
    install('Framing | lacquered bearing plates',green,.006)
    for side in (-1,1):
        for offset,reach in ((.036,.441),(.245,.342),(.878,.541)):
            box(0,side*(depth+reach),z+offset,2*w+.37,.019,.018)
            box(side*(w+reach*.73+.087),0,z+offset,.017,depth*2+.78,.018)
    install('Framing | fine ruled lines',gold)
    for side in (-1,1):
        n=8 if upper else 9
        for j in range(-n,n+1):
            pos=(side*(w+.46),j*(depth-.18)/n,h+.26*(j/n)**10)
            for g in brackets:put(g,pos,side*pi/2)
        for face in (-1,1):
            # Diagonal and two fan brackets spring from the corner post.
            for a in (.36,pi/4,1.19):
                x=side*(w-.292+1.105*cos(a));y=face*(depth-.22+1.09*sin(a))
                for g in brackets:put(g,(x,y,h+.38),atan2(x/abs(x)*cos(a),-face*sin(a)),(.85,1.09,1))
            if upper:
                for g in brackets:put(g,(side*30.78,face*d,h+.41),0 if face<0 else pi)

# Reproduce each hip intersection with exactly the tile skin's curved equation.
def trace(size,side,end):
    W,Y,Z,H,L=size;vmax=.5 if Z>25 else 1
    def point(t,v,dz=0,over=0):
        w=W+(L-W)*v/vmax;d=Y*(1-v)
        h=Z+H*(.38*v+.62*v*v)+1.55*abs(t)**9*(1-v/vmax)**2+dz
        return (side*(w+over),d*t,h) if end else (w*t,side*(d+over),h)
    return point
profiles=[(37,14.5,22,4.35,24),(34,11.5,26.2,6.7,28.25)]
for size in profiles:
    W,Y,Z,H,L=size;upper=Z>25;limit=.157 if upper else .247
    for end in (False,True):
        n=round((Y if end else W)*4)
        for side in (-1,1):
            point=trace(size,side,end)
            params=np.linspace(-1,1,2*n+1)
            def board(profile):
                rows=[[point(u,v,dz,out) for v,dz,out in profile] for u in params]
                if side*(1 if end else -1)<0:rows.reverse()
                rings(rows)
            for k in range(7):
                a,b0=limit*k/7,limit*(k+1)/7
                board([(a,-.271-.98*a,0),(b0,-.271-.98*b0,0),(b0,-.193-.98*b0,0),(a,-.193-.98*a,0)])
            install('Soffit | curved plank bed',shadow)
            board([(0,-.329,.16),(0,-.32,.176),(0,-.146,.176),(0,-.126,.159),(0,-.126,.059),(0,-.329,.059)])
            install('Eave | vermilion barge moulding',red)
            for z in (-.302,-.153):tube([point(u,0,z,.177) for u in params],.007,6)
            install('Eave | hairline fillets',gold,0,True)
            # The ends already exist. Extend the rafters to the bearing purlin,
            # fanning them towards the hip along the same seams as the boards.
            for i in range(-n+1,n):
                u=i/n
                tube([point(u,t,-.454-1.07*t) for t in np.linspace(.003,limit,10)],.083,9)
            install('Flying eaves | round tail and common rafters',green,0,True)
            for i in range(-n+1,n):
                u=i/n
                tube([point(u,0,-.39,.135),point(u,0,-.39,.143)],.037,10)
                tube([point(u,.013,-.538),point(u,.013,-.594)],.014,7)
                bead(point(u,.013,-.606),(.025,.025,.035),7)
            install('Flying eaves | raised end bosses and drops',gold,0,True)
            for t in (.066,limit-.027):tube([point(u,t,-.578-1.07*t) for u in params],.109,12)
            install('Soffit | bearing purlins',blue,0,True)
            # Slender line and standoffs visible against the sky in the site photograph.
            for u in params[1::2]:
                tube([point(u,.006,.061),point(u,.006,.263)],.010,6)
            tube([point(u,.006,.263) for u in params],.012,7)
            install('Eave | supported copper run',iron,0,True)
    for side in (-1,1):
        for end in (-1,1):
            point=trace(size,side,False)
            axis=V(point(end,.08))-V(point(end,0));axis.z=0;axis.normalize()
            cross=V((-axis.y,axis.x,0));levels=np.linspace(.029,limit+.058,17)
            for dz,w,h,m in ((-.451,.209,.17,blue),(-.641,.188,.033,gold),(-.729,.154,.058,green)):
                rings([[V(point(end,v,dz-.99*v))+cross*w*a+V((0,0,h*c)) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for v in levels])
                install('Hip | rising diagonal',m,.006)
            for t in np.linspace(.035,.31 if upper else .34,8):
                tube([point(end,t,.104),point(end,t,.987)],.014,7)
            tube([point(end,t,.987) for t in np.linspace(.035,.31 if upper else .34,26)],.014,7)
            install('Hip | finial conductors',iron,0,True)

# Faceted cloud shoulders meet the column caps, with incised leaf scrolls.
for sign in (-1,1):
    profile=[(.143,.011),(1.396,.011),(1.385,-.091),(1.251,-.124),(1.124,-.232),(.984,-.266),(.907,-.355),(.769,-.373),(.714,-.475),(.553,-.496),(.438,-.554),(.143,-.554)]
    rings([[(sign*x,y,z) for x,z in profile] for y in (.169*sign,-.179*sign)])
body=mesh('Shoulder | pierced cloud ground',green,False)
for sign in (-1,1):
    for j in range(4):
        r=.142-.019*j;x=.544+.211*j;z=-.302+.078*j
        tube([(sign*(x+r*(1-t)*cos(10.6*t)),-.208,z+r*(1-t)*sin(10.6*t)) for t in np.linspace(0,1,41)],lambda t:.019-.01*t,7)
        for a in (0,pi*.5,pi):
            tube([(sign*(x+.91*r*cos(a+.48*cos(t))*sin(t)),-.207,z+.79*r*sin(a+.48*cos(t))*sin(t)) for t in np.linspace(0,pi,14)],.006,5)
    tube([(sign*x,-.2,z+.025) for x,z in profile[2:-1]],.012,7)
scroll=mesh('Shoulder | sunk scrolls',gold)
for sign in (-1,1):
    for j in range(10):
        pos=((j-4.5)*63.6/9,sign*10.842,19.226);rot=0 if sign<0 else pi
        ease(put(body,pos,rot),.008);put(scroll,pos,rot)
        for z,w,h in ((19.285,.672,.085),(19.59,.542,.563),(19.921,.73,.106)):
            box(pos[0],sign*11.126,z,w,.151,h)
install('Column | painted capitals',blue,.012)
for sign in (-1,1):
    for j in range(10):
        x=(j-4.5)*63.6/9
        for k in (-1,1):box(x+k*.218,sign*11.21,19.59,.023,.018,.528)
        for i in range(7):
            a=i*tau/7
            tube([(x+.183*sin(t)*cos(a+.352*cos(t)),sign*11.224,19.59+.19*sin(t)*sin(a+.352*cos(t))) for t in np.linspace(0,pi,18)],.011,6)
install('Column | medallions',gold,0,True)

# Preserve warm direct sunlight; lift the blue diffuse sky, not the exposure.
s.world.node_tree.nodes['Background'].inputs[1].default_value=.639
D.lights['Sun | late afternoon'].energy=3.183
for o in s.objects:
    if o.type=='LIGHT' and o.name.startswith('Reveals | diffuse return'):
        o.visible_glossy=False;o.visible_transmission=False
for m in [m for m in M if m.name.startswith('Hexi | mineral paint')]:
    t=m.node_tree;p=shader(m);c=p.inputs[0].links[0].from_socket
    obj=node(t,'ObjectInfo',-1092,1893).outputs['Random']
    fac=remap(t,obj,0,1,.788,1.144,-859,1893)
    setlink(t,p.inputs[0],mix(t,1,c,fac,'MULTIPLY',-578,1893))
    p.inputs['Specular IOR Level'].default_value=.264
    p.inputs['Roughness'].default_value=.656
D.objects['Painted | roof brackets']['exposure_ev']=1.08
lens('Guancheng | wing corner',(-39.18,-29.44,15.71),(-31.2,-11.34,23.21),43,9,.79)
print('WINGS',len(col.objects),flush=True)
