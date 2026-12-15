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
def rail(x,y,z,dx,dy,count):
 for i in range(count+1):
  a=x+dx*i;c=y+dy*i;box(white,a,c,z+.61,.26,.26,1.22);bulb(white,a,c,z+1.32,.16,.21,8)
  if i<count:
   for h,r in [(.16,.14),(.81,.085),(.96,.06)]:rod(white,(a,c,z+h),(a+dx,c+dy,z+h),r,8)
   for j in range(1,6):cyl(white,a+dx*j/6,c+dy*j/6,z+.24,.051,.52,8)
# Five vaulted openings
last=-64
for x in [-29,-14,0,14,29]:
 r=3.15 if not x else 2.42;h=4.2 if not x else 3.4
 for m,z,d,H in [(red,6.5,37,13),(stone,.62,37.4,1.24),(white,1.28,37.5,.13)]:box(m,(last+x-r)/2,0,z,x-r-last,d,H)
 for j in range(40):
  a=pi*j/40;c=pi*(j+1)/40;X=x-r*cos(a);W=x-r*cos(c)-X;Z=h+r*sin((a+c)/2);box(red,X+W/2,0,(13+Z)/2,W,37,13-Z)
 box(wood,x,6,3.8,2*r,1,7.6);last=x+r
box(red,47.71,0,6.5,32.58,37,13);box(stone,47.71,0,.62,32.58,37.4,1.24);box(white,47.71,0,1.28,32.58,37.5,.13)
for z,w,h,m in [(13,129,.28,white),(13.3,128,.36,stone),(13.61,128.7,.26,white)]:box(m,0,0,z,w,38,h)
rail(-64,-18.75,13.74,2,0,64)
for i in (-1,1):
 box(red,i*183,0,4,238,15,8);box(tile,i*183,0,8.2,238,16,.55);box(white,32*i,-18.75,9.5,33.7,.48,4.08);panel(str(int(i>0)),32*i,-19.01,9.5,33.2,3.64)
 for j in range(4):flag(i*(41+j*6),-17,13.74,1.52)
box(brass,0,-18.92,10.61,5.47,.67,6.65);panel('panel',0,-19.27,10.61,5.02,6.24)
flush('01 | Gate')
def roof(W,Y,Z,H,L):
 for side in (-1,1):
  for end in (False,True):
   A=Y if end else W;B=0 if end else L;N=round(A*8)
   def P(i,j):
    u=i*2/N-1;v=j/10;k=(A+(B-A)*v)*u;d=side*((W if end else Y)*(1-v)+(L*v if end else 0));z=Z+H*(.38*v+.62*v*v)+1.55*abs(u)**9*(1-v)**2;return (d,k,z) if end else (k,d,z)
   for i in range(N+1):
    for j in range(10):
     a=P(i,j);c=P(i,j+1);rod(ridge if i in (0,N) else tile,a,c,.215 if i in (0,N) else .075,7)
     if i<N:mesh(tile,[a,P(i+1,j),P(i+1,j+1),c],[(0,1,2,3)])
    if i<N:
     a=P(i,0);c=P(i+1,0);rod(ridge,a,c,.134);rod(wood,V(a)-V((0,0,.25)),V(c)-V((0,0,.25)),.16)
   for j in range(1,10):
    x,y,z=P(0,j*.46);bulb(ridge,x,y,z+.32,.19,.31,8)
 rod(ridge,(-L-1,0,Z+H),(L+1,0,Z+H),.4,12)
 for i in [-1,1]:
  for j in range(6):bulb(ridge,i*(L+.13*j),0,Z+H+j*.29,.55-j*.065,.41)
roof(37,14.5,22,4.35,24);roof(34,11.5,26.2,6.7,23)
box(blue,0,0,24,61,19,4.6)
for z,w,y in [(21.3,66,11.6),(25.6,61,9.8)]:
 for i in (-1,1):
  for j in range(-int(w),int(w)+1):
   for k,m in enumerate([blue,jade,wood]):box(m,j*.5,i*(y+k*.32),z-.73+.32*k,.26+.09*k,1.52,.29)
  for h,m in [(0,jade),(.17,brass),(.36,blue)]:box(m,0,i*y,z+h,w+2,.55,.16)
for i in (-1,1):
 for x in range(-28,29,7):
  cyl(lac,x,i*10.7,13.74,.43,7,32);cyl(white,x,i*10.7,13.74,.61,.42)
  for z in (14.2,19.4,19.7):cyl(brass,x,i*10.7,z,.45,.09)
for x in range(-28,29,7):
 if x==0:continue
 bulb(silk,x,-11.45,18.95,1.02,.83,24)
 for z in (18.07,19.72):cyl(brass,x,-11.45,z,.4,.14)
 cyl(silk,x,-11.45,17.34,.18,.75);cyl(brass,x,-11.45,19.78,.04,.95)
