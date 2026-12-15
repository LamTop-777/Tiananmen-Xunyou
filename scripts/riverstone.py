from pathlib import Path
import ast

root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Linghua.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(9226)

# Continuous diagonal bars on two slightly different beds. The junctions overlap in depth.
col=D.collections['54 | Gatehouse | vermilion linghua']
bars=[o for o in col.objects if o.name.startswith('Linghua | crossed red cedar bars')]
assert len(bars)==72
for sign in [-1,1]:
    for line in range(-5,12):
        a=max(0,-line);c=min(6,12-line)
        x0=sign*(a-3)*.249;x1=sign*(c-3)*.249;z0=15.612+(a+line)*.244;z1=15.612+(c+line)*.244
        r=hypot(x1-x0,z1-z0);u=(z1-z0)*.0145/r;v=(x0-x1)*.0145/r
        rings([[(x-u,sign*.004-.032,z-v),(x+u,sign*.004-.032,z+v),(x+u,sign*.004+.032,z+v),(x-u,sign*.004+.032,z-v)] for x,z in [(x0,z0),(x1,z1)]])
for side in [-1,1]:box(.3735*side,0,17.072,.024,.076,2.941)
newbars=mesh('Through tenons | paired diagonal beds',bars[0].data.materials[0],False)
for ob in bars:ob.data=newbars;ease(ob,.0022)

# Remove only the islands of the old five central parapets, not the northern bank or arch stones.
def crown(y):return .071+.68*sin(pi*(y+61)/28)**2
def carve(ob,predicate):
    bm=bmesh.new();bm.from_mesh(ob.data);drop=[]
    for seed in bm.verts:
        if seed.tag:continue
        seed.tag=True;island=[seed]
        for v in island:
            for e in v.link_edges:
                other=e.other_vert(v)
                if not other.tag:other.tag=True;island.append(other)
        if predicate(island):drop.extend(island)
    if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
    print('Changed',ob.name,len(drop),'remaining',len(bm.verts),flush=True)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
def railing(island):
    low=min(v.co.x for v in island);high=max(v.co.x for v in island)
    if high-low>.68 or min(abs(abs((low+high)*.5)-x) for x in [4.5,12,18,26,32])>.036:return False
    yy=(min(v.co.y for v in island)+max(v.co.y for v in island))/2
    return -61.12<yy<-32.88 and max(v.co.z for v in island)>crown(yy)+.073
carve(D.objects['04A | Canal and avenue | Marble'],railing)
for ob in list(s.objects):
    if ob.type!='MESH':continue
    if ob.name.startswith('06 | Bridge relief') and max(abs(v[0]) for v in ob.bound_box)<40:
        carve(ob,lambda island:max(v.co.z-crown(v.co.y) for v in island)>.22)
    if ob.name.startswith(('08 | Split balusters','09 | Lotus hearts','Lotus borders | bead and fillet','Cut stone | corner florets')):
        cut(ob,lambda x,y,z:abs(x)<40 and -62<y<-32)
for section in ('19 | Bridge lotus finials','20 | Carved lotus and vines'):
    c=D.collections[section]
    for ob in list(c.objects):
        if abs(ob.location.x)<40:D.objects.remove(ob,do_unlink=True)
    assert len(c.objects)==(60 if section.startswith('19') else 56)

col=group('55 | Jinshui | carved balustrades')
stone='Carved limestone';pale='Marble'
weather=skin('Stone | deep carved beds','817b70','beb9ab',5.42,(.59,.79),.00141,('rock_01',.73),.048)
for z,w,h in [(.074,.332,.145),(.185,.303,.08),(.601,.245,.813),(.965,.286,.074),(1.026,.312,.055),(1.077,.274,.051)]:box(0,0,z,w,w,h)
post=mesh('Wangzhu | shaft and plinth',pale,False)
for side in [-1,1]:
    for sign in [-1,1]:
        box(.124*side,.093*sign,.608,.016,.016,.628)
        box(.094*sign,.124*side,.608,.016,.016,.628)
        for z in [.295,.925]:
            box(.124*side,0,z,.016,.196,.018);box(0,.124*side,z,.196,.016,.018)
    for j in range(4):
        a=tau*j/4
        tube([(.124*side,.056*sin(t)*cos(a+.58*cos(t)),.608+.131*sin(t)*sin(a+.58*cos(t))) for t in np.linspace(0,pi,22)],.007,7)
