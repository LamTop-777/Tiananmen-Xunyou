from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;M=D.materials;s=b.context.scene;verts=[];faces=[]
assert Path(D.filepath).name=='Tiananmen-Yanduan.blend'
col=group('92 | Guancheng | reception and bridge finishes')
rng=random.Random(12981)

def channel(socket):
    return socket.links[0].from_socket if socket.is_linked else socket.default_value

def leaf_surface(k,low,high):
    m=new('Leaves | veined blade '+str(k),high,.51);p=shader(m);t=m.node_tree
    uv=node(t,'TexCoord',-1660,229).outputs['UV']
    xy=node(t,'SeparateXYZ',-1365,708);drive(t,xy.inputs[0],uv)
    stripe=grain(t,mapped(t,uv,(17,.79,1),-1420,82),5.3,-1160,24)
    wax=grain(t,mapped(t,uv,(1.74,6.28,1),-1420,-331),2.9,-1194,-351)
    light=remap(t,stripe,.27,.73,.04,.99,-896,308)
    ground=mix(t,light,rgb(low),rgb(high),'MIX',-645,390)
    a=node(t,'Math',-1197,725);a.operation='SUBTRACT';drive(t,a.inputs[0],xy.outputs[0]);a.inputs[1].default_value=.5
    dist=node(t,'Math',-958,749);dist.operation='ABSOLUTE';drive(t,dist.inputs[0],a.outputs[0])
    rib=remap(t,dist.outputs[0],.003,.031,.58,0,-675,710)
    ground=mix(t,rib,ground,rgb('95a55c'),'MIX',-395,586)
    dry=remap(t,xy.outputs[1],.948+.009*k,.999,0,.49,-477,963)
    ground=mix(t,dry,ground,rgb('9d7c37'),'MIX',-82,500)
    setlink(t,p.inputs[0],ground);p.inputs['Specular IOR Level'].default_value=.33
    setlink(t,p.inputs['Roughness'],remap(t,wax,.29,.74,.31,.59,-475,-186))
    bump=node(t,'Bump',-247,-509);drive(t,bump.inputs['Height'],stripe)
    bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.00035
    drive(t,p.inputs['Normal'],bump.outputs[0]);tr=node(t,'BsdfTranslucent',192,-274);drive(t,tr.inputs[0],ground)
    q=node(t,'MixShader',522,204);q.inputs[0].default_value=.29
    drive(t,q.inputs[1],p.outputs[0]);drive(t,q.inputs[2],tr.outputs[0]);setlink(t,t.nodes['Material Output'].inputs[0],q.outputs[0])
    return m

def blades(mat,age,number):
    tex=[];rand=rng.uniform
    for j in range(24):
        az=j*2.39996+age*1.91+rand(-.25,.25)
        side=V((-sin(az),cos(az),0));front=V((cos(az),sin(az),0));up=V((0,0,1))
        length=rand(.56,.94)-age*.045;maxangle=rand(1.33,2.33)+.25*age
        width=rand(.028,.059);sway=rand(-.127,.127);twist=rand(-.79,.79)
        phase=rand(0,tau);base=rand(.032,.119)+age*.025
        c=front*base+up*.307
        for i in range(51):
            u=i/50;angle=.037+maxangle*u**1.72
            if i:
                mid=.037+maxangle*((i-.5)/50)**1.72
                c+=length/50*(front*sin(mid)+up*cos(mid))+side*(sway*(2*i-1)/2500)
            w=width*(.15*(1-u)+.91*sin(pi*u**1.37)**.61+.004)
            normal=up*sin(angle)-front*cos(angle);roll=u*twist+.078*sin(7*u+phase)
            right=side*cos(roll)+normal*sin(roll);d=normal*cos(roll)-side*sin(roll)
            for j0,v in enumerate((-1,-.82,-.57,-.31,-.09,-.026,0,.026,.09,.31,.57,.82,1)):
                wrinkle=sin(21*u+phase+v)*u**1.32
                depth=.176*v*v+.071*exp(-abs(v)*38)+.069*wrinkle*abs(v)**3
                verts.append(c+w*(right*v*(1+.034*wrinkle)+d*depth));tex.append(((v+1)/2,u))
                n=len(verts)-1
                if i and j0:faces.append((n-14,n-1,n,n-13))
    g=mesh('Planter | curved blade '+str(number),mat,True)
    uv=g.uv_layers.new(name='Veins');idx=np.empty(len(g.loops),'i');g.loops.foreach_get('vertex_index',idx)
    uv.data.foreach_set('uv',np.asarray(tex,'f')[idx].ravel());g.update()
    return g

pots=D.collections['72 | Reception | glazed planters']
for k,(lo,hi) in enumerate((('25451b','5b7928'),('192f19','50682a'),('142417','465b23'))):
    mat=leaf_surface(k,lo,hi);models=[blades(mat,k,k*3+j) for j in range(3)]
    plants=[o for o in pots.objects if o.name.startswith('Planter | arching leaves '+str(k))]
    assert len(plants)==8
    for j,o in enumerate(plants):
        o.data=models[(j+k)%3];o.rotation_euler.z+=rng.uniform(-.85,.85)
