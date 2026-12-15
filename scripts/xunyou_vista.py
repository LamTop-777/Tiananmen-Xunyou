import bpy
from mathutils import Vector
from math import sin, cos

s=bpy.context.scene
def glide(start,mm,p,q,u,v):
    cam=next(m.camera for m in s.timeline_markers if m.frame==start)
    _,end=cam['range'];cam.data.lens=mm
    for i in range(start-1,end+2):
        t=(i-start)/(end-start);w=.64*t+.36*t*t*(3-2*t)
        pos=Vector(p).lerp(Vector(q),w)
        pos+=Vector((.003*sin(i*.139),.004*cos(i*.21),.003*sin(i*.155)))
        target=Vector(u).lerp(Vector(v),w)
        cam.location=pos;cam.rotation_quaternion=(target-pos).to_track_quat('-Z','Y')
        cam.keyframe_insert('location',frame=i);cam.keyframe_insert('rotation_quaternion',frame=i)
        cam.data.dof.focus_distance=(target-pos).length
        cam.data.dof.keyframe_insert('focus_distance',frame=i)
glide(241,23,(1.87,-65,1.93),(.75,-54.4,2.25),(-1,-12,14.85),(0,-11,13.55))
glide(985,27,(-16,-490,5.56),(-10,-494,6.3),(0,-592,17),(0,-592,17.7))
glide(1129,29,(-21,-31,24.5),(-6,-46,48),(1,-255,6.2),(0,-306,1.25))
glide(1297,42,(-1.95,-169.3,2.3),(0,-165.17,2.66),(0,-15,13.05),(0,-15,14.6))
