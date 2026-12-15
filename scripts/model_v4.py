import bpy as b,random,os,sys
from math import *
from mathutils import Vector as V
from collections import defaultdict
os.chdir(os.path.dirname(__file__))
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene; D=b.data; R=s.render; random.seed(40); rand=random.uniform
def mat(name,h,r=.55,metal=0,e=0,grain=0):
 m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF'); c=tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,);m.diffuse_color=c
 for key,value in [('Base Color',c),('Roughness',r),('Metallic',metal),('Emission Color',c),('Emission Strength',e)]:p.inputs[key].default_value=value
 if grain:
  n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=grain;n.inputs['Detail'].default_value=5;t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],n.inputs[0]);a=t.nodes.new('ShaderNodeValToRGB');a.color_ramp.elements[0].color=tuple(i*.52 for i in c[:3])+(1,);a.color_ramp.elements[1].color=c;t.links.new(n.outputs[0],a.inputs[0]);t.links.new(a.outputs[0],p.inputs[0]);q=t.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=.25;q.inputs['Distance'].default_value=.035;t.links.new(n.outputs[0],q.inputs['Height']);t.links.new(q.outputs[0],p.inputs['Normal'])
 return m
red=mat('Cinnabar','af3225',.69,grain=1.4);lac=mat('Lacquer','931a10',.27,grain=5);wood=mat('Rosewood','541f16',.31,grain=9);brass=mat('Gilt bronze','ffc05a',.29,.68);tile=mat('Imperial yellow','d98315',.26,.16,grain=4);ridge=mat('Glazed roll','f2a728',.23,.19);blue=mat('Azurite','103e62');jade=mat('Malachite','138479');white=mat('Marble','ece3d2',.44,grain=6);stone=mat('Granite','afa89e',grain=3);black=mat('Mortar','262225');floor=mat('Polished brick','524648',.24,grain=3);silk=mat('Silk','ee1705',.46,0,.25);light=mat('Amber glass','ffac4b',.3,0,6);paper=mat('Porcelain','fff2d1',.25);grass=mat('Lawn','577237',grain=2);leaves=[mat('Canopy',h,grain=2) for h in ['375328','697332','254736','405624']];water=mat('Jinshui','315958',.14,.27,grain=2);pave=[mat('Paving',h,grain=3) for h in ('bfb7ae','c9c1b6','b7b0ab','c3bcb6')]
batch=defaultdict(lambda:([],[]))
def mesh(m,v,f):
 a,h=batch[m];i=len(a);a.extend(v);h.extend(tuple(i+j for j in face) for face in f)
def flush(name):
 col=D.collections.new(name);s.collection.children.link(col)
 for m,(v,f) in batch.items():
  g=D.meshes.new(m.name);g.from_pydata(v,[],f);g.update();o=D.objects.new(name+' | '+m.name,g);col.objects.link(o);g.materials.append(m)
 batch.clear()
def box(m,x,y,z,w,d,h):
 mesh(m,[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def rod(m,a,b,r,n=10,r2=None):
 a=V(a);b=V(b);v=(b-a).normalized();u=v.orthogonal().normalized();w=v.cross(u);q=[u*cos(t*tau/n)+w*sin(t*tau/n) for t in range(n)];mesh(m,[p+f*i for p,f in [(a,r),(b,r if r2 is None else r2)] for i in q],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def cyl(m,x,y,z,r,h,n=16,rt=None):rod(m,(x,y,z),(x,y,z+h),r,n,rt)
def bulb(m,x,y,z,r,h,n=12):
 for j in range(6):
  a=j*pi/6;c=a+pi/6;cyl(m,x,y,z-h*cos(a),max(.001,r*sin(a)),h*(cos(a)-cos(c)),n,max(.001,r*sin(c)))
def panel(file,x,y,z,w,h):
 m=mat(file,'ffffff');t=m.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=D.images.load(os.path.abspath(file+'.png'));t.links.new(n.outputs[0],t.nodes.get('Principled BSDF').inputs[0]);g=D.meshes.new(file);g.from_pydata([(x+i*w/2,y,z+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)]);g.materials.append(m);u=g.uv_layers.new();
 for l,p in zip(u.data,[(0,0),(1,0),(1,1),(0,1)]):l.uv=p
 s.collection.objects.link(D.objects.new(file,g))
def flag(x,y,z,k):
 cyl(brass,x,y,z,.045*k,4*k);bulb(brass,x,y,z+4*k,.08*k,.08*k)
 def pt(i,j):return (x+i*k*.12,y+.18*k*sin(i*.46+j*.3)*i/18,z+k*(3.95-j*.19-.012*i+.07*sin(i*.4)))
 for i in range(20):
  for j in range(8):mesh(silk,[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],[(0,1,2,3)])
def turn(m,x,y,z,profile,n=32,folds=0):
 v=[];f=[]
 for j,(h,r) in enumerate(profile):
  for i in range(n):
   a=tau*i/n;u=r*(1+folds*cos(32*a));v.append((x+u*cos(a),y+u*sin(a),z+h))
   if j:
    p=(j-1)*n+i;q=(j-1)*n+(i+1)%n;f.append((p,q,q+n,p+n))
 f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]);mesh(m,v,f)
def line(m,pts,r,n=6):
 for a,c in zip(pts,pts[1:]):rod(m,a,c,r,n)
def prism(m,outline,start,end,axis=1):
 v=[];n=len(outline)
 for d in (start,end):
  for a,z in outline:v.append((a,d,z) if axis==1 else (d,a,z))
 f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)]
 mesh(m,v,f if axis==1 else [p[::-1] for p in f])
