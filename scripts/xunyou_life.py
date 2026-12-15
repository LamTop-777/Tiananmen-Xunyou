'''R4: small weight shifts about the original sole-level visitor origins.'''


def _xunyou_life():
    import bpy
    from math import sin, tau
    from random import Random

    scene = bpy.context.scene
    fps = scene.render.fps / scene.render.fps_base
    footprints = {}

    def sway(uniform, limit):
        # Independent slow shifts and smaller corrections. Preserve the R3 pose at 1.
        a, b = uniform(0, tau), uniform(0, tau)
        slow = tau / (fps * uniform(6.4, 14.8))
        fast = tau / (fps * uniform(2.9, 5.3))
        rest = .72*sin(a) + .28*sin(b)
        gain = limit / (1 + abs(rest))
        return (f'{gain:.10f}*(.72*sin({a:.9f}+(frame-1)*{slow:.10f})'
                f'+.28*sin({b:.9f}+(frame-1)*{fast:.10f})-({rest:.10f}))')

    counts = {}
    for name in ('66 | Square | visitors', '75 | Gate | side passage visitors',
                 '78 | Jinshui | crossing the bridges', '97 | Shicheng | walking parties'):
        counts[name] = 0
        for o in bpy.data.collections[name].objects:
            if (o.type != 'MESH' or not o.data.name.startswith('Visitor | ')
                    or o.hide_render or o.parent or o.constraints or o.animation_data
                    or o.modifiers or o.data.shape_keys or o.data.animation_data
                    or o.rotation_mode != 'XYZ' or any(o.rotation_euler[:2])
                    or any(o.delta_rotation_euler)):
                continue

            # Tilt the intact root, including parented hair. Never deform shared scans.
            mesh = o.data
            if mesh not in footprints:
                soles = [v.co for v in mesh.vertices if v.co.z < .08]
                footprints[mesh] = tuple(max(abs(p[i]) for p in soles) for i in (0, 1))
            x, y = footprints[mesh]
            uniform = Random('Xunyou R4 | ' + o.name).uniform
            # Pitch changes contact height by at most |y|*angle, roll by |x|*angle.
            # Split a sub-millimetre budget between them, keeping yaw and location fixed.
            budget = uniform(.00060, .00092)
            roll = uniform(.56, .81)
            pitch_limit = budget * (1-roll) / (y * o.scale.y)
            roll_limit = budget * roll / (x * o.scale.x)
            for axis, limit in enumerate((pitch_limit, roll_limit)):
                o.driver_add('rotation_euler', axis).driver.expression = sway(uniform, limit)
            counts[name] += 1

    print('XUNYOU LIFE', sum(counts.values()), counts, flush=True)


_xunyou_life()


def fix_walk():
    import bpy
    import numpy as np
    from math import sin, cos, pi, asin

    group=bpy.data.collections['Xunyou | strolling couples']
    # Omit one route crossing the south bed and the simultaneous near-duplicate by the museum.
    lawn=[o for o in group.objects if abs(o.location.x-33.934)<.002 and abs(o.location.y+499.310)<.002]
    twins=[o for o in group.objects if 'japanese-woman' in o.name.lower() and o.name.endswith('.010')]
    print('ROUTES',[o.name for o in lawn+twins],flush=True)
    assert len(lawn)==len(twins)==1
    for o in lawn+twins:bpy.data.objects.remove(o,do_unlink=True)
    for o in group.objects:o.scale.y=1
    for mesh in {o.data for o in group.objects}:
        keys=mesh.shape_keys.key_blocks
        assert len(keys)==13
        xyz=np.empty(3*len(mesh.vertices),'f');keys[0].data.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
        x,y,z=xyz.T;leg=np.clip((.493-z/z.max())/.41,0,1);side=np.tanh(x*48)
        for j,k in enumerate(list(keys)[1:]):
            t=j*pi/6
            pose=np.empty_like(xyz);k.data.foreach_get('co',pose.ravel())
            # Match 0.585 m of travel per stance. The returning foot eases through lift.
            planted=.585/pi*asin(sin(t))
            ystep=np.where(side*cos(t)>=-1e-6,planted,.2925*sin(t))
            pose[:,1]+=leg*side*(ystep-.246*sin(t))
            k.data.foreach_set('co',pose.ravel())
    print('STANCES',len(group.objects),'walkers',flush=True)


fix_walk()
