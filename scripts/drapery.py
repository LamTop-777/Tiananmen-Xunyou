from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(9081)
assert Path(D.filepath).name=='Tiananmen-Afternoon.blend'
col=D.collections['80 | Monument | stonework and gilding']
stone=M['Stele | stone flowers'];p=shader(stone);t=stone.node_tree
geo=node(t,'NewGeometry',-1733,2734).outputs['Position']
striae=grain(t,mapped(t,geo,(4.6,4.7,1.09),-1452,2752),61,-1220,2705)
pores=grain(t,geo,152,-1222,2161)
vein=mix(t,.46,striae,pores,'MIX',-841,2660)
chisel=node(t,'Bump',-496,2355);chisel.inputs['Strength'].default_value=.41;chisel.inputs['Distance'].default_value=.00091
drive(t,chisel.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);drive(t,chisel.inputs['Height'],vein);setlink(t,p.inputs['Normal'],chisel.outputs[0])
tone=remap(t,vein,.25,.72,.707,1.118,-497,2791)
setlink(t,p.inputs[0],mix(t,1,p.inputs[0].links[0].from_socket,tone,'MULTIPLY',-270,2984))
def drape(u,v):
    rows=[]
    for j in range(129):
        f=j/128;fall=sin(pi*f);x=u+(v-u)*f
        upper=.318-.438*fall**.83+.018*sin(2*pi*f)
        width=.135+.451*fall**.63
        def point(h):
            wave=h*4.45+.096*sin(2*pi*f+h*3.1)+.32*(1-fall)*sin(h*3.8)
            lip=exp(-((h-.964)/.029)**2)+.7*exp(-((h-.039)/.027)**2)
            ridge=(.5+.5*cos(tau*wave))**.69
            depth=.029+.036*fall+(.032+.055*fall)*ridge+.017*lip+.009*sin(9*h+17*f)
            return (x,-depth,upper-width*h-.007*sin(pi*2*wave)*fall)
        row=[point(h/64) for h in range(65)]
        row.extend([(x,.009,upper-width),(x,.009,upper)])
        rows.append(row)
    rings(rows)
    for i in (2,62):tube([(r[i][0],r[i][1]-.004,r[i][2]) for r in rows],.009,8)
    for j in range(8,122,4):
        x,y,z=rows[j][64];y+=.006
        tube([(x,y,z+.017),(x,y-.002,z-.012),(x,y+.002,z-.033)],lambda t:.013+.004*cos(t*tau),9)
        bead((x,y+.002,z-.034),(.018,.018,.021),9)
for side in (0,1):
    width=5.575 if side==0 else 4.025
    anchors=[-width+.08,-3.35,0,3.35,width-.08] if side==0 else [-width+.08,0,width-.08]
    for start,end in zip(anchors,anchors[1:]):
        u=start+(.01 if start==anchors[0] else .525);v=end-(.01 if end==anchors[-1] else .525)
        drape(u,v)
    for h in (-.805,.804):tube([(-width,-.018,h),(width,-.018,h)],.031,10)
    replacement=mesh('Festoons | gathered carved silk',stone)
    old=[o for o in col.objects if o.name.startswith('Festoons | pleated') and (abs(o.location.x)>1)==bool(side)]
    assert len(old)==2
    for o in old:o.data=replacement;o.name=replacement.name
    print('Drapery',side,len(replacement.polygons),flush=True)

# Retain each medallion profile and sculpt its isolated leaf islands in local coordinates.
for g in sorted({ob.data for ob in col.objects if ob.name.startswith('Garland |')},key=lambda m:m.name):
    import bmesh
    bm=bmesh.new();bm.from_mesh(g);seen=set();leafcount=0
    for v in bm.verts:
        if v in seen:continue
        island=[];queue=[v];seen.add(v)
        while queue:
            q=queue.pop();island.append(q)
            for e in q.link_edges:
                k=e.other_vert(q)
                if k not in seen:seen.add(k);queue.append(k)
        if len(island)!=90:continue
        island.sort(key=lambda k:k.index)
        coords=[q.co.copy() for q in island]
        if (coords[-10]-coords[0]).length<.188:continue
        leafcount+=1
        phase=rng.uniform(0,tau);variation=rng.uniform(.78,1.22)
        for j,k in enumerate(island):
            u=j//10/8;v=cos(j*tau/10);w=sin(j*tau/10);fade=sin(pi*u)
            k.co.y+=fade*(.009*cos(5*v+u*3.8+phase)+.006*sin(5.7*u+phase)-.012*w**6)*variation
            k.co.z+=.005*fade*sin(phase+4.5*u+v*4.2)
        if hypot(coords[0].x,coords[0].z)<.48:continue
        path=[]
        for j in range(9):
            row=[k.co for k in island[j*10:j*10+10]]
            path.append((row[2]+row[3])*.5+V((0,-.001,0)))
        tube(path,lambda t:.0048*(1-.79*t),7)
        for j in (2,3,4,5):
            for d in (-1,1):
                a=path[j];idx=1 if d<0 else 4
                c=island[(j+1)*10+idx].co;mid=(a+c)*.5+V((0,-.003,0))
                tube([a,mid,c],lambda t:.0024*(1-.64*t),6)
    bm.normal_update();bm.to_mesh(g);bm.free();g.update()
    assert leafcount>=30
    relief=mesh('Garland | leaf veins',stone)
    for ob in list(col.objects):
        if ob.data==g:put(relief,ob.location.copy(),ob.rotation_euler.z)
    print(g.name,leafcount,len(relief.polygons),flush=True)

camera0=D.objects['Stone | tribute'];camera0.data.lens=41.93;camera0.data.shift_y=41.93*(18.23-4.17)/(36*hypot(19.8,92.9))
main=D.objects['Capital | west light'];s.camera=main;s.view_settings.exposure=main['exposure_ev']
for screen in D.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.camera=main
b.context.view_layer.objects.active=main;s.render.filepath='//Stills/Beijing-Guangying/'
target=root/'Tiananmen-Guangying.blend';assert not target.exists()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target))
D=b.data;s=b.context.scene
assert not D.actions and not D.libraries and s.render.engine=='CYCLES'
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.image_settings.color_depth)==(3840,2160,100,'16')
assert all(im.packed_file and min(im.size)>0 for im in D.images if im.source=='FILE')
assert sum(o.name.startswith('Garland | leaf veins') for o in s.objects)==8
assert sum(o.name.startswith('Festoons | gathered') for o in s.objects)==4
print('PACKED',target.stat().st_size,len(s.objects),len(D.images),len(D.cameras),sum(len(g.polygons) for g in D.meshes if g.users),flush=True)
