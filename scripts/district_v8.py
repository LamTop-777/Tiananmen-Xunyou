from pathlib import Path
from math import sin, cos, tau, pi, radians
from mathutils import Vector
import bpy as b
import random

root=Path(__file__).resolve().parent
out=root/'Study-v8'
out.mkdir(exist_ok=True)
D=b.data
s=b.context.scene
assert Path(D.filepath).name=='Axis-Model-v7.blend'
rng=random.Random(708)
stone,white,wood,red,tile,gilt,ink,bronze=[D.materials[n] for n in ('Granite','Marble','Rosewood','Cinnabar','Imperial yellow','Gilt bronze','Black lacquer','Patinated bronze')]

def pigment(label,code,roughness=.75,metal=0):
    mat=D.materials.new(label);mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    mat.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(code))+(1,)
    p.inputs['Base Color'].default_value=mat.diffuse_color
    p.inputs['Roughness'].default_value=roughness;p.inputs['Metallic'].default_value=metal
    return mat

slates=[pigment('Clay tile '+str(i),c) for i,c in enumerate(['555458','46464a','5c5955','494947'])]
walls=[pigment('Street masonry '+str(i),c) for i,c in enumerate(['ada194','9c9289','877e76','d2c6b8','c1b09e'])]
glass=pigment('Recessed window glass','405260',.24,.4)
road=pigment('Pavement','555457',.84)
grey=pigment('Blue-grey brick','736f6a')
roof=pigment('Grey ceramic','48464a',.39)
cream=pigment('Limestone trim','d3c2ad')
grove=pigment('Distant park','585f45')
batch={}

def stack(mat,rows):
    v,f=batch.setdefault(mat,([],[]));n=len(rows[0]);a=len(v)
    for i,row in enumerate(rows):
        v.extend(row)
        if i:
            for j in range(n):
                u=a+(i-1)*n+j;w=a+(i-1)*n+(j+1)%n
                f.append((u,w,w+n,u+n))
    f.extend([tuple(reversed(range(a,a+n))),tuple(range(len(v)-n,len(v)))])

def terrace(mat,x,y,levels):
    stack(mat,[[(x+i*w*.5,y+j*d*.5,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,w,d in levels])

def box(mat,x,y,z,w,d,h):
    terrace(mat,x,y,[(z,w,d),(z+h,w,d)])

def column(mat,x,y,profile,n=24):
    stack(mat,[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)] for z,r in profile])

def save(label,bevel=0):
    c=D.collections.new(label);s.collection.children.link(c)
    for mat,(verts,faces) in batch.items():
        g=D.meshes.new(label);g.from_pydata(verts,[],faces);g.materials.append(mat);g.update()
        o=D.objects.new(label+' | '+mat.name,g);c.objects.link(o)
        if bevel:
            mod=o.modifiers.new('Edge glints','BEVEL');mod.width=bevel;mod.segments=2;mod.angle_limit=.56;mod.harden_normals=True
            o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    batch.clear()

# Keep the existing plaza and canal exposed. Extend only beyond the model edge.
box(grove,0,0,-1.64,20000,20000,.52)
box(road,0,-812,-.047,2090,43,.05)
for i in (-1,1):
    box(stone,0,-812+i*21.65,.003,1950,.44,.15)
    box(road,i*355,-936,-.04,31,1180,.05)
    for j in range(-110,111):
        for y in (-821,-813,-804):box(cream,j*8,y,.006,3.14,.115,.008)
save('15A | Ground and south avenue')

# The southern colonnade already exists in v7. Add its cornice, podium and return bays.
for j in range(18):box(stone,0,-646,.18*j,126-j*.87,126-j*.87,.18)
for z,w,h,mat in [(3.18,112,.23,white),(3.44,111,.21,stone),(3.66,110.8,.33,white),(27.08,101,.47,cream),(27.56,105,.34,stone),(28.13,106,.24,white),(29.51,104.6,.32,cream),(30.26,106,.44,white),(31.2,101,.26,bronze)]:
    box(mat,0,-646,z,w,w,h)
