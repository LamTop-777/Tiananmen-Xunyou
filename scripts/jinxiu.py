from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials

def coords(g):
    p=np.empty((len(g.vertices),3),'f');g.vertices.foreach_get('co',p.ravel());return p

# The seam and both strands of stitching follow the same local displacement.
def gather(points,back,k):
    x,y,z=points.T
    v=z-.903 if back else y+.015
    w,h=(.301,.305) if back else (.341,.322)
    rng=np.random.default_rng(6245+23*k+int(back))
    p=4.07 if back else 4.76
    rho=((np.abs(x)/w)**p+(np.abs(v)/h)**p)**(1/p)
    a=np.arctan2(v/h,x/w);d=1-rho
    if back:
        show=np.clip((.293+.114*(z-.914)-y)/.061,0,1)*np.clip((z-.644)*22,0,1)
        trough=-.012*np.exp(-((x+.056*np.cos(k))/.168)**2-((v+.091)/.127)**2)
    else:
        show=np.clip((z-.537)/.033,0,1)*np.clip((.172-y)*12,0,1)
        trough=-.009*np.exp(-((x+.035*np.sin(k))/.167)**2-((v-.016)/.175)**2)
    pull=np.zeros_like(x)
    for corner in np.arange(4)*pi/2+pi/4:
        for j in range(5):
            phi=corner+rng.uniform(-.41,.41)
            bend=rng.uniform(-.61,.61)*d+rng.uniform(-1.42,1.42)*d*d
            q=(a-phi+bend+pi)%tau-pi
            q/=rng.uniform(.024,.043)+.046*np.maximum(d,0)
            fade=np.exp(-((d-.109)/rng.uniform(.11,.258))**2)
            pull+=(q*q-.91)*np.exp(-.6*q*q)*fade*rng.uniform(.0026,.0061)
    low=.0028*np.sin(26*v+2.73*np.cos(13*x+k)+k)*np.exp(-((rho-.72)/.34)**2)
    offset=show*(trough+low+pull)
    if back:y-=offset
    else:z+=offset
    return np.max(abs(offset))

peak=0
for k in range(12):
    for back in (False,True):
        label='Hall grain | '+('Back ' if back else 'Seat ')+str(k)
        for suffix in ('',' | cord',' | stitches'):
            g=D.meshes[label+suffix];a=coords(g);before=a.copy()
            peak=max(peak,gather(a,back,k))
            fixed=before[:,2]<(.644 if back else .537)
            assert np.array_equal(a[fixed],before[fixed])
            g.vertices.foreach_set('co',a.ravel());g.update()
assert .008<peak<.031
print('SILK SEAMS',72,'matched meshes, peak change',peak,flush=True)

def source(p,key):return p.inputs[key].links[0].from_socket

# Pores, rays and worn highlights follow the UVs of each separate cut of wood.
wood=M['Hall grain | Waxed rosewood'];t=wood.node_tree;p=shader(wood)
uv=node(t,'UVMap',-3030,2280);uv.uv_map='Cut timber'
seed=node(t,'ObjectInfo',-3040,2730).outputs['Random']
start=node(t,'VectorMath',-2780,2360);start.operation='ADD'
drive(t,start.inputs[0],uv.outputs[0]);drive(t,start.inputs[1],seed)
board=start.outputs[0]
bend=grain(t,mapped(t,board,(1.2,.21,1),-2530,2780),7.2,-2320,2800)
bias=mapped(t,bend,(.042,.0009,0),-2100,2810)
shift=node(t,'VectorMath',-1830,2450);shift.operation='ADD'
drive(t,shift.inputs[0],board);drive(t,shift.inputs[1],bias)
woodpos=shift.outputs[0]
grainline=grain(t,mapped(t,woodpos,(1,.064,1),-1560,2750),92,-1340,2710)
vessel=grain(t,mapped(t,woodpos,(1,.119,1),-1560,2070),331,-1330,2050)
dark=remap(t,vessel,.256,.439,.278,1.044,-1070,2040)
pale=remap(t,grainline,.272,.723,.59,1.68,-1070,2710)
varnish=mix(t,.77,pale,dark,'MULTIPLY',-713,2310)
figure=mix(t,.88,source(p,0),varnish,'MULTIPLY',-371,2420)
amber=mix(t,.74,figure,(1.137,1.038,.938,1),'MULTIPLY',-93,2390)
setlink(t,p.inputs[0],amber)
setlink(t,p.inputs['Roughness'],mix(t,.57,source(p,'Roughness'),remap(t,vessel,.28,.69,.562,.272,-449,1680),'MIX',140,1820))
p.inputs['Coat Weight'].default_value=.178;p.inputs['Coat IOR'].default_value=1.452
setlink(t,p.inputs['Coat Roughness'],remap(t,grainline,.254,.752,.183,.363,133,1550))
fibre=node(t,'Bump',273,1180);fibre.inputs['Distance'].default_value=.00029
fibre.inputs['Strength'].default_value=.34
drive(t,fibre.inputs['Normal'],source(p,'Normal'));drive(t,fibre.inputs['Height'],dark)
setlink(t,p.inputs['Normal'],fibre.outputs[0])
wood['fitted_pores']=True

