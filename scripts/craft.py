from pathlib import Path
from math import *
from mathutils import Vector as V
import numpy as np, bpy as b, random, sys
root=Path(__file__).resolve().parent
D=b.data;s=b.context.scene;M=D.materials
assert Path(D.filepath).name=='Axis-Atelier.blend'
rng=random.Random(412)
def group(name):
    c=D.collections.new(name);s.collection.children.link(c);return c
def put(g,pos=(0,0,0),rot=0,scale=(1,1,1)):
    o=D.objects.new(g.name,g);col.objects.link(o);o.location=pos;o.rotation_euler.z=rot;o.scale=scale;return o
def rgb(h):return tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,)
def new(name,h,rough):
    m=M.new(name);m.use_nodes=True;m.diffuse_color=rgb(h);p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=rgb(h);p.inputs['Roughness'].default_value=rough;return m
def node(t,key,x,y):
    n=t.nodes.new('ShaderNode'+key);n.location=(x,y);return n
def drive(t,sock,val):
    if isinstance(val,b.types.NodeSocket):t.links.new(val,sock)
    else:sock.default_value=val
def surf(mat,c1,c2,scale,rough,depth,scan=None,weather=0):
    m=M[mat] if type(mat)==str else mat;t=m.node_tree;t.nodes.clear();link=t.links.new
    p=node(t,'BsdfPrincipled',860,0);out=node(t,'OutputMaterial',1210,0);link(p.outputs[0],out.inputs[0]);pos=node(t,'NewGeometry',-1380,210).outputs['Position']
    def noise(k,y):
        n=node(t,'TexNoise',-1020,y);link(pos,n.inputs[0]);n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.63;return n.outputs[0]
    def mix(a,c,d,y,mode='MIX'):
        n=node(t,'MixRGB',-450+y*.63,y);n.blend_type=mode
        for i,v in enumerate((a,c,d)):drive(t,n.inputs[i],v)
        return n.outputs[0]
    def bounds(val,lo,hi,v1,v2,x,y):
        n=node(t,'MapRange',x,y);link(val,n.inputs[0]);
        for i,v in enumerate((lo,hi,v1,v2)):n.inputs[i+1].default_value=v
        return n.outputs[0]
    macro=noise(scale,510);micro=noise(140,-380)
    col=mix(bounds(macro,.24,.77,0,1,-736,575),rgb(c1),rgb(c2),412);height=micro
    if scan:
        vec=node(t,'VectorMath',-1040,-54);vec.operation='SCALE';vec.inputs['Scale'].default_value=1/scan[1];link(pos,vec.inputs[0]);tex=node(t,'TexImage',-780,-42);tex.image=D.images[scan[0]+'_Diffuse.jpg'];tex.projection='BOX';tex.projection_blend=.32;link(vec.outputs[0],tex.inputs[0]);gray=node(t,'RGBToBW',-478,-10);link(tex.outputs[0],gray.inputs[0]);col=mix(.46,col,bounds(gray.outputs[0],.08,.72,.49,1.48,-285,68),622,'MULTIPLY');height=mix(.37,micro,gray.outputs[0],-222)
    if weather:
        ao=node(t,'AmbientOcclusion',-120,1000);ao.samples=3;ao.inputs['Distance'].default_value=weather
        dark=node(t,'MixRGB',337,552);dark.blend_type='MULTIPLY';dark.inputs[0].default_value=.47;link(col,dark.inputs[1]);link(ao.outputs[0],dark.inputs[2]);col=dark.outputs[0]
    link(col,p.inputs[0]);link(bounds(micro,.16,.81,rough[0],rough[1],228,0),p.inputs['Roughness']);bump=node(t,'Bump',525,-312);link(height,bump.inputs['Height']);bump.inputs['Strength'].default_value=.48;bump.inputs['Distance'].default_value=depth;link(bump.outputs[0],p.inputs['Normal']);return p
verts=[];faces=[]
def rings(rows,caps=True):
    a=len(verts);n=len(rows[0]);
    for row in rows:verts.extend(row)
    for j in range(len(rows)-1):
        k=a+n*j
        for i in range(n):
            u=k+i;v=k+(i+1)%n;faces.append((u,v,v+n,u+n))
    if caps:faces.extend([tuple(reversed(range(a,a+n))),tuple(range(len(verts)-n,len(verts)))])
