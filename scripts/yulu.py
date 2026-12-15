from pathlib import Path
from math import atan,pi,sin,sqrt,tau
import bpy as b
import bmesh
import numpy as np

D=b.data;col=D.collections['55 | Jinshui | carved balustrades']
stone=D.materials['Jinshui | calcite beds']
sculpt=stone.copy();sculpt.name='Yulu | sheltered carving'
t=sculpt.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
occlusion=t.nodes.new('ShaderNodeAmbientOcclusion');occlusion.location=(170,3410)
occlusion.inputs['Distance'].default_value=.054;occlusion.samples=5
wash=t.nodes.new('ShaderNodeMixRGB');wash.location=(470,3100);wash.blend_type='MULTIPLY'
wash.inputs[0].default_value=.72;occlusion.inputs['Color'].default_value=(.792,.752,.694,1)
t.links.new(p.inputs[0].links[0].from_socket,wash.inputs[1]);t.links.new(occlusion.outputs[0],wash.inputs[2])
t.links.new(wash.outputs[0],p.inputs[0])
def crown(y):return .071+.68*sin(pi*(y+61)/28)**2
rail=D.objects['Bridge | handrail and panel 0']
foot=[v for v in rail.data.vertices if v.co.z-crown(v.co.y)<.074]
assert len(foot)==152,len(foot)
for v in foot:v.co.z=crown(v.co.y)-.013
rail.data.update();rail.data.materials[0]=stone

# A continuous carved field on each side. The top and bottom margins sink
# into the backing stone instead of ending in visible, paper-thin petals.
def relief(k):
    rows,cols=124,501
    z,y=np.mgrid[-.137:.137:complex(0,rows),-.595:.595:complex(0,cols)]
    rng=np.random.default_rng(7635+k)
    depth=np.zeros_like(y)
    def carve(h):np.maximum(depth,h,out=depth)
    def scroll(y0,z0,r,sign,turn):
        dy=sign*(y-y0);dz=turn*(z-z0)
        radius=np.hypot(dy,dz);a=np.arctan2(dz,dy)
        u=np.mod(a+pi,2*pi)/tau
        for t in (u,u+1):
            x=(radius-r*(1-.571*t))/.013
            carve(.014*np.clip(1-x*x,0,1)**.64*np.clip(2.1-t,0,1))
            carve(.009*np.exp(-((x-1.36)/.29)**2)*np.clip(1.71-t,0,1))
    for sign in (-1,1):
        for turn in (-1,1):
            scroll(.192*sign,.047*turn,.067,sign,turn)
            for n in range(3):
                u=(sign*y-.098-.114*n)/.157;v=(turn*z-.085+.029*np.sin(3.55*u+.8*n))/.027
                side=np.maximum(.0001,np.sin(np.clip(u,0,1)*pi))**.65
                leaf=np.clip(1-(v/side)**2,0,1)**.63
                vein=.0034*np.exp(-65*v*v)
                carve(((.019-vein)*leaf+.002*np.sin(14*u+5*v)*leaf)*side)
    for j in (-1,0,1):
        y0=.389*j+rng.uniform(-.005,.005);z0=rng.uniform(-.003,.003)
        u=(y-y0)/(1.27+.06*sin(j+k));v=z-z0
        a=np.arctan2(v,u);r=np.hypot(u,v)
        for layer,(n,outer,base,h) in enumerate([(10,.119,.031,.023),(8,.088,.017,.033),(7,.055,.008,.042)]):
            q=a+.125*np.sin(3*a+2*k)+.18*layer+.35*k+.116*j+(r-.047)*(2.74+layer)
            edge=np.mod(q*n/tau+.5,1)*2-1
            l=outer*(1+.045*np.sin(4*q+k)+.044*np.cos(3*q+j)-.169*edge**4-.046*np.cos(12*edge))
            t=np.clip((r-base)/(l-base),0,1)
            fold=np.sin(pi*t)**.62*np.clip(1-abs(edge)**3,0,1)**.51
            curl=(.0049*np.exp(-((t-.86)/.105)**2)-.002*np.cos(edge*14+2*t))*fold
            split=.0046*np.exp(-62*(edge+.082*np.sin(6*t))**2)*fold
            carve(h*fold+curl-split+.006*layer*(1-t))
        carve(.043*np.sqrt(np.clip(1-(r/.023)**2,0,1)))
        for l in range(12):
            p=l*tau/12
            d=np.hypot(u-.021*np.cos(p),v-.021*np.sin(p))
            carve(.038*np.sqrt(np.clip(1-(d/.0068)**2,0,1)))
    border=np.minimum(.595-abs(y),.137-abs(z))
    depth*=np.clip(border/.017,0,1)
    depth+=.0015*np.sin(247*y-43*z)*np.sin(137*z+np.cos(71*y))*np.clip(depth/.017,0,1)
    depth+=.0039*np.exp(-((border-.005)/.0029)**2)
    for axis in (0,1,0,1):
        depth=.52*depth+.24*(np.roll(depth,1,axis)+np.roll(depth,-1,axis))
    x=.0581+depth
    xyz=np.concatenate([np.stack((x*sign,y,z),axis=-1).reshape(-1,3) for sign in (1,-1)])
    ids=np.arange(rows*cols,dtype='i').reshape(rows,cols)[:-1,:-1].ravel()
    quads=np.stack([ids,ids+1,ids+cols+1,ids+cols],axis=1)
    faces=np.concatenate((quads,quads[:,::-1]+rows*cols))
    g=D.meshes.new('Yulu | cut peonies '+str(k));g.materials.append(sculpt)
    g.vertices.add(len(xyz));g.vertices.foreach_set('co',xyz.astype('f').ravel())
    g.loops.add(faces.size);g.loops.foreach_set('vertex_index',faces.ravel())
    g.polygons.add(len(faces));g.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype='i'))
    g.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));g.update(calc_edges=True)
    assert not g.validate() and depth.max()<.061
    return g

