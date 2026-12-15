from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(71425)
assert Path(D.filepath).name=='Tiananmen-Guangying.blend'
columns=D.collections['23 | Stone columns'];col=group('86 | Jinshui | carved cloud standards')
stone=skin('Shishi | green-veined stone','95968a','c4c3b5',4.7,(.49,.825),.0019,('rock_01',1.03),.138)
ivory=skin('Huabiao | aged dolomitic marble','aaa799','dad4c7',2.74,(.46,.79),.0014,('rock_01',1.59),.15)
for m in (stone,ivory):
    p=shader(m);t=m.node_tree;pos=node(t,'NewGeometry',-1880,2716).outputs['Position']
    salt=grain(t,pos,283,-1607,2802);strand=grain(t,mapped(t,pos,(4.4,3.6,.84),-1605,2334),3,-1378,2317)
    spots=remap(t,salt,.24,.435,.31,1,-1353,2870);patina=remap(t,strand,.354,.624,.756,1.094,-1112,2266)
    c=mix(t,1,p.inputs[0].links[0].from_socket,patina,'MULTIPLY',-875,2515)
    setlink(t,p.inputs[0],mix(t,.76,c,spots,'MULTIPLY',-621,2830))
    n=node(t,'Bump',-863,2091);n.inputs['Strength'].default_value=.416;n.inputs['Distance'].default_value=.00078
    drive(t,n.inputs['Height'],spots);drive(t,n.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);setlink(t,p.inputs['Normal'],n.outputs[0])
    p.inputs['Specular IOR Level'].default_value=.33
def fuse(name,m,voxel):
    g=mesh(name,m);o=put(g);b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
    g.remesh_voxel_size=voxel;g.remesh_voxel_adaptivity=.12;g.use_remesh_preserve_volume=True
    b.ops.object.voxel_remesh();mod=o.modifiers.new('Hand-polish','SMOOTH');mod.iterations=3;mod.factor=.48
    b.ops.object.modifier_apply(modifier=mod.name);g=o.data
    g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),bool));print(name,len(g.polygons),flush=True)
    D.objects.remove(o,do_unlink=True);return g
def sweep(path,r1,r2,n=10):
    pts=[V(v) for v in path];p=[pts[0]]+pts+[pts[-1]];v=[]
    for a,c,d,e in zip(p,p[1:],p[2:],p[3:]):
        for u in (0,.25,.5,.75):v.append(c+.5*u*((d-a)+u*((2*a-5*c+4*d-e)+u*(3*(c-d)+e-a))))
    tube(v+[pts[-1]],lambda u:r1+(r2-r1)*u,n)

# The main cloud and four subsidiary scrolls rise out of a single stone web.
for side in (-1,1):
    rows=[]
    for q in np.linspace(0,1,94):
        dx=side*(.302+1.657*q);z=7.498+.459*q**2.5-.074*sin(q*pi)
        r=(.352+.062*sin(q*pi))*(1-.48*q**3)+.128*q**2
        rows.append([(dx,.119*copysign(abs(cos(a))**.34,cos(a)),z+r*copysign(abs(sin(a))**.48,sin(a))) for a in np.arange(32)*tau/32])
    rings(rows if side==1 else rows[::-1])
    for cx,cz,r in ((.68,7.355,.221),(.793,7.659,.268),(1.16,7.475,.317),(1.403,7.759,.24),(1.664,7.617,.226),(1.868,7.902,.229),(1.987,8.129,.149)):
        bead((side*cx,0,cz),(r*1.068,.155,r),20)
        for face in (-1,1):
            for arm in (-1,1):
                path=[]
                for u in np.linspace(0,1,49):
                    a=arm*(u*1.32*tau+pi*.09);dist=r*.473*(1-u*.89)
                    path.append((side*(cx+arm*.373*r+arm*dist*cos(a)),face*(.128+.026*u),cz+dist*sin(a)*arm+.043*u))
                tube(path,lambda q:r*(.114-.057*q),7)
            sweep([(side*(cx+r*.924*cos(a)),face*.116,cz+r*.917*sin(a)) for a in np.linspace(-.12,pi+.24,15)],.023,.014,8)
    for face in (-1,1):
        for row in range(5):
            tube([(side*(.441+1.317*q),face*.109,7.247+.04*row+.429*q**3+.053*sin(tau*q+.33*row)) for q in np.linspace(0,1,60)],.022,9)