def bead(c,r,n=10):
    rings([[(c[0]+r[0]*cos(q*tau/n)*sin(a),c[1]+r[1]*sin(q*tau/n)*sin(a),c[2]-r[2]*cos(a)) for q in range(n)] for a in [.035+(pi-.07)*j/8 for j in range(9)]])
def tube(path,R,n=8):
    path=list(map(V,path));rows=[];u=None
    for j,p in enumerate(path):
        z=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized();u=(z.orthogonal() if u is None else u-z.dot(u)*z).normalized();v=z.cross(u);r=R(j/(len(path)-1)) if callable(R) else R
        rows.append([p+r*(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)])
    rings(rows)
def box(x,y,z,w,d,h):rings([[(x+w*a/2,y+d*b/2,z+t*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for t in (-1,1)])
def mesh(name,m,smooth=True):
    g=D.meshes.new(name);g.from_pydata(verts,[],faces);g.materials.append(M[m] if type(m)==str else m);g.update();verts.clear();faces.clear()
    if smooth:g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool));g.set_sharp_from_angle(angle=1.14)
    return g
def camera(name,loc,target,lens):
    d=D.cameras.new(name);d.lens=lens;d.clip_end=10500;o=D.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
import bmesh

def cut(o,test):
    bm=bmesh.new();bm.from_mesh(o.data);drop=[v for v in bm.verts if test(*v.co)]
    bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
    if not len(o.data.polygons):D.objects.remove(o,do_unlink=True)

def turn(x,y,profile,n=32):
    rings([[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z) for j in range(n)] for z,r in profile])
def finish(name,m,smooth=False):return put(mesh(name,m,smooth))
def ease(obj,d):
    mod=obj.modifiers.new('Softened edge','BEVEL');mod.width=d;mod.segments=2;mod.angle_limit=.65;mod.harden_normals=True
    return obj

def blocks(m,prefix,rows):
    for row in rows:box(*row)
    return finish(prefix,m)
col=D.collections['33 | Marble narratives']
stone=M['Fangshan | satin cut stone']
for o in list(col.objects):
    if 'figure_count' in o or o.name.startswith('Marble liner '):D.objects.remove(o,do_unlink=True)
