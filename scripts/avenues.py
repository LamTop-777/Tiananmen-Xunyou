from pathlib import Path
import ast
from mathutils import Matrix
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(77782);rand=rng.uniform
assert Path(D.filepath).name=='Tiananmen-Spring.blend'
notes=D.texts['Material sources']
col=group('64 | Qianmen | lanes and walled courts')
# Replace only the regular distant southern block meshes, not the two gateways.
for c in list(D.collections):
    if c.name.startswith(('16 | Southern blocks','16 | Last street')):
        for o in list(c.objects):D.objects.remove(o,do_unlink=True)
        D.collections.remove(c)
clay=[M['Clay tile '+str(i)] for i in range(4)];walls=[M['Street masonry '+str(i)] for i in range(5)]
wood=M['Rosewood'];glass=M['Recessed window glass'];brick=M['Blue-grey brick'];stone=M['Limestone trim']
park=skin('Qianmen | garden plots','36462c','6c7040',.69,(.59,.88),.006,('rock_01',5.4))
palette=clay+walls+[wood,glass,brick,stone,park]
ids=[]
def paint(i):ids.extend([i]*(len(faces)-len(ids)))
def batch(label):
    g=mesh(label,palette[0],False)
    for m in palette[1:]:g.materials.append(m)
    assert len(g.polygons)==len(ids);g.polygons.foreach_set('material_index',np.asarray(ids,'i'));ids.clear();return g