wing=fuse('Huabiao | layered cloud boards',ivory,.0071)

def whisk(x,y,z,side,r):
    bead((x,y,z),(r,r*.682,r*.94),15)
    for j in range(2):
        path=[]
        for t in np.linspace(0,1,48):
            a=t*tau*1.34+pi*j;rad=r*(1-t*.887)
            path.append((x+side*rad*cos(a),y-r*(.266+.388*t),z+rad*sin(a)))
        tube(path,lambda t:r*(.19-.083*t),8)
def animal(small):
    # The stele guardian has a more upright neck and swept mane than the bridge lions.
    m=ivory if small else stone
    for y,z,xr,yr,zr in ((.24,.608,.454,.581,.583),(.02,.919,.435,.492,.591),(-.19,1.219,.514,.511,.563),(-.21,1.493,.416,.43,.392)):
        bead((0,y,z),(xr,yr,zr),26)
    for h in (-1,1):
        bead((h*.367,.297,.43),(.264,.437,.422),20)
        bead((h*.409,-.008,.147),(.212,.367,.153),18)
        bead((h*.37,-.218,1.116),(.205,.287,.33),20)
        lifted=not small and h==1
        lift=.295 if lifted else 0
        if lifted:
            sweep([(.367,-.21,1.21),(.451,-.29,.874),(.405,-.426,.65),(.336,-.568,.484)],.188,.132,19)
        else:
            sweep([(h*.367,-.21,1.21),(h*.389,-.263,.874),(h*.39,-.393,.51),(h*.389,-.518,.214)],.188,.127,19)
        palm=.333 if lifted else .398
        bead((h*palm,-.588,.139+lift),(.185,.235,.143),24)
        for v in (-1,0,1):
            sweep([(h*(.43+v*.047),-.503,.756+lift*.3),(h*(palm+v*.05),-.633,.362+lift),(h*(palm+v*.044),-.714,.221+lift)],.024,.012)
        for j in range(4):
            x=h*(palm+(j-1.49)*.079);y=-.761+.027*(j-1.5)**2
            z=lift*(.81-.05*(j-1.5)**2)
            bead((x,y,.104+z),(.061,.116,.093),17)
            sweep([(x,y-.046,.122+z),(x,y-.107,.084+z),(x,y-.12,.031+z)],.036,.016)
        for j in range(3):
            sweep([(h*.54,.506-j*.078,.627),(h*.526,.278-j*.103,.756),(h*.409,.133-j*.106,.896)],.031,.008)
    sweep([(0,.693,.282),(.34,.756,.534),(.377,.748,.899),(.228,.644,1.073),(-.021,.582,.965),(.03,.553,.864)],.107,.053,14)
    for j in range(7):
        sweep([(.368,.764,.747),(.362-j*.031,.708+j*.012,1.07),(.147-j*.041,.568+j*.021,1.152),(-.068,.525+j*.014,.942)],.038,.009)
    for h in (-1,1):
        for j in range(4):
            sweep([(h*.26,.019,1.779-j*.069),(h*.458,.181,1.656-j*.107),(h*.449,.279,1.418-j*.09),(h*.324,.485,1.237-j*.084)],.088,.015)
    start=len(verts)
    bead((0,-.257,1.812),(.582,.554,.566),32)
    bead((0,-.557,1.526),(.38,.335,.168),23)
    bead((0,-.639,1.556),(.351,.331,.113),21)
    bead((0,-.735,1.732),(.349,.219,.144),23)
    bead((0,-.83,1.873),(.195,.156,.121),20)
    for h in (-1,1):
        bead((h*.19,-.779,1.747),(.196,.227,.121),20)
        bead((h*.391,-.536,1.715),(.188,.208,.208),18)
        bead((h*.108,-.941,1.877),(.092,.076,.069),16)
        bead((h*.241,-.72,1.964),(.129,.132,.133),20)
        bead((h*.24,-.838,1.957),(.047,.03,.041),19)
        for j in range(3):
            sweep([(h*(.066+j*.016),-.808,2.026+j*.029),(h*.213,-.807+j*.02,2.136+j*.029),(h*.37,-.705+j*.012,2.13+j*.029),(h*.484,-.58,2.177+j*.021)],.016,.009)
        for j in range(4):
            sweep([(h*.097,-.933,1.586-j*.019),(h*.194,-.907,1.428-j*.017),(h*.149,-.818,1.337-j*.014)],.023,.009)
        sweep([(h*.073,-.796,1.99),(h*.144,-.844,2.09),(h*.31,-.776,2.127),(h*.433,-.646,2.083),(h*.506,-.557,2.146)],.055,.033)
        sweep([(h*.112,-.779,1.947),(h*.225,-.82,1.877),(h*.365,-.723,1.914),(h*.411,-.651,1.962)],.029,.021)
        sweep([(h*.361,-.431,2.067),(h*.618,-.315,2.209),(h*.591,-.237,2.017),(h*.482,-.312,1.964)],.087,.053)
        sweep([(h*.334,-.781,1.73),(h*.415,-.713,1.717),(h*.49,-.652,1.839),(h*.408,-.653,1.852)],.051,.018)
        for j in range(3):
            sweep([(h*(.21+j*.032),-.953+j*.013,1.757-j*.029),(h*.383,-.816,1.723-j*.049),(h*.477,-.68,1.786-j*.05)],.026,.011)
        sweep([(h*.288,-.925,1.716),(h*.286,-.952,1.644),(h*.265,-.946,1.595)],.036,.019)
        if small:
            sweep([(h*.181,-.223,2.193),(h*.298,-.051,2.395),(h*.293,.173,2.423),(h*.257,.349,2.303)],.068,.024)
        else:
            for j in range(4):whisk(h*(.52+.036*cos(j)),-.465+j*.025,1.993-j*.176,h,.127)
            # Rows of spiral locks wrap behind the ears rather than stopping at the brow.
            for j in range(5):
                for i in range(6):
                    a=.12+i*.279+(j%2)*.13;z=2.202-.195*j
                    r=.579*sqrt(1-((z-1.804)/.72)**2)
                    cx,cy=h*r*cos(a),-.22+r*sin(a)
                    bead((cx,cy,z),(.131,.125,.136),16)
                    path=[]
                    for u in np.linspace(0,1,51):
                        t=u*9.84+j+i;radius=.121-.11*u;w=radius*cos(t);d=sqrt(.132**2-radius**2)
                        path.append((cx+h*(d*cos(a)-w*sin(a)),cy+d*sin(a)+w*cos(a),z+radius*sin(t)))
                    tube(path,lambda u:.021-.007*u,7)
    for j in range(13):
        a=(j-6)*.241
        whisk(.541*sin(a),-.51+.43*(1-cos(a)),1.854+.463*cos(a),1 if j>=6 else -1,.101 if not small else .078)
    for j in range(9):
        a=(j-4)*.307;whisk(.498*sin(a),-.283+.45*(1-cos(a)),1.912+.446*cos(a),1,.137)
    for j in range(5):
        sweep([((j-2)*.093,-.925,1.516),((j-2)*.11,-.851,1.405),((j-2)*.067,-.668,1.233+.03*abs(j-2))],.05,.019)
    for k in range(start,len(verts)):
        x,y,z=verts[k];a=-.204 if small else .087
        verts[k]=(x+.061*(z-1.67),-.21+(y+.21)*cos(a)-(z-1.68)*sin(a),1.68+(y+.21)*sin(a)+(z-1.68)*cos(a)-.041*x)
    if not small:
        for dz,rd in ((-.048,.027),(0,.054),(.052,.028)):
            tube([(.526*sin(a),-.148-.549*cos(a),1.257-.22*cos(a)+dz) for a in np.linspace(0,tau,80)],rd,9)
        for j in range(9):
            a=(j-4)*.269;x=.544*sin(a);y=-.148-.568*cos(a);z=1.241-.22*cos(a)
            bead((x,y,z),(.053,.052,.057),12)
            for i in range(4):sweep([(x,y,z),(x+.022*(i-1.5),y-.053,z-.106),(x+.033*(i-1.5),y-.015,z-.169)],.02,.009)
        bead((0,-.737,.918),(.124,.109,.147),20)
        tube([(.135*cos(q),-.743+.117*sin(q),.855) for q in np.linspace(0,tau,51)],.022,9)
    return fuse('Huabiao | sky gazer' if small else 'Jinshui | temple guardian',m,.0093 if small else .0064)