trim=mesh('Wangzhu | recessed cartouches',stone)
turn(0,0,[(1.099,.116),(1.113,.137),(1.132,.132),(1.15,.092),(1.182,.092),(1.19,.134),(1.206,.143),(1.221,.146),(1.259,.154),(1.318,.149),(1.35,.127),(1.39,.098),(1.409,.044)],48)
for k in range(2):
    for j in range(12):
        a=(j+.5*k)*tau/12
        def petal(t,v):
            q=a+.255*v*(.12+.88*sin(t*pi)**.67);r=.111+.039*sin(pi*t)+.019*(1-v*v)*sin(pi*t)**.65-.022*k*t
            return (r*cos(q),r*sin(q),1.186+.054*k+t*(.157-.008*k)+.007*sin(pi*t)*cos(2*pi*v))
        off=len(verts)
        for j0 in range(17):
            for k0 in range(9):
                verts.append(petal(j0/16,k0/4-1));i=len(verts)-1
                if j0 and k0:faces.append((i-10,i-9,i,i-1))
bud=mesh('Lotus | folded petals and throat',pale)

def dragon_head(scale):
    bead((0,0,0),(.085*scale,.094*scale,.082*scale),16)
    bead((.001*scale,-.086*scale,-.013*scale),(.067*scale,.071*scale,.042*scale),16)
    bead((0,-.088*scale,-.052*scale),(.06*scale,.067*scale,.021*scale),16)
    for u in (-1,1):
        def pt(x,y,z):return (u*x*scale,y*scale,z*scale)
        bead(pt(.051,-.066,.021),(.031*scale,.026*scale,.03*scale),12)
        bead(pt(.026,-.128,.01),(.022*scale,.024*scale,.023*scale),12)
        tube([pt(.018,-.105,.048),pt(.05,-.092,.066),pt(.076,-.068,.054),pt(.106,.013,.069)],lambda v:scale*(.019-.014*v),10)
        tube([pt(.04,-.009,.054),pt(.054,.038,.113),pt(.081,.099,.148),pt(.062,.14,.159)],lambda t:(.017-.014*t)*scale,9)
        tube([pt(.053,.038,.102),pt(.035,.042,.15),pt(.042,.066,.166)],lambda t:(.012-.01*t)*scale,8)
        tube([pt(.051,-.123,-.018),pt(.086,-.134,-.024),pt(.125,-.09,-.056),pt(.138,-.037,-.044),pt(.123,-.026,-.021)],lambda t:scale*(.009-.006*t),8)
        for k in range(4):
            tube([pt(.053,-.033,.043-k*.021),pt(.104,.041,.04-k*.027),pt(.117,.089,.076-k*.038)],lambda t:scale*(.022-.019*t),8)
dragon_head(1);head=mesh('Dragon | swept horns and curling whiskers',stone)
for sign in (-1,1):
    bead((sign*.056,-.09,.025),(.012,.009,.012),10);bead((sign*.027,-.146,.017),(.009,.008,.006),8)