def tablet(idx,title,pos,rot,width,count):
    # Metric height field. Each brush is limited to its projected bounding box.
    den=224 if idx==8 else 143;h=den*2;w=round(width*den);H=np.zeros((h+1,w+1),dtype=np.float32)
    px=np.linspace(0,width,w+1)[None,:];pz=np.linspace(0,2,h+1)[:,None]
    def stamp(x,z,rx,rz,elev,body,tilt=0,hard=1):
        c=cos(tilt);v=sin(tilt);dx=abs(c*rx)+abs(v*rz);dz=abs(v*rx)+abs(c*rz)
        i=max(0,int((x-dx)*den)-1);j=min(w+1,int((x+dx)*den)+2);k=max(0,int((z-dz)*den)-1);l=min(h+1,int((z+dz)*den)+2)
        if i>=j or k>=l:return
        X=px[:,i:j]-x;Z=pz[k:l]-z;q=1-((X*c+Z*v)/rx)**2-((Z*c-X*v)/rz)**2
        old=H[k:l,i:j];new=(body+elev*np.sqrt(np.maximum(0,q)))*np.clip(q*hard*6,0,1)
        np.maximum(old,new,out=old)
    def line(a,b,r,z,d):
        x,y=a;u,v=b;stamp((x+u)/2,(y+v)/2,hypot(x-u,y-v)*.61+r*.36,r,d,z,atan2(v-y,u-x))
    cuts=[]
    def person(x,y,s,base,lean,phase,sg):
        def point(a,b):return x+s*(sg*a+lean*(b-.4)),y+s*b
        def spot(a,b,rx,rz,offset,lift,t=0):stamp(*point(a,b),rx*s,rz*s,lift,base+offset,t*sg-lean)
        def limb(a,b,r,plus=0,lift=.042):line(point(*a),point(*b),s*r,base+plus,lift)
        def groove(a,c,r=.006,d=.008):cuts.append((point(*a),point(*c),r*s,d,base))
        for side in (-1,1):
            knee=(side*.129+phase*.12,.421-.05*phase);ank=(side*(.16+.145*phase)-phase*.046,.095)
            limb((.088*side,.798),knee,.104,.002+side*.008);limb(knee,ank,.081,side*.009);limb(ank,(ank[0]+.104,.065),.049,.012)
            for j in range(4):
                t=(j+1)/5;ux=knee[0]*(1-t)+ank[0]*t;uz=knee[1]*(1-t)+ank[1]*t
                groove((ux-.038,uz+.028),(ux+.036,uz-.01),.008,.009)
            groove((.088*side,.79),(knee[0]+side*.048,.5),.008,.011)
            for j in range(3):limb((knee[0]-.049,.44+j*.045),(knee[0]+.048,.39+j*.047),.01,.046,.012)
        spot(0,.814,.206,.196,0,.068);spot(0,1.024,.19,.269,.015,.075);spot(.014,1.183,.248,.176,.022,.066)
        for j in range(6):
            u=-.151+j*.055;limb((u*.68,.702),(u+.031*sin(phase+j),.914),.019,.064,.013)
        limb((-.135,1.257),(.142,.833),.023,.087,.022);limb((-.185,.932),(.169,.891),.026,.09,.015)
        for q in range(4):limb((-.127+.062*q,1.22),(-.071+.055*q,1.064),.012,.083,.012)
        spot(.027,1.337,.072,.091,.022,.054);spot(.035,1.464,.108,.148,.025,.07);spot(.112,1.451,.054,.085,.042,.049)
        spot(.134,1.462,.048,.025,.081,.023);spot(.096,1.495,.059,.015,.087,.017);spot(.112,1.402,.042,.011,.082,.012)
        spot(-.011,1.439,.021,.029,.094,.017);spot(.009,1.552,.119,.074,.063,.051,.09)
        spot(.085,1.474,.041,.038,.074,.033);spot(.097,1.451,.03,.021,.077,.024)
        spot(.131,1.465,.016,.045,.085,.031,-.22);spot(.121,1.44,.017,.014,.094,.022)
        spot(.118,1.413,.034,.008,.093,.017);spot(.105,1.378,.033,.028,.075,.017)
        spot(.011,1.453,.018,.028,.093,.018)
        groove((.066,1.476),(.119,1.482),.005,.017);groove((.105,1.46),(.092,1.44),.004,.009)
        groove((.105,1.434),(.144,1.43),.004,.013);groove((.082,1.401),(.136,1.405),.004,.015)
        groove((.074,1.365),(.129,1.375),.006,.009);groove((.001,1.45),(.009,1.46),.005,.009)
        for j in range(7):
            t=-.094+j*.027;groove((t,1.559),(t+.023,1.601),.004,.007)
        for j in range(4):
            t=.965+j*.044;groove((-.14,t+.033),(.044,t-.059),.007,.008)
            spot(.01,1+j*.061,.011,.011,.098,.012)
        for sg0 in [-1,1]:
            groove((sg0*.118,1.278),(.001,1.163),.006,.012)
            groove((sg0*.148,1.155),(sg0*.043,1.149),.007,.011)
            groove((sg0*.145,1.138),(sg0*.054,1.137),.005,.01)
        groove((-.16,.903),(.152,.87),.005,.009)
        if idx in (2,6,7,8,9):limb((-.068,1.527),(.187,1.547),.021,.109,.021)
        if idx in (0,1,4):spot(-.08,1.518,.062,.066,.052,.038)
        for side in (-1,1):
            shoulder=(.169*side,1.219)
            a=phase*1.94+.19 if side>0 else -2.11-.74*phase
            elbow=(shoulder[0]+.251*cos(a),shoulder[1]+.248*sin(a));hand=(elbow[0]+.208*cos(a+.51),elbow[1]+.225*sin(a+.51))
            limb(shoulder,elbow,.078,.05,.065);limb(elbow,hand,.062,.068,.058);spot(*hand,.047,.053,.093,.044)
            for j in range(3):
                u=elbow[0]-.033+j*.035;limb((u-.023,elbow[1]-.041),(u+.006,elbow[1]+.029),.011,.113,.011)
    for j in range(25):
        x=rng.random()*width;stamp(x,rng.uniform(.02,.52),rng.uniform(.18,1.29),rng.uniform(.16,.46),.024,.002,rng.uniform(-.2,.2))
    for j in range(7):
        x=rng.random()*width;z=rng.uniform(1.09,1.79);stamp(x,z,rng.uniform(.21,.79),.052,.014,.004,.07)
    if idx in [1,2,3,4,5,6,8]:
        x=width*rng.uniform(.31,.75);line((x+.21,.156),(x-.09,1.913),.016,.036,.014)
        for j in range(45):
            v=j/45;stamp(x-.079-.99*v,1.754+.049*sin(v*8+idx)-v*.096,.049,.173-.04*v,.029+.013*sin(v*14),.022)
    if idx==8:
        for k in range(13):
            line((.05,.047+k*.029),(width-.12,.092+k*.029),.016,.018,.022)
    back=round(count*.43);front=count-back
    for n in range(back):
        x=.28+(width-.56)*(n+.22)/(back-.57);person(x,rng.uniform(.33,.581),rng.uniform(.71,.849),.021,rng.uniform(-.22,.21),rng.uniform(-.86,.71),rng.choice([-1,1]))
    for n in range(front):
        x=.335+(width-.67)*n/max(1,front-1)+rng.uniform(-.047,.047);k=n+idx*19;u=.88+.086*sin(k*1.91)
        if idx in (0,7,8) and n%3==1:u*=.79
        person(x,.066+.044*cos(k*3.7),u,.086+.017*cos(7*k),.171*sin(k*1.99),.772*sin(k*2.63),1 if idx not in (1,7,9) else -1)
    for j in range(int(width*12)):
        x=rng.uniform(.01,width);stamp(x,.045,.111,.036,.041,.064,rng.uniform(-.39,.39))
    for k in range(2):
        H[1:-1,1:-1]=.46*H[1:-1,1:-1]+.135*(H[2:,1:-1]+H[:-2,1:-1]+H[1:-1,2:]+H[1:-1,:-2])
    for (x,z),(u,v),rad,d,base in cuts:
        ii=max(0,int((min(x,u)-2.5*rad)*den)-1);jj=min(w+1,int((max(x,u)+2.5*rad)*den)+2)
        kk=max(0,int((min(z,v)-2.5*rad)*den)-1);ll=min(h+1,int((max(z,v)+2.5*rad)*den)+2)
        if ii>=jj or kk>=ll:continue
        X=px[:,ii:jj]-x;Z=pz[kk:ll]-z;a=u-x;b1=v-z
        q=np.clip((X*a+Z*b1)/max(.000001,a*a+b1*b1),0,1);delta=(X-a*q)**2+(Z-b1*q)**2
        reg=H[kk:ll,ii:jj];reg-=d*np.exp(-delta/(rad*rad))*np.clip((reg-base)*28,0,1)*np.clip((.153+base-reg)*38,0,1)
    edge=np.minimum(np.minimum(px,width-px),np.minimum(pz,2-pz));H*=np.clip((edge-.044)*22,0,1)
    H+=.007+.014*np.exp(-((edge-.027)/.013)**2)+np.random.default_rng(400+idx).normal(0,.00038,size=H.shape)
    xyz=np.empty((h+1,w+1,3),dtype=np.float32);xyz[:,:,0]=px-width/2;xyz[:,:,1]=-H;xyz[:,:,2]=pz
    I=np.arange(h*(w+1),dtype=np.int32).reshape(h,w+1)[:,:w].ravel();quad=np.array([I,I+1,I+w+2,I+w+1]).T.copy().ravel()
    g=D.meshes.new(title);g.vertices.add(xyz.size//3);g.vertices.foreach_set('co',xyz.ravel());g.loops.add(quad.size);g.loops.foreach_set('vertex_index',quad);g.polygons.add(len(I));g.polygons.foreach_set('loop_start',np.arange(0,quad.size,4,dtype=np.int32));g.polygons.foreach_set('use_smooth',np.ones(len(I),dtype=bool));g.update(calc_edges=True);g.materials.append(stone)
    ob=put(g,pos,rot);ob['interpretation']='Procedural carved study, not an archival scan';ob['figure_count']=count
    box(0,.049,1,width+.035,.112,2.026);ease(put(mesh('Marble liner '+str(idx),stone,False),pos,rot),.009)
# Carved lengths in metres: 4*4.08 + 3*4.44 + 6.4 + 2*2.32 = 40.68.
names=['Humen','Jintian','Wuchang','May Fourth','May Thirtieth','Nanchang','Resistance','Support','River crossing','Welcome']
for i,(sg,y) in enumerate([(1,2.132),(1,-2.132),(-1,-2.132),(-1,2.132)]):
    k=[0,1,5,6][i];tablet(k,names[k],(8.68*sg,-465+y,4.515),sg*pi/2,4.08,[18,16,17,18][i])
for i in range(3):tablet(i+2,names[i+2],((i-1)*4.547,-471.57,4.515),0,4.44,[18,19,18][i])
for k,x,width,num in [(7,4.478,2.32,10),(8,0,6.4,28),(9,-4.478,2.32,11)]:tablet(k,names[k],(x,-458.43,4.515),pi,width,num)

# Rebuild the exposed block bracket tier with stepped arms, tenons, interlocked blocks and gold leaf on the end faces.
col=group('35 | Eaves - dougong and polychrome')
for o in D.collections['02B | Brackets and gallery'].objects:
    if o.data.materials[0].name not in ['Malachite','Azurite','Rosewood']:continue
    bm=bmesh.new();bm.from_mesh(o.data);discard=[]
    for v in bm.verts:
        if v.tag:continue
        island=[v];v.tag=True
        for q in island:
            for e in q.link_edges:
                n=e.other_vert(q)
                if not n.tag:n.tag=True;island.append(n)
        if len(island)!=8:continue
        pts=np.array([a.co[:] for a in island]);width,depth,height=pts.max(axis=0)-pts.min(axis=0);x,y,z=pts.mean(axis=0)
        if abs(height-.29)<.001 and abs(depth-1.52)<.001 and abs(y)>9.65 and width<.48:discard+=island
    bmesh.ops.delete(bm,geom=discard,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()

def arm(L,z,y,d):
    profile=[(-L,.095),(-L,-.007),(-L+.054,-.058),(-L+.119,-.061),(-L+.151,-.098),(-.129,-.098),(-.09,-.137),(.09,-.137),(.129,-.098),(L-.151,-.098),(L-.119,-.061),(L-.054,-.058),(L,-.007),(L,.095)]
    rings([[(x,y+t*d*.5,z+h) for x,h in profile] for t in [1,-1]])

def seat(x,y,z,w,d):
    rings([[(x+a*w*r,y+b*d*r,z+h) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for h,r in [(0,.316),(.06,.48),(.092,.5),(.148,.5)]])
modules=[]
for k in range(3):
    z=.356*k;y=-.245*k;L=.325+k*.157;arm(L,z,y,.264)
    for a in [-1,1]:seat(a*(L-.114),y,z+.095,.195,.263)
    seat(0,y-.13,z+.092,.208,.258)
    box(0,y+.345,z-.016,.137,1.145,.139)
    modules.append(mesh('Bracket | tier %s'%k,['Azurite','Malachite','Azurite'][k],False))
    for a in [-1,1]:
        x=a*(L-.115);box(x,y-.136,z+.195,.161,.015,.084)
        box(x,y-.138,z+.067,.178,.016,.011)
    box(0,y-.221,z-.002,.106,.012,.106)
modules.append(mesh('Bracket | painted bearing faces','Painted turquoise',False))
for k in range(3):
    z=.356*k;y=-k*.245;L=.325+k*.157
    for a in [-1,1]:
        x=a*(L-.115)
        for j in range(4):
            q=j*pi/2;tube([(x+.032*cos(q)+.022*cos(t),y-.149,z+.193+.022*sin(q)+.012*sin(t)) for t in np.linspace(0,tau,10)],.0045,5)
        tube([(a*t,y-.14,z+.025+.023*sin(3.4*pi*t/L)) for t in np.linspace(.118,L-.036,18)],.006,5)
    for r in [.049,.027]:tube([(r*cos(q),y-.238,z+r*sin(q)) for q in np.linspace(0,tau,13)],.006,6)
modules.append(mesh('Bracket | leaf and gilded bosses','Mineral gold'))
for k in range(2):
    z=.356*k;y=-k*.245
    for a in [-1,1]:
        tube([(a*.12,-.058+y,z+.106),(a*.174,y-.228,z+.188),(a*.258,y-.27,z+.226)],.05,8)
modules.append(mesh('Bracket | diagonal ties','Rosewood'))
for z,y,n in [(20.58,12.15,27),(24.88,10.46,25)]:
    for sign in [-1,1]:
        for j in range(-n,n+1):
            for g in modules:put(g,(j*1.183,sign*y,z+.37*(abs(j)/n)**12),0 if sign<0 else pi)
# Paint and satin use independent directional fibres, not a uniform varnish.
for name,rough,gloss,amount in [('Lacquer',.37,.24,.078),('Rosewood',.47,.31,.083),('Silk',.64,.49,.016),('Mineral gold',.41,.32,.13),('Gilt bronze',.36,.28,.19)]:
    t=M[name].node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Coat Weight'].default_value=amount;p.inputs['Coat Roughness'].default_value=gloss
    p.inputs['Specular IOR Level'].default_value=.33 if name!='Silk' else .19
    rough_node=p.inputs['Roughness'].links[0].from_node
    if rough_node.type=='MAP_RANGE':rough_node.inputs[3].default_value=rough-.109;rough_node.inputs[4].default_value=rough+.118
    if name=='Silk':
        p.inputs['Sheen Weight'].default_value=.158
        tr=node(t,'BsdfTranslucent',700,-730);t.links.new(p.inputs[0].links[0].from_socket,tr.inputs[0]);mix=node(t,'MixShader',1220,20);mix.inputs[0].default_value=.18;t.links.new(p.outputs[0],mix.inputs[1]);t.links.new(tr.outputs[0],mix.inputs[2]);output=next(k for k in t.nodes if k.type=='OUTPUT_MATERIAL');output.location=(1500,20);t.links.new(mix.outputs[0],output.inputs[0])
# Real cloth can sag between individual ribs. Keep the framing rings and the crest intact.
g=D.objects['02 | Double eaves | Silk'].data
for v in g.vertices:
    x,y,z=v.co;X=round(x/7)*7;z0=z-18.89
    if X==0 or abs(z0)>.797:continue
    a=atan2(y+12.24,x-X);ratio=1-.0125*(1-cos(32*a))*(1-(z0/.81)**2)+.0027*sin(82*z0+3*a)+.002*sin(7*a-17*z0)
    v.co.x=X+(x-X)*ratio;v.co.y=-12.24+(y+12.24)*ratio
for poly in g.polygons:
    if poly.center.z<20.1:poly.use_smooth=True
g.update()
# Keep the pedestrian group distant from bridge approaches, which the reference shows mostly clear.
vis=D.collections['31 | Visitors - independent street figures']
for o in list(vis.objects):
    x,y,z=o.location
    if -63<y<-40:D.objects.remove(o,do_unlink=True)
for name in ['Rosewood','Lacquer','Marble','Granite','Carved limestone','Fangshan | satin cut stone','Lime plaster | gate wall']:
    t=M[name].node_tree;p=t.nodes.get('Principled BSDF');ln=t.links.new
    asset='fine_grained_wood' if name in ['Rosewood','Lacquer'] else 'white_plaster_02' if name.startswith('Lime') else 'rock_01'
    vector=next(n for n in t.nodes if n.type=='TEX_IMAGE').inputs[0].links[0].from_socket
    def scan(channel,x,y):
        key=asset+'_'+channel+'.jpg';im=D.images.get(key) or D.images.load(str(root/'PBR-v10'/key));im.colorspace_settings.name='Non-Color';n=node(t,'TexImage',x,y);n.projection='BOX';n.projection_blend=.25;n.image=im;ln(vector,n.inputs[0]);return n.outputs[0]
    rm=node(t,'MixRGB',487,-901);rm.inputs[0].default_value=.26;ln(p.inputs['Roughness'].links[0].from_socket,rm.inputs[1]);ln(scan('Rough',-21,-912),rm.inputs[2]);ln(rm.outputs[0],p.inputs['Roughness'])
    if asset!='fine_grained_wood':
        bp=node(t,'Bump',590,-1230);bp.inputs['Strength'].default_value=.47;bp.inputs['Distance'].default_value=.0034 if name=='Granite' else .0022;ln(scan('Displacement',-21,-1329),bp.inputs['Height']);ln(p.inputs['Normal'].links[0].from_socket,bp.inputs['Normal']);ln(bp.outputs[0],p.inputs['Normal'])
cam=camera('Gallery | cross light',(-30.58,-16.38,15.61),(-19.3,-11.15,18.1),51)
cam=camera('Painted | roof brackets',(-11.49,-17.18,19.89),(-8.96,-11.6,20.99),56)
s.camera=D.objects['Chang An | afternoon'];s.camera.data.lens=39
s.render.filepath='//Stills/';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.39
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all();target=root/'Axis-Craft.blend';b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
panels=[o for o in D.collections['33 | Marble narratives'].objects if 'figure_count' in o]
assert len(panels)==10 and all(o.data.polygons[0].normal.y<0 for o in panels)
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len(D.collections['04D | Paving and monuments'].objects)==5 and not D.actions
print('REOPENED',len(panels),len(D.images),len(s.objects),sum(len(g.polygons) for g in D.meshes if g.users),flush=True)