hou=animal(True);lion=animal(False)
for j in range(34):
    q=tau*j/34
    sweep([(.68*cos(q),.68*sin(q),8.163),(.861*cos(q),.861*sin(q),8.299),(.906*cos(q),.906*sin(q),8.405)],.065,.023)
for z,r in ((8.296,.891),(8.408,.913),(8.725,.771)):
    tube([(r*cos(a),r*sin(a),z) for a in np.linspace(0,tau,107)],.021,9)
plate=mesh('Huabiao | carved lotus cup',ivory)
for ob in list(columns.objects):
    back=ob.location.y>-40;sign=1 if ob.location.x>0 else -1
    ob.location.x=sign*(22 if back else 36.1);ob.location.y+=(55 if back else 1.81)
    ob.location.z+=.009 if back else .028
    if ob.name.startswith('Cloud tablet'):ob.data=wing
    if ob.name.startswith('Lotus crown and guardian'):
        ob.data=plate
        put(hou,ob.location+V((0,0,8.724)),ob.rotation_euler.z,(.469,.531,.47))
    if ob.name.startswith('Tapered shaft'):ob.data.materials[0]=ivory
assert len(columns.objects)==44
for x,z in ((.67,.097),(.74,.17),(.693,.252),(.661,.319),(.626,.367),(.633,.568),(.677,.611),(.739,.712),(.796,.811)):
    box(0,0,z,x*2,x*2+.342,.048)
