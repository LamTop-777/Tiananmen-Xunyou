import bpy as b
import numpy as np
from math import tau

D=b.data;s=b.context.scene

def positions(g):
    a=np.empty((len(g.vertices),3),'f');g.vertices.foreach_get('co',a.ravel());return a

# Smooth each angular sample of the pinched edge and carry the same shift
# onto its welt and stitches. Keep the underside and the seating line fixed.
for back in (False,True):
    for i in range(12):
        label='Hall grain | '+('Back ' if back else 'Seat ')+str(i)
        g=D.meshes[label];raw=positions(g).reshape(31,208,3)
        axis=1 if back else 2
        original=raw[:,:,axis].copy();fair=original.copy()
        for repeat in range(4):
            fair=.46*fair+.27*(np.roll(fair,1,1)+np.roll(fair,-1,1))
        strength=np.clip((raw[:,:,2]-(.647 if back else .542))*27,0,1)
        delta=(fair-original)*strength*.82
        assert abs(delta).max()<.01
        raw[:,:,axis]+=delta;g.vertices.foreach_set('co',raw.ravel());g.update()
        cord=D.meshes[label+' | cord'];points=positions(cord).reshape(208,10,3)
        points[:,:,axis]+=delta[11,:,None];cord.vertices.foreach_set('co',points.ravel());cord.update()
        seam=D.meshes[label+' | stitches'];pts=positions(seam).reshape(-1,20,3)
        ring=raw[16].copy();ring[:,axis]=original[16]
        length=np.linalg.norm(np.roll(ring,-1,0)-ring,axis=1)
        cum=np.r_[0,np.cumsum(length)];at=(np.arange(len(pts))+.5)*cum[-1]/len(pts)
        corrections=np.interp(at,cum,np.r_[delta[16],delta[16,0]])
        pts[:,:,axis]+=corrections[:,None];seam.vertices.foreach_set('co',pts.ravel());seam.update()

def dyed(i,tone):
    m=D.materials.new('Suiluo | silk dye '+str(i));t=m.node_tree
    p=t.nodes['Principled BSDF'];p.inputs[0].default_value=(*tone,1)
    p.inputs['Specular IOR Level'].default_value=.182
    p.inputs['Roughness'].default_value=.587;p.inputs['Sheen Weight'].default_value=.213
    p.inputs['Sheen Roughness'].default_value=.538
    p.inputs['Sheen Tint'].default_value=(.48,.163,.098,1)
    return m
palette=[dyed(i,c) for i,c in enumerate([(.186,.008,.004),(.286,.014,.006),(.405,.021,.009),
                                       (.508,.039,.011),(.291,.016,.011),(.445,.177,.033)])]

# Split each rope into a core plus six loosely twisted companions. Curves
# and wind samples are taken from the existing base, not an evaluated frame.
def split(o,index):
    old=o.data;original=positions(old)[:17750].reshape(355,10,5,3).mean(axis=2)
    rng=np.random.default_rng(4021+index)
    n=355*7;rows=22;side=4
    q=np.linspace(0,9,rows,dtype='f');i=np.minimum(q.astype(int),8);v=(q-i)[None,:,None]
    a=original[:,np.maximum(i-1,0)];c=original[:,i];d=original[:,i+1];e=original[:,np.minimum(i+2,9)]
    guide=c+.5*v*((d-a)+v*(2*a-5*c+4*d-e+v*(3*(c-d)+e-a)))
    guides=np.repeat(guide,7,axis=0);t=np.linspace(0,1,rows)[None,:]
    k=(np.arange(n)%7)[:,None]
    twist=np.repeat(rng.uniform(-5.6,5.6,(355,1)),7,axis=0)
    roots=np.repeat(rng.uniform(0,tau,(355,1)),7,axis=0)
    phase=rng.uniform(0,tau,(n,1));angle=roots+k*tau/6+twist*t+.14*np.sin(11*t+phase)
    width=np.where(k==0,.00024,.00259)*rng.uniform(.75,1.23,(n,1))
    fan=t**3.6*rng.uniform(.0015,.0134,(n,1));r=width*(1-.24*t)+fan
    guides[:,:,0]+=r*np.cos(angle)+.00195*t*np.sin(15*t+phase)
    guides[:,:,1]+=r*np.sin(angle)+.00135*t*np.sin(11*t+phase+.3)
    guides[:,:,2]+=t*t*rng.uniform(-.027,.031,(n,1))
    rad=rng.uniform(.00074,.00147,(n,1))*(1-.13*t-.825*t**6)
    theta=np.arange(side)*(-tau/side)+phase[:,:,None]+.36*t[:,:,None]
    points=np.tile(guides[:,:,None,:],(1,1,side,1))
    points[:,:,:,0]+=rad[:,:,None]*np.cos(theta);points[:,:,:,1]+=rad[:,:,None]*np.sin(theta)
    points=points.reshape(-1,3).astype('f')
    ids=np.arange(len(points),dtype='i').reshape(n,rows,side)
    a=ids[:,:-1];c=np.roll(a,-1,axis=2)
    walls=np.stack((a,c,c+side,a+side),axis=-1).reshape(n,-1,4)
    faces=np.concatenate((walls,ids[:,0:1,::-1],ids[:,-1:,:]),axis=1)
    g=D.meshes.new('Suiluo | split tassel '+str(index));g.vertices.add(len(points))
    g.vertices.foreach_set('co',points.ravel());g.loops.add(faces.size);g.loops.foreach_set('vertex_index',faces.ravel())
    g.polygons.add(faces.size//4);g.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype='i'))
    for m in palette:g.materials.append(m)
    shade=rng.choice(6,n,p=(.126,.228,.286,.163,.183,.014))
    g.polygons.foreach_set('material_index',np.repeat(shade,faces.shape[1]).astype('i'))
    g.polygons.foreach_set('use_smooth',np.ones(faces.size//4,bool));g.update(calc_edges=True)
    assert not g.validate() and np.isfinite(points).all()
    o.data=g;o.shape_key_add(name='Basis',from_mix=False)
    v=np.clip((17.815-points[:,2])/.74,0,1.16)
    for j in range(2):
        shape=o.shape_key_add(name='Crosswind '+str(j+1),from_mix=False);live=points.copy()
        live[:,0]+=(.032 if j==0 else .009)*v**1.72*np.cos((j+1.16)*3.55*v+.22*index)
        live[:,1]+=.014*v*v*np.sin(4*v+j*1.8)
        shape.data.foreach_set('co',live.ravel());shape.slider_min=-1
        shape.driver_add('value').driver.expression=f'sin(frame*{(.121,.197)[j]}+{.913*index+1.73*j})'
    assert np.array_equal(points[v==0],live[v==0]) and np.count_nonzero(v==0)==4*n
    print('SUILUO',index,len(points),len(g.polygons),flush=True)

for i in range(8):split(D.objects['Tassel | spun silk '+str(i+1)],i)
D.objects['Jinxiu | outside fringe']['exposure_ev']=1.247
s.frame_set(1);b.context.view_layer.update()