print('FOLIAGE',len(plants)*3*24,'BLADES',flush=True)

# Cobalt follows the thrown profile in local metres, without moving the rim,
# cup foot or saucer. The rim and cup already share the same transform.
seats=D.collections['71 | Reception | carved seating']
cupset=[o for o in seats.objects if o.name.startswith('Tea stand | lidded cup')]
assert len(cupset)==38
cobalt=skin('Cobalt | washed blue','163253','40749c',235,(.178,.25),.000018)
shader(cobalt).inputs['Coat Weight'].default_value=.33
for r,z,thick in ((.0342,.685,.00051),(.0351,.688,.00032),(.0635,.766,.00061),(.0641,.769,.00027),(.0169,.8294,.00032),(.1042,.6779,.00044)):
    tube([(r*cos(a),r*sin(a),z) for a in np.linspace(0,tau,113)],thick,7)
for j in range(18):
    q=j*tau/18
    for side in (-1,1):
        line=[]
        for t in np.linspace(0,1,22):
            r=.023+.032*t;z=.808-(r-.022)*.25 if r<=.042 else .803-(r-.042)*.4
            a=q+side*.084*sin(pi*t);line.append((r*cos(a),r*sin(a),z+.00008))
        tube(line,lambda t:.00022+.00025*sin(pi*t),6)
    line=[]
    for t in np.linspace(0,1,26):
        a=q+t*tau/18;z=.759+.0027*sin(2*pi*t);r=.0388+.024*(z-.704)/.059+.00004
        line.append((r*cos(a),r*sin(a),z))
    tube(line,.00046,6)
    a=q+.023;bead((.0606*cos(a),.0606*sin(a),.7576),(.00076,.00076,.00091),7)
dec=mesh('Tea | brushed cobalt sprig',cobalt)
for o in cupset:
    detail=put(dec);detail.parent=o;detail.rotation_euler.z=rng.random()*tau
print('PORCELAIN',len(cupset),flush=True)

# Isolate the material adjustments to walkers on the bridges and at the
# southern gates. Leave the original shared data on the distant square.
edited={};total=0
for name in ('78 | Jinshui | crossing the bridges','75 | Gate | side passage visitors'):
    for o in D.collections[name].objects:
        if o.type!='MESH' or not o.data.name.startswith('Visitor | '):continue
        for slot in o.material_slots:
            src=slot.material
            if src not in edited:
                m=src.copy();m.name='Near | '+src.name;edited[src]=m;t=m.node_tree;p=shader(m)
                pos=node(t,'TexCoord',-2111,3117).outputs['Generated']
                z=node(t,'SeparateXYZ',-1889,3794);drive(t,z.inputs[0],pos)
                hem=remap(t,z.outputs[2],.17,.31,0,1,-1521,3893)
                collar=remap(t,z.outputs[2],.79,.873,1,0,-1507,3655)
                cloth=mix(t,1,hem,collar,'MULTIPLY',-1244,3720)
                coord=mapped(t,pos,(.63,.58,1.71),-1859,2966)
                yarn=grain(t,coord,231,-1625,2871);fold=grain(t,mapped(t,pos,(1,1,.44),-1873,2464),28,-1618,2450)
                fleck=remap(t,yarn,.25,.76,.58,1.13,-1325,2958)
                mask=mix(t,.61,fleck,remap(t,fold,.262,.748,.6,1.094,-1281,2472),'MULTIPLY',-1053,2660)
                setlink(t,p.inputs[0],mix(t,cloth,channel(p.inputs[0]),mask,'MULTIPLY',-720,3125))
                rough=p.inputs['Roughness'];setlink(t,rough,mix(t,cloth,channel(rough),.744,'MIX',-483,2950))
                bump=node(t,'Bump',-627,2388);bump.inputs['Distance'].default_value=.00039;bump.inputs['Strength'].default_value=.47
                drive(t,bump.inputs['Height'],yarn)
                if p.inputs['Normal'].is_linked:drive(t,bump.inputs['Normal'],channel(p.inputs['Normal']))
                setlink(t,p.inputs['Normal'],bump.outputs[0]);p.inputs['Specular IOR Level'].default_value=.23
            slot.link='OBJECT';slot.material=edited[src];total+=1
print('STREET',len(edited),total,flush=True)
assert len(edited)==14 and total==72
assert all(slot.link=='DATA' or not slot.material.name.startswith('Near | ') for o in D.collections['66 | Square | visitors'].objects for slot in o.material_slots)

# The former black pore mask had the same density on the top faces and in
# the folds. Soften the ink-like flecks; keep their physical relief.
stone=M['Shishi | Jinshui weathered grey-green stone'];tree=stone.node_tree
pores=next(n for n in tree.nodes if n.type=='VALTORGB' and abs(n.color_ramp.elements[0].position-.308)<.001)
pores.color_ramp.elements[0].color=(.335,.353,.328,1)
pores.color_ramp.elements[1].position=.418