def rail(x,y,z,dx,dy,count,rise=0):
 for i in range(count+1):
  a=x+dx*i;c=y+dy*i;h=z+rise*sin(pi*i/count)**2
  box(white,a,c,h+.55,.245,.245,1.1)
  for t,w,d in [(.08,.4,.16),(.21,.32,.1),(.99,.29,.05),(1.09,.33,.085)]:box(white,a,c,h+t,w,w,d)
  turn(white,a,c,h,[(1.11,.13),(1.16,.096),(1.24,.157),(1.34,.15),(1.43,.065),(1.46,.02)],16)
  if i==count:continue
  H=z+rise*sin(pi*(i+1)/count)**2
  for t,r in [(.15,.114),(.77,.052),(.93,.085)]:rod(white,(a,c,h+t),(a+dx,c+dy,H+t),r,12)
  for j in range(1,6):
   u=j/6;turn(white,a+dx*u,c+dy*u,h+(H-h)*u,[(.21,.093),(.32,.087),(.37,.051),(.6,.05),(.64,.081),(.77,.075)],8)
thread=mat('Silk embroidery','dc7a27',.56);bronze=mat('Patinated bronze','855628',.36,.79,grain=14);ink=mat('Black lacquer','211b19',.34,grain=5);mint=mat('Painted turquoise','54a691',.54,grain=21);ochre=mat('Mineral gold','e3ac4c',.42,.45,grain=19)
def tassel(x,y,z,r,h,num):
 turn(brass,x,y,z,[(-h*.22,r*.77),(-h*.17,r),(-h*.13,r*.74),(-h*.09,r*.4),(0,r*.36)],18)
 for j in range(num):
  a=tau*j/num;d=rand(.74,1.2)*r;rod(silk if j%6 else thread,(x+r*.65*cos(a),y+r*.65*sin(a),z-.2*h),(x+d*cos(a)+.034*h,y+d*sin(a),z-h*rand(.935,1.03)),r*.105,6)
