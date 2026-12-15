import bpy as b
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import ceil

D=b.data;s=b.context.scene
axes=(-29,-14,0,14,29)
portals=D.collections['44 | Portals | inward open leaves']
hinges=[o for o in portals.objects if o.type=='EMPTY']
assert len(hinges)==20
def bay(x):return min(axes,key=lambda a:abs(x-a))
def radius(a):return 2.42 if a else 3.15
def spring(a):return 3.4 if a else 4.2
def vault(a):return D.objects['10 | Vault '+str(a)]
wall=D.objects['01 | Gate | Cinnabar']

def test(label):
    b.context.view_layer.update();dp=b.context.evaluated_depsgraph_get()
    def tree(o,offset=0):
        ob=o.evaluated_get(dp);mat=ob.matrix_world.copy();mat.translation.y-=offset
        return BVHTree.FromPolygons([mat@v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
    shell=tree(wall);arches={a:tree(vault(a)) for a in axes}
    overlap=[];gap=100
    for o in portals.objects:
        if not o.parent or o.type!='MESH':continue
        a=bay(o.parent.location.x);dy=175.5 if o.parent.location.y>100 else 0
        obj=tree(o,dy);ar=arches[a];n=len(obj.overlap(shell))+len(obj.overlap(ar))
        if n:overlap.append((o.name,n))
        if o.name.startswith('Portal | rebated boards'):
            for v in o.data.vertices:
                point=o.matrix_world@v.co-Vector((0,dy,0));gap=min(gap,ar.find_nearest(point)[3])
    print('PORTAL',label,'overlapping parts',len(overlap),'triangle pairs',sum(n for k,n in overlap),'nearest board vertex',round(gap,4),overlap[:3],flush=True)
    return len(overlap)

if __name__=='verify':
    assert test('reloaded')==0
else:
    assert test('baseline')>0
    # Match the back of the reveal to existing brick courses, not the camera projection.
    y0=-18.5;pitch=37/31
    y1,y2,y3=[y0+i*pitch for i in (1,4,5)]
    def lift(y,a):return (radius(a)-.36)*max(0,min(1,(y-y0)/pitch,(y3-y)/pitch))
    bm=bmesh.new();bm.from_mesh(wall.data)
    for y in (y1,y2,y3):
        faces=[f for f in bm.faces if len(f.verts)==4 and all(3.39<v.co.z<7.36 for v in f.verts)]
        assert len(faces)>=400
        geom=faces+list({e for f in faces for e in f.edges})+list({v for f in faces for v in f.verts})
        bmesh.ops.bisect_plane(bm,geom=geom,plane_co=(0,y,0),plane_no=(0,1,0),dist=.00001)
    for v in bm.verts:
        if 3.39<v.co.z<7.36 and y0+.001<v.co.y<y3:v.co.z+=lift(v.co.y,bay(v.co.x))
    bm.to_mesh(wall.data);bm.free();wall.data.update()
    for h in hinges:
        a=bay(h.location.x);r=radius(a);d=1 if h.location.x>a else -1
        h.location.x=a+d*(r-.286);h.scale.x=(r-.299)/(r-.17)
    for a in axes:
        g=vault(a).data;r=radius(a);z=spring(a)
        for v in g.vertices:
            if v.co.z>z+.0001:v.co.z+=lift(v.co.y,a)
        g.update()
        bm=bmesh.new();bm.from_mesh(g)
        rows=ceil((r-.36)/.35)
        brick_slot=next(p.material_index for p in g.polygons if p.center.z>z+.3)
        for side in (-1,1):
            for row in range(rows):
                for j in range(5):
                    left=y0+j*pitch+.005;right=left+pitch-.01
                    pts=[]
                    for sgn in (-1,1):
                        for y,k in [(left,0),(right,0),(right,1),(left,1)]:
                            pts.append(bm.verts.new((a+side*(r-.055)+sgn*.017,y,z+lift(y,a)*(row+.012+k*.976)/rows)))
                    for ring in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                        face=bm.faces.new([pts[i] for i in ring]);face.material_index=brick_slot
        bm.to_mesh(g);bm.free();g.update()
    assert test('recessed')==0
