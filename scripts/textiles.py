from pathlib import Path
import ast
root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    source=ast.parse((root/mod).read_text(encoding='utf8'))
    source.body=[n for n in source.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(source,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(33457)
assert Path(D.filepath).name=='Tiananmen-Beijing.blend'
vis=D.collections['66 | Square | visitors'];people=sorted({o.data for o in vis.objects},key=lambda g:g.name)
for g in people:
    for m in g.materials:
        t=m.node_tree;p=shader(m);n=next(n for n in t.nodes if n.type=='HUE_SAT')
        old=n.inputs['Hue'].links[0].from_node;t.nodes.remove(old);n.inputs['Hue'].default_value=.5
        tex=node(t,'TexCoord',-2470,1570);pos=tex.outputs['Object'];xyz=node(t,'SeparateXYZ',-2270,1930);drive(t,xyz.inputs[0],tex.outputs['Generated'])
        cloth=remap(t,xyz.outputs[2],.77,.865,1,0,-1790,1960)
        main=grain(t,mapped(t,pos,(1,1,3.78),-2150,1400),9.7,-1870,1460)
        fiber=grain(t,mapped(t,pos,(1,1,.24),-2160,1020),430,-1890,898)
        wave=remap(t,main,.256,.769,.638,1.137,-1620,1590)
        folds=mix(t,cloth,n.outputs[0],wave,'MULTIPLY',-1209,1741)
        fleck=remap(t,fiber,.224,.769,.552,1.265,-1469,1001)
        base=mix(t,.6,folds,fleck,'MULTIPLY',-847,1614)
        setlink(t,p.inputs[0],base)
        p.inputs['Sheen Weight'].default_value=.079;p.inputs['Specular IOR Level'].default_value=.181
        setlink(t,p.inputs['Roughness'],remap(t,fiber,.28,.72,.475,.817,-919,859))
        for i,(src,depth) in enumerate(((main,.0048),(fiber,.00055))):
            bump=node(t,'Bump',-642+287*i,1219);bump.inputs['Distance'].default_value=depth;bump.inputs['Strength'].default_value=.58
            drive(t,bump.inputs['Height'],src)
            if p.inputs['Normal'].is_linked:drive(t,bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
            setlink(t,p.inputs['Normal'],bump.outputs[0])
        for unused in [v for v in t.nodes if v.type!='OUTPUT_MATERIAL' and v.outputs and not any(s.is_linked for s in v.outputs)]:t.nodes.remove(unused)
    pts=np.empty(len(g.vertices)*3,'f');g.vertices.foreach_get('co',pts);pts=pts.reshape(-1,3)
    normals=np.empty(len(g.vertices)*3,'f');g.vertices.foreach_get('normal',normals);normals=normals.reshape(-1,3)
    x,y,z=pts.T;phase=rng.random()*tau;f=z/z.max();fabric=np.clip((.822-f)*42,0,1)*np.clip((f-.07)*37,0,1)
    crumple=np.sin(103*z+2.6*np.sin(14*x+19*y)+phase)*np.sin(13*x+21*y-12*z)
    drape=np.sin(28*x+46*y+3.1*np.sin(6*z+2*x)+phase)*np.sin(18.4*x-17*y)
    pts+=normals*(fabric*(.0036*crumple+.0046*drape))[:,None];g.vertices.foreach_set('co',pts.ravel());g.update()
# Avoid matching static silhouettes in the foreshortened view along the avenue.
cam=D.objects['Square | spring light'];matrix=cam.matrix_world.inverted();previous=[]
for o in sorted(vis.objects,key=lambda o:(cam.location-o.location).length):
    x,y,z=matrix@(o.location+V((0,0,.83)))
    if z>=0 or abs(x/z)>.228 or abs(y/z)>.144:continue
    if z> -72 and ('hoodie' in o.data.name or 'shopping' in o.data.name):
        o.data=next(g for g in people if ('walking' in g.name or 'casual' in g.name) and g not in previous[-4:])
    if o.data in previous[-5:]:o.data=rng.choice([g for g in people if g not in previous[-6:]])
    previous.append(o.data)
cam.data.dof.aperture_fstop=7.1
print('Dressed',len(people),'sources',len(previous),'in the long view',flush=True)
target=root/'Beijing-Axis.blend';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True);b.ops.wm.open_mainfile(filepath=str(target));s=b.context.scene;D=b.data
assert len(D.collections['66 | Square | visitors'].objects)==380 and s.render.engine=='CYCLES'
assert all(i.packed_file and min(i.size)>0 for i in D.images if i.source=='FILE')
assert sum(o.get('bridge')==0 for o in s.objects)==38 and sum(o.name.startswith('Linghua | panelled leaf') for o in s.objects)==72
assert sum('order' in o and o.name.startswith('Tiananmen | ') for o in s.objects)==80 and not D.actions
print('Verified',len(s.objects),len(D.images),len(D.cameras),sum(len(g.polygons) for g in D.meshes if g.users),flush=True)