silk=M['Hall grain | Silk | scattered florets'];t=silk.node_tree;p=shader(silk)
uv=node(t,'UVMap',-2260,2310);uv.uv_map='Silk repeat'
phase=node(t,'ObjectInfo',-2300,2940).outputs['Random']
warp=grain(t,mapped(t,uv.outputs[0],(1,.092,1),-1920,2450),124,-1640,2450)
weft=grain(t,mapped(t,uv.outputs[0],(.137,1,1),-1920,1920),158,-1640,1920)
light=remap(t,warp,.24,.75,.694,1.27,-1250,2360)
cross=remap(t,weft,.28,.72,.775,1.214,-1240,1810)
texture=mix(t,.632,light,cross,'MULTIPLY',-974,2150)
slub=mix(t,.8,source(p,0),texture,'MULTIPLY',-712,2160)
dye=mix(t,phase,(.863,.946,1.21,1),(.997,1.064,1.34,1),'MIX',-1185,2890)
setlink(t,p.inputs[0],mix(t,1,slub,dye,'MULTIPLY',-369,2490))
p.inputs['Sheen Weight'].default_value=.287;p.inputs['Sheen Roughness'].default_value=.513
p.inputs['Specular IOR Level'].default_value=.302
setlink(t,p.inputs['Roughness'],mix(t,.29,source(p,'Roughness'),remap(t,warp,.28,.74,.72,.38,-400,1705),'MIX',-51,1750))
fibre=node(t,'Bump',272,1350);fibre.inputs['Strength'].default_value=.396;fibre.inputs['Distance'].default_value=.00042
drive(t,fibre.inputs['Height'],texture);drive(t,fibre.inputs['Normal'],source(p,'Normal'))
setlink(t,p.inputs['Normal'],fibre.outputs[0])

