from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[]
col=D.collections['55 | Jinshui | carved balustrades']
def members(name):return [o for o in col.objects if o.name.startswith(name)]
posts=members('Wangzhu | shaft');trims=members('Wangzhu | recessed')
buds=members('Lotus | folded');bottles=members('Stone | turned neck')
assert len(posts)==len(trims)==184 and len(buds)==144 and len(bottles)==696
assert len(members('Dragon | openwork'))==40

# World-space granular stone continues through the stem, capital and relief.
stone=skin('Jinshui | calcite beds','aaa597','d9d6c8',3.7,(.51,.78),.00117,('rock_01',1.47),.037)
t=stone.node_tree;p=shader(stone)
pos=node(t,'NewGeometry',-1830,2360).outputs['Position']
var=node(t,'ObjectInfo',-1270,1410).outputs['Random']
part=remap(t,var,0,1,.917,1.046,-1010,1450)
vein=grain(t,mapped(t,pos,(.76,1.35,6.9),-1570,1980),4.35,-1310,1970)
mineral=remap(t,vein,.367,.62,.73,1.065,-1030,2010)
runoff=grain(t,mapped(t,pos,(3.57,3.11,.74),-1600,2620),5.82,-1310,2660)
damp=remap(t,runoff,.255,.535,.59,1.007,-1000,2670)
color=mix(t,1,p.inputs[0].links[0].from_socket,part,'MULTIPLY',-692,1450)
color=mix(t,.57,color,mineral,'MULTIPLY',-417,1760)
setlink(t,p.inputs[0],mix(t,.62,color,damp,'MULTIPLY',-60,1950))
pores=remap(t,grain(t,pos,246,-1290,-1000),.246,.406,.05,1,-955,-1020)
height=node(t,'Bump',128,-830);height.inputs['Distance'].default_value=.00074
height.inputs['Strength'].default_value=.36
drive(t,height.inputs['Height'],pores);drive(t,height.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
setlink(t,p.inputs['Normal'],height.outputs[0]);p.inputs['Specular IOR Level'].default_value=.32

# The outer line of each Wang bridge rises 50 mm above its inner counterpart.
# Lengthen only the upper shoulder, leaving handrail sockets at their old level.
def raised(o):return int(abs(abs(o.location.x)-18)<.01)
def shaft(dz):
    rows=[]
    for z,r,edge in [(-.013,.132,.011),(.034,.132,.009),(.051,.13,.01),(.083,.124,.01),
                     (.112,.123,.01),(.926,.123,.01),(.94,.123,.01),(.972+dz,.122,.011),
                     (.981+dz,.118,.014),(.989+dz,.11,.022),(.999+dz,.108,.025),
                     (1.007+dz,.116,.03),(1.014+dz,.12,.03),(1.023+dz,.12,.034),
                     (1.032+dz,.116,.037),(1.055+dz,.103,.052),(1.062+dz,.098,.064),
                     (1.068+dz,.098,.086),(1.073+dz,.108,.097),(1.078+dz,.111,.104),
                     (1.091+dz,.111,.104),(1.097+dz,.109,.105),(1.103+dz,.106,.105)]:
        row=[]
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for a in np.linspace(j*pi/2,(j+1)*pi/2,7):
                row.append((sx*(r-edge)+edge*cos(a),sy*(r-edge)+edge*sin(a),z))
        rows.append(row)
    rings(rows)
    return mesh('Wangzhu | softened shoulders',stone)

# A continuous moulding with clipped corners, as in the east balustrade plate.
def fillet(sign,axis,half,low,high,corner):
    boundary=[]
    for j,(su,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for a in np.linspace(j*pi/2,(j+1)*pi/2,10):
            u=su*(half-corner)+corner*cos(a);z=(high-corner if sz==1 else low+corner)+corner*sin(a)
            boundary.append((u,sign*.1227,z) if axis else (sign*.1227,u,z))
    tube(boundary+[boundary[0]],.0037 if half>.067 else .00245,8)
for sign in (-1,1):
    for axis in (0,1):
        fillet(sign,axis,.078,.093,.911,.045);fillet(sign,axis,.059,.113,.892,.036)
strip=mesh('Wangzhu | plain recessed lights',stone)
pillars=[shaft(dz) for dz in (0,.05)]
for o in posts+trims:
    o.modifiers.clear()
    o.data=pillars[raised(o)] if o.name.startswith('Wangzhu | shaft') else strip

# The pedestal, lotus cup, twisted flame and worn tip are one closed surface.
# Radius is sampled on the groove itself, not on a fixed-angle latitude grid.
def finial(k):
    phase=1.774*k
    a=np.arange(240)*tau/240
    rows=[]
    def row(z,r,w=0):
        angle=a+w
        rows.append(list(zip(r*np.cos(angle),r*np.sin(angle),np.full(len(a),z))))
    for z,r in [(1.095,.105),(1.103,.108),(1.112,.104),(1.118,.091),(1.123,.089)]:row(z,r)
    for u in np.linspace(0,1,32):
        c=np.cos(10*a+.17*np.sin(3*a+phase)+.27*u)
        fold=(.5+.5*c)**.54
        relief=.014*fold-.004*(.5+.5*c)**8-.003*(.5-.5*c)**5
        r=.092+.015*u+.017*sin(pi*u)+relief*sin(pi*u)**.64
        row(1.124+.107*u,r)
    for z,r in [(1.234,.11),(1.238,.114),(1.243,.114),(1.248,.109),(1.251,.103)]:row(z,r)
    rad=np.array([.103,.116,.127,.134,.138,.139,.137,.132,.122,.108,.09,.07,.051,.041,.038,.035,.029])
    curve=np.r_[rad[0],rad,rad[-1]]
    def arc(u):
        j=min(15,int(u*16));v=u*16-j;l,m,n,h=curve[j:j+4]
        return m+.5*v*(n-l+v*(2*l-5*m+4*n-h+v*(3*(m-n)+h-l)))
    for u in np.linspace(0,1,76)[1:]:
        w=-.89*u-.17*sin(pi*u)+.048*sin(phase)*u
        offset=.18*np.sin(4*a+phase+2*u)+.1*np.cos(9*a+phase)
        incised=(.5+.5*np.cos(24*a+offset))**3.9
        bite=(.0057+.00081*cos(phase)+.0011*np.cos(5*a+phase)+.0006*np.sin(7*a+13*u))
        patina=.00086*np.cos(3*a+phase+u)+.00056*np.sin(9*a-4*u)+.00028*np.sin(17*a+24*u)
        r=arc(u)+(patina-bite*incised+.0021*sin(phase+4*u))*sin(pi*u)**.66
        row(1.251+.237*u,r,w)
    row(1.490,.022,w);row(1.491,.011,w)
    rings(rows)
    g=mesh('Wangzhu | twenty-four incisions '+str(k),stone)
    assert not g.validate() and len(g.polygons)==(len(rows)-1)*240+2
    return g
carvings=[finial(i) for i in range(6)]
for o in buds:
    o.location.z+=.05*raised(o)
    o.data=carvings[(round((o.location.y+61)*17/28)*5+round(o.location.x))%6]

# Keep all 38 imperial bays intact. On the four side bridges, the centre
# vase carries the cloud block, flanked by two engaged half-brackets.
side_supports=[o for o in bottles if abs(o.location.x)>6]
assert len(side_supports)==544
for o in side_supports:D.objects.remove(o,do_unlink=True)
turn(0,0,[(.554,.067),(.565,.078),(.573,.077),(.58,.069),(.586,.056),(.605,.05),
          (.617,.054),(.622,.062),(.629,.072),(.641,.079),(.653,.077),(.666,.067),
          (.674,.046),(.686,.038),(.694,.039),(.701,.058),(.711,.065),(.724,.064)],56)
vase=mesh('Wangzhu | vase support',stone)

def cloud(end):
    for side in ((1,) if end else (-1,1)):
        path=[]
        for u in np.linspace(0,1,32):
            r=.033+.016*sin(pi*u)+.008*u
            y=side*(.006+.124*u)
            z=.759+.013*sin(1.8*pi*u)+.004*u
            path.append([(.067*cos(a),y,z+side*r*sin(a)) for a in np.linspace(0,tau,33)[:-1][::-1]])
        rings(path)
        for face in (-1,1):
            for i in (0,1):
                path=[]
                for u in np.linspace(0,1,41):
                    a=7.56*u+.3*i;r=(.039-.007*i)*(1-.91*u)
                    path.append((face*(.052+.008*u),side*(.094-.028*i+r*cos(a)),.756+.019*i+r*sin(a)))
                tube(path,lambda u:.014-.006*u,9)
    if not end:
        bead((0,0,.759),(.07,.081,.064),32)
    return mesh('Wangzhu | end scroll' if end else 'Wangzhu | central scroll',stone)
middle=cloud(False);edge=cloud(True)
stride=28/17
def crown(y):return .071+.68*sin(pi*(y+61)/28)**2
rails=[o for o in members('Bridge | handrail and panel ') if o.name.split()[-1]!='0']
assert len(rails)==4,[o.name for o in rails]
for ob in rails:
    x=int(ob.name.split()[-1]);assert x in (-29,-15,15,29)
    for xx in (x-3,x+3):
        for j in range(17):
            y=-61+stride*j;h=crown(y);slope=(crown(y+stride)-h)/stride
            def bed(u):return h+slope*u
            put(vase,(xx,y+stride/2,bed(stride/2)))
            put(middle,(xx,y+stride/2,bed(stride/2))).rotation_euler.x=atan(slope)
            for u,face in ((.115,1),(stride-.115,-1)):
                bracket=put(edge,(xx,y+u,bed(u)),0 if face==1 else pi)
                bracket.rotation_euler.x=face*atan(slope)
            for profile in [((.105,-.018),(.105,.068),(.102,.08),(.089,.089),(.083,.101),(.083,.126),
                             (.079,.132),(.068,.137),(.068,.481),(.075,.486),(.082,.496),(.082,.512),
                             (.09,.521),(.101,.528),(.102,.551),(.097,.56),(.089,.564)),
                            ((.064,.793),(.074,.798),(.075,.812),(.081,.819),(.091,.828),(.093,.861),
                             (.089,.879),(.082,.888),(.069,.891),(.06,.893))]:
                section=list(profile)+[(-r,z) for r,z in reversed(profile)]
                rings([[(xx+r,y+u,bed(u)+z) for r,z in reversed(section)] for u in (.118,stride-.118)])
    ob.data=mesh('Wangzhu | coursed coping '+str(x),stone);ob.modifiers.clear();ease(ob,.0024)

# Incised fields follow the local rise in mesh space: object decomposition
# would halve the shear when the .blend is saved and reopened.
def panel():
    for sign in (-1,1):
        for cy in (-.294,.294):
            for width,h,corner,r in [(.279,.133,.042,.0068),(.248,.106,.046,.0036)]:
                path=[]
                for j,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                    for a in np.linspace(j*pi/2,(j+1)*pi/2,9):
                        y=cy+sy*(width-corner)+corner*cos(a);z=.31+sz*(h-corner)+corner*sin(a)
                        path.append((sign*.0675,y,z))
                tube(path+[path[0]],r,10)
    return mesh('Wangzhu | paired stone fields',stone)
frame=panel();slopes={}
panels=[o for o in col.objects if o.get('bridge') in (-29,29,-15,15)]
assert len(panels)==136
for o in panels:
    j=o['station'];y=-61+stride*j;scale=(stride-.283)/1.26
    if j not in slopes:
        g=frame.copy();slope=(crown(y+stride)-crown(y))/stride
        for v in g.vertices:v.co.z+=slope*scale*v.co.y
        g.update();slopes[j]=g
    o.data=slopes[j];o.scale=(1,scale,1);o.rotation_euler=(0,0,0)
D.meshes.remove(frame)
if 'Material sources' in D.texts:
    D.texts['Material sources'].write('\nJinshui balustrades: DPM, T00066_00.pdf, p.66; DPM u5f9254d1598ec.pdf p.31. Twenty-four channel count and relative rise follow text. Profiles, weathering and transfer of the paired east-bank fields to side spans are visual reconstructions, not measured scans.\n')
print('WANGZHU',len(posts),len(buds),sum(map(raised,buds)),len(panels),flush=True)