rod(brass,(0,-12,24.55),(0,-12.3,24.55),1.53,48);rod(silk,(0,-12.3,24.55),(0,-12.34,24.55),1.33,48)
for x in range(-4,5):box(brass,x*.24,-12.38,24.18,.2,.05,.33)
for x in range(-2,3):bulb(brass,x*.38,-12.4,25.31-abs(x)*.18,.12,.12)
flush('02 | Double eaves')
def lamp(x,y,k,n):
 z=18.78 if k>1 else 19.1
 cyl(brass,x,y,z,.036,2.5);cyl(light,x,y,z-.46*k,.53*k,.92*k,n)
 for h,r in [(-.6,.39),(-.5,.59),(-.37,.56),(.37,.56),(.48,.65),(.56,.53),(.65,.35)]:cyl(brass,x,y,z+h*k,r*k,.062*k,n)
 for j in range(n):
  a=j*tau/n;X=x+.535*k*cos(a);Y=y+.535*k*sin(a);cyl(wood,X,Y,z-.5*k,.038*k,k);cyl(silk,X,Y,z-1*k,.037*k,.46*k);bulb(brass,X,Y,z-.71*k,.073*k,.09*k,8)
 l=D.lights.new('Warm practical','POINT');l.energy=230*k*k;l.color=(1,.55,.24);l.shadow_soft_size=.73*k;o=D.objects.new('Lantern',l);s.collection.objects.link(o);o.location=(x,y,z-.74*k)
box(blue,0,0,21.33,65,20,.3)
for j in range(-15,16):
 for i in range(-4,5):
  x=j*2;y=i*2;box(jade,x,y,21.15,1.92,1.92,.1);box(brass,x,y,21.08,1.7,1.7,.06);box(blue,x,y,21.04,1.61,1.61,.06)
  for r,m,z in [(.76,brass,21),(.71,jade,20.97),(.57,blue,20.94),(.25,brass,20.9)]:cyl(m,x,y,z,r,.04,8)
  for a in range(8):cyl(brass,x+.44*cos(a*pi/4),y+.44*sin(a*pi/4),20.91,.118,.04,6)
for i in range(-32,32):
 for j in range(-9,9):box(floor,i+.5,j+.5,13.78,.994,.994,.08)
for i in [-1,1]:
 box(lac,i*31.5,0,17.45,.38,18,7.3)
 for j in range(-31,32):
  x=j;y=i*8.6;box(wood,x,y,14.65,.99,.2,1.7);box(lac,x,y,19.88,1,.28,2.3);box(lac,x-.48,y,17.1,.1,.18,6.5)
  if i>0:box(paper,x,y+.1,17.1,1,.06,3.4)
  for a in range(4):box(wood,x-.36+a*.24,y,17.1,.037,.07,3.4)
  for a in range(15):box(wood,x,y,15.46+a*.235,1,.09,.037)
 for j in range(-4,5):
  x=7*j;y=i*4.7;cyl(lac,x,y,13.82,.45,7.2,36);cyl(white,x,y,13.82,.56,.26)
  for z in (14.1,19.65,20.34):cyl(brass,x,y,z,.48,.105,32)
  for k in range(4):box([jade,brass,blue,jade][k],x,y,20.13+k*.2,1+.41*k,1+.32*k,.19)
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
   cyl(paper,x+a*.6,i*6.4,14.58,.078,.16,20,.091);cyl(paper,x+a*.6,i*6.4,14.74,.099,.042,20,.035)
lamp(0,0,1.68,8);box(red,0,0,13.84,62,3.7,.03)
for i in [-1,1]:
 for v in [1.63,1.76]:box(brass,0,i*v,13.858,62,.036,.004)
flush('03 | Reception hall')
box(stone,0,-540,-.55,2200,963,1);box(stone,0,180,-.55,2200,430,1);box(water,0,-47,-1.1,900,25,.26)
for y in (-35,-59):
 box(stone,0,y,-1,800,.65,2)
 for a,c in [(-120,-56),(-50,-32),(-26,-18),(-12,-4.5),(4.5,12),(18,26),(32,50),(56,120)]:rail(a,y,0,(c-a)/round((c-a)/2),0,round((c-a)/2))