tube([(.048*sin(t),-.132-.021*cos(t),-.037+.006*cos(t*2)) for t in np.linspace(-pi/2,pi/2,18)],.0035,8)
eyes=mesh('Dragon | drilled eyes and lip',weather)
turn(0,0,[(1.098,.127),(1.116,.149),(1.128,.149),(1.154,.119),(1.203,.125),(1.258,.139),(1.325,.122),(1.427,.118),(1.474,.102),(1.491,.082),(1.505,.024)],48)
for j in range(12):
    a=j*tau/12
    tube([((.122+.023*sin(t*pi))*cos(a+.18*t),(.122+.023*sin(t*pi))*sin(a+.18*t),1.132+.083*t) for t in np.linspace(0,1,14)],lambda t:.007+.011*sin(t*pi),7)
def centre(t):
    q=t*tau*1.36-.617;return V((.125*cos(q),.125*sin(q),1.202+.203*t+.014*sin(q*3)))
tube([centre(t) for t in np.linspace(0,1,103)],lambda t:.008+.044*sqrt(t),16)
for j in range(4,57):
    t=j/57;v=centre(t);r=.008+.044*sqrt(t);q=t*tau*1.36-.617
    a=V((cos(q),sin(q),0));p=V((-sin(q),cos(q),0))
    tube([v+r*(a*cos(w)+V((0,0,sin(w))))-.011*cos(w*2)*p for w in np.linspace(-1.39,1.39,10)],.0038,5)
    if j%2==0:tube([v+V((0,0,r*.76)),v+V((0,0,r+.023))-.016*p],lambda t:.011-.009*t,7)
for k in (0,1,2,3):
    a=k*pi/2
    tube([((.129-.003*cos(t))*cos(a+.38*(1-t/tau)*cos(t)),(.129-.003*cos(t))*sin(a+.38*(1-t/tau)*cos(t)),1.332+.061*(1-t/tau)*sin(t)) for t in np.linspace(0,tau,34)],.011,8)
beast=mesh('Dragon | openwork coiled body',stone)
bead((0,0,1.547),(.084,.084,.083),24);pearl=mesh('Dragon | flame pearl',pale)

# Carve panels in normalized coordinates. A shear matches both ends to the camber.
from mathutils import Matrix
def carving(index):
    def patch(path,width,depth,steps=28):
        for j in range(steps+1):
            t=j/steps;y,z=path(t);a,c=path(t+.00001);r=max(1e-11,hypot(a-y,c-z));u=(a-y)/r;v=(c-z)/r
            for k in range(9):
                q=(k-4)/4;d=width(t)*q;h=depth(t)*(1-q*q)*(.88-.193*cos(2*pi*q))
                verts.append((side*(.0594+h),y-v*d,z+u*d));i=len(verts)-1
                if j and k:faces.append((i-10,i-1,i,i-9) if side<0 else (i-10,i-9,i,i-1))
    for side in (-1,1):
        for j in range(-1,2):
            y0=j*.44;z0=.462+.006*sin(index+j*5);n=7+(index+abs(j))%3
            for ring in range(2):
                for k in range(n):
                    angle=(k+.5*ring)*tau/n+.17*index
                    def pet(t):
                        a=angle+.19*t*sin(3*angle+index);r=(.035+.106*t)*(1-.39*ring)
                        return (y0+1.176*r*cos(a),z0+r*sin(a))
                    patch(pet,lambda t:.0005+.052*(1-.4*ring)*sin(t*pi)**.71,lambda t:(.038+.035*ring)*sin(t*pi)**.68,20)
            bead((side*.081,y0,z0),(.032,.05,.046),14)
            for k in range(11):
                a=k*tau/11;bead((side*.106,y0+.031*cos(a),z0+.027*sin(a)),(.005,.0055,.0055),6)
        for j in (-1,1):
            for up in (-1,1):
                def spiral(t):
                    a=t*tau*1.33;r=.112*(1-.84*t)
                    return j*(.22+.92*r*cos(a)),.46+up*(.034+r*sin(a))
                patch(spiral,lambda t:.014-.01*t,lambda t:.029-.011*t,53)
                for k in (-1,1):
                    patch(lambda t:(j*(.223+.124*k*t),.46+up*(.116+.034*sin(t*pi)-.021*t)),lambda t:.0004+.021*sin(t*pi),lambda t:.021*sin(t*pi),17)
    return mesh('Relief | interlaced peony '+str(index),stone)
