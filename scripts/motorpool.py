from pathlib import Path
import bpy as b
import numpy as np
from math import pi
from mathutils import Matrix,Vector
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
D=b.data;s=b.context.scene
cars=[]
for path in sorted((root/'Traffic-CC0').glob('*.glb')):
    before=set(D.objects);old=set(D.images)
    b.ops.import_scene.gltf(filepath=str(path),import_pack_images=True)
    added=set(D.objects)-before;models=[o for o in added if o.type=='MESH']
    assert len(models)==1
    o=models[0];g=o.data;g.transform(o.matrix_world);o.parent=None;o.matrix_world=Matrix.Identity(4)
    for other in added-{o}:D.objects.remove(other,do_unlink=True)
    for i in set(D.images)-old:
        if not i.packed_file:i.pack()
        i.name=path.stem+' | '+i.name
    pts=np.empty(len(g.vertices)*3,'f');g.vertices.foreach_get('co',pts);pts=pts.reshape(-1,3)
    extent=np.ptp(pts,axis=0);rot=Matrix.Rotation(pi/2 if extent[1]>extent[0] else 0,4,'Z')
    center=(np.min(pts,axis=0)+np.max(pts,axis=0))/2;center[2]=np.min(pts[:,2]);width=5.03 if 'minivan' in path.stem else 4.71
    g.transform(rot@Matrix.Scale(width/max(extent[:2]),4)@Matrix.Translation(-Vector(center)));g.update()
    o.name=g.name='Avenue | '+path.stem;o.location=(5.42*(len(cars)%2-.5),0,5.1-2.25*(len(cars)//2));cars.append(o)
    print('MODEL',len(cars),path.stem,list(np.round(extent*width/max(extent[:2]),3)),len(g.polygons),flush=True)
assert len(cars)>3
b.ops.wm.save_as_mainfile(filepath=str(root/'Traffic-CC0'/'sources.blend'),compress=True)
world=D.worlds.new('Studio');s.world=world;world.color=(.4,.4,.4)
for x in (-5,5):
    l=D.lights.new('Softbox','AREA');l.energy=1580;l.size=9
    ob=D.objects.new(l.name,l);s.collection.objects.link(ob);ob.location=(x,-6,10);ob.rotation_euler=(Vector((0,0,2))-ob.location).to_track_quat('-Z','Y').to_euler()
c=D.cameras.new('Camera');o=D.objects.new(c.name,c);s.collection.objects.link(o);o.location=(0,-22,4);o.rotation_euler=(Vector((0,0,2.48))-o.location).to_track_quat('-Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=10.96;s.camera=o
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.render.resolution_x=1340;s.render.resolution_y=1120;s.render.resolution_percentage=100
s.render.filepath=str(root/'Inspection'/'vehicles.png');b.ops.render.render(write_still=True)