# Preserve the measured strand roots and original wind curvature. Separate
# finer split fibres taper and slip free only near the cut end of each cord.
def fringe(old,exterior,k):
    rows=10 if exterior else 9
    xyz=coords(old).reshape(-1,rows,5,3);centres=xyz.mean(axis=2);n=len(xyz)
    rng=np.random.default_rng(49972+k)
    v=np.linspace(0,1,rows)[None,:];f=np.linspace(0,1,5,endpoint=False)[None,None,:]*tau
    phase=rng.uniform(0,tau,(n,1));base=.00448 if exterior else .00215
    r=base*rng.uniform(.79,1.08,(n,1))*(1-.18*v-.775*v**4)
    centres[:,:,2]-=v**3*rng.uniform(-.012,.025,(n,1))
    centres[:,:,0]+=.0036*v**2*np.sin(phase+7*v)
    centres[:,:,1]+=.0021*v**2*np.cos(phase+9*v)
    loops=[];polys=[];materials=[];offset=0
    original=np.empty(len(old.polygons),'i');old.polygons.foreach_get('material_index',original)
    original=original.reshape(n,-1)[:,0]
    def emit(path,rad,theta,slots):
        nonlocal offset
        tube=np.tile(path[:,:,None,:],(1,1,5,1))
        angle=f+theta[:,:,None]
        tube[:,:,:,0]+=rad[:,:,None]*np.cos(angle)
        tube[:,:,:,1]-=rad[:,:,None]*np.sin(angle)
        loops.append(tube.reshape(-1,3))
        indices=np.arange(tube.size//3,dtype='i').reshape(n,-1,5)+offset
        a=indices[:,:-1];c=np.roll(a,-1,axis=2)
        polys.append(np.stack((a,c,c+5,a+5),axis=-1).reshape(-1,4))
        materials.append(np.repeat(slots,5*(path.shape[1]-1)));offset+=tube.size//3
    emit(centres,r,phase+v*.91,original)
    for direction in (-1,1):
        length=6;u=np.linspace(0,1,length)[None,:]
        path=centres[:,-length:].copy();angle=phase+direction*(1.24+1.78*u)+.21*np.sin(9*u+phase)
        d=r[:,-length:]*.68+u**3*rng.uniform(.0026,.0091,(n,1))
        path[:,:,0]+=np.cos(angle)*d;path[:,:,1]+=np.sin(angle)*d
        path[:,:,2]-=u**3*rng.uniform(-.009,.023,(n,1))
        emit(path,base*rng.uniform(.136,.238,(n,1))*(1-.88*u**2),angle,original)
    xyz=np.vstack(loops);quads=np.vstack(polys)
    g=D.meshes.new('Jinxiu | split thread '+str(k));g.vertices.add(len(xyz))
    g.vertices.foreach_set('co',xyz.ravel());g.loops.add(quads.size);g.loops.foreach_set('vertex_index',quads.ravel())
    g.polygons.add(len(quads));g.polygons.foreach_set('loop_start',np.arange(0,quads.size,4,dtype='i'))
    for mat in old.materials:g.materials.append(mat)
    g.polygons.foreach_set('material_index',np.concatenate(materials).astype('i'))
    g.polygons.foreach_set('use_smooth',np.ones(len(quads),bool));g.update(calc_edges=True)
    assert not g.validate()
    return g

indoor=[o for o in s.objects if o.name.startswith('Hall | twisted fringe ')]
outside=[D.objects['Tassel | spun silk '+str(k+1)] for k in range(8)]
shared={}
for o in outside+indoor:
    if o.data not in shared:shared[o.data]=fringe(o.data,o in outside,len(shared))
    o.data=shared[o.data]
assert len(shared)==14 and len(indoor)==104
for k,o in enumerate(outside):
    base=o.shape_key_add(name='Basis',from_mix=False);xyz=coords(o.data)
    v=np.clip((17.815-xyz[:,2])/.74,0,1.16)
    for j in range(2):
        key=o.shape_key_add(name='Crosswind '+str(j+1),from_mix=False);live=xyz.copy()
        live[:,0]+=(.032 if j==0 else .009)*v**1.72*np.cos((j+1.16)*3.55*v+.22*k)
        live[:,1]+=.014*v*v*np.sin(4*v+j*1.8)
        key.data.foreach_set('co',live.ravel());key.slider_min=-1
        driver=key.driver_add('value').driver;driver.expression=f'sin(frame*{(.121,.197)[j]}+{.913*k+1.73*j})'
    assert not np.any((live-xyz)[v==0])
print('SPLIT FRINGE',len(shared),len(indoor),len(outside),flush=True)
lens('Jinxiu | silk against rosewood',(7.54,-.864,14.919),(8.94,-.205,14.599),53,7.1,2.13)
lens('Jinxiu | outside fringe',(-27.18,-13.53,16.392),(-28.02,-12.238,17.385),57,8,1.02)
s.frame_set(1);b.context.view_layer.update()