panels=[o for o in col.objects if o.get('bridge')==0];assert len(panels)==38
forms=[relief(k) for k in range(4)]
for o in panels:
    i=o['station'];width=28/19;y=-61+i*width
    slope=(crown(y+width)-crown(y))/width
    o.data=forms[(i*3+int(o.location.x>0))%4];o.location.z+=.462
    o.rotation_euler=(atan(slope),0,0);o.scale=(1,(width-.283)/1.19*sqrt(1+slope*slope),1)

# Preserve the existing welded carving. The former eye, nostril and mouth
# were independent beads and wire; recess them into the same marble instead.
dragons=[o for o in col.objects if o.name.startswith('Dragon | openwork')]
beads=[o for o in col.objects if o.name.startswith('Dragon | drilled')]
assert len(dragons)==len(beads)==40 and len({o.data for o in dragons})==1
def chisel(k):
    g=dragons[0].data.copy();g.name='Yulu | carved brow and cloud '+str(k)
    g.materials[0]=sculpt
    bm=bmesh.new();bm.from_mesh(g)
    for step in (0,1):
        region=[]
        for edge in bm.edges:
            pt=edge.verts[0].co
            if pt.y<-.165 and abs(abs(pt.x)-.053)<.037 and abs(pt.z-1.433)<.033 and edge.calc_length()>.00092:
                region.append(edge)
        bmesh.ops.subdivide_edges(bm,edges=region,cuts=1,use_grid_fill=True)
    bm.to_mesh(g);bm.free();g.update()
    a=np.empty((len(g.vertices),3),'f');g.vertices.foreach_get('co',a.ravel())
    x,y,z=a.T;f=np.abs(x);e=f-.053;v=z-1.433
    front=np.clip((-y-.172)*51,0,1)
    ring=np.hypot(e,v*1.17+e*.165)
    lid=.0068*np.exp(-((ring-.016)/.0028)**2)-.0042*np.exp(-((ring-.021)/.0048)**2)
    pupil=np.hypot(e+.0011,v-.0002)
    iris=.0048*np.exp(-((pupil-.0091)/.00165)**2)+.0095*np.exp(-(pupil/.0036)**2)-.004*np.exp(-(pupil/.012)**2)
    dy=(lid+iris)*front
    muzzle=np.clip((-y-.219)*38,0,1)
    nostril=np.hypot((f-.028)*.86,z-1.425+.3*(f-.028))
    dy+=muzzle*(.011*np.exp(-(nostril/.006)**2)-.003*np.exp(-((nostril-.011)/.003)**2))
    mouth=z-1.376+.006*np.cos(x*54)
    dy+=muzzle*.009*np.exp(-(mouth/.0031)**2)*np.clip((.067-f)/.019,0,1)
    # A dozen shallow flutes turn into the base of the curling mane.
    side=np.clip((f-.052)/.03,0,1)*np.clip((.151-f)/.024,0,1)
    strands=np.sin(393*z+23*np.sin(13*y)+31*f+.91*k)
    grooves=.00187*(.5+.5*strands)**4*np.exp(-((z-1.404)/.049)**2)*side
    a[:,0]-=np.sign(x)*grooves
    a[:,1]+=dy
    change=np.clip((z-1.28)/.16,0,1)
    theta=change*(-.064+.049*k+.039*np.sin((z-1.23)*16+k))
    x0=x.copy();y0=y.copy();x[:]=x0*np.cos(theta)-y0*np.sin(theta)
    y[:]=y0*np.cos(theta)+x0*np.sin(theta)
    z+=change*(.0049*np.sin(11*x+13*y+k)+.0026*(k-1.5))
    assert np.isfinite(a).all()
    g.vertices.foreach_set('co',a.ravel());g.update()
    return g
masters=[chisel(k) for k in range(4)]
for o in dragons:
    idx=round((o.location.y+61)*19/28);o.data=masters[(idx*3+int(o.location.x>0))%4]
for o in beads:D.objects.remove(o,do_unlink=True)
print('YULU',len(foot),len(panels),len(dragons),len(masters[0].polygons),flush=True)