def hall(x,y,w,d,h,side,style):
    wall=rng.choice((4,6,8,11,11));r=rng.randrange(4);e=rand(1.27,2.4)
    def place(u,v,z,a,c,t):
        if side:box(x-v,y+u,z,c,a,t)
        else:box(x+u,y+v,z,a,c,t)
    place(0,0,h/2-.05,w,d,h+.16);paint(wall)
    rows=[]
    for z,dx,dy in [(h-.07,w+.82,d+1.16),(h+.16,w+.94,d+1.27),(h+e*.4,w+.44,d*.63),(h+e,w-.13,.16)]:
        rows.append([(x-b*dy/2,y+a*dx/2,z) if side else (x+a*dx/2,y+b*dy/2,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    rings(rows);paint(r)
    place(0,0,h+e+.116,w+.34,.31,.292);paint((r+1)%4)
    if not style:return
    for sign in (-1,1):
        place(sign*w/2,0,h+.26,.28,d+.32,.35);paint(11)
        place(sign*(w*.5+.053),0,h+e+.24,.226,.34,.52);paint(12)
        place(0,sign*(d*.5+.085),h-.28,w,.21,.28);paint(9)
        place(0,sign*(d*.5+.023),h*.56,w-.86,.113,h*.496);paint(10)
        for i in range(1,int(w/2.14)+1):
            place((i/(int(w/2.14)+1)-.5)*w,sign*(d*.5+.14),h*.49,.2,.24,h*.98);paint(9)
    if rng.random()<.38:
        place(w*.31,.67,h+e,.45,.48,1.44);paint(11)
        place(w*.31,.67,h+e+.77,.62,.66,.14);paint(12)

plans=[]
for k in range(24):
    detailed=k<16;courtyard=rng.choice((0,1,2));width=rand(15,21.3)
    hall(0,10.36,width,rand(5.6,7.6),rand(3.35,5.46),False,detailed)
    if courtyard!=1:hall(0,-11.4,rand(11,19),4.84,rand(3.08,4.09),False,detailed)
    for sign in (-1,1):
        if not courtyard or sign<0:hall(sign*8.67,-1.35,rand(9.8,13.8),4.23,rand(2.7,3.8),True,detailed)
        box(sign*11.66,0,1.132,.31,29.6,2.36);box(-sign*6.67,14.68*sign,1.132,10.33,.31,2.36);paint(11)
        box(sign*11.66,0,2.38,.47,29.66,.172);box(-sign*6.67,14.68*sign,2.38,10.49,.46,.16);paint(1)
    if courtyard==1:hall(2,-10.31,4.87,3.37,3.57,False,detailed)
    box(0,0,-.132,23.41,29.47,.24);paint(13 if k%3 else 6)
    box(0,0,-.018,2.65,29.53,.06);paint(4)
    plans.append(batch('Hutong | residential compound '+str(k)))

box(0,-1704,-.25,2460,1600,.32);finish('Qianmen | lanes','Pavement')
groves=[c for c in D.collections if c.name.startswith('Tree source')];assert groves
def plant(x,y,scale):
    o=D.objects.new('Hutong | garden tree',None);col.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=rng.choice(groves)
    o.location=(x,y,-.074);o.rotation_euler.z=rand(0,tau);o.scale=(scale,scale,scale*rand(1,1.59));o.empty_display_size=.1
for sign in (-1,1):
    for band in range(10):
        x0=21+band*104+(37 if band>=3 else 0)
        for row in range(15):
            y0=-927-row*97
            widths=np.array([rand(.69,1.21) for j in range(4)]);widths*=96/widths.sum()
            x=x0
            for w in widths:
                for j in range(3):
                    y=y0-30*j+rand(-.44,.44);u=sign*(x+w/2)
                    if rng.random()<.053:
                        box(u,y,-.062,w,29,.128);paint(13)
                        for count in range(4):plant(u+rand(-6,6),y+rand(-10,10),rand(.68,1.36))
                        continue
                    i=rng.randrange(16) if row<5 and band<5 else rng.randrange(16,24)
                    put(plans[i],(u,y,0),rng.choice((0,pi)),(w/24,.963,rand(.775,1.257)))
                    if rng.random()<.53:plant(u+rand(-3.86,3.86),y+rand(-3,3),rand(.49,1.24))
                x+=w
            if band==0:
                box(sign*16,y0-30,.054,5.9,97,.152);paint(6)
                for j in range(8):plant(sign*15,y0-j*12.1+14,rand(.81,1.22))
                for j in range(5):
                    u=sign*25.66;y=y0+10-j*18.69
                    hall(u,y,17.57,9.56,rand(5.67,8.01),True,2)
if verts:put(batch('Qianmen | shade and shopfronts'))
print('Built southern neighbourhood',len(col.objects),flush=True)

# Recessed strip windows and stepped rooflines on the backs of the street elevations.
col=group('65 | Lateral skyline | return bays')
for c in D.collections:
    if not c.name.startswith('16 | Lateral'):continue
    for o in c.objects:
        if not o.data.materials[0].name.startswith('Street masonry'):continue
        pts=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',pts)
        for block in pts.reshape(-1,8,3):
            low=block.min(axis=0);high=block.max(axis=0);w,d,h=high-low
            if w<32 or d<22 or low[2]>0:continue
            x,y,z=(low+high)/2;z=high[2];sign=1 if x>0 else -1
            if abs(x)>821:continue
            level=max(2,round(z/3.56));tone=rng.randint(4,8);n=rng.randint(5,9)
            for k in range(level):
                Z=z*(k+.5)/level
                box(x,y+d/2+.056,Z,w-2,.153,1.5);box(x+sign*(w/2+.056),y,Z,.153,d-2,1.5);paint(10)
            for j in range(n+1):
                box(x+(w-1.76)*(j/n-.5),y+d/2+.197,z/2,.64,.42,z);paint(tone)
            if rng.random()<.61:
                dx=x+rand(-.27,.27)*w;dy=y+rand(-.19,.19)*d;rise=rand(2.22,5.71)
                box(dx,dy,z+rise/2,w*.318,d*.445,rise);paint(tone)
                box(dx,dy,z+rise+.12,w*.334,d*.46,.26);paint(1)
                for sign2 in (-1,1):box(dx,dy+sign2*d*.223,z+rise*.74,w*.269,.16,.61);paint(10)
            if len(verts)>41000:put(batch('City | returns and clerestories'))
if verts:put(batch('City | returns and clerestories'))

col=group('66 | Square | visitors')
people=[];notes.write('\nVisitors: Mint, CC0 1.0. Static everyday figures for intermediate distances.\n')
for path in sorted((root/'Everyday-CC0').glob('*.glb')):
    before=set(D.objects);images=set(D.images)
    b.ops.import_scene.gltf(filepath=str(path),import_pack_images=True)
    added=set(D.objects)-before;figs=[o for o in added if o.type=='MESH'];assert len(figs)==1
    fig=figs[0];g=fig.data;g.name='Visitor | '+path.stem
    g.transform(fig.matrix_world);g.update()
    pts=np.empty(len(g.vertices)*3,'f');g.vertices.foreach_get('co',pts);pts=pts.reshape(-1,3);lo=pts.min(axis=0);hi=pts.max(axis=0)
    height=1.655 if 'woman' in path.stem or 'female' in path.stem else 1.757
    center=(lo+hi)*.5;center[2]=lo[2];g.transform(Matrix.Scale(height/(hi[2]-lo[2]),4)@Matrix.Translation(-V(center)))
    for image in set(D.images)-images:
        if not image.packed_file:image.pack()
        image.name=path.stem+' | '+image.name
    for m in g.materials:
        m.name='Visitor | '+path.stem;t=m.node_tree;p=shader(m);p.inputs['Specular IOR Level'].default_value=.284
        if p.inputs[0].is_linked:
            src=p.inputs[0].links[0].from_socket;n=node(t,'HueSaturation',-287,279);drive(t,n.inputs['Color'],src)
            jitter=node(t,'ObjectInfo',-1155,754).outputs['Random'];drive(t,n.inputs['Value'],remap(t,jitter,0,1,.74,1.218,-719,574));n.inputs['Saturation'].default_value=.888;setlink(t,p.inputs[0],n.outputs[0])
    for o in added:D.objects.remove(o,do_unlink=True)
    people.append(g);notes.write('https://mint.gg/free-3d-models/'+path.stem+'\n')
assert len(people)>=5;print('CC0 figures',len(people),flush=True)
occupied=[]
def party(x,y,angle):
    pack=rng.sample(people,rng.choice([1,1,2,2,2,3,3,4]))
    for j,g in enumerate(pack):
        offset=(j-.5*len(pack)+.5)*rand(.844,1.16);u=x+cos(angle)*offset+rand(-.19,.19);v=y+sin(angle)*offset+rand(-.19,.19)
        if any(hypot(u-a,v-b0)<.84 for a,b0 in occupied):continue
        if any(hypot(u-c.location.x,v-c.location.y)<10 for c in cameras):continue
        size=rand(.954,1.052);put(g,(u,v,.018),angle+rand(-.66,.66),(size,size,size));occupied.append((u,v))
cameras=[o for o in s.objects if o.type=='CAMERA' and o.location.z<4]
for sign in (-1,1):
    for i in range(25):party(sign*rand(136,149),rand(-391,-217),rng.choice([0,pi]))
    for i in range(36):party(sign*rand(14,99),rand(-378,-235),rand(0,tau))
    for i in range(26):party(sign*rand(24,127),rand(-219,-177),rand(-1,1)+pi)
    for i in range(14):party(sign*rand(58,123),rand(-508,-398),rand(0,tau))
    for i in range(18):party(sign*rand(17,88),rand(-557,-523),rand(0,tau))
print('Visitors',len(occupied),flush=True)
lens('Square | spring light',(84,-294,1.66),(38,-15.8,13.4),88,9,.79)
lens('Square | across the flower beds',(133.87,-302.62,1.34),(7,-454,12.5),67,8,.88)
lens('Qianmen | roofscape',(93,-729,121),(6,-1036,11.57),42,9,.948)
notes.write('Southern courtyards, shopfronts and skyline are contextual, not a cadastral reconstruction.\n')
target=root/'Tiananmen-Avenues.blend';b.context.preferences.filepaths.save_version=0
s.camera=D.objects['Tiananmen | elevation'];s.view_settings.exposure=s.camera['exposure_ev']
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));D=b.data;s=b.context.scene
assert len(D.collections['66 | Square | visitors'].objects)==len(occupied)
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum(o.name.startswith('Petunia | planted globe') for o in s.objects)==18 and not D.actions
print('Reopened',len(s.objects),len(D.images),flush=True)