rings([[(x*side,(x+.17)*q,z) for side,q in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,x in ((-.015,.819),(.093,.819),(.108,.799),(.192,.739),(.287,.696),(.365,.613),(.574,.613),(.645,.676),(.749,.78),(.834,.805),(.894,.792))])
pedestal=mesh('Lion | profiled stone plinth',stone,False)
for side in (-1,1):
    for longitudinal in (True,False):
        d=.785 if longitudinal else .614;span=.611 if longitudinal else .787
        def xyz(x,z,dy=0):return (x,side*(d+dy),z) if longitudinal else (side*(d+dy),x,z)
        for k in range(-3,4):
            cx=k*.286*span
            tube([xyz(cx+.071*cos(a),.471+.071*sin(a),.005) for a in np.linspace(0,tau,32)],.011,7)
            for j in range(6):
                a=j*tau/6;bead(xyz(cx+.037*cos(a),.471+.037*sin(a),.011),(.016,.018,.018),8)
        d=.804 if longitudinal else .623
        for j in range(-12,13):
            cx=span*j/12
            tube([xyz(cx,.604,.052),xyz(cx,.47,.014),xyz(cx,.365,.017)],.0075,6)
frieze=mesh('Lion | pierced cash and pendent tassels',ivory)
for j in range(12):
    a=tau*j/12
    tube([(.165*cos(q)*cos(a),.165*sin(q),.165*cos(q)*sin(a)) for q in np.linspace(-pi/2,pi/2,37)],.007,8)
    for k in (-1,0,1):
        face=V((cos(a)*cos(k*.703),sin(k*.703),sin(a)*cos(k*.703)))
        u=V((-sin(a),0,cos(a)));v=face.cross(u)
        tube([face*.159+(u*cos(t)+v*sin(t))*(.03+.008*cos(t*6)) for t in np.linspace(0,tau,73)],.006,8)
        bead(face*.162,(.014,.014,.014),12)
bead((0,0,0),(.161,.161,.161),36);brocade=mesh('Lion | brocade ball',stone)
for sign in (-1,1):
    for y,z in ((-63.18,.036),(-30.914,.021)):
        loc=V((sign*20.3,y,z))
        base=put(pedestal,loc);mod=base.modifiers.new('Rubbed edges','BEVEL');mod.width=.008;mod.segments=3;mod.harden_normals=True
        put(frieze,loc);put(lion,loc+V((0,0,.888)),sign*.031,(-sign,1,1))
        if sign>0:put(brocade,loc+V((-.316,-.642,1.062)))
        else:put(lion,loc+V((.225,-.615,.895)),.62,(.177,.176,.147))
for eye in ('Huabiao','Dragon | inspection'):
    o=D.objects[eye];o.location+=V((14.1,1.81,0))
lens('Stone | south lion',(24.16,-70.78,1.471),(20.11,-63.3,1.736),43,8,.61)
lens('Stone | cloud tablet',(39.215,-73.321,7.161),(36.15,-65.21,8.091),41,8,.638)
lens('Jinshui | stone and water',(-18.11,-70.23,1.623),(-18.68,-51,3.412),32,10,.71)
print('STANDARDS',len(columns.objects),len(col.objects),flush=True)