for x in (0,-15,15,-29,29,-53,53):
 w=9 if not x else 6;box(white,x,-47,-.52,w,28,1.15)
 for i in [-1,1]:rail(x+i*w/2,-61,.05,0,2,14)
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
for i in [-1,1]:
 for j in range(22):
  x=i*200;y=-159-j*33;cyl(brass,x,y,0,.22,12);cyl(black,x,y,0,.5,2)
  for a in range(8):
   X=x+1.65*cos(a*pi/4);Y=y+1.65*sin(a*pi/4);rod(brass,(x,y,10),(X,Y,11),.09);bulb(paper,X,Y,11.37,.42,.51,8)
 for j in range(128):
  x=i*rand(202,228);y=rand(-900,-120) if j<100 else rand(-40,30)
  if j>=100:x=i*rand(68,210)
  cyl(wood,x,y,0,.4,6)
  for a in range(8):bulb(random.choice(leaves),x+rand(-3,3),y+rand(-3,3),rand(5,10),rand(2,4),rand(2,4),7)
 x=i*310;box(stone,x,-400,18,144,330,36);box(white,x,-400,37,155,338,2)
 for j in range(40):
  y=-556+j*8;cyl(white,i*229,y,4,1.63,28,16);box(blue,i*237,y,18,3,5,23)
 for z,w,h in [(2,30,4),(33,22,3),(35,24,1)]:box(white,i*232,-400,z,w,326,h)
 for j in range(5):box(grass,i*140,-235-j*119,.018,77,97,.1)
for i in range(12):box(stone,0,-465,.15+i*.31,53-i*1.75,56-i*1.75,.32)
for z,w,d,h,m in [(5,21,16,3,white),(7,18,14,1,stone),(8,15,11,1,white),(9,12,9,1,stone),(22,8,5,26,stone),(35,9,6,1,white),(36,8,5,1,stone),(37,6,4,1,stone)]:box(m,0,-465,z,w,d,h)
panel('2',0,-467.52,22,3,22)
for z,w,h,m in [(2,110,4,white),(16,86,24,stone),(29,104,3,white),(32,96,3,tile)]:box(m,0,-646,z,w,w,h)
for i in [-1,1]:
 for j in range(-9,10):
  cyl(white,j*5,-646+i*47,4,1.25,24);cyl(white,i*47,-646+j*5,4,1.25,24)
box(white,0,-174,.48,11,11,1);flag(0,-174,1,7)
for x in range(-200,201,4):box(stone,x,-361,-.044,.05,448,.025)
for y in range(-583,-137,3):box(stone,0,y,-.044,400,.05,.025)
for x in range(-500,501,16):
 for y in range(50,450,46):
  h=rand(4,10);box(random.choice([red,stone,white]),x,y,h/2,15,29,h);box(random.choice([black,tile,wood]),x,y,h,16,31,1.2)
for j in range(240):
 x=rand(-420,420);y=rand(29,230);cyl(wood,x,y,0,.4,8)
 for a in range(5):bulb(random.choice(leaves),x+rand(-4,4),y+rand(-4,4),rand(6,12),rand(3,5),rand(3,5),8)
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
R.engine='CYCLES';prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.max_bounces=5;R.resolution_percentage=100;R.use_persistent_data=True
s.world=D.worlds.new('December sun');s.world.use_nodes=True;t=s.world.node_tree;sky=t.nodes.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=radians(16);sky.sun_rotation=radians(125);sky.sun_size=.025;t.links.new(sky.outputs[0],t.nodes.get('Background').inputs[0]);t.nodes.get('Background').inputs[1].default_value=.25
def camera(name,p,target,l):
 c=D.cameras.new(name);o=D.objects.new(name,c);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=l;c.clip_end=4000;return o
gate=camera('Gate',(0,-124,4.8),(0,0,14),34);hall=camera('Hall',(-20,0,15.35),(0,0,16.9),24);square=camera('Square',(90,-746,246),(0,-356,0),34)
gate.location.z=13;gate.rotation_euler=(V((0,0,14))-gate.location).to_track_quat('-Z','Y').to_euler()
s.frame_end=96;R.fps=24;hall.keyframe_insert('location',frame=1);hall.location.x=-11;hall.keyframe_insert('location',frame=96);s.frame_set(1)
test='draft' in sys.argv;R.resolution_x=720 if test else 1920;R.resolution_y=R.resolution_x*9//16;s.cycles.samples=4 if test else 40;s.camera=hall
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.clip_end=4000
if not test:
 b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Axis.blend'))
for c in (gate,hall,square):
 s.view_settings.exposure=0 if c==hall else -1.55
 s.camera=c;R.filepath=os.path.abspath(c.name+('_test' if test else '')+'.png');b.ops.render.render(write_still=True)
if 'movie' in sys.argv:
 s.camera=hall;s.view_settings.exposure=0;s.cycles.samples=8;R.resolution_x=960;R.resolution_y=540
 if hasattr(R.image_settings,'media_type'):R.image_settings.media_type='VIDEO'
 R.image_settings.file_format='FFMPEG';R.ffmpeg.format='MPEG4';R.ffmpeg.codec='H264';R.ffmpeg.constant_rate_factor='HIGH';R.filepath=os.path.abspath('Hall.mp4');b.ops.render.render(animation=True)
