from pathlib import Path
import ast
from mathutils import Matrix

root=Path(__file__).parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
assert Path(b.data.filepath).name=='Axis-Riverstone.blend'
verts=[];faces=[];D=b.data;s=b.context.scene;M=D.materials;rng=random.Random(731)

# Weld actual solids, polish the chisel transitions and vary exposed stone at submillimetre scale.
def polish(name,parts,voxel,material,steps,weather):
    bm=bmesh.new()
    for g,matrix in parts:
        local=g.copy();local.transform(matrix);bm.from_mesh(local);D.meshes.remove(local)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    g=D.meshes.new(name);bm.to_mesh(g);bm.free();g.materials.append(M[material]);g.update()
    ob=put(g);b.context.view_layer.objects.active=ob;ob.select_set(True)
    g.remesh_voxel_size=voxel;g.remesh_voxel_adaptivity=.072;g.use_remesh_preserve_volume=True
    b.ops.object.voxel_remesh()
    g=ob.data
    mod=ob.modifiers.new('Worn high points','SMOOTH');mod.factor=.65;mod.iterations=steps;b.ops.object.modifier_apply(modifier=mod.name)
    g=ob.data;bm=bmesh.new();bm.from_mesh(g);erase=[];largest=0
    for seed in bm.verts:
        if seed.tag:continue
        seed.tag=True;q=[seed]
        for v in q:
            for e in v.link_edges:
                n=e.other_vert(v)
                if not n.tag:n.tag=True;q.append(n)
        largest=max(largest,len(q))
        if len(q)<620:erase.extend(q)
    if erase:bmesh.ops.delete(bm,geom=erase,context='VERTS')
    bm.to_mesh(g);bm.free();g.update();n=len(g.vertices)
    xyz=np.empty(n*3,'f');norm=np.empty(n*3,'f');g.vertices.foreach_get('co',xyz);g.vertices.foreach_get('normal',norm)
    u,v,w=xyz.reshape(-1,3).T
    rough=weather*(np.sin(50*u+34*v)*np.cos(65*w-19*u)+.33*np.sin(193*w+124*v)*np.cos(95*u-179*v)+.2*np.sin(417*w+93*u-187*v))
    xyz+=np.repeat(rough,3)*norm;g.vertices.foreach_set('co',xyz);g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool));g.update()
    print('SCULPT',name,len(g.polygons),largest,len(erase),flush=True);assert largest>8000
    ob.select_set(False);D.objects.remove(ob,do_unlink=True);return g

col=D.collections['55 | Jinshui | carved balustrades'];identity=Matrix.Identity(4)
def objects_in(c,key):return [o for o in c.objects if o.name.startswith(key)]
heads=objects_in(col,'Dragon | swept');coils=objects_in(col,'Dragon | openwork');pearls=objects_in(col,'Dragon | flame pearl')
assert len(heads)==len(pearls)==len(coils)==40
for i in range(4):
    a=i*pi/2
    for k in range(3):
        def pt(t):
            q=a+.63*t+.104*k;r=.137+.018*sin(pi*t);return (r*cos(q),r*sin(q),1.17+.091*k+.053*sin(4.56*t+k))
        tube([pt(q) for q in np.linspace(0,1,24)],lambda t:.005+.012*sin(pi*t),9)
for i in range(14):
    a=i*tau/14
    tube([((.072+.021*sin(pi*t))*cos(a+.12*t),(.072+.021*sin(pi*t))*sin(a+.12*t),1.409+t*.115) for t in np.linspace(0,1,18)],lambda t:.01+.013*sin(pi*t),9)
for a in np.linspace(0,tau,13)[:-1]:
    tube([((.137+.017*cos(q))*cos(a+.205*sin(q)),(.137+.017*cos(q))*sin(a+.205*sin(q)),1.136+.022*cos(q)) for q in np.linspace(0,tau,19)],.008,7)