for m in [wood,lac,white,stone,brass,red,tile,floor,silk,water]:
 t=m.node_tree;p=t.nodes.get('Principled BSDF');noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=27 if m!=water else 1.9;noise.inputs['Detail'].default_value=5
 tex=t.nodes.new('ShaderNodeTexCoord');scale=t.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1,1,.11) if m in (wood,lac) else ((1,5,1) if m==water else (1,1,1));t.links.new(tex.outputs['Object'],scale.inputs[0]);t.links.new(scale.outputs[0],noise.inputs[0]);bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.037 if m==water else .0028
 if p.inputs['Normal'].links:
  base=p.inputs['Normal'].links[0].from_socket;base.node.inputs['Distance'].default_value=.004;t.links.new(base,bump.inputs['Normal'])
 t.links.new(noise.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal']);mr=t.nodes.new('ShaderNodeMapRange');r=p.inputs['Roughness'].default_value;mr.inputs[3].default_value=max(.05,r-.12);mr.inputs[4].default_value=min(.98,r+.26);t.links.new(noise.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],p.inputs['Roughness'])
silk.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.04
light.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=2.35
# Five vaulted openings
last=-64
for x in [-29,-14,0,14,29]:
 r=3.15 if not x else 2.42;h=4.2 if not x else 3.4
 for m,z,d,H in [(red,6.5,37,13),(stone,.62,37.4,1.24),(white,1.28,37.5,.13)]:box(m,(last+x-r)/2,0,z,x-r-last,d,H)
 arc=[(x-r*cos(pi*j/80),h+r*sin(pi*j/80)) for j in range(81)]
 prism(red,arc+[(x+r,13),(x-r,13)],-18.5,18.5)
 for side in (-1,1):
  y=side*18.51
  for j in range(31):
   a=j*pi/31+.001;c=(j+1)*pi/31-.001
   prism(stone,[(x-d*cos(t),h+d*sin(t)) for d,t in [(r,a),(r,c),(r+.255,c),(r+.255,a)]],y-.05,y+.05)
  for sign in [-1,1]:box(stone,x+sign*(r+.125),y,h/2,.25,.11,h)
 for j in range(18):
  X=x+r*((j+.5)/9-1);H=h+sqrt(r*r-(X-x)**2);box(lac,X,6,H/2,2*r/18-.006,.28,H)
  if j%2:
   for k in range(9):rod(bronze,(X,5.85,.42+k*.46),(X,5.76,.42+k*.46),.073,14,.033)
 last=x+r
box(red,47.71,0,6.5,32.58,37,13);box(stone,47.71,0,.62,32.58,37.4,1.24);box(white,47.71,0,1.28,32.58,37.5,.13)
for z,w,h,m in [(13,129,.28,white),(13.3,128,.36,stone),(13.61,128.7,.26,white)]:box(m,0,0,z,w,38,h)
rail(-64,-18.75,13.74,2,0,64)
rail(-64,18.75,13.74,2,0,64)
for side in [-1,1]:rail(side*64,-18.75,13.74,0,1.875,20)
for j in range(-32,32):
 for k in range(-9,9):box(random.choice(pave),j*2+1,k*2+1,13.756,1.989,1.989,.032)
for i in (-1,1):
 box(red,i*183,0,4,238,15,8);box(tile,i*183,0,8.2,238,16,.55);box(white,32*i,-18.75,9.5,33.7,.48,4.08);panel(str(int(i>0)),32*i,-19.01,9.5,33.2,3.64)
 for j in range(4):flag(i*(41+j*6),-17,13.74,1.52)
box(brass,0,-18.92,10.61,5.47,.67,6.65);panel('panel',0,-19.27,10.61,5.02,6.24)
flush('01 | Gate')
def roof(W,Y,Z,H,L):
 # The upper hip stops at the feet of a vertical gable. Both roof planes share its edge.
 top=Z>25
 stop=.5 if top else 1
 def level(v,u):return Z+H*(.38*v+.62*v*v)+1.55*abs(u)**9*max(0,1-v/stop)**2
 for side in (-1,1):
  if top:
   base=level(stop,0);X=side*L
   outline=[(Y*(1-j/10),level(j/10,0)) for j in range(5,11)]+[(-Y*(1-j/10),level(j/10,0)) for j in range(9,4,-1)]
   prism(wood,outline[::-1],min(X,X-side*.28),max(X,X-side*.28),0)
   for j in range(-21,22):
    y=j*.25;h=level(1-abs(y)/Y,0)-base
    box(lac,X+side*.028,y,base+h/2,.09,.211,h)
   for dz,m in [(0,blue),(.14,ochre),(.26,jade)]:box(m,X+side*.095,0,base+dz,.32,11.55,.13)
   for sign in (-1,1):
    for dz,m,r in [(.14,wood,.17),(.32,ochre,.055),(.46,jade,.086)]:
     line(m,[(X+side*.144,sign*Y*(1-j/10),level(j/10,0)-dz) for j in range(5,11)],r,12)
   for radius in (.64,.82,1.03):line(ochre,[(X+side*.14,radius*cos(j*pi/24),base+1.64+radius*sin(j*pi/24)) for j in range(49)],.032,8)
  for end in (False,True):
   A=Y if end else W;B=0 if end else L;N=round(A*8)
   def P(i,j):
    u=i*2/N-1;v=j/10*(stop if end else 1);x=W+(L-W)*min(v/stop,1);y=Y*(1-v)
    return (side*x,y*u,level(v,u)) if end else (x*u,side*y,level(v,u))
   for i in range(N+1):
    for j in range(10):
     a=P(i,j);c=P(i,j+1);rod(ridge if i in (0,N) else tile,a,c,.215 if i in (0,N) else .075,7)
     if i<N:mesh(tile,[a,P(i+1,j),P(i+1,j+1),c],[(0,1,2,3)])
    if i<N:
     a=P(i,0);c=P(i+1,0);rod(ridge,a,c,.134);rod(wood,V(a)-V((0,0,.25)),V(c)-V((0,0,.25)),.16)
   for i in range(1,N):
    a=V(P(i,0));u=V((side,0,0) if end else (0,side,0));c=a+u*.13
    rod(ridge,a-u*.18,c,.117,16);rod(tile,c,c+u*.022,.091,16);rod(ridge,c+u*.022,c+u*.042,.052,12)
    rod(wood,a-V((0,0,.42)),V(P(i,1))-V((0,0,.64)),.088,10)
    for j in range(1,10):
     q=V(P(i,j));v=(V(P(i,j+1))-q).normalized();rod(ridge,q-v*.015,q+v*.015,.082,8)
   if not end:
    for edge in [0,N]:
     for j in range(1,10):
      x,y,z=P(edge,j*.35);d=1 if edge else -1
      for shift in (-.085,.085):cyl(ridge,x+shift,y,z+.14,.054,.23,10)
      bulb(ridge,x,y,z+.41,.19,.149,14);rod(ridge,(x,y,z+.38),(x+.17*d,y+.07*side,z+.62),.106,12,.074);bulb(ridge,x+.185*d,y+.07*side,z+.64,.12,.115,14);rod(ridge,(x-.11*d,y,z+.41),(x-.24*d,y,z+.62),.061,10,.022)
 rod(ridge,(-L-1,0,Z+H),(L+1,0,Z+H),.4,12)
 for i in [-1,1]:
  if top:
   crest=[(-.78,-.11),(-.85,.45),(-.46,.86),(-.55,1.24),(-1.11,1.66),(-1.26,2.07),(-.48,1.96),(.28,1.52),(.61,.82),(.75,-.18)]
   prism(tile,[(i*(L+x),Z+H+h) for x,h in crest],-.31,.31)
   for side in (-1,1):
    line(ridge,[(i*(L+x),side*.33,Z+H+h) for x,h in crest],.079,12)
    for a in range(4):line(ridge,[(i*(L-.48+.09*a+.81*t),side*.34,Z+H+.34+.22*a+.38*sin(pi*t)) for t in [k/12 for k in range(13)]],.041,8)
    bulb(ridge,i*(L-.37),side*.37,Z+H+.61,.125,.12,16)
roof(37,14.5,22,4.35,24);roof(34,11.5,26.2,6.7,28.25)
flush('02A | Tile courses and roof crests')
box(blue,0,0,24,61,19,4.6)
def brackets(w,d,z):
 for face in range(4):
  side=(-1,1)[face%2];swap=face>=2;A,B=(d,w) if swap else (w,d)
  def place(m,x,y,h,l,b,t):
   if swap:box(m,side*(B+y),x,z+h,b,l,t)
   else:box(m,x,side*(B+y),z+h,l,b,t)
  for h,m,H in [(-.87,wood,1.68),(-1.44,brass,.045),(-1.12,jade,.25),(-.9,ochre,.046),(-.54,blue,.64),(-.18,mint,.1)]:place(m,0,-.32 if m==wood else .015,h,2*A,.65 if m==wood else .13,H)
  count=round(A/1.2)
  for j in range(-count,count+1):
   u=j*A/count
   for k in range(3):
    place([blue,jade,blue][k],u,.165+k*.25,-1.26+k*.37,.48+.44*k,.45,.17)
    for a in [-1,1]:
     place(mint,u+a*(.19+.21*k),.23+k*.25,-1.1+.37*k,.198,.52,.18)
     place(ochre,u+a*(.19+.21*k),.5+k*.25,-1.1+.37*k,.116,.029,.11)
    place(wood,u,.44+k*.24,-1.21+.37*k,.18,.84,.19)
   place(ochre,u,.88,-1.22,.148,.07,.147)
brackets(31.4,10.65,21.51);brackets(30.6,9.54,25.92)
for face in range(4):
 side=(-1,1)[face%2];swap=face>=2;span,depth=(9.5,30.5) if swap else (30.5,9.5)
 def fascia(m,x,d,z,w,t,h):
  if swap:box(m,side*(depth+d),x,z,t,w,h)
  else:box(m,x,side*(depth+d),z,w,t,h)
 for j in range(round(2*span)):
  X=j+.5-span
  fascia(ink,X,.043,23.42,.98,.08,1.91)
  for u in range(7):fascia(jade if u%3 else wood,X+(u-3)*.149,.108,23.42,.043,.11,1.88)
  for v in range(8):fascia(wood,X,.123,22.61+.23*v,1,.084,.046)
  for z in [22.45,24.36]:
   fascia(lac,X,.122,z,1,.183,.142);fascia(ochre,X,.226,z,1,.027,.021)
  for u in [-.31,0,.31]:fascia(bronze,X+u,.172,23.46,.093,.04,.093)
for side in (-1,1):
 for j in range(10):
  x=(j-4.5)*6.59;cyl(lac,x,side*9.78,22.08,.32,2.54,40)
  for h in (22.84,23.86,24.08):cyl(ochre,x,side*9.78,h,.34,.065,36)
 for j in range(-10,11):
  box(lac,side*31.55,j*.85,17.2,.2,.8,6.78)
  for h in (15.2,18.78,19.43):box(bronze,side*31.68,j*.85,h,.096,.83,.07)
  for u in (-.32,.32):box(wood,side*31.69,j*.85+u,17.01,.12,.068,3.55)
 for y in [-6.42,-2.14,2.14,6.42]:
  cyl(lac,side*31.8,y,13.78,.41,7.04,48);turn(white,side*31.8,y,13.78,[(0,.63),(.1,.63),(.17,.51),(.25,.58),(.38,.43)])
for z,w,y in [(21.3,66,11.6),(25.6,61,9.8)]:
 for i in (-1,1):
  for j in range(-int(w),int(w)+1):
   for k,m in enumerate([blue,jade,wood]):box(m,j*.5,i*(y+k*.32),z-.73+.32*k,.26+.09*k,1.52,.29)
  for h,m in [(0,jade),(.17,brass),(.36,blue)]:box(m,0,i*y,z+h,w+2,.55,.16)
for i in (-1,1):
 for j in range(10):
  x=(j-4.5)*31.8/4.5
  cyl(lac,x,i*10.7,13.74,.43,7,64);turn(white,x,i*10.7,13.77,[(0,.66),(.1,.66),(.16,.54),(.22,.6),(.31,.57),(.39,.46)],48)
  for z in (14.2,19.4,19.7):cyl(brass,x,i*10.7,z,.45,.09)
flush('02B | Brackets and gallery')
for x in range(-28,29,7):
 if x==0:continue
 y=-12.24;z=18.89
 prof=[(.81*sin(a),1.03*cos(a)**.78) for a in [-1.32+2.64*j/48 for j in range(49)]]
 turn(silk,x,y,z,prof,192,.008)
 for j in range(32):
  a=tau*j/32;line(thread,[(x+r*1.007*cos(a),y+r*1.007*sin(a),z+h) for h,r in prof],.006,5)
 for side in [-1,1]:
  for u,r,h,m in [(.753,.421,.04,thread),(.793,.38,.08,brass),(.859,.325,.049,bronze),(.911,.265,.048,brass)]:cyl(m,x,y,z+side*u-h/2,r,h,48)
 tassel(x,y,z-.92,.144,.89,58);cyl(bronze,x,y,z+.91,.035,1.06)
rod(brass,(0,-12,24.55),(0,-12.3,24.55),1.53,48);rod(silk,(0,-12.3,24.55),(0,-12.34,24.55),1.33,48)
for j in range(64):
 a=tau*j/64;rod(ochre,(1.2*cos(a),-12.38,24.55+1.2*sin(a)),(1.43*cos(a+.063),-12.38,24.55+1.43*sin(a+.063)),.055,8,.018)
for z,w,h in [(23.98,1.94,.19),(24.17,1.45,.18),(24.32,1.6,.086),(24.42,1.02,.136),(24.53,1.17,.08)]:box(brass,0,-12.396,z,w,.078,h)
for x in range(-2,3):
 r=.26 if not x else .127
 prism(brass,[(x*.382+r*(.43 if j%2 else 1)*cos(pi/2+j*pi/5),25.35-abs(x)*.182+r*(.43 if j%2 else 1)*sin(pi/2+j*pi/5)) for j in range(10)],-12.47,-12.37)
flush('02 | Double eaves')
def lamp(x,y,k,n):
 z=18.78 if k>1 else 19.1
 cyl(brass,x,y,z,.036,2.5);cyl(light,x,y,z-.46*k,.53*k,.92*k,n)
 for h,r in [(-.6,.39),(-.5,.59),(-.37,.56),(.37,.56),(.48,.65),(.56,.53),(.65,.35)]:cyl(brass,x,y,z+h*k,r*k,.062*k,n)
 for j in range(n):
  a=j*tau/n;X=x+.535*k*cos(a);Y=y+.535*k*sin(a);cyl(wood,X,Y,z-.5*k,.038*k,k);tassel(X,Y,z-.48*k,.043*k,.56*k,22)
  u=a+pi/n;w=.53*sin(pi/n);d=.53*cos(pi/n)+.006
  def pt(t,h):return (x+k*(d*cos(u)-t*sin(u)),y+k*(d*sin(u)+t*cos(u)),z+k*h)
  for v in [-1,1]:
   rod(wood,pt(v*w*.8,-.4),pt(v*w*.8,.4),.009*k)
   rod(wood,pt(-w,v*.335),pt(w,v*.335),.011*k)
   for sign in [-1,1]:
    line(bronze,[pt(v*(w*.8-t),sign*(.335-h)) for t,h in [(0,.139),(.063,.139),(.063,.059),(.135,.059),(.135,0)]],.009*k)
  for r in [.126,.147]:line(bronze,[pt(r*cos(tau*i/36),r*sin(tau*i/36)) for i in range(37)],.006*k)
  for t in range(8):
   q=t*pi/4;line(wood,[pt(r*cos(q+da),r*sin(q+da)) for r,da in [(.022,0),(.071,.32),(.122,0),(.071,-.32),(.022,0)]],.005*k)
  rod(bronze,(X,Y,z+.51*k),(x,y,z+1.03*k),.012*k)
 flush('03L | Lantern %d %d'%(x,y))
 l=D.lights.new('Warm practical','POINT');l.energy=230*k*k;l.color=(1,.55,.24);l.shadow_soft_size=.73*k;o=D.objects.new('Lantern',l);s.collection.objects.link(o);o.location=(x,y,z-.74*k)
box(blue,0,0,21.33,65,20,.3)
flush('03A | Ceiling backing')
for w,z,m in [(2,21.09,wood),(1.91,21.04,jade),(1.81,20.99,ochre),(1.76,20.96,blue)]:box(m,0,0,z,w,w,.12)
for r,z,m in [(.83,20.88,ochre),(.798,20.865,jade),(.737,20.845,blue),(.38,20.82,ochre),(.341,20.805,red),(.16,20.765,brass)]:cyl(m,0,0,z,r,.065,48)
for i in range(16):
 a=tau*i/16
 for radius,extent,width,Z,m in [(.53,.184,.089,20.825,ochre),(.53,.135,.057,20.813,mint),(.237,.076,.04,20.778,brass)]:
  pts=[]
  for j in range(16):
   t=j*tau/16;r=radius+extent*cos(t);u=width*sin(t)*(.85-.25*cos(t));pts.append((r*cos(a)-u*sin(a),r*sin(a)+u*cos(a),Z))
  mesh(m,pts,[tuple(reversed(range(16)))])
 for j in range(4):cyl(ochre,.766*cos(a+j*pi/32),.766*sin(a+j*pi/32),20.833,.015,.04,8)
for i in (-1,1):
 for j in (-1,1):
  for h in [0,.09,.18]:line(ochre,[(i*(.41+h),j*.846,20.884),(i*(.846-h),j*.846,20.884),(i*(.846-h),j*(.41+h),20.884)],.011)
flush('03B | Coffers')
coffers=D.collections['03B | Coffers']
for o in list(coffers.objects):
 for a in range(-15,16):
  for c in range(-4,5):
   if a==0 and c==0:continue
   dup=o.copy();dup.location=(2*a,2*c,0);coffers.objects.link(dup)
for i in range(-32,32):
 for j in range(-9,9):box(floor,i+.5,j+.5,13.78,.994,.994,.08)
for i in [-1,1]:
 box(lac,i*31.5,0,17.45,.38,18,7.3)
 for j in range(-31,32):
  x=j;y=i*8.6;box(wood,x,y,14.65,.99,.2,1.7);box(lac,x,y,19.88,1,.28,2.3);box(lac,x-.48,y,17.1,.1,.18,6.5)
  if i>0:box(paper,x,y+.034,17.1,1,.01,3.4)
  for a in range(4):box(wood,x-.36+a*.24,y,17.1,.037,.07,3.4)
  for a in range(15):box(wood,x,y,15.46+a*.235,1,.09,.037)
  for sign in (-1,1):
   box(lac,x,y+sign*.116,14.69,.82,.065,1.24)
   for v in (-1,1):
    box(wood,x+v*.354,y+sign*.16,14.69,.048,.043,1.11)
    box(wood,x,y+sign*.16,14.69+v*.54,.749,.043,.052)
    for h in (15.31,18.86,19.52):box(ochre,x,y+sign*.17,h,.93,.032,.024)
   box(blue,x,y+sign*.155,19.19,.87,.077,.49)
   for u in range(-2,3):
    line(ochre,[(x+u*.155+.073*cos(a*pi/2),y+sign*.202,19.18+.158*sin(a*pi/2)) for a in range(5)],.009)
  if not j%2:
   for side in (-1,1):
    rod(bronze,(x+.305,y,15.28),(x+.305,y+side*.24,15.28),.085,24)
    line(brass,[(x+.305+.072*cos(a*tau/24),y+side*.265,15.21+.082*sin(a*tau/24)) for a in range(25)],.012)
 flush('03W | Lattice and floor %d'%i)
 for j in range(-4,5):
  x=7*j;y=i*4.7;cyl(lac,x,y,13.82,.45,7.2,36);cyl(white,x,y,13.82,.56,.26)
  for z in (14.1,19.65,20.34):cyl(brass,x,y,z,.48,.105,32)
  for k in range(4):box([jade,brass,blue,jade][k],x,y,20.13+k*.2,1+.41*k,1+.32*k,.19)
  turn(white,x,y,13.82,[(0,.62),(.064,.62),(.11,.57),(.19,.615),(.24,.58),(.29,.51),(.32,.46)],48)
  for h,m,r in [(19.42,blue,.46),(19.49,ochre,.47),(19.53,jade,.465),(19.59,brass,.47)]:cyl(m,x,y,h,r,.05,48)
  flush('03P | Column %d %d'%(x,i))
  if j:lamp(x,i*2.42,1,6)
  for a in [-1,1]:
   X=x+a*1.55;Y=i*6.4
   for u in [-.42,.42]:
    for v in [-.4,.4]:box(wood,X+u,Y+v,14.11,.092,.095,.58)
    box(wood,X+u,Y,14.62,.115,.96,.11);box(wood,X+u,Y-i*.39,14.47,.08,.08,.34)
   box(wood,X,Y,14.32,1,.99,.15);box(silk,X,Y,14.44,.84,.82,.11);box(wood,X,Y+i*.44,14.86,.98,.12,1.04);box(red,X,Y+i*.363,14.91,.78,.08,.71)
  box(wood,x,i*6.4,14.53,1.14,.8,.085)
  for a in [-.46,.46]:
   for v in [-.3,.3]:box(wood,x+a,i*6.4+v,14.17,.073,.073,.7)
   u=x+a*.6;v=i*6.4
   turn(paper,u,v,14.575,[(0,.079),(.009,.119),(.022,.13),(.025,.067),(.042,.052),(.065,.061),(.131,.08),(.175,.085),(.18,.088),(.187,.083),(.202,.056),(.206,.019),(.22,.014),(.226,.03)],48)
   for h,r in [(.016,.128),(.17,.086),(.19,.081)]:cyl(blue,u,v,14.575+h,r,.003,48)
  for side in (-1,1):
   box(wood,x,i*6.4+side*.349,14.435,1.01,.051,.076)
   box(bronze,x,i*6.4+side*.382,14.44,.91,.013,.009)
   box(wood,x+1.55*side,i*6.4-i*.436,14.22,.86,.056,.071)
   for shift in [-.39,.39]:box(wood,x+1.55*side+shift,i*6.4,14.03,.061,.81,.053)
  flush('03F | Tea setting %d %d'%(x,i))
lamp(0,0,1.68,8);box(red,0,0,13.84,62,3.7,.03)
for side in [-1,1]:
 for j in range(155):
  x=-30.8+j*.4
  for d in [0,.014]:line(thread,[(x+u,side*(1.69+d+v),13.858) for u,v in [(-.2,0),(-.09,0),(-.09,.042),(.075,.042),(.075,-.036),(-.02,-.036),(-.02,0),(.2,0)]],.0045,5)
 for a in range(-4,5):
  y=a*1.72;box(wood,side*31.23,y,17.35,.12,1.54,5.87)
  box(lac,side*31.14,y,17.35,.09,1.38,5.66)
  for v in (-1,1):
   box(ochre,side*31.08,y+.61*v,17.35,.018,.021,5.49)
   box(ochre,side*31.08,y,17.35+2.74*v,.018,1.24,.021)
   box(wood,side*31.03,y,17.35+1.62*v,.12,1.46,.084)
  for v in range(-4,5):box(wood,side*31.02,y+v*.15,17.35,.075,.041,3.18)
  for v in range(-9,10):box(wood,side*31.02,y,17.35+v*.161,.075,1.41,.042)
for i in [-1,1]:
 for v in [1.63,1.76]:box(brass,0,i*v,13.858,62,.036,.004)
flush('03 | Reception hall')
box(stone,0,-540,-.55,2200,963,1);box(stone,0,180,-.55,2200,430,1);box(water,0,-47,-1.1,900,25,.26)
for y in (-35,-59):
 box(stone,0,y,-1,800,.65,2)
 for a,c in [(-120,-56),(-50,-32),(-26,-18),(-12,-4.5),(4.5,12),(18,26),(32,50),(56,120)]:rail(a,y,0,(c-a)/round((c-a)/2),0,round((c-a)/2))
for x in (0,-15,15,-29,29,-53,53):
 w=9 if not x else 6
 def deck(j):return -61+j*.5,.062+.68*sin(pi*j/56)**2
 def under(j):return -61+j*.5,-1.6+1.77*sqrt(max(0,1-((j-28)/24)**2))
 prism(stone,[under(j) for j in range(57)]+[deck(j) for j in range(56,-1,-1)],x-w/2,x+w/2,0)
 for j in range(56):
  y,h=deck(j);Y,H=deck(j+1);prism(white,[(y,h-.105),(Y-.004,H-.105),(Y-.004,H+.01),(y,h+.01)],x-w/2-.085,x+w/2+.085,0)
 for i in [-1,1]:rail(x+i*w/2,-61,.071,0,2,14,.68)
for i in [-1,1]:
 for y in [-26,-67]:
  x=i*22
  for z,r,h in [(0,1.5,.4),(.4,1.2,.45),(.85,.93,.35),(1.2,.54,7.1),(8.3,.95,.3),(8.6,.74,.27)]:cyl(white,x,y,z,r,h,12)
  for j in range(82):bulb(white,x+.54*cos(j*.29),y+.54*sin(j*.29),1.3+j*.081,.122,.138,6)
  box(white,x,y,7.6,4,.34,.52);bulb(white,x,y,9.22,.53,.51)
 box(grass,i*96,-26,.015,115,16,.1)
box(black,0,-104,-.018,1700,65,.05)
for j in range(-5,6):
 for x in range(-430,430,10):box(white,x,-104+5*j,.013,4,.15,.01)
for j in range(21):
 for i in range(-60,60):box(random.choice(pave),i*1.5+.75,-60-j*.6,.008,1.49,.589,.064)
flush('04A | Canal and avenue')
def tree_source(index):
 turn(wood,0,0,0,[(0,.46),(.52,.32),(2.7,.224),(5.4,.136),(7.4,.044)],12)
 for k in range(24):
  a=k*2.39996;r=rand(1.4,4.2);h=rand(5,9.6)-r*.46
  p=V((r*cos(a),r*sin(a),h));q=V((p.x*.43,p.y*.43,h-1.55))
  rod(wood,(0,0,h-2.75),q,.113,8,.067);rod(wood,q,p,.071,7,.029)
  for j in range(6):
   v=p+V((rand(-1.23,1.23),rand(-1.23,1.23),rand(-.22,1.42)));rod(wood,p,v,.034,6,.009)
   tone=random.choice(leaves)
   for u in range(64):
    center=v+V((rand(-.75,.75),rand(-.75,.75),rand(-.74,.74)))
    ang=rand(0,tau);L=rand(.152,.39);axis=V((cos(ang),sin(ang),rand(-.65,.9)))*L;across=V((-sin(ang),cos(ang),rand(-.62,.48)))*L*.52
    mesh(tone,[center-axis,center+across,center+axis,center-across,center+V((0,0,.044))],[(0,4,1),(1,4,2),(2,4,3),(3,4,0)])
 name='Tree source %d'%index;flush(name);col=D.collections[name];s.collection.children.unlink(col);return col
species=[tree_source(i) for i in range(4)]
grove=D.collections.new('04B | Planted avenues');s.collection.children.link(grove)
def tree(x,y):
 o=D.objects.new('Courtyard tree',None);grove.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=random.choice(species);o.location=(x,y,-.06);o.rotation_euler.z=rand(0,tau);k=rand(.77,1.24);o.scale=(k,k,rand(.84,1.4));o.empty_display_size=.2
for i in [-1,1]:
 for j in range(22):
  x=i*200;y=-159-j*33;cyl(brass,x,y,0,.22,12);cyl(black,x,y,0,.5,2)
  for a in range(8):
   X=x+1.65*cos(a*pi/4);Y=y+1.65*sin(a*pi/4);rod(brass,(x,y,10),(X,Y,11),.09);bulb(paper,X,Y,11.37,.42,.51,8)
 for j in range(128):
  x=i*rand(202,228);y=rand(-900,-120) if j<100 else rand(-40,30)
  if j>=100:x=i*rand(68,210)
  if abs(y+400)>72 and (abs(y)>40 or abs(x)>76):tree(x,y)
 x=i*310;box(stone,x,-400,18,144,330,36);box(white,x,-400,37,155,338,2)
 for j in range(40):
  y=-556+j*8
  if abs(y+400)<60:continue
  if i<0:box(stone,i*230,y,17.5,4.4,2.35,27)
  else:box(white,i*232,y,17.5,7,1.36,27)
  for z in [8,15.5,23,29]:
   box(ink,i*237,y,z,2.12,5.75,5.76)
   for dy in [-2.45,-1.26,0,1.26,2.45]:box(stone,i*235.87,y+dy,z,.23,.135,5.8)
   box(white,i*236,y,z-3,2.8,6.45,.3)
 for j in range(20):box(stone,i*(203+j*.71),-400,(j+1)*.1,.72,124,(j+1)*.2)
 for j in range(-7,8):
  y=-400+j*7.45
  box(ink,i*237,y,16.5,2.3,7.14,25)
  for t in range(-2,3):box(bronze,i*235.76,y+t*1.41,16.5,.17,.118,25)
  for h in (4,10.8,12,16,20,24,28.9):box(bronze,i*235.72,y,h,.16,7.4,.154)
  for t in (-1,1):box(brass,i*235.55,y+t*.21,5.5,.19,.06,1.18)
 box(white,i*226,-400,2,20,126,4)
 if i<0:
  for j in range(12):
   y=-400+(j-5.5)*9.35
   turn(white,-221,y,4,[(0,2.16),(.45,2.16),(.67,1.87),(.9,1.99),(1.14,1.66),(2,1.56),(23.22,1.39),(23.51,1.55),(23.78,1.48),(24.46,1.98),(25,2.06)],64)
   for k in range(24):
    a=k*tau/24;rod(stone,(-221+1.534*cos(a),y+1.534*sin(a),5.96),(-221+1.374*cos(a),y+1.374*sin(a),27.11),.042,6)
   box(white,-221,y,29.22,4.21,4.21,.46)
  for z,w,h,m in [(29.6,24,.48,white),(31.3,22,3.06,stone),(33.17,23,.66,white),(33.72,24,.36,stone),(34.08,25,.38,white),(35.42,21,2.34,stone),(36.77,23,.45,white)]:box(m,-227,-400,z,w,119,h)
  for k in range(-39,40):box(white,-215.86,-400+k*1.47,31.25,.31,.29,2.26)
  rod(brass,(-214,-400,34.55),(-212.9,-400,34.55),3.53,72);rod(silk,(-212.89,-400,34.55),(-212.7,-400,34.55),3.13,72)
  for j in range(-2,3):
   r=.55 if j==0 else .28
   prism(brass,[(-400+j*.96+r*(.43 if k%2 else 1)*cos(pi/2+k*pi/5),36.27-abs(j)*.43+r*(.43 if k%2 else 1)*sin(pi/2+k*pi/5)) for k in range(10)],-212.69,-212.52,0)
  for j in range(4):box(brass,-212.56,-400,33.18+.32*j,.19,4.6-j*.59,.28)
  box(stone,-295,-400,39,111,139,5);box(white,-295,-400,41.65,114,143,.45)
 else:
  for side in [-1,1]:
   box(stone,225,-400+side*55,18.25,24,15,28.5)
   for k in range(11):box(white,212.83,-400+side*55,5.34+k*2.44,.37,15.3,.14)
   for k in range(4):box(white,222,-400+side*(29+5.1*k),17,11,1.46,26)
  for j in range(-3,4):
   y=-400+7*j;box(white,224,y,16.6,7,2.01,25.2)
   box(white,224,y,4.7,8,2.69,1.4)
  for z,w,h,m in [(28,20,1.24,stone),(30.6,23,4.1,white),(33.12,25,.94,stone),(34.08,26,.86,white)]:box(m,223,-400,z,w,128,h)
  for j in range(-24,25):box(bronze,210.98,-400+j*2.49,30.6,1.16,.64,2.79)
  for j in range(-9,10):box(white,228,-400+j*4,26.6,18,.61,1.46)
 flush('04W | Great Hall' if i<0 else '04E | Museum')
 for k in range(5):box(white,i*230,-402,33+k*.79,22+k*.6,330,.26)
 for z,w,h in [(2,30,4),(33,22,3),(35,24,1)]:box(white,i*232,-400,z,w,326,h)
 for j in range(5):
  Y=-235-j*119;box(grass,i*140,Y,.018,77,97,.1)
  for u in (-1,1):
   box(white,i*140+u*38.5,Y,.065,.31,97,.15);box(white,i*140,Y+u*48.5,.065,77,.31,.15)
   box(leaves[0],i*140+u*37.6,Y,.29,1.35,95,.57);box(leaves[0],i*140,Y+u*47.6,.29,75,1.31,.57)
flush('04C | East and west facades')
for i in range(12):box(stone,0,-465,.15+i*.31,53-i*1.75,56-i*1.75,.32)
for z,w,d,h,m in [(5,21,16,3,white),(7,18,14,1,stone),(8,15,11,1,white),(9,12,9,1,stone),(22,8,5,26,stone),(35,9,6,1,white),(36,8,5,1,stone),(37,6,4,1,stone)]:box(m,0,-465,z,w,d,h)
panel('2',0,-467.52,22,3,22)
for z,w,h,m in [(2,110,4,white),(16,86,24,stone),(29,104,3,white),(32,96,3,tile)]:box(m,0,-646,z,w,w,h)
for i in [-1,1]:
 for j in range(-9,10):
  cyl(white,j*5,-646+i*47,4,1.25,24);cyl(white,i*47,-646+j*5,4,1.25,24)
box(white,0,-174,.48,11,11,1);flag(0,-174,1,7)
for x in range(-200,200,2):
 for y in range(-584,-137,2):
  if 101<abs(x+1)<178 and any(abs(y+1+235+119*j)<48 for j in range(5)):continue
  box(random.choices(pave,[5,2,1,6])[0],x+1,y+1,-.035,1.982,1.98,.06)
for x in range(-200,201,20):box(stone,x,-360,-.002,.29,448,.01)
for y in range(-584,-137,16):box(stone,0,y,-.002,400,.29,.01)
for j in range(3):
 box(white,0,-174,.15+j*.13,16-j*1.3,16-j*1.3,.27)
for i in (-1,1):
 for j in range(8):
  box(white,i*4.02,-465,11+j*3,.15,5.16,.061)
  box(white,i*3.59,-467.54,22,.2,.18,24)
 for j in range(5):
  box(stone,0,-465,34.5+j*.26,8.5+.46*j,5.4+.4*j,.18)
 for j in range(-8,9):
  box(ink,j*5,-646+i*43.1,15,3.88,.33,17)
  for a in (-1,0,1):box(bronze,j*5+a*1.1,-646+i*43.31,15,.102,.136,17)
  for z in (9,14,19,24):box(white,j*5,-646+i*43.31,z,4,.22,.176)
flush('04D | Paving and monuments')
for x in range(-500,501,16):
 for y in range(50,450,46):
  if abs(x)<28 or y<80:continue
  h=rand(4,9);box(random.choice([red,stone,white]),x,y,h/2,15,29,h);prism(random.choice([black,tile,wood]),[(x-8,h-.24),(x+8,h-.24),(x+8,h),(x,h+2.8),(x-8,h)],y-15,y+15)
for j in range(240):
 x=rand(-420,420);y=rand(29,230)
 if abs(x)>32:tree(x,y)
flush('04 | Square and bridges')
skin=mat('Skin','c78961');coat=[blue,black,lac,wood,white,jade,stone]
for j in range(340):
 X=rand(-96,96);Y=rand(-555,-145)
 if abs(Y+465)<32 and abs(X)<30:continue
 if j<35:X=rand(-50,50);Y=rand(-32,-21) if j<21 else rand(-70,-62)
 for k in range(random.randint(1,4)):
  x=X+k*.75;y=Y+rand(-.5,.5);m=random.choice(coat);z=rand(1.43,1.68)
  for i in (-1,1):
   rod(black,(x+i*.13,y+i*.13,0),(x+i*.085,y,.81),.078,7,.096);rod(m,(x+i*.24,y+.06,.82),(x+i*.17,y,z-.23),.066,7,.083)
  cyl(m,x,y,.71,.204,z-.88,9,.217);bulb(skin,x,y,z,.119,.16,8);bulb(black,x,y,z+.061,.133,.12,8)
flush('05 | Visitors')
D.collections['05 | Visitors'].hide_render=True;D.collections['05 | Visitors'].hide_viewport=True
for o in s.objects:
 if o.type!='MESH' or not o.name.startswith(('03F','03W','03P','02B','03L','03 |')):continue
 if o.data.materials[0] in (wood,lac,floor,white,red,brass):
  bevel=o.modifiers.new('Edge highlights','BEVEL');bevel.width=.008;bevel.segments=3;bevel.limit_method='ANGLE';bevel.angle_limit=.64;bevel.harden_normals=True
  o.modifiers.new('Surface normals','WEIGHTED_NORMAL')
R.engine='CYCLES';prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.max_bounces=5;R.resolution_percentage=100;R.use_persistent_data=True
s.world=D.worlds.new('December sun');s.world.use_nodes=True;t=s.world.node_tree;sky=t.nodes.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=radians(16);sky.sun_rotation=radians(125);sky.sun_size=.025;t.links.new(sky.outputs[0],t.nodes.get('Background').inputs[0]);t.nodes.get('Background').inputs[1].default_value=.25
def camera(name,p,target,l):
 c=D.cameras.new(name);o=D.objects.new(name,c);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=l;c.clip_end=4000;return o
gate=camera('Gate',(0,-124,4.8),(0,0,14),34);hall=camera('Hall',(-20,0,15.35),(0,0,16.9),24);square=camera('Square',(90,-746,246),(0,-356,0),34)
gate.location.z=13;gate.rotation_euler=(V((0,0,14))-gate.location).to_track_quat('-Z','Y').to_euler()
gallery=camera('Gallery',(-31,-15,16.55),(-12,-10.9,18.5),39)
lantern=camera('Lantern study',(-5,-1.1,17.85),(0,0,18.75),43)
roofcam=camera('Eaves',(-47,-30,22),(-25,-9,24),47)
bridge=camera('Bridge',(-11,-58,2),(0,-44,1.35),35)
rear=camera('Rear',(65,68,18),(0,0,17),28)
tea=camera('Tea',(-1.9,-4.96,15.11),(0,-6.4,14.78),41)
west=camera('West',(-73,-386,11),(-225,-400,17),34)
east=camera('East',(73,-405,10),(222,-400,17),34)
gable=camera('Gable',(88,-8,25),(0,0,23),41)
test='draft' in sys.argv;R.resolution_x=800 if test else 1920;R.resolution_y=R.resolution_x*9//16;s.cycles.samples=5 if test else 32;s.camera=hall
s.view_settings.exposure=-.57;R.filepath='//Study/';s.render.image_settings.file_format='PNG';s.unit_settings.system='METRIC'
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.clip_end=4000
if not test:
 R.filepath='//Study-v4/';b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Axis-Model-v4.blend'),compress=True)
for c in ((gable,west,east,roofcam,gate) if test else (gable,west,east,roofcam,gate,hall,lantern,gallery,bridge,tea,rear,square)):
 s.view_settings.exposure=-.57 if c in (hall,tea,lantern) else -1.7
 s.camera=c;R.filepath=os.path.abspath(('draft_v4/' if test else 'Study-v4/')+c.name+'.png');b.ops.render.render(write_still=True)
