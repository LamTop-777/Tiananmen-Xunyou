from pathlib import Path
from math import sin, cos, pi, tau
import bpy as b
import bmesh

root = Path(__file__).resolve().parent
D = b.data
s = b.context.scene
assert Path(D.filepath).name == 'Axis-Model-v10.blend'
out = root / 'Study-v11'
out.mkdir(exist_ok=True)

# The old flowers span the two faces. Identify their isolated prisms by depth.
panels = [o for o in s.objects if o.type == 'MESH' and o.name.startswith('06 | Bridge relief')]
assert len(panels) == 7, [o.name for o in panels]
for obj in panels:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    remove = []
    counts = [0, 0]
    for v in bm.verts:
        if v.tag:
            continue
        stack = [v]
        v.tag = True
        island = []
        while stack:
            p = stack.pop()
            island.append(p)
            for edge in p.link_edges:
                q = edge.other_vert(p)
                if not q.tag:
                    q.tag = True
                    stack.append(q)
        xs = [p.co.x for p in island]
        depth = max(xs)-min(xs)
        for i, (n, span) in enumerate([(8, .172), (16, .168)]):
            if len(island) == n and abs(depth-span) < .00002:
                remove.extend(island)
                counts[i] += 1
    assert counts == [672, 56], counts
    bmesh.ops.delete(bm, geom=remove, context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

col = D.collections.new('20 | Carved lotus and vines')
s.collection.children.link(col)
stone = D.materials['Carved limestone']

# One reusable pair of carved faces for each longitudinal station. The top and
# bottom edges follow the actual chord of the slab, not a flat tangent plane.
def mould(station):
    verts, faces = [], []
    def height(u):
        return .071 + .68*sin(pi*(2*station+1+u)/28)**2
    def relief(x, y, z):
        t = max(-1, min(1, y/.896))
        return x, y, z + (height(-.896)*(1-t)+height(.896)*(1+t))*.5
    def patch(fn, rows, cols):
        start = len(verts)
        for j in range(rows+1):
            for k in range(cols+1):
                verts.append(relief(*fn(j/rows, 2*k/cols-1)))
                if j and k:
                    n = start+j*(cols+1)+k
                    face = (n-cols-2, n-1, n, n-cols-1)
                    faces.append(face if side > 0 else face[::-1])
    for side in (-1, 1):
        for center in (-.59, 0, .59):
            for i in range(8):
                angle = i*tau/8
                def petal(t, v):
                    q = .016+.123*t
                    w = .049*(.045+sin(pi*t)**.66)*(.7+.61*t)
                    u = v*w+.008*sin(pi*t)*sin(2*angle+.7)
                    lobes = 1-.26*cos(2*pi*v)
                    rise = .035*sin(pi*t)**.64*(1-v*v)*lobes
                    return side*(.056+rise), center+1.53*(q*cos(angle)-u*sin(angle)), .451+q*sin(angle)+u*cos(angle)
                patch(petal, 18, 12)
        for c in (-.295,.295):
            for sign in (-1,1):
                def vine(t, v):
                    a = t*tau*1.15
                    r = .097*(1-.91*t)+.009*v
                    return side*(.056+.016*(1-v*v)), c+sign*(.16-r*cos(a))*.62, .45+sign*(.029+r*sin(a))
                patch(vine, 40, 6)
                def leaf(t, v):
                    y = .17*t-.077
                    z = .092+.023*sin(pi*t)+v*(.022*sin(pi*t)+.0003)
                    return side*(.056+.024*sin(pi*t)*(1-v*v)), c+sign*y,.45+sign*z
                patch(leaf, 18, 8)
    g = D.meshes.new('Stone carving %02d'%station)
    g.from_pydata(verts, [], faces)
    g.materials.append(stone)
    g.update()
    assert not g.validate(), g.name
    for f in g.polygons:
        f.use_smooth = True
    return g

for j in range(14):
    g = mould(j)
    for x in (-53,-29,-15,0,15,29,53):
        for side in (-1, 1):
            obj = D.objects.new('Lotus | %d %d %d'%(x,side,j),g)
            obj.location = (x+side*(4.5 if not x else 3), -60+2*j, 0)
            col.objects.link(obj)
assert len(col.objects)==196
prefs = b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
for d in prefs.get_devices_for_type('OPTIX'):
    d.use = d.type == 'OPTIX'
s.render.filepath = '//Study-v11/'
s.camera = D.objects['Gallery']
s.cycles.samples = 64
target = root/'Axis-Model-v11.blend'
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
b.ops.wm.open_mainfile(filepath=str(target))
s=b.context.scene
imgs=[i for i in b.data.images if i.source=='FILE']
assert len(imgs)==15 and all(i.packed_file and min(i.size)>0 for i in imgs)
assert not b.data.actions and len(b.data.cameras)==22 and s.render.engine=='CYCLES'
print('REOPEN OK',len(imgs),len(b.data.collections['20 | Carved lotus and vines'].objects),flush=True)
s.render.use_persistent_data=True
for name in ['Carving','Bridge','Gallery','Hall','North vista','Square']:
    s.camera=b.data.objects[name]
    s.cycles.samples=36 if name=='Carving' else 24
    s.view_settings.exposure=-.57 if name=='Hall' else -1.55
    s.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