panels=[carving(i) for i in range(6)]
turn(0,0,[(.68,.063),(.696,.076),(.712,.072),(.723,.051),(.764,.044),(.779,.06),(.795,.061),(.817,.052)],28)
spindle=mesh('Stone | turned neck',pale)
for x in [-29,-15,0,15,29]:
    n=19 if x==0 else 17;stride=28/n
    for sign in (-1,1):
        xx=x+sign*(4.5 if x==0 else 3)
        for j in range(n+1):
            y=-61+j*stride;h=crown(y);pos=(xx,y,h)
            ease(put(post,pos),.006);put(trim,pos)
            if x==0:
                rot=sign*pi/2;put(beast,pos,rot);put(pearl,pos)
                for g in (head,eyes):put(g,(xx+sign*.107,y,h+1.411),rot)
            else:put(bud,pos,pi*rng.random())
            if j==n:continue
            y2=y+stride;h2=crown(y2);dy=(h2-h)/stride
            def z(u):return h+dy*u
            for a,w,dep in [(.139,.212,.177),(.242,.178,.059),(.461,.12,.396),(.661,.174,.062),(.82,.138,.047)]:
                rings([[(xx+v*w*.5,y+u,z(u)+a+k*dep*.5) for v,u in [(-1,.117),(1,.117),(1,stride-.117),(-1,stride-.117)]] for k in (-1,1)])
            for face in (-1,1):
                for top in (.291,.634):
                    for off,d in [(0,.016),(.023 if top<.45 else -.023,.006)]:
                        tube([(xx+face*.061,y+u,z(u)+top+off) for u in [.127,stride-.127]],d,9)
            tube([(xx,y+u,z(u)+.908) for u in [.111,.135,stride-.135,stride-.111]],.089,36)
            for k in range(4):
                u=.155+(k+.5)*(stride-.31)/4;put(spindle,(xx,y+u,z(u)))
            o=put(panels[(j+abs(x)+2*sign)%6]);o['bridge']=x;o['station']=j
            o.matrix_world=Matrix.Translation((xx,y+.5*stride,(h+h2)*.5))@Matrix(((1,0,0,0),(0,1,0,0),(0,dy,1,0),(0,0,0,1)))@Matrix.Diagonal((1,(stride-.283)/1.26,1,1))
    ease(finish('Bridge | handrail and panel '+str(x),pale,True),.004)
print('Parapets',len(col.objects),flush=True)

# Rebuild the ridge figures on the same hip lines as the tiled surfaces.
col=group('56 | Eaves | fired ridge sculpture')
old=D.objects['02A | Tile courses and roof crests | Glazed roll']
sites=[]
for W,Y,Z,H,L in [(37,14.5,22,4.35,24),(34,11.5,26.2,6.7,28.25)]:
    for side in [-1,1]:
        for end in [-1,1]:
            for j in range(1,10):
                q=.035*j;u=q/(.5 if Z>25 else 1);h=Z+H*(.38*q+.62*q*q)+1.55*(1-u)**2
                sites.append((end*(W+(L-W)*u),side*Y*(1-q),h,j,atan2(side*Y,end*(W-L)/(.5 if Z>25 else 1))))
def isfigure(island):
    if len(island)>370:return False
    a=island[0].co
    if abs(a.x)<28.96 or abs(a.y)<7.46:return False
    x=(min(v.co.x for v in island)+max(v.co.x for v in island))/2;y=(min(v.co.y for v in island)+max(v.co.y for v in island))/2
    z=(min(v.co.z for v in island)+max(v.co.z for v in island))/2
    return any(abs(x-u)<.256 and abs(y-v)<.145 and .207<z-w<.708 for u,v,w,j,r in sites)