scales=mesh('Dragon | layered cloud collar','Carved limestone')
sculpt=polish('Wangzhu | continuous dragon relief',[(coils[0].data,identity),(heads[0].data,Matrix.Translation((0,-.107,1.411))),(pearls[0].data,Matrix.Translation((0,0,-.017))),(scales,identity)],.00238,'Carved limestone',5,.0011)
for ob in coils:ob.data=sculpt
for ob in heads+pearls:D.objects.remove(ob,do_unlink=True)
for ob in objects_in(col,'Dragon | drilled'):ob.data.materials[0]=M['Stone | deep carved beds']
for ob in objects_in(col,'Lotus | folded'):
    if ob.data.get('ribbed'):continue
    # Spiralling channels converge into the point of the bud.
    rows=[]
    for t in np.linspace(0,1,69):
        r=.012+.154*(sin(pi*t)**.74)*(1.13-.32*t);z=1.145+t*.32
        rows.append([((r-.009*(.5+.5*cos(24*a+19*t))**3*sin(t*pi))*cos(a),(r-.009*(.5+.5*cos(24*a+19*t))**3*sin(t*pi))*sin(a),z) for a in np.linspace(0,tau,193)[:-1]])
    rings(rows);turn(0,0,[(1.092,.138),(1.101,.153),(1.125,.147),(1.145,.122),(1.158,.097),(1.169,.114),(1.185,.127)],48)
    ribbed=mesh('Lotus | spiral incised channels','Marble');ribbed['ribbed']=True
    prev=ob.data
    for copy in list(col.objects):
        if copy.data==prev:copy.data=ribbed
    break

# The earlier figure islands may have shared the caps of adjacent courses. Remove only detached pieces above the hip.
col=D.collections['56 | Eaves | fired ridge sculpture']
g=D.objects['02A | Tile courses and roof crests | Glazed roll'].data
bm=bmesh.new();bm.from_mesh(g);drop=[]
for seed in bm.verts:
    if seed.tag:continue
    seed.tag=True;island=[seed]
    for v in island:
        for e in v.link_edges:
            u=e.other_vert(v)
            if not u.tag:u.tag=True;island.append(u)
    if len(island)>600:continue
    x,y,z=seed.co
    if abs(x)<28 or abs(y)<7:continue
    for W,Y,Z,H,L,stop in [(37,14.5,22,4.35,24,1),(34,11.5,26.2,6.7,28.25,.5)]:
        p=1-abs(y)/Y
        if not .006<p<.35 or abs(abs(x)-(W+(L-W)*p/stop))>.61:continue
        if min(v.co.z for v in island)>Z+H*(.38*p+.62*p*p)+1.55*(1-p/stop)**2+.259:
            drop.extend(island);break
print('Ridge | detached elements',len(drop),flush=True)
if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
bm.to_mesh(g);bm.free();g.update()
heads=objects_in(col,'Ridge | horned ceramic head');assert len(heads)==144
for k in range(9):
    groupobs=objects_in(col,'Ridge guardian | pose '+str(k));assert len(groupobs)==16
    # Different snout, neck and crest proportions along the line of ceramic figures.
    h=.55+.015*(k%4);size=1+.088*sin(k*2.38)
    orient=Matrix.Translation((.124,0,h))@Matrix.Rotation(pi/2,4,'Z')@Matrix.Diagonal((size*(.91+.04*(k%3)),size*(.95+.094*(k%4)),size,1))
    attachments=[(groupobs[0].data,identity),(heads[0].data,orient)]
    for side in (-1,1):
        for i in range(4):
            tube([(.09-.263*t,side*(.056+.045*sin(t*pi)),.442+.026*i+(.118 if k%2==0 else .058)*t*t) for t in np.linspace(0,1,17)],lambda t:.008+.015*sin(pi*t),7)
    if k in (0,3,6):
        for i in range(5):tube([(.071-.012*i-.064*t,0,h+.042+.036*t+.067*sin(pi*t)-.007*i) for t in np.linspace(0,1,17)],lambda t:.026*(1-t)+.004,8)
    attachments.append((mesh('Ridge | folded wings','Imperial yellow | pooled glaze'),identity))
    fired=polish('Glazed ridge | modelled pose '+str(k),attachments,.0042,'Imperial yellow | pooled glaze',4,.00081)
    for ob in groupobs:ob.data=fired