terrace(tile,0,-646,[(33.45,96.2,96.2),(33.72,96.7,96.7),(35.38,78,78),(35.57,77.6,77.6)])
box(stone,0,-646,35.58,77,77,.18)
for k in range(-70,71):
    for sign in (-1,1):
        box(cream,k*.73,-646+sign*52.09,28.54,.17,.43,.93)
        box(cream,sign*52.09,-646+k*.73,28.54,.43,.17,.93)
for sign in (-1,1):
    for k in range(-9,10):
        for x,y in [(5*k,-646+47*sign),(47*sign,-646+5*k)]:
            column(cream,x,y,[(4,1.64),(4.44,1.64),(4.53,1.49),(4.83,1.41),(5,1.26)],32)
            column(cream,x,y,[(26.3,1.26),(26.48,1.35),(26.74,1.47),(26.92,1.57),(27.11,1.59)],32)
        box(glass,sign*43.06,-646+k*4.47,5.3,.26,3.86,19.9)
        for u in [-1,0,1]:box(bronze,sign*43.23,-646+k*4.47+u*1.2,5.3,.18,.117,19.9)
        for z in [9,14,19,24]:box(white,sign*43.24,-646+k*4.47,z,.21,4.28,.23)
    for j in range(18):box(white,0,-646+sign*(62.8-j*.435),j*.18,53,.465,.18)
    for j in (-1,1):
        for k in range(22):
            x=j*(27.7+k*1.05)
            box(white,x,-646+sign*53.1,4,.18,.18,1.18)
        box(white,j*38.8,-646+sign*53.1,4.92,22.5,.22,.17)
save('15B | South podium and colonnade',.028)

# Two separate historic gateway masses along the southern axis, at context detail.
for idx,(y,w,d,z,levels) in enumerate([(-755,58,34,12.4,2),(-862,52,25,12.8,1)]):
    terrace(grey,0,y,[(-.02,w+2,d+2),(z-.42,w,d),(z,w+1,d+1)])
    for j in range(3):box(cream,0,y,z-.92+.32*j,w+.33*j,d+.33*j,.12)
    for side in (-1,1):
        for j in range(-14,15):box(grey,j*w/30,y+side*d*.495,z,.93,.82,1.19)
        box(ink,0,y+side*(d/2+.88),.02,5.98,.24,5.73)
        for j in range(48):
            x=-2.99+(j+.5)*5.98/48;h=(9-x*x)**.5
            box(ink,x,y+side*(d/2+.88),5.73,.126,.24,h)
    for j in range(levels):
        base=z+1+j*7.7;W=w-13-j*3.8;depth=d-10-j*2.4
        box(red if idx==0 else grey,0,y,base,W,depth,7.7)
        for side in (-1,1):
            for k in range(-6,7):
                x=k*(W-2)/12
                if idx:
                    for a in range(3):box(ink,x,y+side*(depth/2+.05),base+1.32+a*1.71,.83,.16,.84)
                else:
                    box(wood,x,y+side*(depth/2+.04),base+.53,2.14,.26,4.8)
                    column(red,x,y+side*(depth/2+.87),[(base,.29),(base+6.36,.27)],16)
        for h,mat in [(5.7,wood),(6.04,ink),(6.4,bronze)]:box(mat,0,y,base+h,W+3,depth+3,.31)
        terrace(roof,0,y,[(base+6.65,W+6.9,depth+6.9),(base+7.05,W+7,depth+7),(base+9.2,W-1.2,depth-.8),(base+12.42,W-12.5,.48)])
        box(roof,0,y,base+12.4,W-11,.87,.61)
        for side in [-1,1]:
            for k in range(4):box(roof,side*(W/2-5.85+.15*k),y,base+12.51+.32*k,.73,.71,.41)
    save('15C | Southern gate %d'%idx,.021)

# Streets, alleys, courts and low roof clusters break up the previously empty horizon.
for block in range(-10,11):
    for row in range(15):
        x0=block*102;y0=-935-row*96
        if abs(block)==3:continue
        for i in range(4):
            for j in range(3):
                x=x0+(i-1.5)*23;y=y0-j*29
                if abs(x)<19:continue
                w=rng.uniform(17,21);d=rng.uniform(9,13);h=rng.uniform(3.75,6.87)
                mat=rng.choice(walls);cap=rng.choice(slates)
                box(mat,x,y,-1.14,w,d,h+1.14)
                terrace(cap,x,y,[(h-.07,w+1.45,d+1.55),(h+.23,w+1.36,d+1.46),(h+2.89,w-.98,.19)])
                for side in (-1,1):box(mat,x+side*(w-.34)/2,y+10,-1.15,.36,11.5,3.86)
        if row%4==3:save('16 | Southern blocks %d %d'%(block,row))
