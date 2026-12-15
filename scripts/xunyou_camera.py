import bpy as b
from math import sin,cos,pi
from mathutils import Vector as V

D=b.data;s=b.context.scene
shots=[
 ('01 Avenue',144,45,(-74,-138.85,1.82),(-70.6,-138.8,1.81),(-8,-13,13.8),(-4,-13,13.5)),
 ('02 Cotton lamps',96,62,(-69.1,-146,2.3),(-67.4,-146.4,2.52),(-50.7,-139.28,11.76),(-50.7,-139.28,12.14)),
 ('03 Jinshui',168,31,(1.88,-56,1.99),(1.24,-50.3,2.27),(-2,-14,9.73),(-.94,-14,8.81)),
 ('04 Threshold',168,22,(-.78,-23.58,1.67),(-.47,-15.28,1.68),(.31,-13.3,2.88),(.8,-3.1,2.92)),
 ('05 Great hall',144,34,(-73,-384,4.37),(-74.85,-388.3,4.66),(-223,-399,16.73),(-223,-402,16.92)),
 ('06 Flower scroll',120,48,(-95.5,-328,1.71),(-96.4,-330.6,1.83),(-119.3,-336,.71),(-120,-343,2.08)),
 ('07 Museum',144,34,(77.6,-390.4,4.82),(76,-394.5,4.51),(223,-397,16.2),(223,-400,16.65)),
 ('08 Memorial hall',144,31,(-14,-495,6.14),(-10.5,-497,5.74),(0,-592,16.91),(0,-592,17.9)),
 ('09 Terrace',168,30,(7.4,-17.68,15.55),(9.3,-17.68,15.61),(0,-240,6.87),(1,-240,4.75)),
 ('10 Gate',144,43,(-1.26,-165.24,1.86),(0,-165.17,1.89),(0,-15,13.1),(0,-15,14.05))]
assert sum(row[1] for row in shots)==1440
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
cut=D.collections.new('Xunyou | 60 seconds');s.collection.children.link(cut)
start=1
for name,count,mm,p,q,u,v in shots:
    g=D.cameras.new('XY | '+name);g.lens=mm;g.clip_start=.055;g.clip_end=5600
    o=D.objects.new(g.name,g);cut.objects.link(o);o.rotation_mode='QUATERNION'
    g.dof.use_dof=True;g.dof.aperture_fstop=6.3 if mm<60 else 8;g.dof.aperture_blades=9
    m=s.timeline_markers.new(name,frame=start);m.camera=o
    for k in range(-1,count+1):
        t=k/(count-1);a=(start+k)/24;f=.64*t+.36*t*t*(3-2*t)
        eye=V(p).lerp(V(q),f);aim=V(u).lerp(V(v),f)
        eye+=V((.004*sin(3.34*a),.003*cos(5.2*a),.004*sin(3.73*a)))
        aim.x+=.013*cos(1.54*a);aim.z+=.008*sin(2.25*a)
        o.location=eye;o.rotation_quaternion=(aim-eye).to_track_quat('-Z','Y')
        o.keyframe_insert('location',frame=start+k);o.keyframe_insert('rotation_quaternion',frame=start+k)
        g.dof.focus_distance=(eye-aim).length;g.dof.keyframe_insert('focus_distance',frame=start+k)
    o['range']=[start,start+count-1];start+=count
s.frame_start=1;s.frame_end=1440;s.render.fps=24;s.render.fps_base=1
s.frame_set(1);s.camera=cut.objects[0]
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.adaptive_threshold=.014
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
s.render.filepath='//Film-Xunyou/frames/';s.render.use_persistent_data=True
for frame,ev in [(1,.51),(144,.51),(145,.46),(240,.46),(241,.54),(408,.54),(409,.69),(474,1.22),(534,1.93),(576,2.04),(577,.94),(720,.94),(721,.54),(840,.54),(841,.58),(984,.58),(985,.87),(1128,.87),(1129,.38),(1296,.38),(1297,.51),(1440,.51)]:
    s.view_settings.exposure=ev;s.keyframe_insert('view_settings.exposure',frame=frame)
s.frame_set(1);s.render.use_motion_blur=True;s.render.motion_blur_shutter=.38
print('CAMERAS',[(m.frame,m.camera.name) for m in s.timeline_markers],flush=True)