for ob in heads:D.objects.remove(ob,do_unlink=True)

# Create a mineral grain band at a physical scale between the scanned albedo and the micro-normal.
for name in ('Carved limestone','Marble','Lime plaster | gate wall','Red ochre | polished muntins','Lacquer','Imperial yellow | pooled glaze'):
    m=M[name];t=m.node_tree;p=shader(m);albedo=p.inputs[0]
    if not albedo.is_linked:continue
    a=albedo.links[0].from_socket;pos=node(t,'NewGeometry',-1865,-2980).outputs['Position'];isStone=name in ('Carved limestone','Marble')
    n=grain(t,pos,37.14 if isStone else 12.93,-1510,-2827);fine=grain(t,pos,317,-1517,-3184)
    specks=remap(t,fine,.173,.362,.93,0,-1210,-3178);field=remap(t,n,.223,.774,.624 if isStone else .811,1.24,-1210,-2788)
    base=mix(t,.546,a,field,'MULTIPLY',-781,-2847)
    mark=mix(t,specks,base,(.31,.272,.23,1) if isStone else (.62,.525,.468,1),'MULTIPLY',-366,-2944)
    setlink(t,albedo,mark)
    if isStone:
        hollow=node(t,'Bump',46,-2796);hollow.inputs['Strength'].default_value=.52;hollow.inputs['Distance'].default_value=.00075;hollow.invert=True;drive(t,hollow.inputs['Height'],specks)
        drive(t,hollow.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);setlink(t,p.inputs['Normal'],hollow.outputs[0])

# Use cameras with level verticals, with optical shift rather than perspective correction in post.
def rise(name,origin,look,lens_mm,ev):
    eye=V(origin);target=V(look);level=V((target.x,target.y,eye.z));dist=(level-eye).length
    ob=lens(name,eye,level,lens_mm,8.0,ev);ob.data.shift_y=(target.z-eye.z)*lens_mm/(36*dist);return ob
main=rise('Across Jinshui',(-10.35,-99.92,1.58),(.65,-8.9,14.33),29.9,.828)
rise('West embankment',(-32.26,-69.19,1.64),(-1.55,-11.9,12.41),24.19,.84)
rise('Lantern hall',(-23.11,-.616,15.4),(0,.12,16.37),26.3,2.03)
lens('Stone dragon',(-5.816,-56.54,1.97),(-4.586,-55.1,1.74),74,8,.86)
lens('Stonework',(-5.597,-57.11,1.431),(-4.52,-55.714,1.038),51,7.1,.9)
lens('Eave detail',(36.84,-20.76,28.46),(32.375,-9.79,27.865),85,8,.7)
s.camera=main;s.view_settings.exposure=main['exposure_ev'];s.render.resolution_percentage=100
s.render.filepath='//Stills/';s.cycles.samples=128;s.render.image_settings.color_depth='16'
s.render.image_settings.color_mode='RGB';s.render.fps=24
note=D.texts['Material sources'];note.write('\nEvidence checked: Palace Museum journal, u5f9254d1598ec.pdf (pp. 9-10); CNR Gu Jianhua, Tiananmen, 9 April 2021, t20210409_525457907. Sources support the primary bridge counts, 36 front screens, 17 lanterns and lamp diameters, not every ornamental motif or the rear screens.\n')
for screen in D.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='MATERIAL'
b.context.preferences.filepaths.save_version=0;target=root/'Axis-Jinshui.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert len([o for o in s.objects if o.get('bridge')==0])==38
assert len([o for o in s.objects if o.get('bridge') in (-29,-15,15,29)])==136
assert len(D.collections['56 | Eaves | fired ridge sculpture'].objects)==144
assert len(D.collections['21 | Raised characters'].objects)==18 and not D.actions and s.render.engine=='CYCLES'
assert s.camera.name=='Across Jinshui'
print('VERIFIED MASTER',s.render.engine,len(s.objects),len(D.cameras),len(D.images),flush=True)