save('16 | Last street')
for side in [-1,1]:
    for i in range(13):
        for j in range(27):
            x=side*(462+i*77+rng.uniform(-6,6));y=573-52*j
            if -139<y<-65:continue
            w=rng.uniform(37,62);d=rng.uniform(26,42);h=rng.choice([9,12,15,18,24,33,45])
            wall=rng.choice(walls);box(wall,x,y,-1.16,w,d,h+1.16)
            box(rng.choice(slates),x,y,h,w+.31,d+.31,.68)
            box(wall,x,y,h+.68,w*.36,d*.57,1.92)
            for k in range(1,int(h/3.25)):
                box(glass,x-side*w*.5,y,k*3.25,.24,d-3,1.46)
                box(glass,x,y-d*.5,k*3.25,w-3,.24,1.46)
            for k in range(-4,5):
                box(wall,x-side*w*.5,y+k*d*.105,0,.44,.45,h)
                box(wall,x+k*w*.104,y-d*.5,0,.47,.47,h)
    save('16 | Lateral skyline %d'%side)

trees=D.collections['04B | Planted avenues']
variants=[c for c in D.collections if c.name.startswith('Tree source')]
for i in range(420):
    x=rng.uniform(-690,690);y=rng.choice([-896,-878,-788,-838,-713])+rng.uniform(-4.3,4.3)
    if abs(x)<57 or abs(abs(x)-355)<19:continue
    o=D.objects.new('South street planting',None);trees.objects.link(o)
    o.instance_type='COLLECTION';o.instance_collection=rng.choice(variants);o.location=(x,y,-.04)
    factor=rng.uniform(.63,1.12);o.scale=(factor,factor,factor*rng.uniform(.92,1.27));o.rotation_euler.z=rng.uniform(0,tau);o.empty_display_size=.12

# A shallow atmospheric layer gives the distant blocks lower contrast, without a backdrop plane.
haze=D.materials.new('Dry winter air');haze.use_nodes=True
nodes=haze.node_tree.nodes;links=haze.node_tree.links
nodes.remove(nodes.get('Principled BSDF'))
air=nodes.new('ShaderNodeVolumeScatter');air.inputs['Density'].default_value=.00038
air.inputs['Anisotropy'].default_value=.36;air.inputs['Color'].default_value=(.73,.83,.95,1)
links.new(air.outputs[0],nodes.get('Material Output').inputs['Volume'])
box(haze,0,-350,-7,6500,6400,335);save('17 | Air perspective')
volume=D.collections['17 | Air perspective'].objects[0];volume.display_type='WIRE';volume.hide_select=True
s.cycles.volume_bounces=1
for o in D.objects:
    if o.type=='CAMERA':o.data.clip_end=10500
def camera(name,point,target,lens):
    data=D.cameras.new(name);data.lens=lens;data.clip_end=10500
    o=D.objects.new(name,data);s.collection.objects.link(o);o.location=point
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
camera('South approach',(56,-519,12),(0,-646,16),35)
camera('Plaza eye level',(-43,-207,2.15),(0,-462,13),49)
camera('North vista',(-24,-154,4.6),(0,0,14),39)
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.camera=D.objects['North vista'];s.view_settings.exposure=-1.4;s.cycles.samples=64
s.render.filepath='//Study-v8/';s.render.use_persistent_data=True
b.ops.wm.save_as_mainfile(filepath=str(root/'Axis-Model-v8.blend'),compress=True)
s.cycles.samples=24
for name in ['Axis aerial','South approach','North vista','Monument N','Plaza eye level','Gallery','Hall','Bridge','Square']:
    s.camera=D.objects[name];s.view_settings.exposure={'Monument N':-.87,'Hall':-.48,'South approach':-.9,'Plaza eye level':-1.12}.get(name,-1.45)
    s.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