carve(old,isfigure)
fire=skin('Imperial yellow | pooled glaze','87430d','d7902c',7.37,(.245,.49),.00081,('white_plaster_02',.58),.047)
shader(fire).inputs['Coat Weight'].default_value=.216
figures=[]
for k in range(9):
    box(0,0,.213,.426,.242,.092)
    for v in (-1,1):
        for u in (-1,1):
            x=.127*v;y=.068*u
            tube([(x+.026,y,.254),(x,y,.305),(x-.043*v,y,.368),(x-.016*v,y,.426)],lambda t:.035+.023*t,10)
            bead((x+.016,y,.271),(.063,.038,.035),10)
            for t in [-.021,0,.021]:bead((x+.068,y+t,.269),(.026,.012,.016),8)
    bead((-.039,0,.437),(.186,.109,.114),18)
    tube([(.036,0,.428),(.089,0,.476),(.117,0,.529),(.123,0,.554+.015*(k%4))],lambda t:.103-.031*t,16)
    for v in (-1,1):
        for i in range(6):
            tube([(.105-.014*i-.16*q,v*(.073+.041*sin(pi*q)),.44+.017*i+(.146 if k in (0,2,5,7) else .055)*q*q) for q in np.linspace(0,1,13)],lambda q:.023-.019*q,8)
    tube([(-.16-.084*sin(t*pi)+.037*t,0,.451+t*(.18+.054*sin(k))) for t in np.linspace(0,1,17)],lambda t:.045-.03*t,11)
    if k in (0,2,5,7):
        for j in range(4):tube([(-.174-.093*t,0,.455+.145*t+j*.027*t) for t in np.linspace(0,1,9)],lambda t:.017-.012*t,8)
    figures.append(mesh('Ridge guardian | pose '+str(k),fire))
glazehead=head.copy();glazehead.name='Ridge | horned ceramic head';glazehead.materials[0]=fire
for x,y,z,k,rot in sites:
    put(figures[k-1],(x,y,z),rot)
    h=.55+.015*((k-1)%4);size=1+.088*sin(k*2.38)
    put(glazehead,(x+.124*cos(rot),y+.124*sin(rot),z+h),rot+pi/2,(size,size,size))
    for ob in [figures[k-1],glazehead]:
        dst=put(ob,(x,y+175.5,z),rot)
        if ob==glazehead:dst.location+=(V((.124*cos(rot),.124*sin(rot),h)));dst.rotation_euler.z+=pi/2;dst.scale=(size,size,size)

lens('Jinshui | carved dragon',(-3.02,-55.98,1.862),(-4.47,-55.106,1.689),66,7.1,.87)
lens('Jinshui | carved frieze',(-2.54,-55.32,1.073),(-4.48,-54.39,.855),55,7.1,1.06)
lens('Eaves | sculpted ridge',(37.93,-21.77,28.52),(32.21,-9.76,27.86),94,9,.46)
lens('Jinshui | centre',(-1.89,-67.58,1.646),(.16,-9.32,13.79),26.6,8,.79)
s.camera=D.objects['Jinshui | procession'];s.view_settings.exposure=s.camera['exposure_ev']
s.render.filepath='//Stills/';s.render.resolution_percentage=100;s.cycles.samples=128;s.render.image_settings.color_depth='16'
D.texts['Material sources'].write('\nFive primary bridge spans: historic bay counts reinterpreted on the existing deck; dragon heads, relief panels and ridge figures modelled by hand, not scans. Outer spans retain the previous reconstruction.\n')
b.context.preferences.filepaths.save_version=0;target=root/'Axis-Riverstone.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len([o for o in s.objects if o.get('bridge')==0])==38
assert len([o for o in s.objects if o.get('bridge') in (-29,-15,15,29)])==136
assert sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert len(D.collections['21 | Raised characters'].objects)==18 and not D.actions and s.render.engine=='CYCLES'
print('REOPENED',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
